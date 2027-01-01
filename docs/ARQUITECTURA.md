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
- Diff engine (`diff.blood`, pure Blood Myers diff with hunks/limits and
  reconstruction), line actions and find matches.
- Terminal panel interface/state and its drawing (pure core); the PTY process
  and `pkg/vt` parsing live in the Linux layer.
- Screens and UI components with `pkg/tui` (keyboard, mouse, painting, status
  bar, dialogs, theme panel).
- Configuration data formats; the Linux layer reads files and passes text.
- Logic tests and screen tests with `tui.TestApp`.

Current files: `core.blood`, `app.blood`, `ui.blood`, `language.blood`,
`highlight.blood`, `theme.blood`, `journal.blood`, `diff.blood`,
`warnings.blood`, `display.blood`, their `*_tests.blood` test files, and
`tests/capture_screens.py` (documentation captures from PTY output).

### `linux` (Linux layer)

- Terminal/input layer specific to the OS where `pkg/terminal` does not cover
  something.
- Safe file loading and saving, permissions, symlink rules, read-only targets.
- Recovery journals: canonical path key, per-session files, legacy handling.
- Configuration loading: `$VEIN_CONFIG_DIR`, `$XDG_CONFIG_HOME/vein` or
  `~/.config/vein`; strict TOML limits; symlink and non-regular file
  rejection; atomic `settings.toml` writes with mode 0600.
- Entry point and CLI flags (`--version`, `--help`), terminal loop, effects
  (`SaveTheme`, `ReloadColors`, `OpenTerminal`, `CloseTerminal`).
- Integrated terminal PTY process (`pkg/pty`), `pkg/vt` parsing, key encoding,
  output sanitization, resize, scrollback pump and disk-change warning in
  `terminal_panel.blood` and `main.blood`. PTY code exists only here.
- Pseudoterminal end-to-end tests.

Current files: `main.blood`, `save.blood`, `config.blood`,
`terminal_panel.blood`, `save_tests.blood`, `config_tests.blood`,
`terminal_tests.blood`, `tests/pty_e2e.py`, `.github/workflows/release.yml`,
and `package.blood` with the `vein.main` entry.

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
- `pkg/diff`: evaluated and not used. It requires FFI (`allow_ffi` plus
  `blood_diff_*`/`blood_differ_*`/`blood_edit_*` callbacks), which is
  incompatible with the pure core. Vein uses its own pure Blood Myers diff in
  `diff.blood`.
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
- `pkg/pty` (FFI, Linux layer only) and `pkg/vt` (pure Blood VT emulator,
  Linux layer only) are pinned in `package.lock` for the v0.5 integrated
  terminal; `main` does not depend on them.

## Current data flow

1. `main.blood` reads arguments: `--version`/`-V` and `--help`/`-h` print
   fixed text and exit before opening state; otherwise it loads text with
   `load_text`, opens the terminal host and creates `App` with the terminal
   size and initial path. The language is detected from the path extension.
2. `main.blood` reads `settings.toml` and `colors.toml` through `config.blood`.
   Invalid files show an error in the footer and keep the default/previous
   configuration. The configured depth (`auto`, `mono`, `c16`, `c256`,
   `truecolor`) is resolved against the terminal depth.
3. On startup, `main.blood` scans the canonical key in the state directory for
   per-session recovery journals and legacy entries. A legacy relative entry
   is reported and kept; multiple entries report and keep the unoffered ones.
4. `App.handle_event` maps terminal events to `Effect` values (`None`,
   `Redraw`, `Save`, `SaveNow`, `Quit`, `ClearJournal`, `SaveTheme`,
   `ReloadColors`, `RequestClipboard`, `OpenTerminal`, `CloseTerminal`).
   Pending Save As targets stay pending until a successful save. While the
   terminal panel has focus, `main.blood` forwards keys/paste to the PTY
   (except `Ctrl+T`) and lets `App` handle mouse/resize.
5. `Effect.Save` compares the disk state with the baseline, then shows the save
   review dialog. `Effect.SaveNow` confirms the target, writes with
   `save_text` (read-only targets are refused), reports the result and clears
   only the current session's journal.
6. `main.blood` schedules deferred journal writes (250 ms debounce, 1 s
   maximum) for the current session, flushes them on save, clean exit and
   `SIGINT`/`SIGTERM`/`SIGHUP`, clears the current session's journal on save,
   and clears the offered recovery entry when leaving recovery.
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
  the pseudoterminal test and text captures.
- `pkg/pty` shell spawn and resize, `pkg/vt` output filtering and terminal
  panel interactions are covered by Linux tests and PTY e2e; real interactive
  shell behavior on the operator's terminal remains to be tried manually.
- Hyprland palette data format (planned).
- Windows support (out of scope for now).

## Known limitations

- The integrated terminal runs `$SHELL` with the operator's privileges and
  renders complex full-screen programs as plain text only; shell output is
  filtered through `pkg/vt` and sanitized, but Kitty graphics and hyperlinks
  are not supported.
- Hard links are not detected: two hard-linked paths have different canonical
  path keys and therefore separate journals. Opening the same inode through a
  symlink or an equivalent relative/absolute path shares one key.
- Unnamed buffers do not write recovery journals (there is no path to key
  them); the recovery dialog is path-based.
- Blood 0.0.28 has no atomic compare-and-swap file replacement, so the final
  window between disk recheck and rename cannot be closed.
- Legacy recovery entries with a non-canonical relative stored path are not
  restored; they are reported and kept on disk.

## v0.5 notes

- `diff.blood` implements Myers O(ND) diff with hunks, three lines of context,
  limits (`DIFF_MAX_EDITS`, `DIFF_MAX_TRACE_CELLS`, `DIFF_MAX_LINES`) and exact
  reconstruction from all operations. `App.refresh_review_diff` caches it for
  save review and external changes; `draw` only reads cached rows.
- `App.commands()` is the source for both the palette and `F1` help.
- The terminal panel state is in `App` (pure core); `main.blood` owns the
  `Option<pty.Pty>` handle and `vt.Terminal` for the Linux layer. Shell bytes
  are only fed to `pkg/vt`; rendered lines and title are sanitized before draw.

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

## v0.6 notes

- `keymap.blood` owns command ids/slugs, default shortcuts, normalization of
  supported chords, validation, conflict detection and persistence-oriented
  lookups. `config.blood` parses/writes `settings.toml`, including `[keys]`, with
  the existing 4 KiB limit, symlink/non-regular rejection and atomic 0600 writes.
- `App.export_settings` snapshots theme, depth, mouse, review-before-save, wrap
  and the full keymap; `Effect.SaveSettings` calls `save_settings` in the Linux
  layer. Invalid input keeps the previous snapshot and shows a persistent error.
- Transient footer state is `message`, `message_is_error` and `message_until`
  (0 means persistent). `App.expire_message` is called from the existing Linux
  event loop with `host.now()`, and the loop includes the message deadline in
  its read timeout, so expiry redraws without blocking.
- `diff.blood` still produces cached `DiffResult` values. `App.diff_dialog_width`,
  `diff_inner_width`, `diff_visible_rows`, `diff_footer_rows` and the hint lists
  are pure layout helpers shared by drawing and key/mouse handling; the two-row
  footer is chosen when navigation plus actions exceed the inner width.
- Modal footers are drawn inside the dialogs (Help, Settings, Themes, Recovery,
  review, external changes). `draw_editor` suppresses the editor footer for
  those modes while still rendering persistent messages. Palette and confirmations
  keep their existing footer behavior.
- Mouse events from the Linux terminal layer are handled in the existing modal
  dispatch; diff/list wheel scrolling uses the same geometry as drawing, and
  mouse-disabled state short-circuits all mouse effects. No new input parser,
  FFI surface or syscall was introduced.
- Tests: `v06_tests.blood` for keymap/settings/transient messages/adaptive
  layout/modal mouse, `config_tests.blood` for atomic private writes and symlink
  rejection, and `tests/pty_e2e.py` for end-to-end persistence, expiry, widths,
  wheel and footer restoration.
