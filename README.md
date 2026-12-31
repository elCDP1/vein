# Vein

A terminal text editor as simple as `micro`, written in Blood. The interface is
meant to be discoverable without memorizing shortcuts.

## Status

v0.1 is implemented. The branch `main` holds the pure core: buffer, cursor,
editing, undo/redo, application state, UI drawing and their tests. The branch
`linux` adds the terminal entry point, the Linux terminal loop and safe file
saving, and builds the `vein` binary.

Not implemented yet: search, command palette, syntax highlighting, configuration
and terminal panel (see Roadmap).

## What it is

- Simple core: open, edit, save, undo, quit.
- Discoverable interface: contextual bottom bar and dialogs show what can be
  done; the command palette arrives in v0.2.
- Few dependencies: Blood and its standard packages only (`tui`, `terminal`,
  `ui.tokens`).
- Linux is the main platform. Windows is a possible future target; no work is
  planned for it now.

## Requirements

- Blood `0.0.28` (`#de7e0ab5`)
- Clang 16+ (needed by Blood to build native code)

## Build

On the `linux` branch:

```sh
git switch linux
blood build
```

The output binary is `vein` in the repository root. It is ignored by Git.

## Usage

```sh
./vein file.txt
./vein
```

- `./vein file.txt` opens the file; if it does not exist, an empty buffer is
  created and the file is written on the first save.
- `./vein` starts an unnamed buffer. It can be edited, but saving is refused
  until a file name exists (there is no save-as in v0.1).
- Binary files (NUL bytes) and files that are not valid UTF-8 are refused with
  an error message and exit code 1.
- CRLF line endings, LF line endings and a missing final newline are preserved
  on save. A file without a final newline keeps it that way.
- Saving writes a sibling temporary file, fsyncs it and renames it over the
  target. Existing permission bits are kept. A final symlink is followed and
  the link itself is preserved. If saving fails, the target on disk is left
  unchanged and the error is shown in the footer.
- The editor needs a terminal on standard input; without one it exits with
  code 2 and a message.
- Terminals smaller than 40x10 use a basic mode: text only, no header or
  footer, with a `40x10+ recommended` warning. Resizing switches modes.

## Key bindings

| Key | Action |
|-----|--------|
| `Ctrl+S` | Save |
| `Ctrl+Q` | Quit (asks before discarding unsaved changes) |
| `Ctrl+C` | Quit when clean; asks before discarding when modified |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| Arrow keys | Move the cursor |
| `Home`, `End` | Start or end of line |
| `Page Up`, `Page Down` | Move by one screen |
| `Enter` | New line |
| `Backspace`, `Delete` | Delete before or after the cursor |
| `Tab` | Insert four spaces |
| Paste | Insert text at the cursor (bracketed paste) |
| `Esc` | Close the confirmation dialog |

The confirmation dialog for unsaved changes uses `S` (save and quit), `N`
(discard and quit) and `Esc` (cancel). Other keys in the dialog do nothing.

Planned later: `Ctrl+F` find (v0.2), `Ctrl+P` command palette (v0.2), `Ctrl+T`
terminal panel (v0.4).

## Tests

On the `linux` branch, with dependencies resolved:

```sh
blood check
blood test
blood test --fuzz 300
blood lint
blood build
python3 tests/pty_e2e.py ./vein
```

`blood test --fuzz N` runs the seeded core tests in fuzz mode (random edit
sequences and random text round-trips).

`tests/pty_e2e.py ./vein` runs the real binary in a pseudoterminal with a
built-in screen reconstruction. It covers empty and missing files, UTF-8
(`ñ`, accents, emoji, CJK), CRLF, no final newline, long lines, a 20000-line
file, unreadable and read-only directories, binary and invalid UTF-8 files,
small terminals, resizing, `Ctrl+C`, the quit confirmation dialog, symlinks
and terminal restoration. It uses only files under the system temporary
directory. It requires Python 3 on a POSIX system.

On `main` (no binary): `blood check`, `blood test`, `blood lint`.

## Branches

- `main`: common core. No operating-system code.
- `linux`: `main` plus the Linux layer. Builds the unpacked binary.
- `feature/*`: one feature per branch, created from `main`, or from `linux`
  for platform work.

`main` is merged into `linux`, never the other way.

## Known limitations (v0.1)

- One file per process; no save-as for unnamed buffers.
- Long lines are clipped to the terminal width; there is no horizontal scroll
  or line wrapping.
- No search, command palette, syntax highlighting, settings file or terminal
  panel yet.
- Only UTF-8 text is supported.
- The basic mode below 40x10 hides the header, footer and modified marker.

## Roadmap

- v0.1: minimal usable editor with the base interface.
- v0.2: command palette with fuzzy search (main feature).
- v0.3: syntax highlighting with per-language palettes, configurable in TOML.
- v0.4: terminal panel (`Ctrl+T`) and Hyprland desktop colors.
- v0.5+: later ideas.

See `ROADMAP.md` for details and `docs/IDEAS.md` for evaluated ideas.

## Documentation

- `AGENTS.md`: short context for agents.
- `WORKFLOW.md`: ideas, branches, work cycle, release and security steps.
- `ROADMAP.md`: versions and scope.
- `docs/IDEAS.md`: evaluated ideas and what `micro` already offers.
- `docs/UI.md`: interface sketches and rules.
- `docs/ARQUITECTURA.md`: what goes in `main` and what goes in `linux`.
- `.agents/SKILLS.md`: installed skills and origins.
