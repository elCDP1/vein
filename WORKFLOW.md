# Vein workflow

Project rules. Read the section that applies before starting a task.

## 1. Ideas and approval

Every new feature starts as an idea, not as code. To propose an idea, write:

- **Problem:** what hurts or is missing today.
- **Proposal:** what is done, in 1-3 sentences.
- **Scope:** what is included and what is left out.
- **Acceptance criteria:** how we know it is done (observable behavior).

The user approves the idea before code is written. Document accepted v0.2
features in `docs/` with their acceptance criteria. Ideas under study live in
`docs/IDEAS.md`.

## 2. Branches

- `main`: common core. Never contains operating-system code.
- `linux`: `main` plus the Linux layer. Builds the unpacked binary.
- Features for the core start from `main`. Linux-specific features start from
  `linux` and merge back into `linux`, never into `main`.
- `main` is merged into `linux`. Never the other way.
- Keep branches short: one idea per branch, close it after merging.

## 3. Work cycle

1. Create a branch: `git switch -c feature/<name>` from `main`, or from
   `linux` for platform work.
2. Edit the code.
3. Test in a loop: `blood test`.
4. Before merging:
   - `blood check`
   - `blood lint`
   - `blood test --fuzz 300` on `linux`
   - `blood build` and `python3 tests/pty_e2e.py ./vein` on `linux`
5. Review the diff and merge.

Do not leave temporary files or dead code. New tests go with the change.

## 4. Keeping branches in sync

- Merge `main` into `linux`:
  ```
  git switch linux && git merge main
  ```
- Update feature branches with `git rebase main` (or merge `main` if they are
  already shared).
- Do not merge `linux` into `main`. If a platform change seems to belong to
  the core, move it to a branch from `main`, merge it there, then merge `main`
  into `linux`.
- Check that no Linux-layer files move into `main`.

## 5. Conflicts

- Resolve conflicts on the branch that is being updated, not on `main`.
- No platform files or platform `if` statements may appear in `main`.
- After resolving: `blood check`, `blood lint` and `blood test`.
- Do not use `--force` and do not rewrite shared branches.

## 6. Verify each platform

- `main`: `blood check`, `blood lint`, `blood test`.
- `linux`: also `blood test --fuzz 300`, `blood build`, and run the binary
  (`python3 tests/pty_e2e.py ./vein`).
- If something could not be tested, say so in the summary.

## 7. Reuse before reimplementing

- Before writing a helper, search with `blood pkg search` and
  `blood map --sig 'std.*<word>*'`.
- Use `std` and official packages first.
- Verify signatures with `blood show` or `blood map`; do not invent APIs.

## 8. Looks, UI and TUI

- Before writing terminal UI, read `blood guide ui`, `docs/UI.md` and
  `.agents/skills/vein-ui/SKILL.md`.
- Do not reimplement keyboard input, styles or the screen buffer when
  `pkg/terminal` or `pkg/tui` already provide them.

## 9. Security review before release

- Read `SECURITY.md` and `.agents/skills/security-audit/SKILL.md` (install it
  locally with `scripts/install-skills.sh`) before a release.
- Review changes since the last release with the diff review workflow.
- Record findings and fixes. Do not publish a release with unresolved high
  findings.
- In Freebuff there are no subagents: do the diff review in the same session
  or agree another mode with the user.

## 10. Language and commits

- Replies to the user, plans and explanations: Spanish.
- Everything in the repository: English.
- Commit messages: conventional commits in English, imperative, one-line
  summary; the body explains why when needed.

## 11. Blood bugs

If something looks like a compiler, `std` or tooling bug:

1. Create a minimal reproduction (small `.blood` file or command).
2. Record the version (`blood --version`), OS, command and output.
3. Tell the user and publish nothing (issues, commits in external repos,
   releases).
4. If it blocks the task, continue with the rest and report it.
