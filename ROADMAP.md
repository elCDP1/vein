# Vein roadmap

This file separates implemented work from planned work. Each planned item
needs an approved proposal and its own branch.

## v0.1 - first usable version (implemented)

- Open a file from the command line (`vein file.txt`) or start an unnamed
  buffer.
- Edit UTF-8 text: type, delete, move the cursor, new lines, paste.
- Save with `Ctrl+S`, save as with `Alt+S`, and save unnamed buffers through a
  path prompt.
- Safe saving that keeps permissions and symlinks and never loses data on
  failure.
- Undo and redo.
- Quit with a confirmation dialog using `Y`/`N`.
- Find text with next and previous matches (`Ctrl+F`).
- Navigate with arrows, `Home`, `End`, `Page Up`, `Page Down`; long lines
  scroll horizontally.
- Header with file name, modified marker and position; contextual footer;
  line numbers on wide terminals.
- Basic mode below 40x10 with a warning.
- Unit tests, seeded fuzz tests, a pty end-to-end test, and CI.

Out of v0.1: tabs, syntax highlighting, command palette, settings file,
terminal panel, start screen, mouse selection.

Acceptance: open a file, edit it, undo, save and quit without data loss, on
Linux, with the interface in `docs/UI.md`.

## v0.2 - safety and discoverability (implemented)

Features, in order:

1. **Command palette** with fuzzy search (`Ctrl+P`) and the shortcut of each
   action shown on its row.
2. **Crash recovery**: a journal of unsaved changes with private permissions,
   and an offer to restore it when the file is reopened.
3. **External change warning**: detect that the file changed on disk, show a
   diff, and offer reload, keep mine or cancel. Never overwrite silently.
4. **Review changes before saving**: diff against the file on disk.
5. **Dangerous character warnings**: invisible characters, bidirectional
   controls, and mixed line endings.

Also implemented for v0.2: contextual footer for the new states and help from
the palette.

Out of v0.2: per-hunk selection in the save review, highlighting dangerous
characters in place, automatic removal of dangerous characters, and automatic
merge of external changes.

## v0.3 - configurable syntax highlighting and themes (implemented, unreleased)

Proposal with scope and acceptance criteria: `docs/proposals/v0.3-syntax-themes.md`.

- Syntax highlighting by extension with language label always visible,
  including monochrome and basic mode.
- Built-in Blood Dark and Paper Light themes, per-language palettes, optional
  Custom theme from `colors.toml`, and Mono/C16/C256/Truecolor depth.
- Strict TOML configuration with limits and symlink rejection; `colors.toml`
  is read-only and the active theme is saved to `settings.toml`.
- Theme panel with live preview (`Ctrl+G`), Reload colors (`Ctrl+R`), lazy
  line lexing and incremental highlight cache.
- C++ uses the C lexer as basic compatibility; Java, Rattle and Markdown stay
  plain text with their language label. Hard links and unnamed-buffer
  recovery are documented limitations.

## Later (planned, not started)

- Themes that follow Hyprland desktop colors (Linux branch). Integrated
  terminal moved to v0.5 and is implemented there.
- Bracket closing (auto-indent was implemented in v0.4).
- Validation of TOML, JSON and YAML on save.
- Secret warnings.
- Named checkpoints.
- Saving files that require root.
- Undo history as a navigable timeline.
- Tabs and quick open.
- Linux packaging.
- Windows support (possible future target; not worked on now).

## v0.3.1 - editing polish and safety (implemented)

- Visual tabs at four columns, separate visual/logical coordinates, reverse
  cursor, dynamic palette, adaptive footers, WCAG contrast checks and preview
  lexing.
- Session advisory locking, open-file warning, multiple recovery selector, safe
  journal transfer and recovery disabling when canonicalization fails.

## v0.4 - editing and performance (implemented)

- Selection, clipboard with OSC 52, word editing, auto-indent, indent/unindent,
  replace with confirmation, mouse selection and wheel, `Ctrl+L` go to line.
- Incremental `HighlightCache`, deferred journaling with bounded maximum delay
  and signal flush, cached review/external diffs, reproducible benchmark.
- Seeded edit fuzzing against undo/redo snapshot models and invariants.

## v0.5 - diff, usability and integrated terminal (implemented, 0.5.0-alpha)

- Correct diff viewer for save review and external changes: minimal Myers diff,
  hunks/context, scroll, hunk jump, line numbers, colors and intra-line
  highlighting, EOL/final newline/trailing spaces, limits with a clear message,
  exact reconstruction tests and fuzz.
- Usability: scrollable help generated from the command table, find
  highlights/counter/case, line move/duplicate/comment, visual wrap,
  `review_before_save` and `wrap` settings, compact dialogs, legacy `0x08`
  Backspace.
- Linux integrated terminal panel (`Ctrl+T`/palette): `$SHELL`, all keys except
  `Ctrl+T` to shell, resize, scrollback, clean close/reap, running-process
  confirmation, Ctrl+C to shell, untrusted output filtered (OSC 52, title,
  malformed escapes), disk-change warning, threat model updated.
- CLI `--version`/`--help`, version `0.5.0-alpha`, Linux x86_64 release workflow
  (runs on version tags) with SHA-256 and known limitations.

Out of 0.5.0-alpha: Hyprland theme import, bracket closing, Windows layer,
per-hunk save selection, side-by-side diff. No tag or release is published yet.

## v0.6 - settings, keybindings, transient messages and adaptive diffs (implemented, 0.6.0-alpha)

- Centralized `Settings` screen from `Ctrl+P`: Appearance (theme, color depth,
  custom colors), Behavior (mouse, visual wrap, review before save) and
  Keyboard (view, assign, unbind, restore one default or all defaults). Strict
  TOML validation, atomic 0600 writes, unknown-key/type rejection and
  preservation of existing values.
- Persistent custom global shortcuts in `[keys]`: rebind, swap on conflict,
  unbind (action remains in Commands/Help), restore one default or all
  defaults. Defaults are preserved; unsupported chords, invalid syntax and
  duplicate conflicts are rejected. Commands, F1 help and the footer show the
  effective shortcuts. Full keymap is exported and reloaded between sessions.
- Transient footer messages: 3 s normal, 5 s recoverable errors/warnings, using
  the monotonic clock and the existing event loop; new messages replace and
  restart the timer; expiry restores contextual shortcuts; persistent integrity
  warnings stay visible.
- Adaptive diff dialogs for save review and external changes: wider text/code
  area, separated key/action hints, one or two footer rows, tested at 40, 50,
  60, 80 and 120 columns, low heights and resizes. Colors, borders and diff
  content are unchanged; the Myers algorithm and the no-Git constraint remain.
- Modal dialogs draw their own footer, removing duplicate editor-footer
  shortcuts; persistent messages remain visible.
- Mouse wheel scrolling in diff dialogs and modal lists through official
  terminal mouse events, with `mouse = false` respected. No ANSI parser, FFI
  or syscall was added.
- Tests for expiry/replacement/restoration, settings persistence/validation,
  keybinding conflicts/swap/unbind/restore, adaptive dimensions, modal mouse
  and footer deduplication; PTY coverage and regenerated real captures.

## v0.7 - footer, Options, preserved config, accent, messages and long diff (implemented, 0.7.0-alpha)

- Fixed five-action editor footer using effective shortcuts, omitting unbound
  actions, without cutting labels or adding a second row at 40-120 columns.
  Modal footers remain intact.
- `Options` replaces `Settings` (command 26 keeps the `settings` slug);
  `Ctrl+O` opens it from the editor and palette and it is rebindable.
- `settings.toml` saves preserve comments, unknown keys, unknown command slugs
  and customized shortcuts; invalid TOML is not overwritten without
  confirmation; replacement files are private and symlinks rejected.
- Accent presets plus strict `#RRGGBB`, Esc cancellation, theme fallback,
  atomic persistence and startup application; a missing accent uses the theme
  accent and theme changes do not clear the preference.
- Transient messages last 1.5 s (errors 5 s) with a tested expiry boundary,
  reset-on-new-message and footer restoration on expiry.
- Diff review adds horizontal scrolling, hidden-text indicators, fixed line
  numbers and optional wrapping for long lines, including tabs, CJK, emoji and
  external changes.
- Keyboard capture accepts `Enter`/`Tab`, rejects printable keys, and supports
  restoring individual or all defaults.
- Startup applies the persisted accent; the Linux PTY suite passes 426 checks
  after fixing the harness drain timing and adding accent fallback coverage.
- Accent fallback uses the active theme accent when unset (Blood Dark keeps
  `#FF6E87`, Paper Light keeps `#B3264A`) and never writes an accidental
  override. Dark and light preset variants meet 4.5:1 WCAG contrast, follow
  theme changes, and custom colors with insufficient contrast are rejected;
  stored custom colors that become unreadable fall back without losing the
  preference.

Not in 0.7.0-alpha: the full Appearance > Customize colors editor with
per-element overrides and `theme-overrides.toml`; `colors.toml` remains the
read-only Custom theme source. Hyprland theme import, bracket closing, Windows
layer, per-hunk save selection, side-by-side diff and cross-platform packaging
remain out of scope. No tag or release is published yet.

Out of 0.6.0-alpha: Hyprland theme import, bracket closing, Windows layer,
per-hunk save selection, side-by-side diff and cross-platform packaging. No tag
or release is published yet.
