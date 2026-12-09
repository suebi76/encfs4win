# Changelog

Changes in this independent maintenance fork are listed here. Historical
upstream releases are documented in the
[upstream release history](https://github.com/jetwhiz/encfs4win/releases).

## Unreleased

### Documentation

- Replace the inherited project overview with fork-specific requirements,
  download, upgrade, build, support and licensing information.
- Add contribution guidelines, support guidance, a fork security policy,
  issue templates and a pull request template.

## 1.11.0-beta.5-suebi.1 - 2026-12-09

Based on upstream `v1.11.0-beta.4`. This is a fork prerelease, distributed as a
Win32 portable ZIP with a SHA-256 checksum file.

### Fixed

- Incorrect sizes and timestamps in Windows directory listings: request full
  attributes through `getattr` instead of supplying an incomplete stat structure
  to Dokan. Addresses upstream
  [#155](https://github.com/jetwhiz/encfs4win/issues/155).
- Incorrect stat-structure initialization size in the read-only workaround.
- GUI resources referring to a private Dokan instance variable: use the GUI
  executable's instance and remove the private Dokan object-file dependency.
- Outdated installer version defaults and temporary Dokan-installer cleanup
  filename. These source corrections do not constitute a validated installer.

### Added

- Windows build script with pinned dependency commits and checked command exits.
- Mounted-volume regression tests for metadata, Windows copies, content hashes
  and common file operations.
- Compatibility test that creates a new volume with an older executable and
  remounts it with the fork.
- Build instructions, validation results and third-party license files in the
  portable package.

### Changed

- OpenSSL build dependency from 1.1.1n to 1.1.1w, retaining the 1.1.1 line.
- Fork version string to distinguish this build from upstream releases.

### Validation

Original defect reproduced: 11 assertions. Fixed standard mode: 30 assertions.
Fixed paranoia mode: 30 assertions. Upgrade compatibility: 31 assertions.
See [VALIDATION.md](VALIDATION.md) for details and limits.
