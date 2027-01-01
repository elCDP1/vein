# Review changes before saving

## Problem

Saving replaces the file on disk without showing what changed. A mistyped edit
or an accidental deletion can be saved too easily.

## Proposal

When the buffer has unsaved changes and the save is not blocked by an external
change, Vein shows a review dialog with a line diff of the file on disk versus
the buffer. The user confirms the save or cancels it.

## Scope

Included: a review dialog with a minimal Myers diff, hunks and three lines of
context, scrolling (arrows, Page Up/Down, Home/End), hunk jump (`Tab`/`Shift+Tab`),
`hunk X/Y` counter, old/new line numbers, colors plus `-`/`+`, intra-line
highlights, CRLF/LF, final-newline and trailing-space indicators, added/removed
counts, `Y` or `Enter` to save, `N` or `Esc` to cancel, and integration with the
save flow including quit-with-save. The same viewer is used for external-change
dialogs. Time/memory limits (`DIFF_MAX_EDITS = 2048`,
`DIFF_MAX_TRACE_CELLS = 4,000,000`, `DIFF_MAX_LINES = 100,000`) show a clear
message instead of a partial or fake diff. The implementation is pure Blood in
`diff.blood`; `pkg/diff` was evaluated and rejected because it requires FFI
callbacks (`allow_ffi` plus `blood_diff_*` callbacks), incompatible with the
pure core. Not included: per-hunk selection, side-by-side view, or editing
inside the diff.

## Acceptance criteria

- Saving a dirty buffer shows `Review changes` with a line diff (`-` disk,
  `+` buffer) and the counts of removed and added lines.
- `Y` or `Enter` saves the buffer and shows `Saved`; if saving is part of
  quitting, the editor exits after the save succeeds.
- `N` or `Esc` cancels the save, leaves the disk file unchanged, and shows
  `Save cancelled`.
- Saving a clean buffer does not show the review dialog.
- If the disk changed externally, the external-change dialog appears before
  the review dialog.
- Unit, seeded fuzz and pty tests cover the behavior, including the 200-line
  reproduction (`!` line 1, `?` line 190), a 20k-line insertion, exact
  reconstruction under fuzz, limits, EOL/final newline/trailing spaces,
  scrolling and hunk jump.
