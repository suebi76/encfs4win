[CmdletBinding()]
param(
    [string]$DokanSdk = "$env:ProgramFiles\Dokan\Dokan Library-2.0.4",
    [string]$Perl = 'perl.exe'
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = $PSScriptRoot

function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with exit code $LASTEXITCODE" }
}
function Get-Source([string]$Name, [string]$Url, [string]$Ref, [string]$Commit) {
    $path = Join-Path $root "deps\$Name"
    if (!(Test-Path -LiteralPath $path)) {
        Invoke-Checked 'git' @('clone', '--depth', '1', '--branch', $Ref, $Url, $path)
    }
    $actual = (& git -C $path rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0 -or $actual -ne $Commit) {
        throw "Unexpected source revision for $Name. Expected $Commit, got $actual"
    }
    return $path
}

# Import the compiler environment for this process only. No global PATH changes.
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (!$vs) { throw 'Visual Studio C++ Build Tools are required.' }
$vcvars = Join-Path $vs 'VC\Auxiliary\Build\vcvars32.bat'
$toolset = if ($vs -match '\\2019\\') { 'v142' } else { 'v143' }
$compilerEnvironment = & $env:ComSpec /d /c "call `"$vcvars`" >nul && set"
if ($LASTEXITCODE -ne 0) { throw 'Could not initialize the x86 compiler.' }
foreach ($line in $compilerEnvironment) {
    if ($line -match '^([^=]+)=(.*)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
    }
}
$Perl = (Get-Command $Perl -ErrorAction Stop).Source
$perlPlatform = & $Perl -e 'print $^O'
if ($perlPlatform -ne 'MSWin32') { throw 'Use native Windows Perl (for example Strawberry Perl), not MSYS Perl.' }
if (!(Test-Path -LiteralPath "$DokanSdk\x86\lib\dokanfuse2.lib")) {
    throw "Dokan 2.0.4 SDK with x86 import libraries is required at $DokanSdk"
}

$openssl = Get-Source 'openssl' 'https://github.com/openssl/openssl.git' 'OpenSSL_1_1_1w' 'e04bd3433fd84e1861bf258ea37928d9845e6a86'
$null = Get-Source 'tinyxml2' 'https://github.com/leethomason/tinyxml2.git' '9.0.0' '1dee28e51f9175a31955b9791c74c430fe13dc82'
$logging = Get-Source 'easyloggingpp' 'https://github.com/amrayn/easyloggingpp.git' 'v9.97.0' '49da71da884d1e756a51df617437b87071c2b1a7'
$dokan = Get-Source 'dokan' 'https://github.com/dokan-dev/dokany.git' 'v2.0.4.1000' '3d91b76caf1cece908825408d63f1ba51525181d'
# Apply the upstream Windows header compatibility patch, once.
& git -C $logging apply --reverse --check "$root\deps\easyloggingpp.patch" 2>$null
if ($LASTEXITCODE -ne 0) {
    Invoke-Checked 'git' @('-C', $logging, 'apply', '--ignore-whitespace', "$root\deps\easyloggingpp.patch")
}
$dokanLib = Join-Path $dokan 'Win32\Release'
$null = New-Item -ItemType Directory -Force $dokanLib
Copy-Item -LiteralPath "$DokanSdk\x86\lib\dokan2.lib", "$DokanSdk\x86\lib\dokanfuse2.lib" -Destination $dokanLib

$install = Join-Path $openssl 'install-dir'
if (!(Test-Path -LiteralPath "$install\lib\libcrypto.lib")) {
    Push-Location $openssl
    try {
        Invoke-Checked $Perl @('Configure', 'VC-WIN32', 'no-asm', 'no-tests', "--prefix=$install", "--openssldir=$install\SSL")
        Invoke-Checked 'nmake.exe' @('/nologo')
        Invoke-Checked 'nmake.exe' @('/nologo', 'install_sw')
    } finally { Pop-Location }
}
$env:OPENSSL_ROOT = $install
$env:DOKAN_ROOT = $dokan
Push-Location $root
try {
    Invoke-Checked 'msbuild.exe' @('encfs\encfs.sln', '/m', '/p:Configuration=Release', '/p:Platform=x86', "/p:PlatformToolset=$toolset", '/verbosity:minimal')
    $out = Join-Path $root 'build\portable'
    $null = New-Item -ItemType Directory -Force $out
    foreach ($name in 'encfs.exe', 'encfsctl.exe', 'encfsw.exe') {
        Copy-Item -LiteralPath "$root\encfs\Release\$name" -Destination $out
    }
    Copy-Item -LiteralPath "$install\bin\libcrypto-1_1.dll", "$install\bin\libssl-1_1.dll", "$root\encfs\win\dialog-password.ico" -Destination $out
    Copy-Item -LiteralPath "$root\FORK.md" -Destination "$out\README.md"
    $licenses = Join-Path $out 'licenses'
    $null = New-Item -ItemType Directory -Force $licenses
    Copy-Item -LiteralPath "$root\COPYING", "$root\COPYING.GPL", "$root\COPYING.LGPL", "$root\AUTHORS" -Destination $licenses
    Copy-Item -LiteralPath "$openssl\LICENSE" -Destination "$licenses\OpenSSL-LICENSE.txt"
    Copy-Item -LiteralPath "$root\deps\tinyxml2\LICENSE.txt" -Destination "$licenses\tinyxml2-LICENSE.txt"
    Copy-Item -LiteralPath "$logging\LICENSE" -Destination "$licenses\easyloggingpp-LICENSE.txt"
    Write-Output "Portable build: $out (requires installed Dokan 2.0.4)"
} finally { Pop-Location }
