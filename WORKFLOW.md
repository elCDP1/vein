# Vein workflow

Project rules. Read the section that applies before starting a task.

## 1. Ideas and approval

Every new feature starts as an idea, not as code. To propose an idea, write:

- **Problem:** what hurts or is missing today.
- **Proposal:** what is done, in 1-3 sentences.
- **Scope:** what is included and what is left out.
- **Acceptance criteria:** how we know it is done (observable behavior).

The user approves the idea before code is written. Document accepted features
in `docs/` with their acceptance criteria. Ideas under study live in
`docs/IDEAS.md`.

## 2. Branches

Permanent branches are the integration targets and are never edited directly:

- `main`: common core. Never contains operating-system code.
- `linux`: `main` plus the Linux layer. Builds the unpacked binary.
- `windows`: reserved for a future Windows layer; do not create it until the
  project starts Windows work.

All work happens on temporary branches:

- Create `feature/<name>`, `fix/<name>`, `docs/<name>` or
  `integration/<name>` from the permanent branch that will receive it.
- Core work starts from `main`. Linux-specific work starts from `linux` and
  merges back into `linux`, never into `main`.
- Integrate with `git merge` (use `--no-ff` for feature integration so the
  history keeps the branch boundary). Do not rebase shared branches and do not
  force-push.
- Merge `main` into `linux`, never the other way.
- Keep one idea per temporary branch. Delete only your own temporary branches
  after their merge is verified; leave branches and content that belong to the
  user. At the end of a task only the permanent branches should remain.
- If a Linux-layer change belongs in the core, move it to a branch from
  `main`, merge it into `main`, then merge `main` into `linux`.

## 3. Work cycle

1. Create a temporary branch from the target permanent branch.
2. Edit the code.
3. Test in a loop: `blood test`.
4. Before merging:
   - `blood check`
   - `blood lint`
   - `blood test --fuzz 300` on `linux`
   - `blood build` and `python3 tests/pty_e2e.py ./vein` on `linux`
5. Review the diff, commit with a conventional message, merge into the target
   permanent branch, and verify the target again.
6. Clean up your own verified temporary branches.

Do not leave temporary files or dead code. New bug fixes and features bring
their tests.

## 4. Keeping branches in sync

- Merge `main` into `linux` through a temporary integration branch if `linux`
  needs to stay untouched until checks pass, then fast-forward or merge the
  integration branch into `linux`:
  ```
  git switch -c integration/main-to-linux linux
  git merge main
  # run checks, then merge back into linux
  git switch linux && git merge --ff-only integration/main-to-linux
  ```
- Update a temporary branch with `git merge main` (or the matching permanent
  branch); do not rewrite its history with rebase once it is shared.
- Do not merge `linux` into `main`.
- Check that no Linux-layer files move into `main`.

## 5. Conflicts

- Resolve conflicts on the temporary or integration branch that is being
  updated, not directly on a permanent branch.
- No platform files or platform `if` statements may appear in `main`.
- After resolving: `blood check`, `blood lint` and `blood test`.
- Do not use `--force` and do not rewrite shared branches.

## 6. Verify each platform

- `main`: `blood check`, `blood lint`, `blood test`.
- `linux`: also `blood test --fuzz 300`, `blood build`, and run the binary
  (`python3 tests/pty_e2e.py ./vein`).
- CI runs those checks for each branch. Do not weaken or disable CI to make a
  change pass.
- If something could not be tested, say so in the summary.

## 7. Reuse before reimplementing

- Before writing a helper, search with `blood pkg search` and
  `blood map --sig 'std.*<word>*'`.
- Use `std` and official packages first.
- Verify signatures with `blood show` or `blood map`; do not invent APIs.
- Dependencies are pinned in `package.lock` with official hashes; do not add
  FFI or OS capabilities to `main`.

## 8. Looks, UI and TUI

- Before writing terminal UI, read `blood guide ui`, `docs/UI.md` and
  `.agents/skills/vein-ui/SKILL.md`.
- Do not reimplement keyboard input, styles or the screen buffer when
  `pkg/terminal` or `pkg/tui` already provide them.

## 9. Skills

- Run `sh scripts/install-skills.sh` to install or verify local skills. The
  script verifies existing directories against `scripts/skills.sha256` with
  SHA-256 and reports discrepancies without overwriting or deleting them.
- Never edit or delete `.agents/skills` directories that belong to the user.
- The `vein-ui` skill is tracked in this repository; the third-party `blood`
  and `security-audit` skills are local and ignored by Git.

## 10. Security review before release

- Read `SECURITY.md`, `docs/THREAT_MODEL.md` and
  `.agents/skills/security-audit/SKILL.md` (verify it with
  `scripts/install-skills.sh`) before a release.
- Review changes since the last release with the diff review workflow.
- Record findings and fixes. Do not publish a release with unresolved high
  findings.
- In Freebuff there are no subagents: do the diff review in the same session
  or agree another mode with the user.
- Do not create tags or releases unless the user asks.

## 11. Language and commits

- Replies to the user, plans and explanations: Spanish.
- Everything in the repository: English.
- Commit messages: conventional commits in English, imperative, one-line
  summary; the body explains why when needed.

## 12. Blood bugs

If something looks like a compiler, `std` or tooling bug:

1. Create a minimal reproduction (small `.blood` file or command).
2. Record the version (`blood --version`), OS, command and output.
3. Tell the user and publish nothing (issues, commits in external repos,
   releases).
4. If it blocks the task, continue with the rest and report it.

## 13. v0.6 closure checklist

Before merging a v0.6 closure:

- Verify transient footer expiry, replacement and restoration with deterministic
  tests, including persistent warnings that must not expire.
- Verify Settings persistence/validation, keybinding conflicts, swap/unbind and
  default restoration, and that unbound actions remain in Commands/Help.
- Verify diff dialogs at 40, 50, 60, 80 and 120 columns, low heights and
  resizes, with one or two footer rows and unchanged colors/diff content.
- Verify mouse wheel behavior only through official Blood/terminal mouse events;
  document it as unsupported when the terminal/protocol cannot deliver it.
- Run the full main/linux command set from `WORKFLOW.md` section 6, regenerate
  PTY captures from the real binary, update `README.md`, `CHANGELOG.md`,
  `ROADMAP.md`, `SECURITY.md`, `INSTALLATION.md` and this workflow if needed,
  and write `docs/reports/2027-01-01-v0.6.md` with real commands, results,
  limitations, commits/SHAs and CI status.
