# Vein 0.5.0-alpha

First alpha of Vein, a terminal text editor written in Blood. This version is
built for Linux x86_64 from the `linux` branch.

## Highlights

- Correct save-review and external-change diff viewer with minimal Myers diff,
  hunks/context, scroll, hunk jump, line numbers, colors, intra-line highlights,
  EOL/final-newline/trailing-space indicators and clear limits.
- Usability: scrollable `F1` help generated from the command table, find
  highlights/counter/case toggle, line move/duplicate/comment actions, visual
  wrap, `review_before_save` and `wrap` settings, compact dialogs.
- Linux integrated terminal panel (`Ctrl+T`): `$SHELL`, PTY resize, scrollback,
  clean close/reap, running-process confirmation, `Ctrl+C` to shell, filtered
  shell output (OSC 52, title, malformed escapes), disk-change warning.
- CLI `--version` and `--help`.

## Requirements

- Linux x86_64 (64-bit x86 CPU, baseline x86-64 ISA with SSE2).
- glibc 2.38 or newer; the binary links dynamically to `libc.so.6`.
- A POSIX shell (`$SHELL`, fallback `/bin/sh`) and `/dev/ptmx` for the
  integrated terminal.
- 80x24 terminal recommended; 40x10 minimum.

## Known limitations

- Linux x86_64 only; no Windows, macOS or ARM builds in this alpha.
- The integrated terminal runs the shell with the operator's full privileges;
  it can modify open files. Vein warns when an open file changes on disk but
  does not prevent it.
- Escape sequences from shell output are parsed/filtered, but complex terminal
  applications (full-screen TUIs, Kitty graphics, hyperlinks) are rendered as
  plain text only.
- Hyprland desktop theme import, bracket closing, per-hunk save selection and
  side-by-side diffs are not included.
- Hard links are not detected for recovery journals; unnamed buffers do not
  write recovery journals.
- A hard crash (`SIGKILL`/power loss) within the journal debounce window can
  lose recent edits; normal exits, saves and catchable signals flush.
- This alpha is unreleased for tag/release creation by the preparation task;
  no tag or published release is created automatically until the release
  workflow is run on a version tag.
