# Local skills

Third-party skills are not tracked in Git. They stay on each machine, ignored
by Git, and are installed with:

```sh
sh scripts/install-skills.sh
```

The script copies real files (no symlinks). Only `vein-ui` is tracked in this
repository.

## blood

- Source: local Blood `0.0.28` toolchain, directory
  `~/.blood/toolchains/v0.0.28/share/skill/`.
- Content: `SKILL.md`, `references/`, `examples/`, `pkg.sig`, `std.sig`.
- The copy from the toolchain matches the pinned version `0.0.28`.
- Override the source directory with `BLOOD_SKILL_SRC=/path/to/skill`.

## security-audit

- Source: `github.com/cloudflare/security-audit-skill`, path
  `skills/security-audit/`.
- Pinned commit: `ff8913ca900023b4b50b7d0db54fb9c321d7d29f`.
- Node scripts (`.cjs`) plus `delegate/omp-source.py`. Tested with
  `node advise.cjs --repo .`.
- The diff review can be done in one session, which fits Freebuff. Full
  multi-agent mode needs external agent processes.

## vein-ui (own, tracked)

- Source: created for Vein at `.agents/skills/vein-ui/SKILL.md`.
- Short rules for the interface: discoverability, `pkg/tui`, colors, shortcuts,
  small terminals, tests.
- Relies on `docs/UI.md` and `docs/ARQUITECTURA.md`.
