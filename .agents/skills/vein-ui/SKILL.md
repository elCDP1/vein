---
name: vein-ui
description: Rules for building the Vein terminal interface. Use before changing screens, styles, shortcuts or themes.
---

# Vein interface

Identity: a simple terminal editor with a clean interface that is discovered on
screen, without memorizing shortcuts. It must be hard to lose or break a file.

Read first: `docs/UI.md` (sketches and rules) and `blood guide ui`.

## Build with

- `pkg/tui` over `pkg/terminal` (`tui.Runtime`, `tui.View<Msg>`,
  `tui.kit.status_bar`/`key_hints`/`modal`/`toast`, `tui.VList`,
  `tui.filter_commands`).
- Colors and themes with `tui.Theme` / `ui.tokens.Theme`; never loose values.
- External text with `v.text_untrusted` or `terminal.sanitize`.
- Verify signatures with `blood map`/`blood show`; do not invent APIs.

## Rules

1. **Discoverability:** every important action is visible in the footer, a
   prompt, a dialog or the command palette, with its shortcut beside it.
2. **Contextual:** the footer shows only keys useful for the current state
   (edit, confirm, find, save as, palette, dialog, terminal panel).
3. **Discreet:** text leads; borders, decorations and accent colors are used
   with restraint. Red only for real errors.
4. **Clear:** one accent color for focus, selection and modified state. Comfort
   contrast (target 4.5:1). Degrade color with `ColorDepth`.
5. **`Esc` closes the top layer** and never discards changes without asking.
   Inside the terminal panel, `Esc` goes to the shell.
6. **Base shortcuts:** `Ctrl+S` save, `Alt+S` save as, `Ctrl+Q` quit,
   `Ctrl+Z`/`Ctrl+Y` undo/redo, `Ctrl+F` find, `Ctrl+P` palette (v0.2),
   `Ctrl+T` terminal panel (v0.4). Nothing unusual without a visible action.
7. **Syntax (v0.3):** language name always visible; a distinct palette per
   language; language accent in the status bar; colors in TOML without
   recompiling; legible in truecolor and 256 colors. Do not rely on color alone.
8. **Terminal (v0.4):** opens with `Ctrl+T` or the palette; while focused, keys
   go to the shell except `Ctrl+T`; uses `$SHELL`; panel goes below at less
   than 80 columns.
9. **Small terminals:** minimum 40x10. Below 60 columns hide line numbers and
   shorten status/hints; never break hint labels.
10. **Variable size:** resizing recomposes without restart and keeps cursor and
    scroll; the terminal panel receives the new size.
11. **Repeatable drawing:** `draw` can be called several times per frame; do
    not store state inside `draw`.
12. **Tests for everything:** screens with `tui.TestApp`, plus `blood test`,
    then `blood check` and `blood lint`.
