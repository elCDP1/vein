# Security Policy

## Supported versions

Only the latest state of the `linux` branch (and the `main` core it builds on)
is supported. v0.2 through v0.5 are implemented and unreleased; `0.5.0-alpha`
is the package version in `package.blood`, and no tag or release has been
published.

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
  whose target does not exist yet. Existing read-only files are refused before
  writing.
- Recovery journals are keyed by canonical path and session. Hard-linked paths
  have different canonical path keys and therefore separate journals; hard
  links are not detected. Legacy recovery entries with a non-canonical relative
  stored path are reported and kept on disk, not restored. Unnamed buffers do
  not write journals because recovery is keyed by path.
- Configuration files are read from `$VEIN_CONFIG_DIR`, `$XDG_CONFIG_HOME/vein`
  or `~/.config/vein`. Symlinked directories and files, non-regular files and
  files over 256 KiB (`colors.toml`) or 4 KiB (`settings.toml`) are rejected.
  Invalid configuration reports an error and keeps the previous palette
  unchanged. Parent directories and the environment variables that select the
  config and state directories are trusted.
- Theme preview changes only the drawn colors; `settings.toml` is written
  atomically with mode 0600 only when a theme is applied.

## v0.5 controls and tests

- The integrated terminal panel starts only from an explicit operator action
  (`Ctrl+T` or the palette `Terminal` command) on the Linux branch. It runs
  `$SHELL` (fallback `/bin/sh`) with the operator's full privileges; the
  environment variable is trusted, and shell commands can change or delete any
  file the operator can. Vein shows a warning when the opened file changes on
  disk but does not prevent the change.
- Raw PTY output is fed only into the pure `pkg/vt` emulator. Rendered rows
  and the title are plain text passed through `terminal.sanitize` and
  `text_untrusted`; OSC 52, title sequences and malformed escapes from shell
  output are never forwarded to the host terminal or clipboard. Tests cover
  OSC 52, titles and malformed escapes in `terminal_tests.blood` and the PTY
  suite.
- Closing a panel with a running process, or quitting while it runs, requires
  confirmation; cancellation keeps the shell alive. Closing and exiting reap
  the child process, and the PTY suite verifies no zombie remains.
- CLI `--version`/`-V` and `--help`/`-h` print fixed text and exit 0 without
  opening files, state or configuration. Unknown flags remain file paths.
- Mouse events are parsed only in Edit mode and only when mouse support is
  enabled; coordinates are clamped to document rows and columns.
- The release workflow runs only on `v*` tags, pins `actions/checkout` to a
  commit SHA, verifies the downloaded Blood archive against `SHA256SUMS.txt`,
  and uses `GITHUB_TOKEN` with `contents: write` only in that tag-triggered job.

## v0.4 controls and tests

- OSC 52 paste input is accepted only as a strict user-triggered reply: bounded
  target, bounded base64 (`262144` byte decoded limit), strict standard base64,
  valid UTF-8, then `sanitize_paste`. Tests cover EOF, hostile escape injection
  and internal fallback.
- Mouse events are parsed only in Edit mode and only with mouse enabled;
  coordinates are clamped to document rows/columns.
- Deferred journal writes keep atomic temp-file/rename/fsync, 0700/0600 modes,
  no-follow descriptors, session locks and safe transfer. Signal handling only
  sets an event-loop stop flag and performs no I/O in the handler; tests cover
  debounce, failed writes, transfer and `SIGTERM` flush. Hard kills within the
  debounce window remain a documented residual loss window.
- Review diffs are cached and bounded by the existing dialog row render limit.
