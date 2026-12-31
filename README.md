# Vein

[![CI main](https://github.com/elCDP1/vein/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/elCDP1/vein/actions/workflows/ci.yml)
[![CI linux](https://github.com/elCDP1/vein/actions/workflows/ci.yml/badge.svg?branch=linux)](https://github.com/elCDP1/vein/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Blood 0.0.28](https://img.shields.io/badge/blood-0.0.28-blue.svg)](https://github.com/anomalyco/blood/releases/tag/v0.0.28)

A simple terminal text editor written in Blood for Linux. Its interface is
meant to be discoverable without memorizing shortcuts. Its main goal is that
it is hard to lose or break a file with Vein.

## Screenshot

Real capture of the `vein` binary at 80x14 (text reconstruction from the
terminal output):

```text
 notes.txt                                                                  1:1
1 ▏# Vein notes
2
3 A terminal editor that stays out of your way.
4 Save with Ctrl+S. Find with Ctrl+F. Quit with Ctrl+Q.







 Ctrl+S Save  Ctrl+F Find  Alt+S Save as  Ctrl+Z Undo  Ctrl+Q Quit
```

## Status

Latest published release: `0.1.0` (see `CHANGELOG.md`). Current development:
v0.2 is implemented on `main` and `linux` and is not released yet. No release
tags are created for v0.2.

### Implemented (v0.1)

- Open a file from the command line (`vein file.txt`) or start an unnamed buffer.
- Edit UTF-8 text: type, delete, move the cursor, split and join lines, paste.
- Save with `Ctrl+S`, save as with `Alt+S`, and save unnamed buffers through a
  path prompt.
- Safe saving: a sibling temporary file is written, synced and renamed over the
  target. Permission bits are kept. A final symlink is followed and preserved.
  A failed save leaves the target unchanged.
- Quit with `Ctrl+Q` or `Ctrl+C`; a confirmation dialog appears when there are
  unsaved changes. The dialog uses `Y` (save and quit), `N` (discard) and `Esc`.
- Undo and redo (`Ctrl+Z`, `Ctrl+Y`).
- Find text (`Ctrl+F`): type a query, `Enter` goes to the next match,
  `Shift+Enter` to the previous match, `Esc` closes the prompt.
- Navigate with arrows, `Home`, `End`, `Page Up`, `Page Down`. Long lines scroll
  horizontally to keep the cursor visible.
- Header with file name, modified marker and line:column position; contextual
  footer with useful keys; line numbers on wide terminals.
- Basic mode below 40x10: text only, with a `40x10+ recommended` warning.
- Terminal is restored on exit. Missing files open as an empty buffer. Binary
  files (NUL bytes) and invalid UTF-8 files are refused with an error.

### Implemented (v0.2)

- Command palette (`Ctrl+P`) with fuzzy search over the editor actions and the
  shortcut shown on each row.
- Crash recovery journal for unsaved changes, stored with private permissions
  in the user state directory; on reopen, `R` restores it or `D` discards it.
- External change warning: before saving, Vein compares the file on disk with
  the loaded baseline and shows a diff. `R` reloads from disk, `K` keeps the
  buffer and saves it, `Esc` cancels.
- Review changes before saving: a dirty buffer shows a diff against the file on
  disk with removed and added counts. `Y` or `Enter` saves, `N` or `Esc`
  cancels.
- Dangerous character warnings: a banner above the editor reports invisible
  characters, bidirectional controls and mixed line endings; it refreshes as
  the buffer changes.

### Planned (not implemented yet)

- v0.3: configurable syntax highlighting with per-language palettes in TOML.
- v0.4: integrated terminal panel.
- Later: validation of TOML/JSON/YAML on save, secret warnings, named
  checkpoints, and saving files that require root.

## Requirements

- Linux
- Blood `0.0.28` (`#de7e0ab5`)
- Clang 16+ (needed by Blood to build native code)

## Installation

The editable program lives on the `linux` branch:

```sh
git clone -b linux https://github.com/elCDP1/vein.git
cd vein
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
- `./vein` starts an unnamed buffer. Pressing `Ctrl+S` asks for a path, and
  `Alt+S` opens the same prompt from any buffer.
- The editor needs a terminal on standard input; without one it exits with
  code 2 and a message.
- CRLF and LF line endings and a missing final newline are preserved on save.
- Files are refused with exit code 1 if they are binary (contain NUL bytes),
  invalid UTF-8, or unreadable.
- Saving writes a temporary file in the same directory, fsyncs it and renames
  it over the target. Existing permissions stay. A final symlink is followed.
  If saving fails, the target on disk is unchanged and the error is shown in
  the footer.

## Key bindings

| Key | Action |
|-----|--------|
| `Ctrl+S` | Save; opens the save-as prompt when the buffer has no file name |
| `Alt+S` | Save as |
| `Ctrl+P` | Command palette with fuzzy search and shortcut hints |
| `Ctrl+F` | Find: type text, `Enter` next match, `Shift+Enter` previous match, `Esc` close |
| `Ctrl+Q` | Quit (asks before discarding unsaved changes) |
| `Ctrl+C` | Quit when clean; asks before discarding when modified |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| Arrow keys | Move the cursor; long lines scroll horizontally |
| `Home`, `End` | Start or end of line |
| `Page Up`, `Page Down` | Move by one screen |
| `Enter` | New line |
| `Backspace`, `Delete` | Delete before or after the cursor |
| `Tab` | Insert four spaces |
| Paste | Insert text at the cursor (bracketed paste) |
| `Esc` | Close the find or save-as prompt, or the confirmation dialog |

The confirmation dialog for unsaved changes uses `Y` (save and quit), `N`
(discard and quit) and `Esc` (cancel). Other keys in the dialog do nothing.

- Crash recovery dialog: `R` restore, `D` discard.
- External change dialog: `R` reload from disk, `K` keep mine and save,
  `Esc` cancel.
- Save review dialog: `Y` or `Enter` save, `N` or `Esc` cancel.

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
built-in screen reconstruction. It covers empty and missing files, UTF-8, CRLF,
no final newline, long lines and horizontal scroll, a 20000-line file,
unreadable and read-only directories, binary and invalid UTF-8 files, small
terminals, resizing, `Ctrl+C`, the quit dialog, save as, find, symlinks,
palette, crash recovery, external changes, save review, dangerous character
warnings and terminal restoration. It uses only files under the system temporary directory
and requires Python 3 on a POSIX system.

On `main` (no binary): `blood check`, `blood test`, `blood lint`.

## Architecture

- `main` holds the pure core: buffer, cursor, editing, undo/redo, find,
  application state, key handling, UI drawing and their tests. It has no
  operating-system code.
- `linux` adds `main.blood` (entry point and terminal loop), `save.blood`
  (safe file loading and saving), `save_tests.blood`, the Linux `package.blood`
  entry, and `tests/pty_e2e.py`.

`main` is merged into `linux`, never the other way.

See `docs/ARQUITECTURA.md` and `docs/UI.md` for details.

## Roadmap

- v0.1: minimal usable editor with the base interface (implemented).
- v0.2: command palette with fuzzy search, crash recovery, external change
  warning, review changes before saving, dangerous character warnings
  (implemented).
- v0.3: configurable syntax highlighting with per-language palettes in TOML
  (planned).
- v0.4: integrated terminal panel (planned).
- Later: TOML/JSON/YAML validation on save, secret warnings, named checkpoints,
  saving files that require root (planned).

See `ROADMAP.md` for details and `docs/IDEAS.md` for evaluated ideas.

## Documentation

- `AGENTS.md`: short context for contributors and agents.
- `WORKFLOW.md`: ideas, branches, work cycle and review steps.
- `ROADMAP.md`: versions and scope.
- `docs/IDEAS.md`: evaluated ideas.
- `docs/UI.md`: interface sketches and rules.
- `docs/ARQUITECTURA.md`: what goes in `main` and what goes in `linux`.
- `.agents/SKILLS.md`: local skills and how to install them.

## License

MIT. See `LICENSE`.
