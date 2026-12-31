# Command palette

## Problem

Vein has several actions, but users must remember their keys or read the
footer. There is no single place to discover and run every action.

## Proposal

Open a command palette with `Ctrl+P` from normal editing, find or save-as
states. Type to filter with fuzzy search, move with `Up`/`Down`, run with
`Enter`, and close with `Esc`. Each row shows the action and its shortcut.

## Scope

Included: palette UI, fuzzy filtering, keyboard navigation, and commands for
Save, Save as, Find, Undo, Redo and Quit. Not included: settings, themes,
terminal or file open commands (later versions).

## Acceptance criteria

- `Ctrl+P` opens a centered palette titled `Commands`.
- The query line filters commands with fuzzy matching; an empty query lists
  all commands in order.
- Each row shows the command title and its shortcut on the right when it has
  one.
- `Up`/`Down` move the selection and wrap; `Enter` runs the selected command;
  `Esc` closes the palette.
- A query with no matches shows `No matching commands` without closing.
- Running Save, Save as, Find, Undo, Redo and Quit performs the same action as
  its key.
- The footer shows the palette keys: `↑↓ Choose`, `Enter Run`, `Esc Close`.
- Unit, seeded fuzz and pty tests cover the behavior.
