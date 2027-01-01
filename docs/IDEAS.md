# Vein ideas

Catalog of ideas after v0.1. Each one needs user approval and its own branch
(`WORKFLOW.md`). Versions are proposals.

Utility: how much it helps in daily use (high / medium / low).
Difficulty: implementation effort in Blood (low / medium / high).

These are common editor capabilities. Vein does not claim them as original;
the goal is to fit them into a small, discoverable editor.

## Ideas proposed

| # | Idea | Utility | Difficulty | Version |
|---|---|---|---|---|
| 1 | Command palette with fuzzy search (main feature) | High | Medium | v0.2 |
| 2 | Settings and themes panel with live preview | High | Medium | v0.3 |
| 3 | Themes that follow Hyprland desktop colors | Medium | Medium (Linux layer) | v0.4 |
| 4 | Review changes before saving (diff against disk) | High | Medium | v0.2 |
| 5 | Undo history as a navigable timeline | Medium | High | v0.5 |
| 6 | Footer with help for the current state | High | Low | v0.1 base; v0.2 contextual |
| 7 | Start screen with recent files | Medium | Low | v0.2 |
| 8 | Distraction-free mode | Medium | Low | v0.2 |
| 9 | Syntax highlighting with per-language palettes | High | Medium | v0.3 |
| 10 | Integrated terminal panel | High | Medium (part in Linux) | v0.4 |
| 11 | Quick open file (fuzzy file search) | High | Medium | v0.2 |
| 12 | Find and replace with live highlight | High | Medium | v0.2 |
| 13 | External change warning and reload | High | Low | v0.2 |
| 14 | Keyboard and mouse selection | High | Medium | v0.3 |
| 15 | Tabs and recent files in the bar | High | Medium | v0.3 |
| 16 | Soft wrap and toggleable line numbers | Medium | Low | v0.3 |
| 17 | Line ending detection (LF/CRLF) and encoding | Medium | Low | v0.2 |
| 18 | Crash recovery | Medium | Medium | v0.2 |
| 19 | Theme gallery with preview | Medium | Low | v0.3 |
| 20 | Auto indent and bracket closing | Medium | Low | v0.4 |
| 21 | Navigable built-in help | Medium | Low | v0.2 |
| 22 | Light and dark themes with terminal detection | Medium | Low | v0.3 |
| 23 | Dangerous character warnings (invisible, bidi, mixed line endings) | High | Medium | v0.2 |
| 24 | Validation of TOML, JSON and YAML on save | Medium | Medium | Later |
| 25 | Secret warnings | Medium | Medium | Later |
| 26 | Named checkpoints | Medium | Medium | Later |
| 27 | Saving files that require root | Medium | Medium | Later |

## Details of the main ideas

### 9. Syntax highlighting (v0.3)

- Languages requested: C, C++, Java, Rust, Python, JavaScript, Blood, Rattle
  (`.rt`), YAML, TOML, JSON, Markdown and shell.
- **Distinct default palette per language:** keywords, strings, comments,
  numbers and types use colors that are easy to tell apart. Each language has
  its own accent color in the status bar.
- **Colors configured in a TOML file without recompiling.**
- **Legible in truecolor and 256 colors:** degrade the palette by
  `ColorDepth`; do not depend on truecolor.
- **Language name always visible** in the status bar, not only by color.
- **Current `pkg/syntax` coverage (Blood 0.0.28):** C, Rust, Python,
  JavaScript (shared with TypeScript), shell, JSON, Blood, YAML/TOML. C++ maps
  to the C lexer. Missing: Java, Rattle (`.rt`) and Markdown; their lexers
  must be written or adapted. See `docs/ARQUITECTURA.md`.

### 10. Integrated terminal panel (v0.4)

- Opens and closes with a key and from the palette, without typing commands or
  changing modes.
- Proposed key: **`Ctrl+T`**. It does not conflict with Vein's base shortcuts
  (`Ctrl+S`, `Ctrl+Q`, `Ctrl+Z`, `Ctrl+Y`, `Ctrl+F`, `Ctrl+P`).
- **While the panel is focused, keys go to the shell**, except the panel
  toggle. `Esc` goes to the shell; `Ctrl+T` closes the panel.
- **Uses `$SHELL`** in the directory of the open file when possible; falls
  back to `/bin/sh` with a one-line warning.
- **Verified packages:** `pkg/pty` (Linux uses `pty.c`) and `pkg/vt` (pure
  Blood VT emulator).
- **Split:** panel interface and logic go in `main`; Linux spawn, signals and
  real size go in `linux`.

### 18. Crash recovery (v0.2)

- A journal of unsaved changes, written with private permissions (0600) in a
  private directory.
- When a file is reopened after an unexpected exit, offer to restore the
  journal entry.
- Killing the process in the middle of an edit is a test case.

### 13. External change warning (v0.2)

- Detect that the file changed on disk since it was loaded.
- Show a diff and offer reload, keep mine or cancel.
- Never overwrite the disk file silently.

### 23. Dangerous character warnings (v0.2)

- Warn about invisible characters, bidirectional control characters, and mixed
  line endings.
- Show where the characters are and let the user continue or fix them.

## Discarded for now

- **Vim-style modes:** against "simple, no modes to memorize".
- **Own plugin system:** too much complexity and dependencies; core first.
- **LSP and smart autocomplete:** useful, but far from v0.1 and expensive.

## Deferred beyond v0.4

- Integrated terminal panel (v0.5).
- Multi-cursor editing, folding and plugin lexers remain ideas only.
- Real terminal OSC 52 clipboard interoperability needs manual verification on
  each terminal emulator; automated PTY tests inject protocol replies.
