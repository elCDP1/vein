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

Permanent branches:

- `main`: common core. Never contains operating-system code.
- `linux`: `main` plus the Linux layer. Builds the unpacked `vein` binary.
- `windows`: reserved for a future Windows layer. It does not exist yet and
  must not be created now.

Temporary branches are mandatory for all work. Never commit directly on a
permanent branch: create a temporary branch (`feature/...`, `fix/...`,
`docs/...`, `integration/...`) from the target permanent branch, commit there,
and merge it back. Keep only permanent branches at the end; delete only your
own temporary branches after they are verified and merged. Do not delete
branches or content that belong to the user.

`main` is merged into `linux`, never the other way. A platform change that
belongs to the core goes to a branch from `main`, is merged into `main`, and
then `main` is merged into `linux`.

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
- Do not use `--force` on shared branches and do not rewrite shared history.
- Do not create tags or releases unless the user asks.
- Run `sh scripts/install-skills.sh` to verify local skills against the pinned
  SHA-256 manifest; it never overwrites existing directories.

## Read next

- `WORKFLOW.md`: ideas, branches, work cycle and review steps.
- `ROADMAP.md`: versions and scope.
- `docs/IDEAS.md`: evaluated ideas.
- `docs/UI.md`: interface sketches and rules.
- `docs/ARQUITECTURA.md`: what goes in `main` and what goes in `linux`.
- `docs/THREAT_MODEL.md`: assets, surfaces and controls with their status.
- `.agents/skills/vein-ui/SKILL.md`: interface rules before changing UI.
- `.agents/SKILLS.md`: local skills and how to install and verify them.
- `INSTALLATION.md`: build/install/use/uninstall tutorial for Linux x86_64.
- `docs/reports/2027-01-01-v0.6.md`: v0.6 verification, security review and
  limitations.
- `docs/reports/2027-01-02-v0.7.md`: v0.7 verification, core sync, accent
  fallback/contrast corrections and security review.
