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

No release has been published yet and no release tags exist. The package
version in `package.blood` is `0.5.0-alpha`; v0.2 through v0.5 are implemented
on `main` and `linux` and remain unreleased (see `CHANGELOG.md`). The first
alpha binary is built from the `linux` branch.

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

### Implemented (v0.3, unreleased)

- Syntax highlighting for C, C++ (basic C compatibility lexer), Rust, Python,
  JavaScript/TypeScript, Blood, TOML, YAML, JSON and shell; files are detected
  by extension and unsupported extensions stay plain text. Java, Rattle
  (`.rt`) and Markdown show their language label and stay plain text.
- Language label in the header on every depth, including monochrome and basic
  mode (`[C]`, `[Python]`, `[Blood]`, `[Text]`...).
- Built-in `Blood Dark` and `Paper Light` themes with per-language tone
  palettes, plus an optional `Custom` theme loaded from `colors.toml`.
- Strict TOML configuration with `#RRGGBB` colors and rejection of unknown
  keys; `colors.toml` is read-only and the active theme is saved to
  `settings.toml`.
- `Mono`, `C16`, `C256` and `Truecolor` color depth selection from
  `settings.toml` (`auto` follows the terminal), with readable fallbacks.
- Theme panel (`Ctrl+G` or palette "Themes") with `↑↓` live preview, `Enter`
  to apply and save, and `Esc` to cancel. Palette "Reload colors" (`Ctrl+R`)
  reloads configuration without restarting; errors keep the previous palette.
- Lazy line lexing with per-line checkpoints outside `draw`, incremental
  invalidation from the changed row, and no re-lexing on redraw or theme
  changes.

### Data-integrity fixes (unreleased)

- Save As keeps its target pending until the save succeeds; cancelling keeps
  the original path and Ctrl+S saves there.
- Read-only files (such as `0444`) refuse writes, keep the buffer modified,
  and still allow Save As to another path.
- Recovery journals use a canonical absolute path key: relative, absolute and
  symlinked equivalents share one recovery; identical relative names in
  different directories do not collide. Legacy relative entries are reported
  and kept, not restored.
- Journals are per session: concurrent instances do not overwrite or clear
  each other's recovery; multiple recoveries report and keep the unoffered
  entries.
- Hard links are a documented limitation (different paths, separate journals).

### Implemented (v0.5, unreleased: 0.5.0-alpha)

- Correct save-review diff: minimal Myers diff with hunks and context, scrolling
  (arrows, page, home/end), hunk jump (`Tab`/`Shift+Tab`), hunk counter, line
  numbers, colors plus `-`/`+`, intra-line highlights, CRLF/LF, final-newline
  and trailing-space warnings, the same view for external changes, and clear
  time/memory limits. The diff is pure Blood in `main` (`diff.blood`), not
  `pkg/diff` (which requires FFI callbacks).
- Usability: scrollable `F1` help generated from the same command table as the
  palette; find highlights with counter and case toggle (`Alt+C`); line move
  (`Alt+Up/Down`), duplicate (`Ctrl+D`) and language-aware comment toggle
  (`Ctrl+/`); visual wrap (`Alt+Z` and `wrap` setting); `review_before_save`
  setting (default true); compact dialogs; legacy `0x08` Ctrl+Backspace
  mapped to Backspace without conflicts.
- Integrated terminal panel on Linux (`Ctrl+T` or palette `Terminal`): uses
  `$SHELL` (fallback `/bin/sh`), all keys except `Ctrl+T` go to the shell,
  `Ctrl+C` reaches the shell, resize and scrollback, clean close/reap without
  zombies, confirmation when closing/quitting with a running process, shell
  output filtered through pure `pkg/vt` (OSC 52, titles and malformed
  sequences never reach the real terminal), and a warning when a terminal
  command changes the open file on disk. PTY code lives only in the Linux
  layer (`pkg/pty`).
- CLI: `vein --version` prints `vein 0.5.0-alpha`; `vein --help` prints usage
  and options.

### Planned (not implemented yet)

- Hyprland desktop theme import, indentation and bracket closing.
- Later: validation of TOML/JSON/YAML on save, secret warnings, named
  checkpoints, and saving files that require root.

## Requirements

- Linux x86_64 (64-bit x86 CPU; the build uses the baseline x86-64 ISA with
  SSE2).
- glibc 2.38 or newer (the distributed binary links dynamically to `libc.so.6`
  and requires `GLIBC_2.38`).
- Blood `0.0.28` (`#de7e0ab5`)
- Clang 16+ (needed by Blood to build native code)
- An 80x24 terminal or larger is recommended; the minimum supported interface
  is 40x10. The integrated terminal needs `/dev/ptmx` and a POSIX shell
  (`$SHELL`, else `/bin/sh`).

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
  the footer. Existing read-only files are refused.

## Configuration

Vein reads two optional TOML files from `$VEIN_CONFIG_DIR`, else
`$XDG_CONFIG_HOME/vein`, else `~/.config/vein`:

- `colors.toml` (read by Vein, never written, limit 256 KiB): optional
  `[interface]` and `[language.NAME]` `#RRGGBB` colors; adds the `Custom`
  theme. Unknown keys and bad colors reject the whole file.
- `settings.toml` (limit 4 KiB, written atomically with mode 0600 when a theme
  is applied): `theme` selects a built-in or `Custom` theme; `depth` is
  `auto`, `mono`, `c16`, `c256` or `truecolor`. Unknown keys are rejected.

Symlinked or non-regular configuration files are rejected, and invalid files
show an error while keeping the previous palette. `colors.toml` example:

```toml
[interface]
background = "#101014"
text = "#e6e6f0"
accent = "#ff4d6d"

[language.C]
keyword = "#ff79c6"
string = "#f1fa8c"
comment = "#6272a4"
number = "#bd93f9"
function = "#8be9fd"
type = "#8be9fd"
```

## Key bindings

| Key | Action |
|-----|--------|
| `Ctrl+S` | Save; opens the save-as prompt when the buffer has no file name |
| `Alt+S` | Save as |
| `Ctrl+P` | Command palette with fuzzy search, themes, reload colors and shortcut hints |
| `Ctrl+G` | Theme panel: `↑↓` preview, `Enter` apply and save, `Esc` cancel |
| `Ctrl+R` | Reload `colors.toml` and `settings.toml` without restarting |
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
built-in screen reconstruction (244 checks). It covers empty and missing files,
UTF-8, CRLF, no final newline, long lines and horizontal scroll, a 20000-line
file, unreadable and read-only directories, binary and invalid UTF-8 files,
small terminals, resizing, `Ctrl+C`, the quit dialog, save as, find, symlinks,
palette, crash recovery, external changes, save review, dangerous character
warnings, terminal restoration, pending Save As, read-only targets, canonical
per-session journals, multiple recoveries, syntax highlighting, custom colors,
theme preview/apply/save, reload colors, invalid configuration and rejected
symlinked configuration. It uses only files under the system temporary
directory and requires Python 3 on a POSIX system.

On `main` (no binary): `blood check`, `blood test`, `blood lint`.

## Architecture

- `main` holds the pure core: buffer, cursor, editing, undo/redo, find,
  language detection, highlight cache, themes and strict TOML parsing,
  application state, key handling, UI drawing and their tests. It has no
  operating-system code.
- `linux` adds `main.blood` (entry point and terminal loop), `save.blood`
  (safe file loading, saving and recovery journals), `config.blood`
  (configuration paths, limits and atomic settings), their tests, the Linux
  `package.blood` entry, and `tests/pty_e2e.py`.

`main` is merged into `linux`, never the other way.

See `docs/ARQUITECTURA.md` and `docs/UI.md` for details.

## Roadmap

- v0.1: minimal usable editor with the base interface (implemented).
- v0.2: command palette with fuzzy search, crash recovery, external change
  warning, review changes before saving, dangerous character warnings
  (implemented).
- v0.3: configurable syntax highlighting, built-in themes, strict TOML color
  configuration and theme panel (implemented, unreleased).
- v0.4: editing controls, selection, clipboard, mouse, deferred journaling and
  benchmark (implemented, unreleased).
- v0.5: diff review, usability, integrated terminal panel and `0.5.0-alpha`
  (implemented, unreleased).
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
- `docs/THREAT_MODEL.md`: assets, surfaces and controls with status.
- `docs/reports/2027-01-01-v0.3.md`: final v0.3 and integrity report.
- `docs/reports/2027-01-01-v0.5.md`: v0.5 verification, security review and
  limitations report.
- `.agents/SKILLS.md`: local skills and how to install and verify them.

## License

MIT. See `LICENSE`.

## v0.5 highlights

- Save review and external-change diff viewer: minimal Myers diff, hunks,
  scrolling, hunk jump, line numbers, colors and intra-line highlighting,
  EOL/final-newline/trailing-space indicators, limits with a clear message.
- Help (`F1`) generated from the command table, find matches/counter/case,
  line move/duplicate/comment, visual wrap, `review_before_save` and `wrap`
  settings, compact dialogs.
- Integrated terminal panel (`Ctrl+T`) on Linux with `$SHELL`, filtered shell
  output, resize, scrollback, confirmation for running processes and disk
  change warnings.
- CLI `--version` and `--help`; version `0.5.0-alpha`.

## v0.4 editing highlights

- Selection with `Shift` keys and `Ctrl+A`; copy/cut/paste with internal
  clipboard plus OSC 52 write/read fallback; word editing and document
  boundaries; `Ctrl+L` go to line; auto-indent and selection indent/unindent.
- Palette Replace with count and confirmation; mouse click/drag/wheel on Linux
  with `mouse = true|false` in `settings.toml`.
- Incremental highlight cache, deferred atomic journal with 250 ms debounce and
  1 s maximum, signal-safe flush on `SIGINT`/`SIGTERM`/`SIGHUP`, cached review
  diffs, and a reproducible benchmark (`python3 tests/benchmark.py ./vein`).
- Seeded edit fuzzing in `fuzz_edit_tests.blood`.
