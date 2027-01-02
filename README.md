# Vein

[![CI main](https://github.com/elCDP1/vein/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/elCDP1/vein/actions/workflows/ci.yml)
[![CI linux](https://github.com/elCDP1/vein/actions/workflows/ci.yml/badge.svg?branch=linux)](https://github.com/elCDP1/vein/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Blood 0.0.28](https://img.shields.io/badge/blood-0.0.28-blue.svg)](https://github.com/anomalyco/blood/releases/tag/v0.0.28)

A simple terminal text editor written in Blood for Linux. Its interface is
meant to be discoverable without memorizing shortcuts. Its main goal is that
it is hard to lose or break a file with Vein.

## Screenshot

Real plain-text screen captures of the `vein 0.7.0-alpha` binary are in
[`docs/reports/screens/`](docs/reports/screens/) (main editor, command palette,
help, find, save-review hunks, external change, themes, integrated terminal,
confirmations, replace, go-to-line, recovery, basic mode, Options sections,
a keybinding conflict, a temporary footer message, a narrow save review and
the restored shortcuts after the message expires).
They are produced from actual PTY output by
`python3 tests/capture_screens.py ./vein` and are regenerated from the built
binary.

## Status

No release has been published yet and no release tags exist. The package
version in `package.blood` is `0.7.0-alpha`; v0.2 through v0.7 are implemented
on `main` and `linux` and remain unreleased (see `CHANGELOG.md`). The alpha
binary is built from the `linux` branch.

### Implemented (v0.1)

- Open a file from the command line (`vein file.txt`) or start an unnamed buffer.
- Edit UTF-8 text: type, delete, move the cursor, split and join lines, paste.
- Save with `Ctrl+S`, save as with `Alt+S`, and save unnamed buffers through a
  path prompt.
- Safe saving: a sibling temporary file is written, synced and renamed over the
  target. Permission bits are kept. A final symlink is followed and preserved.
  A failed save leaves the target unchanged.
- Quit with `Ctrl+Q`; a confirmation dialog appears when there are unsaved
  changes. The dialog uses `Y` (save and quit), `N` (discard) and `Esc`.
  `Ctrl+C` never quits; from v0.4 it copies the selection.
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

### Implemented (v0.4, unreleased)

- Selection (`Shift+arrows`, `Shift+Home/End`, `Ctrl+A`) drawn with the theme
  selection background; undo/redo restore text, cursor, selection and modified
  state. Word movement/deletion (`Ctrl+left/right`, `Ctrl+Backspace/Delete`),
  `Ctrl+Home/End`, and `Ctrl+L` go to line.
- Copy/cut/paste (`Ctrl+C`, `Ctrl+X`, `Ctrl+V`) with an internal clipboard and
  OSC 52 terminal clipboard write; paste reads OSC 52 only on request with a
  150 ms timeout and size limits, then falls back to the internal clipboard.
- Auto-indent on `Enter`; `Tab`/`Shift+Tab` indent/unindent a selection;
  palette Replace with match count, confirmation, cancellation and one undo
  entry.
- Linux mouse support: click to place the cursor, drag to select, wheel to
  scroll; `mouse` setting in `settings.toml` (default true) and palette toggle.
- Incremental `HighlightCache` across edits with lazy lexing outside `draw`;
  deferred journal writes with 250 ms debounce and 1 s maximum, flushed on save,
  normal exit and `SIGINT`/`SIGTERM`/`SIGHUP` without I/O in signal handlers;
  cached save-review and external-change diffs.
- Reproducible benchmark (`python3 tests/benchmark.py ./vein`) and seeded edit
  fuzz tests in `fuzz_edit_tests.blood`.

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

### Implemented (v0.6, unreleased: 0.6.0-alpha)

- Centralized `Settings` screen reachable from `Ctrl+P` (renamed `Options` and
  bound to `Ctrl+O` in v0.7): Appearance (theme, color depth, custom colors),
  Behavior (mouse, visual wrap, review before save) and Keyboard
  (view, assign, unbind, restore one default or all defaults). Changes are
  validated and persisted to `settings.toml` atomically with mode 0600;
  invalid input keeps the previous values and shows an error.
- Customizable global keybindings: rebind, swap on conflict, unbind an action
  (it stays available in Commands/Help), restore a single default or all
  defaults, and persist the full keymap between sessions. Defaults are kept;
  unsupported chords, invalid syntax and duplicate conflicts are rejected.
  The Commands menu, F1 help and footer show effective shortcuts.
- Transient footer messages: normal messages expire after 3 s in v0.6 and
  1.5 s in v0.7, recoverable errors/warnings after 5 s, using the monotonic
  clock and the existing event loop. A new message replaces the old one and restarts the timer; expiry
  restores contextual shortcuts. Persistent file-integrity warnings remain
  visible.
- Adaptive `Review changes` / `External changes` dialogs: wider text/code area,
  separated key and action hints, one row when everything fits and two rows on
  narrow terminals, tested at 40, 50, 60, 80 and 120 columns, low heights and
  resizes. Colors, borders and diff rendering are unchanged; the Myers algorithm
  and the no-Git limitation are unchanged.
- Modal dialogs draw their own footer, so the editor footer no longer duplicates
  shortcut text behind Help, Options (Settings in v0.6), Themes, Recovery,
  Palette, review or
  external-change dialogs. Important persistent messages remain visible.
- Mouse wheel scrolling in the diff dialogs and in modal lists (Commands,
  Themes, Recovery, Options (Settings in v0.6), Help), with mouse disabled
  respected. This uses
  the official Blood/terminal mouse events; no ANSI parser, FFI or syscall was
  added.
- Tests for transient expiry/replacement/restoration, settings validation and
  persistence, keybinding conflicts/swap/unbind/restore, adaptive widths and
  low heights, modal mouse and footer duplication. `tests/pty_e2e.py` covers
  the real binary end to end (420 checks).

### Implemented (v0.7.0-alpha)

- The editor footer is a fixed five-action bar: `Ctrl+S Save`, `Ctrl+F Find`,
  `Ctrl+Q Quit`, `Ctrl+P Commands` and `Ctrl+O Options`. It uses the effective
  shortcuts, omits unbound actions, and never cuts labels or adds a second row
  at 40, 60, 80 or 120 columns. Modal footers are unchanged.
- `Settings` is now `Options`; command 26 keeps the `settings` slug for
  compatibility. `Ctrl+O` opens it from the editor and the palette, and it can
  be rebound from Keyboard without collisions.
- `settings.toml` preservation: comments, unknown top-level keys, unknown
  command slugs and a customized `[keys] save="Ctrl+W"` survive saves. Invalid
  TOML is not overwritten without confirmation; replacement files are private
  and symlinks are rejected.
- Accent color: presets plus `#RRGGBB`, strict validation, Esc cancellation,
  theme fallback when absent, and startup application of the stored accent.
  The preference survives theme changes and is written atomically. An absent
  accent uses the active theme accent (`#FF6E87` in Blood Dark, `#B3264A` in
  Paper Light); each preset has a dark and a light variant, and a preset
  follows theme changes. A custom color must reach 4.5:1 WCAG contrast on the
  active theme background and selection, or it is rejected with a message; a
  stored custom color that becomes unreadable on another theme falls back to
  that theme accent while the preference stays stored for the original theme.
- Transient messages last 1.5 s (errors 5 s); the boundary is tested, new
  messages reset the deadline, and expiry restores the footer shortcuts.
- Diff review supports horizontal scrolling (`Left`/`Right`, `Home`/`End`),
  hidden-text indicators, fixed line numbers and optional wrapping for long
  lines, including tabs, CJK, emoji and external changes.
- Keyboard capture accepts `Enter` and `Tab`; printable keys are rejected.
  Individual defaults and all defaults can be restored.
- Startup applies the persisted accent; a missing accent falls back to the
  active theme accent. The Linux PTY suite covers this and passes 426 checks,
  including startup fallback for unset and low-contrast stored accents.
- Saving an unrelated setting never writes an accent override when the user
  has not chosen one.

### Planned (not implemented yet)

- Hyprland desktop theme import and bracket closing.
- Later: the full Appearance > Customize colors editor with per-element
  overrides and `theme-overrides.toml`, TOML/JSON/YAML validation on save,
  secret warnings, named checkpoints, and saving files that require root.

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

The full tutorial is in [INSTALLATION.md](INSTALLATION.md). In short, the
editable program lives on the `linux` branch:

```sh
git clone -b linux https://github.com/elCDP1/vein.git
cd vein
blood build
```

The output binary is `vein` in the repository root. It is ignored by Git.
[Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28) must be
installed and pinned; see `INSTALLATION.md` for checksummed installation, PATH
setup for Bash/Fish, usage, updates and uninstallation.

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
- `settings.toml` (limit 4 KiB, written atomically with mode 0600 whenever a
  setting changes): `theme` selects a built-in or `Custom` theme; `depth` is
  `auto`, `mono`, `c16`, `c256` or `truecolor`; `mouse` (default `true`),
  `review_before_save` (default `true`) and `wrap` (default `false`) control
  mouse input, the save-review dialog and visual wrapping; the optional
  `accent` is a `#RRGGBB` custom accent (absent or empty uses the active theme
  accent). A `[keys]` table
  overrides global command shortcuts (for example `save = "Ctrl+G"`); empty
  values unbind an action, defaults are restored with `R`, and all defaults
  with the final Keyboard row. Unknown keys, invalid shortcuts, duplicate
  conflicts and wrong types reject the whole file. Missing keys keep their
  defaults.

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
| `Ctrl+S` | Save; opens Save review when modified, or the save-as prompt without a file name |
| `Alt+S` | Save as |
| `Ctrl+P` | Command palette with fuzzy search, themes, reload colors, Options and shortcut hints |
| `Ctrl+O` | Options (same command as the Options entry in `Ctrl+P`) |
| `Ctrl+G` | Theme panel: `↑↓` preview, `Enter` apply and save, `Esc` cancel |
| `Ctrl+R` | Reload `colors.toml` and `settings.toml` without restarting |
| `Ctrl+F` | Find: type text, `Enter` next match, `Shift+Enter` previous match, `Alt+C` case toggle, `Esc` close |
| `Ctrl+Q` | Quit (asks before discarding unsaved changes) |
| `Ctrl+C` | Copy selection to the internal clipboard and OSC 52; never quits |
| `Ctrl+X` | Cut selection |
| `Ctrl+V` | Paste (requests OSC 52 from the terminal if supported, else internal clipboard) |
| `Ctrl+A` | Select all |
| `Shift+arrows`, `Shift+Home/End` | Select text |
| `Ctrl+left/right` | Move by word |
| `Ctrl+Backspace/Delete` | Delete previous/next word |
| `Ctrl+Home/End` | Start or end of document |
| `Ctrl+L` | Go to line |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| `Ctrl+D` | Duplicate current line or selection |
| `Ctrl+/` | Toggle language-aware comment on selected lines |
| `Alt+Up/Down` | Move current line or selection up/down |
| `Alt+Z` | Toggle visual wrap |
| `F1` | Scrollable help generated from the command table |
| `Ctrl+T` | Open or focus the integrated terminal panel (Linux) |
| Arrow keys | Move the cursor; long lines scroll horizontally |
| `Home`, `End` | Start or end of line |
| `Page Up`, `Page Down` | Move by one screen |
| `Enter` | New line with auto-indent |
| `Backspace`, `Delete` | Delete before or after the cursor |
| `Tab`, `Shift+Tab` | Insert four spaces, or indent/unindent the selection |
| Paste | Insert text at the cursor (bracketed paste) |
| `Esc` | Close the top prompt or dialog; inside the terminal panel it goes to the shell |
| Mouse | Click to place the cursor, drag to select, wheel to scroll (when `mouse = true`) |

Shortcuts are configurable from `Ctrl+P` → `Options` → `Keyboard`, or from `Ctrl+O` → `Keyboard`. Defaults
are preserved; a new shortcut is checked against unsupported chords, invalid
syntax and existing conflicts. On a conflict the dialog offers to unbind the
other action or swap the two shortcuts, and `Esc` cancels without changing
anything. An unbound action remains available in Commands and F1 help. Every
change is written to `settings.toml` atomically (temporary file, sync, rename,
mode 0600) and reloaded on the next start. `R` restores one default and the
last row restores all defaults.

The confirmation dialog for unsaved changes uses `Y` (save and quit), `N`
(discard and quit) and `Esc` (cancel). Other keys in the dialog do nothing.

Diff dialogs use the available width (up to 140 columns) and allocate as much
room as possible to text/code. On narrow terminals the footer uses two rows:
navigation on one row and actions on the other. Modal dialogs draw their own
shortcut row, so the editor footer is not duplicated behind them. Persistent
integrity warnings stay visible even when a dialog is open.

- Crash recovery dialog: `↑↓` select, `R` restore, `D` discard, `Esc` keep.
- External change dialog: scroll with arrows/page/home/end, `Tab`/`Shift+Tab`
  hunk jump, `R` reload from disk, `K` keep mine and save, `Esc` cancel.
- Save review dialog: scroll and hunk jump as above, `Y` or `Enter` save,
  `N` or `Esc` cancel.
- Running terminal confirmation: `Y` close or quit anyway, `Esc` cancel.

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
built-in screen reconstruction (426 checks). It covers empty and missing files,
UTF-8, CRLF, no final newline, long lines and horizontal scroll, a 20000-line
file, unreadable and read-only directories, binary and invalid UTF-8 files,
small terminals, resizing, `Ctrl+Q`, the quit dialog, save as, find, symlinks,
palette, crash recovery, external changes, save review, dangerous character
warnings, terminal restoration, pending Save As, read-only targets, canonical
per-session journals, multiple recoveries, syntax highlighting, custom colors,
theme preview/apply/save, reload colors, invalid configuration, rejected
symlinked configuration, selection, clipboard and OSC 52, mouse, replace,
auto-indent, deferred journal and signal flush, 300-case fuzz, save-review and
external-change diff scrolling and hunks, adaptive widths and narrow footer
rows, help, find counters and case toggle, line actions, wrap, Options and
keybinding persistence/conflicts/restore, temporary footer expiry, modal mouse
and wheel scrolling, the integrated terminal panel (keys, resize, scrollback,
escape filtering, confirmations, reaping and disk-change warning), advisory
session locks and recovery transfer, and CLI `--version`/`--help`. It uses only
files under the system temporary directory and requires Python 3 on a POSIX
system. `tests/capture_screens.py ./vein docs/reports/screens` regenerates the
real PTY captures committed under `docs/reports/screens/`.

On `main` (no binary): `blood check`, `blood test`, `blood lint`.

## Architecture

- `main` holds the pure core: buffer, cursor, editing, undo/redo, find,
  language detection, highlight cache, themes, strict TOML parsing, keymap
  normalization/conflict resolution, application state, transient footer timing,
  diff computation/caching, UI drawing and their tests. It has no
  operating-system code.
- `linux` adds `main.blood` (entry point, CLI flags and terminal loop),
  `save.blood` (safe file loading, saving and recovery journals),
  `config.blood` (configuration paths, limits and atomic settings),
  `terminal_panel.blood` (PTY process and `pkg/vt` output handling), their
  tests, the Linux `package.blood` entry, `.github/workflows/release.yml` and
  `tests/pty_e2e.py`.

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
- v0.6: centralized Settings (renamed Options in v0.7), persistent customizable
  keybindings with conflict resolution, transient footer messages, adaptive diff
  dialogs and modal mouse (implemented, unreleased: `0.6.0-alpha`).
- v0.7: fixed five-action footer, Options/Ctrl+O, preserved settings, configurable
  accent, 1.5 s messages, long-line diff review and startup accent application
  (implemented, unreleased: `0.7.0-alpha`).
- Later: the full Appearance > Customize colors editor with per-element overrides
  and `theme-overrides.toml`, TOML/JSON/YAML validation on save, secret warnings,
  named checkpoints and saving files that require root (planned).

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
- `INSTALLATION.md`: independent build/install/use/uninstall tutorial for Linux
  x86_64 with Blood 0.0.28.
- `docs/reports/2027-01-01-v0.5.md`: v0.5 verification, security review and
  limitations report.
- `docs/reports/2027-01-01-v0.6.md`: v0.6 verification, security review and
  limitations report (created with this version).
- `.agents/SKILLS.md`: local skills and how to install and verify them.

## License

MIT. See `LICENSE`.
