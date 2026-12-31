# Security Policy

## Supported versions

Only the latest state of the `linux` branch (and the `main` core it builds on)
is supported. v0.2 is implemented and unreleased; the latest release recorded
in `CHANGELOG.md` is v0.1.0.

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

## Known limitations

- Vein rechecks the file on disk before writing and shows the diff the user
  confirms. Blood 0.0.28 has no compare-and-swap file replacement, so a small
  window remains between that recheck and the final rename. A local process
  that can write to the same directory could still replace the file in that
  window.
- Journal files are read and written through descriptors opened with
  `O_NOFOLLOW` inside a private (`0700`) state directory. Parent directories
  of the state directory and the environment variables that select it
  (`VEIN_STATE_DIR`, `XDG_STATE_HOME`, `HOME`) are trusted.
- Saving a symlink follows its target by design, including a broken symlink
  whose target does not exist yet.
