# Support and troubleshooting

Use this fork's [issues](https://github.com/suebi76/encfs4win/issues/new/choose)
for reproducible bugs and feature requests. There is no guaranteed response
time, commercial support commitment or release schedule.

## Collect these details

- EncFS version reported by the exact executable you launched.
- Dokan runtime version, Windows version/build and host architecture.
- Whether you used the GUI or command line, and the mount options.
- Whether the encrypted folder is local, on a network share or cloud-synced.
- Minimal steps using a new test volume, expected behavior and actual behavior.
- Sanitized error messages and relevant log excerpts.

Remove passwords, keys, recovery information, personal filenames and private
paths from reports. Do not upload real encrypted containers or their
configuration files. A small synthetic reproducer is preferable.

## Wrong sizes or dates in Explorer

The first fork release addresses upstream beta.4's incomplete directory
attributes. Run the following in the folder containing the executable you use:

```powershell
.\encfs.exe --version
```

For the fixed release, it should report `1.11.0-beta.5-suebi.1`. Check the target
and working directory of Start menu, desktop and startup shortcuts. Unmount the
old process and exit its tray application before launching a different copy.
Installing another copy does not change an already-running process.

If the problem persists with this fork, report both the size shown in the
directory listing and the result of a direct file-attribute query. Use a dummy
file rather than publishing a personal filename.

## Missing DLL or failure to mount

Keep the complete portable package together. Confirm that Dokan 2.0.4.1000 and
any required Microsoft Visual C++ x86 runtime are installed. Use an unused drive
letter, not a directory mount point. Do not mix application binaries or DLLs
from different builds.

The portable ZIP does not install Dokan or update Windows shortcuts. See the
[README](README.md) for setup and upgrade instructions.

## Data or compatibility problems

Keep the encrypted files and EncFS configuration backed up before testing a
different application version. Work on a copy or create a synthetic test volume
when investigating unexpected writes, renames or truncation. Describe the
configuration mode and storage backend in your report.

For sensitive vulnerability reports, use [SECURITY.md](SECURITY.md) instead of a
public issue. For design background, see [DESIGN.md](DESIGN.md); for command-line
options, see the [EncFS manual](encfs/encfs.pod).
