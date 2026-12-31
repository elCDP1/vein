# Contributing to Vein

Thanks for your interest. Vein is a small Blood project. Keep changes focused
and easy to review.

## Workflow

1. Read `AGENTS.md`, `WORKFLOW.md` and the relevant document in `docs/`.
2. Open a short branch:
   - `feature/<name>` from `main` for core work.
   - `feature/<name>` from `linux` for Linux-specific work.
3. Make one change per branch. Add or update tests with the change.
4. Run the checks for the branch:
   - `main`: `blood check`, `blood test`, `blood lint`.
   - `linux`: also `blood test --fuzz 300`, `blood build` and
     `python3 tests/pty_e2e.py ./vein`.
5. Open a pull request. Do not push with `--force` to shared branches.

`main` is merged into `linux`, never the other way. Core changes go through
`main` and then reach `linux`.

## Language and style

- Everything in the repository is in English: documents, comments, program
  strings, tests and commits.
- Use conventional commit messages in English (`feat:`, `fix:`, `docs:`, `test:`,
  `chore:`, `refactor:`), with a one-line summary and a short body when needed.
- Keep the code small. Check Blood APIs with `blood guide`, `blood map` and
  `blood show` before using them. Reuse `std` and official packages first.

## Tests

- Use temporary files and directories in tests. Never touch real user files.
- Every fixed bug needs a regression test.
- For UI changes, add a `tui.TestApp` test when possible.
- For Linux behavior, add a case to `tests/pty_e2e.py` when possible.

## Local skills

Third-party skills are not tracked in Git. Install them locally with:

```sh
sh scripts/install-skills.sh
```

See `.agents/SKILLS.md` for details.

## Reporting bugs and security issues

- Use the bug report template for normal bugs.
- Do not report security issues in public issues. Follow `SECURITY.md`.
