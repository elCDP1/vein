# Vein architecture

What lives in each branch and which Blood 0.0.28 packages are reused.

## Branch split

### `main` (common core, no operating-system code)

- Editor loop and document model: buffer, lines, cursor, editing,
  undo/redo, find.
- Commands and palette logic (v0.2), settings and themes (data and rules).
- Syntax highlighting: lexers, per-language palettes and TOML color loading
  (no OS paths).
- Terminal panel: interface, focus, keyboard, VT screen painting and open/close
  logic (no OS spawn).
- Screens and UI components with `pkg/tui` (keyboard, mouse, painting, status
  bar, dialogs).
- Reading and writing files with `std.sys.Fs` where no OS path or direct FFI
  is needed.
- Configuration formats (TOML/JSON) and recent files (data).
- Logic tests and screen tests with `tui.TestApp`.

Current files: `core.blood`, `app.blood`, `ui.blood`, `journal.blood`,
`diff.blood`, `warnings.blood` and their `*_tests.blood`.

### `linux` (Linux layer)

- Terminal/input layer specific to the OS where `pkg/terminal` does not cover
  something.
- Theme that reads Hyprland desktop colors (future).
- Terminal panel: starting the shell with `pkg/pty`, signals, real window size
  and PTY reads/writes (future).
- Process, terminal and resize signals.
- Unpacked binary and its execution tests.

Current files: `main.blood` (entry point, terminal loop), `save.blood` (safe
file loading and saving), `save_tests.blood`, `tests/pty_e2e.py`,
`package.blood` with the `vein.main` entry.

Rule: `main` has no platform `if` or platform files. If something from
`linux` serves the core, it goes through a branch from `main`.

## Blood 0.0.28 packages reviewed

- `pkg/tui`: retained terminal UI over `pkg/terminal`, `ui.tokens`, `ui.doc`
  and `pkg/fuzzy`. Useful pieces: `tui.Runtime`, `tui.View<Msg>`,
  `tui.VList`, `tui.Theme`, `tui.filter_commands`, `tui.fuzzy_score`,
  `tui.chord`/`matches_chord`, `tui.kit` (`status_bar`, `key_hints`, `modal`,
  `confirm_dialog`, `toast`, `tabs`, `panel`, `card`), `tui.TestApp`,
  `ui.tokens.wrap_break` and `str_width`.
- `pkg/terminal`: cells, grid, diff encoding, keyboard/mouse/paste input and
  synchronous host. Includes a Windows console backend; only the common API
  is used.
- `pkg/fuzzy`: scored fuzzy matching without capabilities or FFI.
  `fuzzy.Matcher.new`, `score_only`, `match_indices`, `rank_lines`,
  `parse_terms`.
- `pkg/diff`: pure Blood diff (`diff.diff_lines`, `diff.compare`,
  `diff.format_unified`, `diff.apply_unified`). Useful for unsaved-change
  views.
- `pkg/syntax`: line lexer without C. Supports C, Rust, Python, JavaScript
  (shared with TypeScript), Blood, YAML/TOML (shared config lexer), JSON and
  shell. Missing dedicated lexers: C++, Java, Rattle (`.rt`) and Markdown.
  Needed in v0.3.
- `pkg/pty`: pseudo-terminal; Linux uses `pty.c` (`allow_ffi`). Useful for
  the v0.4 terminal panel on `linux`.
- `pkg/vt`: pure Blood VT500/xterm emulator. Useful for painting the terminal
  panel in `main`.

## Current data flow

1. `main.blood` reads arguments, loads text with `load_text`, opens the
   terminal host, creates `App` with the terminal size and records the disk
   baseline.
2. On startup, `main.blood` reads any recovery journal for the path and offers
   it through `App.offer_recovery`.
3. `App.handle_event` maps terminal events to `Effect` values (`None`,
   `Redraw`, `Save`, `SaveNow`, `Quit`, `ClearJournal`).
4. `Effect.Save` compares the disk state with the baseline, shows the external
   change dialog when needed, then shows the save review dialog for dirty
   buffers. `Effect.SaveNow` writes the file with `save_text`, reports the
   result to `App.finish_save` and clears the journal.
5. After each event, `main.blood` writes or clears the recovery journal and
   redraws fully when the warning banner toggles.
6. `draw` renders the whole screen from `App` with `pkg/tui`; it has no side
   effects.

## Not verified yet

- Real human interactive terminals (Kitty, tmux, limited `TERM` values) beyond
  the pseudoterminal test.
- `pkg/syntax` with real samples of every language; C++, Java, Rattle and
  Markdown lexers do not exist yet.
- `pkg/pty` shell spawn and resize; `pkg/vt` painting with real shell output.
- `pkg/diff` without FFI/callbacks.
- Hyprland palette data format.
- Windows: out of scope for now.
