# Changelog

All notable changes to Vein are recorded here. The format follows Keep a
Changelog and the project uses semantic versions.

## [Unreleased] (v0.2 and v0.3)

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

### Fixed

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

### Changed

- Branch workflow: permanent branches `main`, `linux` (and future `windows`)
  are never edited directly; all work uses temporary branches merged back.
- Threat model rewritten with `implemented`/`planned`/`assumption`/
  `limitation` status for every control.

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

Package version only; no tag or release has been published for this version.

### Added

- First usable Linux terminal editor: open a file, edit, undo/redo, save,
  quit with confirmation, and a base visual interface with contextual footer.
- Safe saving with a temporary sibling file, permissions kept, symlinks
  preserved, and no data loss on failure.
- UTF-8 editing, CRLF preservation, missing final newline preservation, basic
  mode for small terminals, and terminal restoration on exit.
- Unit tests, seeded fuzz tests, a pseudoterminal end-to-end test, and CI.
