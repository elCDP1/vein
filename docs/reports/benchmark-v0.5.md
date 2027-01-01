# v0.5 benchmark

Command: `python3 tests/benchmark.py ./vein 11`

- Commit: `4433a1e` (Linux branch, block 3 integrated terminal)
- OS / kernel: Linux 7.4.0-3-cachyos x86_64
- CPU: 12th Gen Intel(R) Core(TM) i5-12400
- Toolchain: blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)
- Terminal: 80x24 PTY (`TERM=xterm-256color`, `COLORTERM=truecolor`)
- Fixture: `line 0` ... `line N-1`, one line per row, final newline
- Operation: open file, wait for idle, send `Enter` at row 1, measure time to the first repaint byte, 11 iterations per size, 80 ms idle between iterations
- Sizes: 1,000 lines / 8,890 bytes; 20,000 lines / 208,890 bytes; 100,000 lines / 1,088,890 bytes

| Lines | Bytes | Iterations | Median (ms) | p95 (ms) | v0.4 median (ms) | v0.4 p95 (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 8,890 | 11 | 0.35 | 0.41 | 0.34 | 0.36 |
| 20,000 | 208,890 | 11 | 1.20 | 1.28 | 1.11 | 1.25 |
| 100,000 | 1,088,890 | 11 | 5.07 | 5.73 | 4.36 | 5.03 |

Raw samples are in `docs/reports/benchmark-v0.5-results.json`. Baseline is
`docs/reports/benchmark-v0.4-baseline.md`, measured on the same machine, OS,
CPU and toolchain.

## Comparison note

The v0.5 medians differ from v0.4 by +0.01 ms (1k), +0.09 ms (20k) and
+0.71 ms (100k) on this local machine. Both runs are single-machine PTY
measurements with 11 iterations; the differences are small and no speedup is
claimed. The v0.5 changes add the diff viewer, help/find/line actions, terminal
panel and settings loading; this benchmark does not exercise the terminal
panel or diff viewer.

## Residual journal loss window

A hard crash (`SIGKILL`/power loss) within the 250 ms debounce (1 s maximum)
can lose edits made since the last flush. This is the documented deferred
journal tradeoff from v0.4 and is unchanged in v0.5.
