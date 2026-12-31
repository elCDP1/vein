# Changelog

All notable changes to Vein are recorded here. The format follows Keep a
Changelog and the project uses semantic versions.

## [Unreleased]

### Added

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

### Changed

- The unsaved-changes dialog uses `Y` and `N` keys.
- Footer hints show find and save-as actions.
- Saving a dirty buffer asks for confirmation in the save review dialog.
- Saving a file with mixed line endings normalizes them to the detected style.

## [0.1.0] - 2026-12-31

### Added

- First usable Linux terminal editor: open a file, edit, undo/redo, save,
  quit with confirmation, and a base visual interface with contextual footer.
- Safe saving with a temporary sibling file, permissions kept, symlinks
  preserved, and no data loss on failure.
- UTF-8 editing, CRLF preservation, missing final newline preservation, basic
  mode for small terminals, and terminal restoration on exit.
- Unit tests, seeded fuzz tests, a pseudoterminal end-to-end test, and CI.
