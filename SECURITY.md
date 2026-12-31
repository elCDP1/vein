# Security Policy

## Supported versions

Only the latest state of the `linux` branch (and the `main` core it builds on)
is supported. v0.1 is the current version.

## Reporting a vulnerability

Do not open a public issue for a security problem. Report it privately through
GitHub Security Advisories:

https://github.com/elCDP1/vein/security/advisories/new

Include:

- a description of the problem and its impact;
- the version or commit;
- steps to reproduce with a harmless test file;
- any suggested fix, if you have one.

Please avoid attaching real personal data or files. Use temporary test files.

## Scope

Vein is a local terminal text editor. Its main security and safety goals are:

- never lose or silently change a file when saving fails or when a file is
  modified outside the editor;
- refuse binary files and invalid UTF-8 files with a clear error;
- sanitize untrusted text shown in the terminal;
- do not execute content from edited files.

Reports about these properties, file handling, terminal escape injection, or
path handling are in scope. Vulnerabilities in Blood or its standard packages
should be reported to the Blood project.
