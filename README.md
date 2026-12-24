[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/xinyao904575755-lang/set-cover-benchmark/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/xinyao904575755-lang/set-cover-benchmark/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

# Exact Set Cover Benchmark — fastest Python solver

Entry for the make.fun competition "Exact Set Cover Benchmark (Python)"
(`u-luna-dev-exact-set-cover-benchmark-python-1efc1918`). $2.01 total,
3 paid places ($1.00 / $0.60 / $0.41), free entry, deadline
2026-12-28T16:00:00Z.

## What it does

`main.py` reads a batch of exact set cover instances and writes the
minimum number of subsets needed to cover all elements `{0..U-1}`
(or `-1` if impossible) to standard output, one integer per line.
Line 1 is `T` (1–64); each instance is `U M` (U ≤ 40, M ≤ 64) followed
by M subset lines. Exact optimal counts only; least CPU time wins.

The kit overrides the brief's stdin/stdout wording: the grader mounts
files, so `main.py` reads the single `.in` file in
`MAKEFUN_INPUT_DIR` (fallback `/input`) and writes the matching `.out`
file to `MAKEFUN_OUTPUT_DIR` (fallback `/output`). Without those
directories it reads stdin and writes stdout, as the brief's local
check does (`python3 main.py < sample_in.txt | diff -u - sample_out.txt`).

## How it is fast

Bitmask branch and bound with Python ints as bitsets:

- Preprocessing: drop empty/duplicate sets, drop dominated sets (a set
  contained in another can never help a minimum cover), force sets that
  are the only cover of some element; repeat to a fixpoint.
- Greedy cover as the initial incumbent; its sets are tried first when
  branching.
- Depth-first branch and bound from above: branch on the uncovered
  element with the fewest covering sets, remember each remainder mask
  with the fewest sets used to reach it, and prune with two lower
  bounds — ceil(remaining / largest set) and a packing bound (elements
  no two of which share a set), the latter cut off as soon as it
  reaches the number of sets still allowed.
- No imports beyond `os` and `sys`; single buffered read, single
  buffered write; deterministic — two runs write byte-identical output.

## Local verification (Python 3.12.3; grader uses 3.13)

- Byte-exact output on all 4 public examples shipped in the kit
  (`ex1-brief`, `ex2-edges`, `p1-practice`, `p2-large`).
- Correctness cross-checked against brute force on 300 small random
  instances (0 mismatches) and against an independent
  iterative-deepening implementation on 320 generated instances of
  every maker kind in the kit's rules (sizes, chance, fixed count,
  neighborhoods, hidden covers, adversarial hidden covers) plus the
  kit's own edge instances (0 mismatches).
- No banned names (`ctypes`, `_ctypes`, `cffi`,
  `ExtensionFileLoader`, `create_dynamic`, `.so` strings); plain
  `main.py` only, no compression loader.

Local timings (child CPU time, median of 3 runs, `python3 -P -s`,
includes ~28 ms interpreter startup):

| case | this entry | naive iterative-deepening baseline |
|---|---:|---:|
| ex1-brief (2 instances) | 28 ms | 29 ms |
| ex2-edges (40 instances) | 261 ms | 277 ms |
| p1-practice (61 instances) | 620 ms | 1268 ms |
| p2-large (60 instances) | 624 ms | 1126 ms |

## Files

- `main.py` — the entry (stdlib only, no banned names).
- `LICENSE` — MIT (competition requires an OSI license).
