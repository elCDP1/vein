# Vein interface

Sketches and rules for the terminal interface. The technical base is `pkg/tui`
over `pkg/terminal` (`docs/ARQUITECTURA.md`). Construction rules are in
`.agents/skills/vein-ui/SKILL.md`.

## Visual identity

- Simple and clean: text leads; decorations are discreet.
- Discovered on screen: the footer and prompts always show what can be done
  now, and the command palette arrives in v0.2.
- No memorized shortcuts needed: every important action appears on screen
  (footer, prompt, dialog or palette), with its shortcut beside it when one
  exists.
- Width-aware: works from 40 columns.

## Main screen (v0.1)

```
  archivo.txt  ● modified                                           3:14
┌──────────────────────────────────────────────────────────────────────┐
│ 1  # Notes                                                           │
│ 2                                                                    │
│ 3  Editing is writing, deleting and moving the cursor.               │
│ 4  Save with Ctrl+S, find with Ctrl+F, quit with Ctrl+Q.             │
│ 5▏                                                                   │
│ 6                                                                    │
│ 7                                                                    │
└──────────────────────────────────────────────────────────────────────┘
 Ctrl+S Save   Ctrl+F Find   Alt+S Save as   Ctrl+Z Undo   Ctrl+Q Quit
```

- Top line: file name, `● modified` marker only when there are unsaved
  changes, and line:column on the right.
- Center: text with quiet line numbers and a clean margin. On terminals below
  60 columns the line numbers are hidden.
- Bottom line: keys useful for the current state (edit, find, save as,
  confirm, quit dialog). No keys that do nothing now.
- Long lines scroll horizontally to keep the cursor visible.

## Prompts and dialogs (v0.1)

Find prompt (`Ctrl+F`):

```
 Find: alpha▏
 Enter Next   Shift+Enter Previous   Esc Close
```

Save as prompt (`Alt+S`, or `Ctrl+S` on an unnamed buffer):

```
 Save as: notes.txt▏
 Enter Save   Esc Cancel
```

Current layout uses the footer line for the prompt, and `Not found` appears
next to the query when there is no match.

Unsaved changes dialog:

```
┌ Unsaved changes ───────────────────────────┐
│ Save changes before quitting?              │
│ Y Save and quit   N Discard   Esc Cancel   │
└────────────────────────────────────────────┘
```

## Contextual footer (v0.2)

```
 Edit           Ctrl+S Save   Ctrl+F Find   Ctrl+P Commands   Ctrl+Q Quit
```

In the palette:

```
 Palette        ↑↓ Choose   Enter Run   Esc Close
```

Rule: the first three hints are the most likely actions for the current state.
If not everything fits, trim from the right; never break a hint.

## Command palette (v0.2, main feature)

```
┌  Commands ──────────────────────────────────────────────────────────┐
│ > save                                                             │
├────────────────────────────────────────────────────────────────────┤
│   Save file                                         Ctrl+S         │
│   Save as…                                          Alt+S          │
│   Review changes before saving                                     │
└────────────────────────────────────────────────────────────────────┘
 ↑↓ Choose   Enter Run   Esc Close
```

- It is the main way to use Vein: commands, open file, settings, themes,
  terminal and help come from here. `Ctrl+P` opens it in any state.
- Fuzzy search (`pkg/fuzzy`) over the name and keywords.
- Each row shows the action and, on the right, its shortcut if it has one.
- The list filters while typing; `↑↓` move, `Enter` runs, `Esc` closes.
- If there are no results: a clear message in the same box, without closing
  the palette.
- Maximum width: 60 columns or terminal width minus 4.

## External change and save review (v0.2)

- Before saving, show a diff against the file on disk and let the user confirm.
- If the file changed on disk, show a diff and offer reload, keep mine or
  cancel. Never overwrite silently.

## Syntax highlighting (v0.3)

```
  main.c   [C]  ● modified                                        12:5
┌──────────────────────────────────────────────────────────────────────┐
│  1  #include <stdio.h>                                               │
│  2                                                                   │
│  3  int main(void) {                                                 │
│  4      printf("hola\n");                                           │
│  5      return 0;                                                    │
│  6  }                                                                │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
 Ctrl+S Save   Ctrl+F Find   Ctrl+P Commands   Ctrl+T Terminal
```

- Language name always visible in the status bar between brackets (`[C]`,
  `[Python]`, `[Blood]`, `[Rattle]`, `[Markdown]`…). Never rely on color only.
- Each language has its own distinct palette: keywords, strings, comments,
  numbers, functions and types use different colors.
- The active language accent is used as a mark in the status bar.
- Legible in truecolor and 256 colors: if the terminal lacks truecolor, use a
  256-color version of the same palette with good contrast.
- Colors are read from a TOML file (`~/.config/vein/colors.toml` or similar,
  to be fixed at implementation). Editing the file and reloading (or
  restarting) applies colors without recompiling.

```
# Example colors.toml (draft)
[interface]
background = "#101014"
text = "#e6e6f0"
accent = "#ff4d6d"

[language.C]
keyword = "#ff79c6"
string = "#f1fa8c"
comment = "#6272a4"
number = "#bd93f9"
type = "#8be9fd"
```

- Language coverage rule (see `docs/ARQUITECTURA.md`): C, C++, Java, Rust,
  Python, JavaScript, Blood, Rattle (`.rt`), YAML, TOML, JSON, Markdown and
  shell.

## Theme selector (v0.3)

```
┌  Themes ────────────────────────────────────────────────────────────┐
│ >                                                                   │
├───────────────────────────────┬─────────────────────────────────────┤
│   › Blood (dark)              │  1  # Title                         │
│     Night                     │  2  normal text                     │
│     Paper (light)             │  3  // comment                      │
│     Hyprland                  │  4  "string"  123                   │
│     Automatic                 │                                     │
│                               │  background text accent error       │
└───────────────────────────────┴─────────────────────────────────────┘
 ↑↓ Choose   Enter Apply   Tab Preview   Esc Cancel
```

- The preview on the right uses the highlighted theme live, without saving.
- `Enter` applies and saves the choice; `Esc` returns to the previous theme.
- "Hyprland" only appears on Linux when Hyprland data exists; otherwise a
  one-line explanation is shown and nothing breaks.

## Terminal panel (v0.4)

```
  archivo.txt  [Blood]  ● modified                                 12:5
┌────────────────────────────────────┬─────────────────────────────────┐
│  1  pub fn main() -> u8 {          │  ~/projects/vein $ ls           │
│  2      let x = 1                  │  docs  README.md  main.blood    │
│  3      return 0                   │  ~/projects/vein $ █            │
│  4  }                              │                                 │
│                                    │                                 │
└────────────────────────────────────┴─────────────────────────────────┘
 Ctrl+T Leave panel   Ctrl+S Save file   Ctrl+P Commands
```

- Opens and closes with `Ctrl+T` or from the palette ("Open terminal" /
  "Close terminal"). No commands to type or mode to change.
- While the panel is focused, **all keys go to the shell**, except the leave
  key (`Ctrl+T`). `Esc` goes to the shell.
- Uses `$SHELL`; if it does not exist, `/bin/sh` with a one-line warning.
- The footer changes to the panel keys (leave panel, save file, palette) so
  leaving is visible without memorizing anything.
- On narrow terminals (below 80 columns), the panel appears below the editor
  instead of on the right, with the same leave key.
- The panel does not close on `Esc`; only `Ctrl+T` or the palette command.

## Color rules

- A theme defines: background, text, quiet text, accent, selection, border,
  focused border, warning, error and syntax tones (when present).
- Comfortable contrast (WCAG AA target, 4.5:1). Do not use raw 16-color values
  for everything when the terminal supports 256/truecolor; degrade with
  `std.sys.ColorDepth` (`ui.tokens.Theme` + `tui.Theme`).
- Accent is used sparingly: focus, selection, modified marker and language
  accent in the status bar. Error only for real errors, not decoration.
- File text never uses the accent color for its whole background.
- Colors come from theme tokens (`ui.tokens` / `tui.Theme`) or the color TOML;
  never loose values in code.
- Respect the terminal background when the theme is "Automatic" (do not paint
  extra cells).
- In syntax highlighting, each language has its own default palette; color is
  not the only language signal (the name is always visible).

## Shortcut rules

- Common editor base: `Ctrl+S` save, `Alt+S` save as, `Ctrl+Q` quit,
  `Ctrl+Z` undo, `Ctrl+Y` redo, `Ctrl+F` find, `Ctrl+P` palette (v0.2),
  `Ctrl+T` terminal panel (v0.4), arrows / `Home` / `End` / `Page Up` /
  `Page Down`.
- `Ctrl+T` is proposed because it does not conflict with Vein's base shortcuts
  or the terminal flow control (`Ctrl+S`/`Ctrl+Q`). If tabs need it later, it
  changes and always stays in the palette.
- `Esc` closes the top layer (prompt, dialog, palette, selector) and never
  closes the editor with unsaved changes. Inside the terminal panel, `Esc`
  goes to the shell.
- Every shortcut has a visible action in the footer or the palette.
- No strange combinations: if an action needs a new key, it must be in the
  palette first.
- Do not override a terminal shortcut that cannot be recovered.

## Small terminals

- Minimum supported: 40 columns x 10 rows. Below that, show a warning and the
  editor in basic mode (no decorations), without losing data.
- Below 60 columns: hide line numbers and shorten the footer (fewer hints).
- Below 30 rows: the layout does not change; only the text area shrinks.
- Below 80 columns: the terminal panel goes below the editor (not beside it).
- The palette and selector never exceed the available width or height; if the
  two selector columns do not fit, show only the list with a sample strip
  below.
- On terminal resize, the layout recomposes without restart and keeps cursor
  and scroll; the terminal panel receives the new size.
- All external text (file name, lines, shell output) goes through
  `terminal.sanitize` or `v.text_untrusted`.
