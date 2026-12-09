# Validation of 1.11.0-beta.5-suebi.1

Tested on 2026-12-09 on a Windows x64 host, OS build 10.0.26300, with the
installed Dokan 2.0.4.1000 runtime. Executables are Win32 Release builds produced
with Visual Studio 2022 Build Tools and the v143 toolset. Dependencies are pinned
by commit in `build-windows.ps1`.

| Test | Result | Assertions |
| --- | --- | ---: |
| Original beta.4, expected-defect mode | Wrong enumeration sizes reproduced; direct sizes and contents correct | 11 |
| Fork, standard configuration | Passed | 30 |
| Fork, paranoia configuration | Passed | 30 |
| New standard volume created with beta.4, remounted with fork | Passed | 31 |

The fixed-version tests compare directory enumeration against direct attributes
and expected sizes/timestamps. They cover empty files, one byte, a block-sized
file, a file larger than 1 MiB, umlauts and spaces, nested directories, Windows
`CopyFileW` in both directions, content hashes, overwrite, truncate, rename and
delete. All four test runs removed their test drive letter successfully through
the Dokan API. Existing user volumes are not inputs to these tests.

All three executables build successfully. `encfs.exe --version` reports
`1.11.0-beta.5-suebi.1`. The portable GUI starts and remains running with its tray
interface; interactive dialog behavior has not been exhaustively tested.

`git diff --check` passes with CRLF accepted for the existing Visual Studio
project file. Build and per-run JSON logs are kept locally in ignored `build/`;
machine-specific paths and logs are not included in the release.

Scope limits: this is a targeted maintenance release, not a full security audit.
It does not validate multi-gigabyte files, symlinks, all Unicode scripts, x64
builds, Debug builds, or the legacy installer. The portable ZIP requires the
already-installed Dokan 2.0.4 runtime. OpenSSL remains on the legacy 1.1.1 line.
