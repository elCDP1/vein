# Crash recovery

## Problem

If the editor process ends unexpectedly (crash, kill, terminal closed), edits
that were not saved are lost.

## Proposal

While a buffer has unsaved changes, Vein writes a journal entry with private
permissions in a private state directory. When the same file is opened again,
Vein offers to restore the journaled text or discard it. The journal is
removed on save, on discard, or on a normal exit.

## Scope

Included: journal encoding and decoding, atomic private writes (0600 file,
0700 directory), load on startup, restore/discard dialog, cleanup, and tests
including a test that kills the process mid-edit. Not included: multiple
versions of history or merging journal and disk changes.

## Acceptance criteria

- With unsaved changes, each edit writes the journal entry atomically.
- Journal files have mode 0600 and the journal directory has mode 0700.
- Reopening the file after a kill shows `Unsaved changes found` with
  `R Restore` and `D Discard`.
- `R` restores the journaled text as a modified buffer; `D` discards it and
  removes the journal file.
- Saving, discarding or exiting normally removes the journal entry.
- A journal from another path is never restored for the current file.
- Unit, seeded fuzz and pty tests cover the behavior.
