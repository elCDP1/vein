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

## v0.3 - configurable syntax highlighting and themes (planned)

Proposal with scope and acceptance criteria: `docs/proposals/v0.3-syntax-themes.md`.

- Configurable syntax highlighting with per-language palettes in TOML, without
  recompiling.
- Legible with truecolor and 256 colors; the language name is always visible.
- Theme panel with live preview.

## v0.4 - integrated terminal and desktop themes (planned)

- Integrated terminal panel (`Ctrl+T`) using `$SHELL`, in the Linux layer.
- Themes that follow Hyprland desktop colors (Linux branch).
- Indentation and bracket closing.

## Later (planned, not started)

- Validation of TOML, JSON and YAML on save.
- Secret warnings.
- Named checkpoints.
- Saving files that require root.
- Undo history as a navigable timeline.
- Mouse selection and system clipboard, tabs, custom key bindings.
- Linux packaging.
- Windows support (possible future target; not worked on now).
