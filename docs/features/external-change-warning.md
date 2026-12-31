# External change warning

## Problem

A file can change on disk while it is open in Vein. Saving then overwrites
those changes silently.

## Proposal

Before saving a named file, Vein reads the file on disk and compares it with
the content loaded last. If it changed, Vein shows a line diff and offers:
reload the disk version, keep mine (save over the disk version) or cancel.
Saving never overwrites an external change silently.

## Scope

Included: disk state tracking (`exists` and text), a pure line diff, the
warning dialog with diff, reload/keep/cancel actions, Save-as reset of the disk
baseline, and tests. Not included: automatic background checks or merging.

## Acceptance criteria

- A plain save with no external change works as before.
- If the disk content or existence differs from the loaded baseline when
  saving, Vein shows `File changed on disk` with a line diff (`-` old, `+`
  new) and the keys `R Reload`, `K Keep mine`, `Esc Cancel`.
- `R` replaces the buffer with the disk text, clears modifications and shows
  `Reloaded from disk`.
- `K` saves the buffer over the disk version.
- `Esc` cancels the save and leaves the disk file unchanged.
- A failed disk read reports a save error and leaves the file unchanged.
- Unit, seeded fuzz and pty tests cover the behavior.
