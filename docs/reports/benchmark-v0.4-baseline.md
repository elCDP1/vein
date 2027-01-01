# v0.4 benchmark baseline

Command: `python3 tests/benchmark.py ./vein 11`

- Base commit: `031ace2` plus the Block 4 working-tree changes (committed with Block 4)
- OS / kernel: Linux 7.4.0-3-cachyos x86_64
- CPU: 12th Gen Intel(R) Core(TM) i5-12400
- Toolchain: blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)
- Terminal: 80x24 PTY (`TERM=xterm-256color`, `COLORTERM=truecolor`)
- Fixture: `line 0` ... `line N-1`, one line per row, final newline
- Operation: open file, wait for idle, send `Enter` at row 1, measure time to the first repaint byte, 11 iterations per size, 80 ms idle between iterations
- Sizes: 1,000 lines / 8,890 bytes; 20,000 lines / 208,890 bytes; 100,000 lines / 1,088,890 bytes

| Lines | Bytes | Iterations | Median (ms) | p95 (ms) |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 8,890 | 11 | 0.34 | 0.36 |
| 20,000 | 208,890 | 11 | 1.11 | 1.25 |
| 100,000 | 1,088,890 | 11 | 4.36 | 5.03 |

Raw samples are in `docs/reports/benchmark-v0.4-results.json`.

## Comparison note

Preliminary user measurements for the same Enter operation on their earlier setup were about 15 ms at 20k lines and 66 ms at 100k lines. Those values were not reproduced on this machine: the same operation measures 1.11 ms and 4.36 ms median here. The difference includes hardware, kernel, filesystem and terminal environment, so this document records the reproducible local baseline rather than claiming a like-for-like speedup. The benchmark script is the source of truth for re-running the comparison on the target machine.

## What Block 4 changed

- `HighlightCache` now keeps per-line text and entry/exit lexer state. Inserting or deleting lines preserves the valid prefix and shifts cached rows; rows are reused only when both the line text and the incoming lexer state match. Theme and depth changes do not clear the cache, and `draw` performs no lexing.
- The session journal is written by the event loop after 250 ms of inactivity and at most 1 s after the first pending change. Saves, normal exits and watched `SIGINT`/`SIGTERM`/`SIGHUP` flush pending text; signal handlers do no file I/O. Writes keep the existing atomic/fsync/permission/lock behavior.
- `SaveReview` and `ExternalChange` diffs are computed when those modes open or their inputs change, cached on `App`, and only read by `draw`.

Residual journal loss window: a hard crash (`SIGKILL`, power loss) within the debounce window can lose edits made since the last flush. This is the documented tradeoff of deferred journaling.
