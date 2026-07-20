<!-- docs/profiling/EB-12-speedup.md — measured speedup evidence for the parallel route sweep -->

# EB-12 — Parallelize the route sweep: the measurement

**Two claims to prove, both in the PR: `--n-workers` now changes wall time, and the numbers did
not move.**

## What changed

`RouteStage` fans its evacuation sources out over a `concurrent.futures.ProcessPoolExecutor`.
The shape that keeps it correct on macOS (spawn) and Linux alike:

- the worker is a module-level function with picklable arguments;
- the per-timestep cost surfaces go to each worker once, through the pool `initializer`,
  instead of riding along with every task;
- the pool is created once per run, and the sources are split into one contiguous chunk
  per worker;
- every result is written back into the output matrix at its own source index, so worker
  completion order cannot change anything downstream.

`--n-workers 1` takes the untouched serial path. The same function does the per-source solve
either way, which is why the outputs can be compared byte for byte.

## How I measured

Wall-clock of the routes-only CLI invocation, `time.perf_counter` around each run, same
machine, same generated data, machine otherwise idle. The timing loop was a throwaway
script that ran the CLI as a subprocess; it stays out of the repo on purpose. This document
is the record: the method and every number, which is what a reviewer needs.

Runs alternate serial and parallel so slow machine drift cancels inside each pair: 3 rounds
of worker counts `[1, 4, 1, 2, 1, 8]`, 18 runs total, 9 of them serial, with a 90 s cooldown
between runs and a 150 s settle before the first. Each parallel run is ratioed against the
serial run immediately before it. The table reports the median of the 3 paired ratios per
worker count, with the min and max beside it, and every raw time is below.

Machine: Apple-silicon Mac, macOS 26.5.2, 10 cores (4 performance + 6 efficiency), 24 GB,
Python 3.13.9.

One caveat the raw data shows plainly: the first serial run came in at 14.3 s against
11.9 to 12.7 s for the eight after it. The first run pays to pull all 405 data files into
the page cache; every later run reads them warm. Spread across all 9 serial runs is 20.4%;
excluding that first run it is 6.7%. The first run's one inflated pair is why the 4-worker
maximum reads 2.52; the median ignores it.

## The numbers

| workers | median wall (s) | paired speedup (median) | min | max |
|---|---|---|---|---|
| 1 | 12.31 | 1.00 (baseline) | | |
| 2 | 7.64 | 1.65 | 1.58 | 1.66 |
| 4 | 5.67 | 2.24 | 2.13 | 2.52 |
| 8 | 4.16 | 2.96 | 2.71 | 3.03 |

Raw walls (s), in run order, worker count in parentheses:
14.303 (1), 5.671 (4), 12.670 (1), 7.644 (2), 12.353 (1), 4.564 (8), 12.285 (1), 5.758 (4),
12.673 (1), 8.013 (2), 12.234 (1), 4.034 (8), 11.876 (1), 5.291 (4), 12.117 (1), 7.359 (2),
12.311 (1), 4.157 (8).

## The plateau, measured

Two workers give 1.65 and four give 2.24, so the curve is sub-linear from the start, and
three things pay for that. Each worker is a spawned process that re-imports the toolkit and
receives all 101 cost surfaces once through the pool initializer, roughly 30 MB of pickled
arrays per worker, a fixed cost a 12 s job has to amortize. The sources go out as one
contiguous chunk per worker, so a worker that draws expensive sources finishes last while
the rest idle. And this machine has 4 performance cores plus 6 efficiency cores: the first
four workers can land on fast cores, workers five through eight land on slow ones, which is
why doubling from 4 to 8 workers buys 1.32x rather than 2x.

The plateau near 3x is this hardware's honest ceiling for this job shape. That is
information about the machine, and the number to report is the one measured, with the
method next to it.

## The science did not move

All 18 runs produced byte-identical stage outputs regardless of worker count
(`routes.json` + `route_costs.npy`, joint SHA-256
`c7216565424d91a74ed943b38a5b9f06a2a41a4fab019f017c6ff04aa52cae99`; `invocation.json`
differs by design, since it records each run's own arguments). The full-sweep regression
test is green after the change:

```
$ python -m pytest -q --run-slow
46 passed in 15.18s
```

Both facts go in the PR description: the measured speedup, and the green suite that proves
the parallel sweep computes the same science.
