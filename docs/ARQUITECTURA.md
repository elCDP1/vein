# Vein architecture

What lives in each branch and which Blood 0.0.28 packages are reused.

## Branch split

Permanent branches are `main`, `linux`, and a future `windows` (not created
yet). All changes are made on temporary branches and merged back (see
`WORKFLOW.md`).

### `main` (common core, no operating-system code)

- Editor loop and document model: buffer, lines, cursor, editing,
  undo/redo, find.
- Commands and palette logic, settings and themes as data and rules.
- Syntax highlighting: extension detection, line lexer adapter over
  `pkg/syntax`, lazy per-line highlight cache and TOML color parsing with
  `pkg/toml` (no OS paths).
- Terminal panel interface and VT logic (v0.4 planned).
- Screens and UI components with `pkg/tui` (keyboard, mouse, painting, status
  bar, dialogs, theme panel).
- Configuration data formats; the Linux layer reads files and passes text.
- Logic tests and screen tests with `tui.TestApp`.

Current files: `core.blood`, `app.blood`, `ui.blood`, `language.blood`,
`highlight.blood`, `theme.blood`, `journal.blood`, `diff.blood`,
`warnings.blood` and their `*_tests.blood`.

### `linux` (Linux layer)

- Terminal/input layer specific to the OS where `pkg/terminal` does not cover
  something.
- Safe file loading and saving, permissions, symlink rules, read-only targets.
- Recovery journals: canonical path key, per-session files, legacy handling.
- Configuration loading: `$VEIN_CONFIG_DIR`, `$XDG_CONFIG_HOME/vein` or
  `~/.config/vein`; strict TOML limits; symlink and non-regular file
  rejection; atomic `settings.toml` writes with mode 0600.
- Entry point, terminal loop, effects (`SaveTheme`, `ReloadColors`), and the
  pseudoterminal end-to-end tests.

Current files: `main.blood`, `save.blood`, `config.blood`, `save_tests.blood`,
`config_tests.blood`, `tests/pty_e2e.py`, and `package.blood` with the
`vein.main` entry.

Rule: `main` has no platform `if` or platform files. If something from
`linux` serves the core, it goes through a branch from `main`.

## Blood 0.0.28 packages reviewed

- `pkg/tui`: retained terminal UI over `pkg/terminal`, `ui.tokens`, `ui.doc`
  and `pkg/fuzzy`. Used: `tui.Runtime`, `tui.View<Msg>`, `tui.Theme`,
  `tui.filter_commands`, `tui.chord`/`matches_chord`, `tui.kit`
  (`key_hints`), `tui.Overlay`, `tui.TestApp`.
- `pkg/terminal`: cells, grid, diff encoding, keyboard/mouse/paste input and
  synchronous host. Also `terminal.sanitize`,
  `terminal.rgb_to_ansi256_euclidean` and `terminal.caps_from_env`.
- `pkg/fuzzy`: scored fuzzy matching without capabilities or FFI.
- `pkg/diff`: pure Blood diff (`diff.diff_lines`, etc.) for review dialogs.
- `pkg/syntax`: line lexer without C or FFI, pinned in `package.lock` to
  the official Blood source (`c3b7430d...`, blake3
  `cd4e2118...`). Built-in languages used: C, Rust, Python, JavaScript
  (shared with TypeScript), Blood, YAML/TOML (shared config lexer), JSON and
  shell. C++ uses the C lexer as a basic compatibility mode. Java, Rattle
  (`.rt`) and Markdown are detected by extension and shown with their language
  label but remain plain text because dedicated lexers do not exist.
- `pkg/toml`: strict TOML parser without capabilities or FFI, pinned in
  `package.lock` (`c3b7430d...`, blake3 `8b3f303c...`). Used for
  `colors.toml` and `settings.toml`.
- `pkg/pty` and `pkg/vt`: reserved for the v0.4 terminal panel; not used now.

## Current data flow

1. `main.blood` reads arguments, loads text with `load_text`, opens the
   terminal host and creates `App` with the terminal size and initial path.
   The language is detected from the path extension.
2. `main.blood` reads `settings.toml` and `colors.toml` through `config.blood`.
   Invalid files show an error in the footer and keep the default/previous
   configuration. The configured depth (`auto`, `mono`, `c16`, `c256`,
   `truecolor`) is resolved against the terminal depth.
3. On startup, `main.blood` scans the canonical key in the state directory for
   per-session recovery journals and legacy entries. A legacy relative entry
   is reported and kept; multiple entries report and keep the unoffered ones.
4. `App.handle_event` maps terminal events to `Effect` values (`None`,
   `Redraw`, `Save`, `SaveNow`, `Quit`, `ClearJournal`, `SaveTheme`,
   `ReloadColors`). Pending Save As targets stay pending until a successful
   save.
5. `Effect.Save` compares the disk state with the baseline, then shows the save
   review dialog. `Effect.SaveNow` confirms the target, writes with
   `save_text` (read-only targets are refused), reports the result and clears
   only the current session's journal.
6. After each event, `main.blood` writes or clears the current session's
   journal, and clears the offered recovery entry when leaving recovery.
7. Before redraw, `App.ensure_highlight` lexes lazily only up to the visible
   rows from the last checkpoint. `draw` reads cached spans and never lexes.
   Theme changes and redraws reuse spans; edits invalidate only from the
   changed row.
8. `draw` renders with `pkg/tui`; `App.active_tui_theme` selects the applied
   theme, or the preview selection while the theme panel is open. The language
   label `[C]`, `[Python]`, `[Blood]`, etc. is always drawn, including in
   monochrome and basic mode.

## Not verified yet

- Real human interactive terminals (Kitty, tmux, limited `TERM` values) beyond
  the pseudoterminal test.
- `pkg/pty` shell spawn and resize; `pkg/vt` painting with real shell output.
- Hyprland palette data format (v0.4).
- Windows support (out of scope for now).

## Known limitations

- Hard links are not detected: two hard-linked paths have different canonical
  path keys and therefore separate journals. Opening the same inode through a
  symlink or an equivalent relative/absolute path shares one key.
- Unnamed buffers do not write recovery journals (there is no path to key
  them); the recovery dialog is path-based.
- Blood 0.0.28 has no atomic compare-and-swap file replacement, so the final
  window between disk recheck and rename cannot be closed.
- Legacy recovery entries with a non-canonical relative stored path are not
  restored; they are reported and kept on disk.

## v0.4 notes

- `HighlightCache` stores per-line text, spans and entry/exit lexer state. A
  single mutation keeps the valid prefix, shifts candidate rows by the line
  count delta and reuses a row only when text and entry state match. Multiple
  unsynced revisions reset conservatively. Theme/depth changes keep the cache;
  `draw` never lexes.
- The event loop writes the journal after 250 ms idle or 1 s maximum, and flushes
  on save, clean exit and watched signals (`std.sys.Signals`); handlers do no
  I/O. SaveReview/ExternalChange diffs are computed in `App.refresh_review_diff`
  and only read in `draw`.
- `Editor` keeps exclusive selection anchors in undo entries; `App` owns the
  clipboard, mouse mapping and replace/go-to-line modes.
