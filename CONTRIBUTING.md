# Contributing

Thank you for helping maintain EncFS4win. This fork focuses on small,
reviewable Windows fixes supported by reproducible evidence.

## Before opening an issue

Check the [README](README.md), [support guide](SUPPORT.md), existing
[issues](https://github.com/suebi76/encfs4win/issues) and
[upstream issues](https://github.com/jetwhiz/encfs4win/issues).
Confirm which executable version and Dokan runtime you are using. The Start
menu may still point to a different copy of EncFS.

Use the bug-report template for reproducible failures and the feature-request
template for proposed behavior. Report potential vulnerabilities privately as
described in [SECURITY.md](SECURITY.md).

## Development workflow

1. Fork this repository and create a topic branch from `maintenance`.
2. Follow [FORK.md](FORK.md) to build the Win32 Release configuration.
3. Make one focused change. Preserve surrounding style and existing notices.
4. Reproduce the problem with synthetic data before applying the fix when
   possible. Add a regression that verifies externally observable behavior.
5. Run checks appropriate to the change and record their exact results.
6. Open a pull request against `maintenance` using the provided template.

Do not include generated binaries, downloaded dependencies, local configuration,
credentials, personal file paths or real encrypted data in a pull request.
Build outputs belong in the ignored `build/` and `deps/` directories.

## Validation expectations

For filesystem behavior, build all three executables and run the relevant
mounted-volume tests from [FORK.md](FORK.md). Check standard and paranoia modes
when a change affects file contents, names, attributes or configuration.
Preserve compatibility with existing volumes unless a change explicitly
documents and tests otherwise.

Use newly created disposable test volumes and an unused drive letter. Do not
point destructive tests at a personal volume. The historical Perl test suite
hard-codes drive Z: and needs adaptation before use on a personal computer.

For documentation-only changes, check local links, commands and consistency
with the current build script. A full rebuild is not required.

## Pull request descriptions

Describe the trigger, observed behavior, cause, resulting behavior and validation.
State any checks you could not run. Link related issues and separate incidental
refactoring from the fix. Dependency updates should include their compatibility
impact and the source revision used.

Contributions must be compatible with the project's existing licenses. Preserve
copyright and third-party notices. See [COPYING](COPYING) for licensing details.

Reviews and releases are best effort. Please keep discussions constructive and
provide enough information for someone else to reproduce the result.
