# EncFS4win maintenance fork

This fork starts at upstream `v1.11.0-beta.4` (not the older upstream default
branch). Its first prerelease is `1.11.0-beta.5-suebi.1`.

## Changes

- Fix directory enumeration reporting uninitialized file sizes and timestamps.
  EncFS now passes no attributes to the FUSE directory filler, so Dokan obtains
  complete decrypted attributes through `getattr`. This addresses upstream #155.
- Initialize the actual Windows stat structure size in the read-only workaround.
- Use the GUI executable's own resource instance instead of a private global
  from Dokan. Remove the dependency on Dokan's private object files and use the
  official x86 import libraries instead.
- Align the installer defaults with Dokan 2.0.4 and the fork version, and correct
  the name of the temporary Dokan installer removed during cleanup.
- Add a Windows build entry point with checked exit codes and pinned source
  revisions. It uses OpenSSL 1.1.1w instead of upstream beta.4's 1.1.1n.
- Add a real mounted-volume regression for enumeration, timestamps, file types,
  CopyFileW in both directions, content hashes, nested directories, overwrite,
  truncation, rename and deletion.

## Build on Windows

Install Visual Studio 2019/2022 C++ Build Tools, a Windows SDK, native Windows
Perl (such as Strawberry Perl), Git, and the Dokan 2.0.4 SDK/runtime. The build
uses the installed Dokan driver and official x86 import libraries; it does not
replace or build a kernel driver. Only the Win32 Release configuration is
supported by this build entry point.

```powershell
.\build-windows.ps1 -Perl C:\Strawberry\perl\bin\perl.exe
```

If needed, supply `-DokanSdk 'C:\Program Files\Dokan\Dokan Library-2.0.4'`.
Dependencies are fetched into ignored `deps/`, and portable files are placed in
`build/portable/`. A mounted-volume test additionally requires Python 3.

## Regression test

Choose an unused drive letter. The runner refuses occupied letters, creates a
new encrypted test volume with a synthetic password, and unmounts its own volume
in a `finally` block. Test files and JSON reports remain in the temporary folder
printed by the runner. No existing encrypted folder is accepted as input.
Unmounting uses the Dokan API directly, rather than `dokanctl /u`, which requires
an elevated process. The runner waits for the drive letter to disappear before
reusing it.

```powershell
python tests/windows_metadata.py --binary build/portable/encfs.exe --drive K: --mode standard
python tests/windows_metadata.py --binary build/portable/encfs.exe --drive K: --mode paranoia
python tests/windows_metadata.py --binary build/portable/encfs.exe --creator-binary 'C:\Program Files (x86)\encfs\encfs.exe' --drive K: --mode standard
```

To reproduce the original bug, pass the original beta.4 executable and add
`--expect-broken`. The optional `--creator-binary` creates a fresh test volume
with the old version and verifies the new version against those existing data.
Do not run the old `tests/normal.t.pl` unchanged on a personal
computer: it hard-codes drive Z:, which may already be in use.

## Portable use

Keep all five binaries together (`encfs.exe`, `encfsctl.exe`, `encfsw.exe`,
`libcrypto-1_1.dll`, `libssl-1_1.dll`) and keep the icon beside them. Dokan 2.0.4
must be installed. Unmount volumes and exit the old tray application before
starting this fork's `encfsw.exe`. No encrypted-volume conversion is introduced.

This is a focused maintenance prerelease. It is not a full audit of EncFS or a
migration to a currently supported OpenSSL major release. The upstream legacy
installer and x64/Debug projects have not been modernized.
