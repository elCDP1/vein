# Review changes before saving

## Problem

Saving replaces the file on disk without showing what changed. A mistyped edit
or an accidental deletion can be saved too easily.

## Proposal

When the buffer has unsaved changes and the save is not blocked by an external
change, Vein shows a review dialog with a line diff of the file on disk versus
the buffer. The user confirms the save or cancels it.

## Scope

Included: a review dialog with diff and added/removed counts, `Y` or `Enter`
to save, `N` or `Esc` to cancel, and integration with the save flow including
quit-with-save. Not included: per-hunk selection, side-by-side view, or editing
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
- Unit, seeded fuzz and pty tests cover the behavior.
