# Local skills

Third-party skills are not tracked in Git. They stay on each machine, ignored
by Git, and are installed with:

```sh
sh scripts/install-skills.sh
```

The script verifies every existing skill directory against
`scripts/skills.sha256` with SHA-256, reports differences file by file, and
never overwrites or deletes an existing directory. It is idempotent: a
verified installation prints `verified` and leaves the files unchanged. It
copies real files (no symlinks). Only `vein-ui` is tracked in this repository.

## blood

- Source: local Blood `0.0.28` toolchain, directory
  `~/.blood/toolchains/v0.0.28/share/skill/`.
- Content: `SKILL.md`, `references/`, `examples/`, `pkg.sig`, `std.sig`.
- The installed copy and the toolchain source are both verified against the
  pinned SHA-256 manifest `scripts/skills.sha256` (24 files).
- Override the source directory with `BLOOD_SKILL_SRC=/path/to/skill`; the
  override must match the same pinned manifest or nothing is installed.

## security-audit

- Source: `github.com/cloudflare/security-audit-skill`, path
  `skills/security-audit/`.
- Pinned commit: `ff8913ca900023b4b50b7d0db54fb9c321d7d29f`.
- Archive SHA-256: `c52022ff392095f9c395cc785596716a69ed387e9a5b55561d2436493a508a1a`.
- Installed tree is verified against `scripts/skills.sha256` (85 files); the
  `SKILL.md` hash is
  `aaa50f472a339eb6ee810d9f7e6fb695f93c0c33bb426b816e2de62dc1445165`.
- Node scripts (`.cjs`) plus `delegate/omp-source.py`. Tested with
  `node advise.cjs --repo .`.
- The diff review can be done in one session, which fits Freebuff. Full
  multi-agent mode needs external agent processes.

## vein-ui (own, tracked)

- Source: created for Vein at `.agents/skills/vein-ui/SKILL.md`.
- Short rules for the interface: discoverability, `pkg/tui`, colors, shortcuts,
  small terminals, tests.
- Relies on `docs/UI.md` and `docs/ARQUITECTURA.md`.
