## Summary

What changes and why?

## Checklist

- [ ] The change is focused on one idea.
- [ ] Tests cover the change (unit, fuzz or pty as needed).
- [ ] `blood check`, `blood test` and `blood lint` pass.
- [ ] On `linux`: `blood test --fuzz 300`, `blood build` and
      `python3 tests/pty_e2e.py ./vein` pass.
- [ ] Documents, comments, program strings, tests and commits are in English.
- [ ] `main` has no operating-system code.
