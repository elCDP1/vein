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
 Edit           Ctrl+S Save   Ctrl+F Find   Ctrl+Q Quit   Ctrl+P Commands   Ctrl+O Options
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

## Syntax highlighting (v0.3, implemented)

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
 Ctrl+S Save   Ctrl+F Find   Alt+S Save as   Ctrl+Z Undo   Ctrl+Q Quit
```

- The language label is always visible in the header between brackets
  (`[C]`, `[C++]`, `[Python]`, `[Blood]`, `[Java]`, `[Rattle]`,
  `[Markdown]`, `[Text]`...). In basic mode the label appears on the warning
  line. Never rely on color alone.
- Language detection is by file extension, case-insensitively. Unsupported
  extensions use plain `[Text]`.
- Highlighted languages: C, C++ (basic C compatibility lexer), Rust, Python,
  JavaScript, TypeScript, Blood, TOML, YAML, JSON and shell. Java, Rattle
  (`.rt`) and Markdown are detected and labeled but stay plain text.
- Each language has its own tone palette: keywords, strings, comments,
  numbers, functions and types. Built-in themes are `Blood Dark` and
  `Paper Light`; `colors.toml` adds the `Custom` theme.
- Legible in truecolor, 256 colors, 16 colors and monochrome. The depth is
  selected in `settings.toml` (`auto`, `mono`, `c16`, `c256`, `truecolor`);
  `auto` follows the terminal capability. Monochrome drops colors but keeps
  text attributes and the language label.
- Configuration lives in `$VEIN_CONFIG_DIR`, else `$XDG_CONFIG_HOME/vein`,
  else `~/.config/vein`. `colors.toml` is read-only (limit 256 KiB) and
  `settings.toml` is limited to 4 KiB. Unknown keys, bad colors, symlinks and
  non-regular files are rejected; errors keep the previous palette.

```toml
# colors.toml (read-only)
[interface]
background = "#101014"
text = "#e6e6f0"
accent = "#ff4d6d"

[language.C]
keyword = "#ff79c6"
string = "#f1fa8c"
comment = "#6272a4"
number = "#bd93f9"
function = "#8be9fd"
type = "#8be9fd"
```

```toml
# settings.toml (written atomically with mode 0600 on apply)
theme = "Blood Dark"
depth = "auto"
```

- `Ctrl+G` opens the theme panel; `Ctrl+R` reloads configuration from disk
  without restarting. Both actions also appear in the command palette with
  their shortcuts.
- Redraws and theme changes reuse the lazy highlight cache; `draw` never
  lexes. Edits invalidate only from the changed row.

## Theme panel (v0.3, implemented)

```
┌ Themes ──────────────────────────────────────────────────────────┐
│ › Blood Dark  (active)                                           │
│   Paper Light                                                    │
│   Custom                                                         │
│ Preview                                                          │
│ # Title                                                          │
│ normal text                                                      │
│ // comment                                                       │
│ "string"  123  fn run  int                                       │
│ ↑↓ Choose   Enter Apply   Esc Cancel                             │
└──────────────────────────────────────────────────────────────────┘
 ↑↓ Preview   Enter Apply   Esc Cancel
```

- The panel lists the built-in themes and `Custom` when `colors.toml` is
  valid.
- `↑↓` moves the selection and previews that theme live (colors and the sample
  update). The active theme and `settings.toml` do not change until `Enter`.
- `Enter` applies the theme and saves it to `settings.toml`; `Esc` restores
  the previous active theme and closes the panel.
- On narrow terminals the list and the sample strip stay in one column.
- Hyprland theme import, "Automatic" desktop theme and the terminal background
  follow option are planned work, not part of v0.3 or v0.4.

## Terminal panel (v0.5, implemented on Linux)

```
  archivo.txt  [Blood]  ● modified                                 12:5
│  1  pub fn main() -> u8 {                                             │
│  2      let x = 1                                                     │
│  3      return 0                                                      │
│  4  }                                                                 │
  Terminal • [/bin/sh] running
$ ls
 docs  README.md  main.blood
$ █
 Ctrl+T Leave panel
```

- Opens with `Ctrl+T` or from the palette (`Terminal`). The panel is always at
  the bottom of the window and takes a fixed share of the height.
- While the panel is focused, **all keys go to the shell**, except `Ctrl+T`.
  `Esc`, arrows, `Ctrl+C`, `Ctrl+Z` and paste go to the shell; mouse wheel over
  the panel scrolls local scrollback.
- Uses `$SHELL`; if spawning fails, a footer error reports that the terminal
  did not start.
- Closing a running terminal (or quitting with one running) shows a compact
  confirmation: `Y` closes/quits anyway, `Esc` cancels. An exited panel closes
  without confirmation.
- Shell output is untrusted: only plain text rows and plain-text title are
  drawn; OSC 52, title escapes and malformed sequences never reach the real
  terminal. The header shows `running`/`exited` and a plain-text title.
- A footer warning reports when a terminal command changes the open file on
  disk.
- The panel does not close on `Esc`; only `Ctrl+T` or closing confirmation.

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
- Respect the terminal background when the theme is "Automatic" (planned;
  not implemented).
- In syntax highlighting, each language has its own default palette; color is
  not the only language signal (the name is always visible).

## Shortcut rules

- Common editor base: `Ctrl+S` save, `Alt+S` save as, `Ctrl+Q` quit,
  `Ctrl+Z` undo, `Ctrl+Y` redo, `Ctrl+F` find, `Ctrl+P` palette (v0.2),
  `Ctrl+O` options (v0.7), `Ctrl+G` theme panel, `Ctrl+R` reload colors
  (v0.3), `Ctrl+C`/`Ctrl+X`/`Ctrl+V` copy/cut/paste and selection keys
  (v0.4), `F1` help and `Ctrl+T` terminal panel (v0.5), arrows / `Home` /
  `End` / `Page Up` / `Page Down`.
- `Ctrl+T` is used because it does not conflict with Vein's base shortcuts or
  the terminal flow control (`Ctrl+S`/`Ctrl+Q`). If tabs need it later, it
  changes and always stays in the palette. `Ctrl+C` never quits.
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
- Below 60 columns: hide line numbers; the five-action footer still fits and
  omits unbound actions without cutting labels or adding a second row.
- Below 30 rows: the layout does not change; only the text area shrinks.
- Below 80 columns: the terminal panel goes below the editor (not beside it).
- The palette and selector never exceed the available width or height; if the
  two selector columns do not fit, show only the list with a sample strip
  below.
- On terminal resize, the layout recomposes without restart and keeps cursor
  and scroll; the terminal panel receives the new size.
- All external text (file name, lines, shell output) goes through
  `terminal.sanitize` or `v.text_untrusted`.

## v0.4 editing controls

- `Shift+arrows`, `Shift+Home/End`, `Ctrl+A`: selection (highlighted with the
  theme selection background).
- `Ctrl+C`, `Ctrl+X`, `Ctrl+V`: copy, cut, paste; paste tries OSC 52 read and
  falls back to the internal clipboard with a notice.
- `Ctrl+left/right`, `Ctrl+Backspace/Delete`, `Ctrl+Home/End`: word movement,
  word deletion, document start/end.
- `Ctrl+L`: go to line; `Ctrl+P` palette includes Replace, Select all, Indent,
  Unindent, Toggle mouse, Copy, Cut and Paste.
- `Tab` with selection indents, `Shift+Tab` unindents; `Enter` keeps auto-indent.
- Mouse: click to place cursor, drag to select, wheel to scroll vertically or
  horizontally. `mouse = false` in `settings.toml` disables it.
- Header shows language, modified marker, EOL and visual `Ln`/`Col`; footers
  show mode-specific hints. Review and external-change dialogs show cached line
  diffs.
- Palette has 24 entries (including Help, line actions, wrap, move line and
  Terminal); when they do not fit, two rows are reserved for scroll indicators.

## v0.5 interface additions

- `F1` opens scrollable help generated from the palette command table plus
  navigation notes (`↑↓`, Page Up/Down, Home/End, Esc).
- Find (`Ctrl+F`) highlights matches, shows `pos/total Aa|aa` in the prompt and
  toggles case with `Alt+C`.
- `Alt+Up/Down` moves the current line/selection, `Ctrl+D` duplicates it,
  `Ctrl+/` toggles the language comment prefix. `Alt+Z` toggles visual wrap.
- Save review and external-change dialogs use the shared diff viewer: line
  numbers, `-`/`+` signs, colors, intra-line highlight, `hunk X/Y`, `↑↓`/
  Page/Home/End scroll, `Tab`/`Shift+Tab` hunk jump. Warnings report CRLF/LF,
  final newline and trailing spaces. Limits show `Cannot show accurate diff:`
  instead of a partial diff.
- Dialogs have no extra blank lines (`gap: 0`); overlays stay compact.
- Options: `review_before_save = true` (default) and `wrap = false` besides
  `theme`, `depth`, `mouse` and `accent`; strict TOML validation remains.
  Accent is optional and empty means the active theme accent.

## v0.6 interface additions

- Footer messages are transient: normal messages (`Saved`, `Save cancelled`,
  `Replace cancelled`) disappear after 1.5 s in v0.7 (3 s in v0.6), while
  recoverable errors and warnings (`Save failed`, `Settings not saved`,
  recovery problems) remain for 5 s. A new message replaces the previous text and restarts the timer. On
  expiry the contextual shortcuts return. Persistent integrity warnings
  (`message_until == 0`) never expire. Timing uses the monotonic clock and the
  existing event loop; the interface never blocks on a timer.
- `Review changes` and `File changed on disk` use the shared adaptive diff
  dialog. The dialog grows with the terminal up to 140 columns, gives text/code
  rows the remaining width, separates navigation hints from actions, and uses
  two footer rows on narrow terminals (for example 40–65 columns). At 40, 50,
  60, 80 and 120 columns, and at low heights or after resize, content stays
  inside the screen and actions remain visible. Colors, borders, diff content,
  hunk navigation and the Myers algorithm are unchanged.
- Modal dialogs draw their own footer: Help, Options, Themes, Recovery,
  Palette, review and external-change dialogs show their shortcuts inside the
  dialog.
  The editor footer is suppressed for those modes so actions are not duplicated,
  while persistent messages still occupy the footer. Confirmations and text
  prompts keep their footer because their dialogs do not render one.
- `Ctrl+P` opens the Commands menu; `Options` is a first-class command and
  `Ctrl+O` opens it directly. It has three tabs: Appearance, Behavior and
  Keyboard. Appearance lists theme, color depth, accent and custom colors;
  Behavior lists mouse, wrap and review-before save; Keyboard lists every
  command with its effective shortcut, default and `unbound` state. `Enter`
  assigns, `Del` unbinds, `R` restores one default and the final row restores
  all defaults. Tab switches sections and the dialog footer shows the current
  action keys.
- Shortcut capture accepts chords with Ctrl/Alt/Shift, function/special keys,
  `Enter` and `Tab`, rejects bare printable keys and unsupported modifiers,
  and reports
  conflicts with `U Unbind other`, `S Swap` and `Esc Cancel`. Swapping or
  unbinding applies immediately and persists; an unbound action remains in
  Commands and Help.
- Mouse wheel scrolls diff content and modal lists; clicks/hovers still work.
  With `mouse = false`, mouse events are ignored, including in dialogs.
- Captures `16`–`22` in `docs/reports/screens/` show the Options tabs, a
  keybinding conflict, a temporary footer message, a narrow save review with
  two footer rows and the restored shortcuts after expiry.

## v0.7 interface additions

- The editor footer is a fixed five-action bar: `Ctrl+S Save`, `Ctrl+F Find`,
  `Ctrl+Q Quit`, `Ctrl+P Commands` and `Ctrl+O Options`. It uses effective
  shortcuts, omits unbound actions and fits 40, 60, 80 and 120 columns without
  cutting labels or adding an unnecessary second row. Modal footers are
  unchanged.
- `Options` replaces `Settings`; command 26 keeps the `settings` slug for
  compatibility. `Ctrl+O` opens it from the editor and the palette, and it can
  be rebound from Keyboard without collisions.
- `settings.toml` saves preserve comments, unknown top-level keys, unknown
  command slugs and customized shortcuts; invalid TOML is not overwritten
  without confirmation. Replacement files are private (0600) and symlinks are
  rejected.
- Accent color in Appearance: presets plus strict `#RRGGBB`, Esc cancels,
  applying saves, theme fallback when absent, and startup application. Theme
  changes do not clear the preference. Each preset has a dark and a light
  variant (the dark values keep `#FF6E87` first for Blood Dark) and follows
  theme changes; Paper Light uses `#B3264A` when no preference is stored. A
  custom color must keep 4.5:1 WCAG contrast on the active background and
  selection or it is rejected with a message. A stored custom color that is
  not readable on the new theme falls back to that theme accent while the
  preference remains stored.
- Transient messages last 1.5 s (errors 5 s); the boundary is tested, new
  messages reset the deadline and expiry restores the footer shortcuts.
- Diff review adds horizontal scrolling (`Left`/`Right`, `Home`/`End`),
  hidden-text indicators, fixed line numbers and optional wrapping for long
  lines, including tabs, CJK, emoji and external changes.
- Keyboard capture accepts `Enter` and `Tab` and still rejects printable keys.
  Startup applies the persisted accent; a missing accent falls back to the
  active theme accent. The Linux PTY suite passes 420 checks.
