# EncFS4win maintenance fork

An independent maintenance fork of [jetwhiz/encfs4win](https://github.com/jetwhiz/encfs4win),
the Windows port of [EncFS](https://github.com/vgough/encfs).

**Current fork release: `1.11.0-beta.5-suebi.1`**

[Download the prerelease](https://github.com/suebi76/encfs4win/releases/tag/v1.11.0-beta.5-suebi.1)
| [Changelog](CHANGELOG.md)
| [Build and test instructions](FORK.md)
| [Validation results](VALIDATION.md)
| [Report a bug](https://github.com/suebi76/encfs4win/issues/new/choose)

## What this project does

EncFS exposes an encrypted directory as a virtual Windows drive. Applications
access decrypted files through that drive while the underlying directory stores
encrypted files. The `encfsw.exe` tray application manages mounts, and
`encfs.exe` provides the command-line interface. The filesystem interface uses
[Dokan](https://github.com/dokan-dev/dokany).

This fork starts from upstream `v1.11.0-beta.4`. It focuses on repeatable
Windows builds and fixes that can be demonstrated with mounted-volume tests.
It is maintained independently of the original project.

## Why this fork exists

Upstream beta.4 can report implausibly large file sizes and incorrect timestamps
in Windows directory listings. A file may open normally while Explorer refuses
to copy it because the reported size is enormous. This is tracked in upstream
[issue #155](https://github.com/jetwhiz/encfs4win/issues/155).

EncFS supplied a partially initialized attribute structure to the directory
filler. Dokan used the unset size and timestamp fields. This fork passes no
attributes at that point, allowing Dokan to request complete decrypted
attributes through `getattr`.

The release also fixes a stat-structure initialization size and the GUI's
dependency on a private Dokan resource-instance variable. See the
[changelog](CHANGELOG.md) for all changes.

## Requirements

| Component | Requirement |
| --- | --- |
| Platform | Windows; tested environment and limits are recorded in [VALIDATION.md](VALIDATION.md) |
| Application | Win32 Release executables; also tested on a Windows x64 host |
| Filesystem runtime | Dokan **2.0.4.1000** installed separately |
| Runtime dependencies | Keep the two supplied OpenSSL DLLs beside the executables; the Microsoft Visual C++ x86 runtime may also be required |

The current release is a **portable prerelease**. It does not contain a setup
wizard, a kernel driver, or an automatic updater. The repository's historical
installer scripts are not published as a tested installer for this fork.

## Download and run

1. Open the [release page](https://github.com/suebi76/encfs4win/releases/tag/v1.11.0-beta.5-suebi.1).
2. Download `encfs4win-1.11.0-beta.5-suebi.1-win32-portable.zip` and `SHA256SUMS.txt`.
3. Check the ZIP's SHA-256 hash against the checksum file:

   ```powershell
   Get-FileHash .\encfs4win-1.11.0-beta.5-suebi.1-win32-portable.zip -Algorithm SHA256
   ```

4. Extract the complete ZIP into a dedicated folder. Keep the executable files,
   DLLs and icon together.
5. Make sure Dokan 2.0.4.1000 is installed.
6. Start `encfsw.exe` and use the tray application to mount your encrypted
   directory on an unused drive letter, such as `F:`.

To check the executable version:

```powershell
.\encfs.exe --version
```

For command-line mounting, an example using an existing encrypted directory is:

```powershell
.\encfs.exe "C:\Encrypted" F:
```

Replace the example path and choose an unused drive letter. See the
[EncFS manual](encfs/encfs.pod) for command-line options and configuration.

## Upgrading from upstream beta.4

Back up the encrypted directory, including its EncFS configuration file, before
changing software versions. Unmount volumes and exit the old tray application
before starting the fork. Extract the fork into its own folder and update any
Start menu or desktop shortcuts to point to that folder's `encfsw.exe`.

This release introduces no encrypted-volume format conversion. A test volume
created with beta.4 was successfully remounted with this fork. That test does
not replace checking your own backup and configuration. Do not remove the
shared Dokan runtime when replacing the EncFS application.

## Build from source

Install Git, Visual Studio 2019 or 2022 C++ Build Tools, a Windows SDK, native
Windows Perl, and the Dokan 2.0.4 SDK/runtime. Then run:

```powershell
git clone --branch maintenance https://github.com/suebi76/encfs4win.git
cd encfs4win
.\build-windows.ps1 -Perl C:\Strawberry\perl\bin\perl.exe
```

The script checks native-command failures and pins dependency source revisions.
It downloads sources into `deps/` and produces `build/portable/`. It does not
install or replace a kernel driver. The supported build configuration is
**Win32 Release**. Details and regression commands are in [FORK.md](FORK.md).

## Testing and project status

The mounted-volume regression covers directory sizes, timestamps, file types,
Windows file copies in both directions, content hashes, nested directories,
umlauts and spaces, overwrite, truncate, rename and deletion. It also supports
creating a fresh test volume with an older executable before remounting it with
the fork.

The first release passed standard-mode, paranoia-mode and beta.4-upgrade tests.
The original enumeration defect was reproduced separately. All tests use newly
created test volumes. See [VALIDATION.md](VALIDATION.md) for the recorded results
and coverage limits.

This is a focused maintenance prerelease, not a full security audit. It retains
the legacy OpenSSL 1.1.1 line. There is no claim of complete Unicode, symlink,
x64-build, or legacy-installer support. Historical upstream documentation and
build scripts remain in the repository; use [FORK.md](FORK.md) for this fork's
current build procedure.

## Contributing and support

- [Contributing guidelines](CONTRIBUTING.md)
- [Support and troubleshooting](SUPPORT.md)
- [Security policy and private vulnerability reporting](SECURITY.md)
- [Pull requests](https://github.com/suebi76/encfs4win/pulls)

Bug reports and contributions are welcome. Maintenance is best effort; there
is no guaranteed response time or release schedule.

## License and credits

The EncFS library is licensed under the LGPL and the main programs under the
GPL. See [COPYING](COPYING), [COPYING.LGPL](COPYING.LGPL) and
[COPYING.GPL](COPYING.GPL) for the applicable terms and third-party notices.
This fork preserves the existing licensing and attribution.

Thanks to the contributors to [vgough/encfs](https://github.com/vgough/encfs),
[freddy77/encfs4win](https://github.com/freddy77/encfs4win),
[jetwhiz/encfs4win](https://github.com/jetwhiz/encfs4win), Dokan and the included
dependencies. See [AUTHORS](AUTHORS) for the inherited author list.
