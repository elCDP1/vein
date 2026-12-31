# Vein

A terminal text editor as simple as `micro`, written in Blood. The interface is
meant to be discoverable without memorizing shortcuts.

## Status

Early development. The v0.1 editor is not implemented yet: there is no
`package.blood` and no source code in this repository. The sections below
describe the planned v0.1 behavior and the commands that apply once the code
exists.

## What it is

- Simple core: open, edit, save, undo, quit.
- Discoverable interface: a command palette and a contextual bottom bar show
  what can be done at any time.
- Few dependencies: Blood and its standard packages only.
- Linux is the main platform. Windows is a possible future target; no work is
  planned for it now.

## Requirements

- Blood `0.0.28` (`#de7e0ab5`)
- Clang 16+ (needed by Blood to build native code)

## Build

Not available yet. Once the v0.1 code lands:

```sh
blood build
```

The output binary is `vein`. It is ignored by Git.

## Usage

Not available yet. Planned v0.1 command:

```sh
./vein file.txt
```

## Key bindings

Planned base bindings (v0.1):

| Key | Action |
|-----|--------|
| `Ctrl+S` | Save |
| `Ctrl+Q` | Quit (asks before discarding changes) |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| Arrow keys, `Home`, `End`, `Page Up`, `Page Down` | Move the cursor |
| `Esc` | Close the top layer (dialog, palette) |

Planned later: `Ctrl+F` find (v0.2), `Ctrl+P` command palette (v0.2), `Ctrl+T`
terminal panel (v0.4).

## Tests

Not available yet. Check commands for the Blood package:

```sh
blood test
blood check
blood lint
```

## Branches

- `main`: common core. No operating-system code.
- `linux`: `main` plus the Linux layer. Builds the unpacked binary.
- `feature/*`: one feature per branch, created from `main`.

`main` is merged into `linux`, never the other way.

## Roadmap

- v0.1: minimal usable editor with the base interface.
- v0.2: command palette with fuzzy search (main feature).
- v0.3: syntax highlighting with per-language palettes, configurable in TOML.
- v0.4: terminal panel (`Ctrl+T`) and Hyprland desktop colors.
- v0.5+: later ideas.

See `ROADMAP.md` for details and `docs/IDEAS.md` for evaluated ideas.

## Documentation

- `AGENTS.md`: short context for agents.
- `WORKFLOW.md`: ideas, branches, work cycle, release and security steps.
- `ROADMAP.md`: versions and scope.
- `docs/IDEAS.md`: evaluated ideas and what `micro` already offers.
- `docs/UI.md`: interface sketches and rules.
- `docs/ARQUITECTURA.md`: what goes in `main` and what goes in `linux`.
- `.agents/SKILLS.md`: installed skills and origins.
