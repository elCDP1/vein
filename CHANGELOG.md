# Changelog

All notable changes to Vein are recorded here. The format follows Keep a
Changelog and the project uses semantic versions.

## [0.7.0-alpha] - 2027-01-02

Editor footer, Options, settings preservation, configurable accent, message
timing, long-line diff review and startup accent application. No tag or
release has been published for this version.

### Added

- Fixed five-action editor footer: `Ctrl+S Save`, `Ctrl+F Find`, `Ctrl+Q Quit`,
  `Ctrl+P Commands` and `Ctrl+O Options`, using effective shortcuts and
  omitting unbound actions. It fits at 40, 60, 80 and 120 columns without
  cutting labels or adding an unnecessary second row.
- `Options` replaces `Settings` (command 26 keeps the `settings` slug for
  compatibility). `Ctrl+O` opens it from the editor and the palette, and it can
  be rebound from Keyboard without collisions.
- Accent color with presets and strict `#RRGGBB` validation, Esc cancellation,
  theme fallback when unset, atomic persistence and startup application. A
  missing accent falls back to the active theme accent; changing the theme does
  not clear the preference.
- Diff review horizontal scrolling (`Left`/`Right`, `Home`/`End`), hidden-text
  indicators, fixed line numbers and optional wrapping for long lines, tested
  with tabs, CJK, emoji and external changes.
- Keyboard capture accepts `Enter` and `Tab` while rejecting printable keys;
  individual and all default shortcuts can be restored.
- Startup applies the persisted accent; an old config without `accent` uses the
  theme accent. The Linux PTY suite covers this end to end (426 checks,
  including unset and low-contrast fallback).

### Changed

- Transient messages last 1.5 s (errors 5 s); the expiry boundary is tested,
  new messages reset the deadline and expiry restores footer shortcuts.
- `settings.toml` saves preserve comments, unknown top-level keys, unknown
  command slugs and customized shortcuts. Invalid TOML is not overwritten
  without confirmation; replacement files are private and symlinks rejected.
- The editor footer no longer shows false combinations for unbound shortcuts
  and keeps modal footers intact.

### Fixed

- Accent fallback: an absent `accent` now uses the active theme accent (`Blood
  Dark` keeps `#FF6E87`, `Paper Light` keeps `#B3264A`) instead of defaulting
  to the dark theme rose. Saving an unrelated setting does not add an accent
  override when the user has not chosen one.
- Accent contrast: presets have dark and light variants that meet 4.5:1 WCAG
  contrast on both theme backgrounds and follow theme changes. Custom
  `#RRGGBB` values with insufficient contrast are rejected with a message, and
  a stored custom color that becomes unreadable on another theme falls back to
  that theme accent while the preference stays stored.
- PTY harness drained with a non-blocking descriptor and a monotonic deadline,
  eliminating the multi-second waits that hid transient messages and stalled
  the suite.

## [0.6.0-alpha] - 2027-01-01

First alpha with centralized settings, persistent customizable shortcuts,
transient footer messages and adaptive diff dialogs; no tag or release has
been published for this version.

### Added

- Centralized `Settings` screen reachable from `Ctrl+P` with Appearance
  (theme, color depth, custom colors), Behavior (mouse, visual wrap, review
  before save) and Keyboard (view, assign, unbind, restore one default or all
  defaults). Settings are validated strictly, persisted atomically with mode
  0600, and invalid input keeps the previous values.
- Customizable global shortcuts with persisted `[keys]` in `settings.toml`:
  rebind, swap on conflict, unbind (the action stays in Commands/Help), restore
  one default or all defaults. Defaults are preserved; unsupported chords,
  invalid syntax and duplicate conflicts are rejected. Commands, F1 help and
  the footer show effective shortcuts.
- Transient footer messages using the monotonic clock and the existing event
  loop: normal messages 3 s, recoverable errors/warnings 5 s, new messages
  replace and restart the timer, expiry restores contextual hints. Persistent
  file-integrity warnings remain visible.
- Adaptive `Review changes` and `External changes` dialogs: wider text/code
  area, separated key/action hints, one footer row when it fits and two rows on
  narrow terminals, at 40, 50, 60, 80 and 120 columns plus low heights and
  resizes. Colors, borders, diff content and the Myers algorithm are unchanged;
  Git is not used.
- Modal dialogs draw their own footer, removing duplicate editor-footer
  shortcuts behind Help, Settings, Themes, Recovery, Palette, review and
  external-change dialogs. Persistent messages stay visible.
- Mouse wheel scrolling in diff dialogs and modal lists (Commands, Themes,
  Recovery, Settings, Help) through the official terminal mouse events, with
  `mouse = false` respected. No ANSI parser, FFI or syscall was added.
- Tests for expiry, replacement, restoration, settings validation/persistence,
  keybinding conflicts/swap/unbind/restore, adaptive widths/heights/resizes,
  modal mouse and footer deduplication; PTY coverage for the real binary
  (416 checks) and regenerated screen captures.

### Changed

- `App.flash_message`/`expire_message` use the monotonic clock; the event loop
  wakes at the message deadline and redraws when a transient message expires.
- Settings writes use the existing atomic settings writer and preserve other
  keys; keymap assignments parse regardless of table order.
- Footer rendering now suppresses duplicate shortcut rows for dialogs that
  render their own, while still showing messages.

### Fixed

- Modal footers no longer duplicate the actions shown inside Help, Settings,
  Themes, Recovery, review or external-change dialogs.
- Settings mode no longer shows the generic quit/discard footer.

## [0.5.0-alpha] - 2027-01-01

First alpha prepared; no tag or release has been published for this version.

### Added

- Save-review and external-change diff viewer: minimal Myers diff with hunks
  and three lines of context, scroll (arrows/page/Home/End), hunk jump
  (`Tab`/`Shift+Tab`), hunk counter, old/new line numbers, colors plus `-`/`+`,
  intra-line highlights, CRLF/LF, final-newline and trailing-space indicators,
  and clear limits (`DIFF_MAX_EDITS`, `DIFF_MAX_TRACE_CELLS`,
  `DIFF_MAX_LINES`) that show a message instead of a fake diff. Pure Blood
  implementation in `diff.blood`; `pkg/diff` was rejected because it requires
  FFI callbacks.
- Usability: scrollable `F1` help generated from the palette command table;
  find match highlights with `pos/total` counter and `Alt+C` case toggle;
  `Alt+Up/Down` move line, `Ctrl+D` duplicate line, `Ctrl+/` language-aware
  comment toggle; `Alt+Z` visual wrap and `wrap` setting;
  `review_before_save` setting (default true); compact dialogs; legacy `0x08`
  Ctrl+Backspace maps to Backspace.
- Linux integrated terminal panel (`Ctrl+T` or palette `Terminal`): `$SHELL`
  (fallback `/bin/sh`), all keys except `Ctrl+T` forwarded to the shell,
  `Ctrl+C` to the shell, PTY resize and scrollback, clean close/reap without
  zombies, confirmation when closing/quitting with a running process, shell
  output parsed by pure `pkg/vt` and sanitized (OSC 52, title and malformed
  sequences never reach the real terminal), and warning when a terminal
  command changes the open file on disk.
- CLI flags `vein --version` (`vein 0.5.0-alpha`) and `vein --help`.
- Linux x86_64 release workflow (runs on version tags) with SHA-256 checksum,
  release notes and known limitations; glibc/CPU requirements documented.
- Tests: `diff_tests.blood` (two hunks, 20k insertion, reconstruction fuzz,
  limits, final newline/EOL/trailing spaces), `usability_tests.blood`,
  `terminal_tests.blood` and PTY coverage for diff scroll/hunks, help, find,
  line actions, wrap, settings, terminal panel, escape filtering, resize,
  Ctrl+C, confirmation and reaping.
- Benchmark v0.5 report and raw results against the v0.4 baseline.

### Changed

- `Effect.Save` honors `review_before_save`; `wrap` is applied from settings.
- Theme save preserves `review_before_save` and `wrap`.
- `docs/THREAT_MODEL.md` documents the v0.5 integrated-terminal boundary.

## [Unreleased] (v0.2, v0.3 and v0.4)

### Added (v0.4 editing and performance)

- Selection with `Shift+arrow`, `Shift+Home/End`, `Ctrl+A`; exclusive ranges
  with undo/redo restoring text, cursor, anchor and modified state.
- Copy, cut and paste (`Ctrl+C`, `Ctrl+X`, `Ctrl+V`) with an internal
  clipboard, OSC 52 write on copy, and OSC 52 read only after paste with a
  150 ms timeout, size limits, strict base64/UTF-8 validation and internal
  fallback.
- Word movement and deletion (`Ctrl+left/right`, `Ctrl+Backspace/Delete`),
  `Ctrl+Home/End`, `Ctrl+L` "Go to line", auto-indent on Enter, selection
  indent/unindent (`Tab`/`Shift+Tab`), and one-transaction undo for each.
- Replace from the palette with query, replacement, match count, confirmation,
  cancellation and one undo entry.
- Linux mouse support: click, drag selection, wheel scroll; `mouse` setting in
  `settings.toml` (default true) and palette toggle.
- Deferred session journal: debounce 250 ms of inactivity, maximum delay 1 s,
  flush on save, normal exit and watched `SIGINT`/`SIGTERM`/`SIGHUP` from the
  event loop without file I/O in handlers. Hard-kill loss inside the debounce
  window is documented.
- Reproducible benchmark script `tests/benchmark.py` and baseline report
  `docs/reports/benchmark-v0.4-baseline.md`.
- Seeded edit fuzzing in `fuzz_edit_tests.blood` against reference undo/redo
  snapshots and invariants.

### Changed (v0.4)

- `HighlightCache` is incremental across line insertion/deletion: preserves the
  valid prefix, shifts cached rows and reuses rows only when text and incoming
  lexer state match. Theme changes and `draw` do not lex.
- Save-review and external-change diffs are cached on `App` and computed
  outside `draw`.
- `Ctrl+Q` is the only quit shortcut; `Ctrl+C` never quits.
- `Ctrl+Backspace` and `Ctrl+Delete` map to word deletion when the terminal
  sends the corresponding key events.

### Added (v0.3)

- Syntax highlighting by extension for C, C++ (basic C lexer), Rust, Python,
  JavaScript/TypeScript, Blood, TOML, YAML, JSON and shell. Java, Rattle and
  Markdown show their language label and stay plain text.
- Built-in `Blood Dark` and `Paper Light` themes, per-language tone palettes,
  optional `Custom` theme from `colors.toml`, and `Mono`/`C16`/`C256`/
  `Truecolor` depth selection.
- Strict TOML configuration (`colors.toml` read-only, 256 KiB limit;
  `settings.toml` 4 KiB limit, atomic 0600 writes); unknown keys and bad
  colors reject the whole file and keep the previous palette. Symlinked and
  non-regular config files are rejected.
- Theme panel (`Ctrl+G`) with live preview, `Enter` to apply and save, `Esc`
  to cancel; palette commands "Themes" and "Reload colors" (`Ctrl+R`).
- Lazy line lexing with per-line checkpoints outside `draw` and incremental
  invalidation from the changed row.
- Session advisory locking, multiple recovery selector and safe journal
  transfer; recovery is disabled when canonicalization fails.

### Fixed (v0.3 and safety)

- Save As target stays pending until the save succeeds; cancelling keeps the
  original path.
- Existing read-only files refuse writes, keep the buffer modified and still
  allow Save As.
- Recovery journals use canonical absolute path keys; relative, absolute and
  symlinked equivalents share one recovery and different directories do not
  collide. Legacy relative entries are reported and kept, not restored.
- Recovery journals are per session; concurrent instances no longer overwrite
  or clear each other's recovery, and multiple recoveries report and keep the
  unoffered entries.
- Skill installer verifies existing skills against pinned SHA-256 manifests
  and reports discrepancies without overwriting or deleting foreign
  directories.

### Added (v0.2)

- Command palette (`Ctrl+P`) with fuzzy search over editor actions and
  shortcut hints.
- Crash recovery journal for unsaved changes with private permissions and a
  recovery dialog (`R` restore, `D` discard).
- External change warning with a line diff and reload (`R`), keep mine (`K`)
  and cancel (`Esc`).
- Save review dialog showing the diff against disk with removed and added
  counts; `Y`/`Enter` save, `N`/`Esc` cancel.
- Dangerous character warnings for invisible characters, bidirectional
  controls and mixed line endings.
- Save as (`Alt+S`) and saving unnamed buffers through a path prompt.
- Find text (`Ctrl+F`) with next (`Enter`) and previous (`Shift+Enter`).
- Horizontal scrolling to keep the cursor visible on long lines.

### Fixed (v0.2)

- Paste in a dialog follows the active mode and never edits the document from
  the command palette, recovery, external-change or save-review dialogs.
- Pasted text drops NUL, DEL, C0 and C1 control characters; it keeps newlines
  and tabs and converts CRLF/CR to LF. Typing C1 controls is also ignored.
- Saving rechecks the file on disk before writing, blocks on read errors and
  keeps the document modified when a save fails.
- Recovery journal failures show a warning, retry on later edits and clear the
  warning after a successful write.
- The journal directory, temporary file and rename use no-follow descriptors;
  journal reads reject symlinks, non-regular files and invalid UTF-8. A failed
  symlink check stops a save.
- The save flow redraws fully when the mode changes, so no dialog text stays
  behind.
- CI uses `actions/checkout` pinned to v7.0.1 and runs the 300-case fuzz level.
- The skill installer verifies the pinned archive checksum.

### Changed (v0.2)

- The unsaved-changes dialog uses `Y` and `N` keys.
- Footer hints show find and save-as actions.
- Saving a dirty buffer asks for confirmation in the save review dialog.
- Saving a file with mixed line endings normalizes them to the detected style.
- Branch workflow: permanent branches `main`, `linux` (and future `windows`)
  are never edited directly; all work uses temporary branches merged back.
- Threat model rewritten with `implemented`/`planned`/`assumption`/
  `limitation` status for every control.

### Tests (v0.4)

- New `editor_v04_tests.blood`, incremental highlight tests, journal deadline
  tests, cached diff tests, seeded edit fuzz tests in `fuzz_edit_tests.blood`,
  and PTY coverage for selection, clipboard/OSC 52, mouse, replace, auto-indent,
  deferred journal and signal flush.

## [0.1.0] - 2026-12-31

Package version only; no tag or release has been published for this version.

### Added

- First usable Linux terminal editor: open a file, edit, undo/redo, save,
  quit with confirmation, and a base visual interface with contextual footer.
- Safe saving with a temporary sibling file, permissions kept, symlinks
  preserved, and no data loss on failure.
- UTF-8 editing, CRLF preservation, missing final newline preservation, basic
  mode for small terminals, and terminal restoration on exit.
- Unit tests, seeded fuzz tests, a pseudoterminal end-to-end test, and CI.
