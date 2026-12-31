# Vein

Vein is a terminal text editor written in Blood. Its interface is meant to be
discoverable without memorizing shortcuts. The main goal is that it is hard to
lose or break a file with Vein.

This repository is a Blood package (`package.blood` plus `.blood` files). Run
`blood guide` for syntax and standard library signatures.

## Principles

- Simple: few features, easy to understand and use.
- Fast: immediate response in normal terminals.
- Few dependencies: use `std` and official packages before writing new code.
- Clear interface: actions are visible on screen; shortcuts are learned on the
  way.

## Blood

- Pinned version: `blood 0.0.28` (`#de7e0ab5`).
- Commands: `blood check`, `blood test`, `blood test --fuzz N`,
  `blood lint`, `blood build`.
- Verify APIs with `blood guide`, `blood map` and `blood show`. Do not invent
  APIs.

## Branches

- `main`: common core. Never contains operating-system code.
- `linux`: `main` plus the Linux layer. Builds the unpacked `vein` binary.
- Feature branches are short and start from `main`, or from `linux` for
  platform work.

`main` is merged into `linux`, never the other way.

## Language

- Replies to the user and plans: Spanish.
- Everything in the repository: English (documents, comments, program strings,
  tests and commits).
- Commits: conventional commits in English (`feat:`, `fix:`, `docs:`, `test:`,
  `chore:`, `refactor:`).

## Working rules

- Every fixed bug gets a test. Use only temporary files in tests.
- If something looks like a Blood bug, create a minimal reproduction, tell the
  user, and do not publish anything.
- Do not use `--force` on shared branches.

## Read next

- `WORKFLOW.md`: ideas, branches, work cycle and review steps.
- `ROADMAP.md`: versions and scope.
- `docs/IDEAS.md`: evaluated ideas.
- `docs/UI.md`: interface sketches and rules.
- `docs/ARQUITECTURA.md`: what goes in `main` and what goes in `linux`.
- `.agents/skills/vein-ui/SKILL.md`: interface rules before changing UI.
- `.agents/SKILLS.md`: local skills and how to install them.
