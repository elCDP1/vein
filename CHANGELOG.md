# Changelog

All notable changes to Vein are recorded here. The format follows Keep a
Changelog and the project uses semantic versions.

## [Unreleased]

### Added

- Save as (`Alt+S`) and saving unnamed buffers through a path prompt.
- Find text (`Ctrl+F`) with next (`Enter`) and previous (`Shift+Enter`).
- Horizontal scrolling to keep the cursor visible on long lines.

### Changed

- The unsaved-changes dialog uses `Y` and `N` keys.
- Footer hints show find and save-as actions.

## [0.1.0] - 2026-12-31

### Added

- First usable Linux terminal editor: open a file, edit, undo/redo, save,
  quit with confirmation, and a base visual interface with contextual footer.
- Safe saving with a temporary sibling file, permissions kept, symlinks
  preserved, and no data loss on failure.
- UTF-8 editing, CRLF preservation, missing final newline preservation, basic
  mode for small terminals, and terminal restoration on exit.
- Unit tests, seeded fuzz tests, a pseudoterminal end-to-end test, and CI.
