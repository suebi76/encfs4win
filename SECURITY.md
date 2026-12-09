# Security policy

## Scope and maintenance status

This policy applies to the independent `suebi76/encfs4win` maintenance fork.
It does not describe the security-support policy of the upstream project.

The current fork release is `1.11.0-beta.5-suebi.1`. Reports against this release
or the `maintenance` branch are welcome. Historical upstream versions are not
maintained by this fork, and no response-time or security-update commitment is
made for any version.

The fork's first release fixes demonstrated Windows metadata and build issues.
It has not undergone a full security audit and retains the legacy OpenSSL
1.1.1 dependency line. Functional regression results do not establish security
against all threats. See [VALIDATION.md](VALIDATION.md) for the checks performed.

## Reporting a vulnerability privately

Use GitHub's [private vulnerability reporting form](https://github.com/suebi76/encfs4win/security/advisories/new)
for this repository. Do not publish exploit details, keys or sensitive data in a
public issue or pull request. The upstream contact address is not a contact
channel for this fork.

Please include:

- Affected fork version or commit and relevant dependency versions.
- Windows version/build, architecture and mount configuration.
- The expected security property and observed impact.
- Minimal reproduction steps using synthetic data, if available.
- Any suggested mitigation or proposed fix.

Do not send real passwords, encryption keys, recovery information, personal
encrypted files or production configuration files. If GitHub's private form is
unavailable, open a public issue requesting a private reporting channel without
describing the vulnerability itself.

## Handling reports

Reports are reviewed on a best-effort basis. Reproduction, impact assessment,
fixes and disclosure coordination depend on maintainer availability. A report
may also affect EncFS or Dokan upstream; coordinate sharing sensitive details
privately before posting them elsewhere.
