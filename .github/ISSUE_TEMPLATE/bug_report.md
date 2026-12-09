---
name: Bug report
about: Report a reproducible problem in the maintenance fork
title: ''
labels: ''
assignees: ''
---

<!-- Report vulnerabilities privately using SECURITY.md. Do not attach real
passwords, keys, encrypted containers, configuration files or personal paths. -->

## Description

Describe the problem, expected behavior and actual behavior.

## Reproduction

Provide the smallest reproduction using a newly created test volume.

1.
2.
3.

## Environment

- Exact output of `encfs.exe --version`:
- Fork commit or release download:
- Dokan runtime version:
- Windows version/build and host architecture:
- GUI or command line; mount options:
- Standard, paranoia or custom volume configuration:
- Storage location: local disk, network share or cloud-synced folder:

## Evidence

Include sanitized errors or relevant log excerpts. For metadata issues, include
the size/time shown by directory enumeration and by a direct attribute query.
Remove identifying filenames and paths before posting screenshots or logs.

## Additional context

Does the same synthetic test behave differently with upstream beta.4?
Did you verify that the shortcut points to the intended executable?
