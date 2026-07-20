<!-- docs/milestones/06-profile-parallel.md: M6 brief: profile the route sweep, then parallelize it across sources -->

# M6: Profile, then parallelize

**Sprint 6 · tickets EB-11 (find the heat) + EB-12 (parallelize the route-finder) · ~2 h (0.75 + 1.25)**
**Definition of done:** regression suite green **+** PR merged **+** tutor review passed.

> Standalone brief. If the tutor ever confuses you, this file is the whole milestone. Read it and
> work straight from it.

---

## Why your real method is waiting on this exact skill

Your route sweep is slow. You can feel it: the full sweep takes a dozen-plus seconds while the rest
of the pipeline finishes in a blink. So the instinct is to reach straight for parallelism and make
it fast.

Hold that thought. That instinct is how people burn a Saturday speeding up code that was never the
slow part.

The rule this milestone drills in is old and it holds: measure first, then change one thing. You
profile, you read the numbers, you name the function that actually eats the runtime, and only then do
you touch it.

Next week your real Dijkstra faces the same question. Is it slow because of the search itself, or
because of how you load the frames around it? A profiler answers that in 30 seconds. A guess costs
you a weekend and might speed up the wrong thing.

That's why EB-11 is a hard gate. EB-12, the parallel work, does not start until you've named the
bottleneck in writing with profile lines pasted as evidence. No "I'm pretty sure it's the Dijkstra."
Show me the line.

---

## Before you profile: send a subagent to scout the terrain

One short mission first, and it's hands-on. From your Claude Code session, dispatch a read-only
research subagent to survey profiling approaches: stdlib `cProfile` versus sampling profilers like
`py-spy`, deterministic versus statistical sampling, what each one is good for, and what you can
trust from each. Then verify what it hands back against the stdlib `cProfile` and `pstats` docs
yourself.

Two lessons ride along. A bounded survey question is exactly what a subagent is for: it reads wide
and reports a summary without cluttering your main context. And you check its map against the source
before you act on it. Trust, then verify, every time.

Then come back here and profile for real.

---

## EB-11: find the heat (the gate)

Profile the full route sweep with `cProfile`, run through the real CLI, serially. Dump the stats to a
file and read them back afterward:

```
python -m cProfile -o routes.prof -m toolkit.cli \
    --data "$EMBERLINE_DATA" --out results/profile01 --routes --n-workers 1

python -c "import pstats; pstats.Stats('routes.prof').strip_dirs().sort_stats('cumulative').print_stats(12)"
```

Dumping to `routes.prof` and reading it back keeps the profiler's own output out of the run's stdout,
and lets you re-sort the table without re-running the whole sweep. (`strip_dirs()` just shortens the
file paths to basenames so the table fits your terminal.)

### Read the table: cumulative time vs total time

Two columns carry the signal, and confusing them sends you optimizing the wrong function:

- **cumtime** (cumulative) is the time spent in a function plus everything it calls.
- **tottime** (total) is the time spent in that function's own body, with its callees stripped out.

Sort by cumulative and the top rows will look alarming: `exec`, `<frozen runpy>`, the module load,
`main`, `run_pipeline`. Each shows close to 100% cumulative time. Of course it does. Everything runs
inside them. They're scaffolding, and they have almost no tottime of their own. Keep reading down the
table. Your bottleneck is the first row where a single function's own body starts eating real
seconds: where tottime stops being roughly 0 and becomes a big fraction of the total.

On the build machine the sweep profiled like this. The hot row was `dijkstra_route` at
`routes.py:115`: 17.992 s of 18.531 s cumulative, 97.1% of the run. It was called 4040 times, which
is exactly the shape of the work (40 evacuation sources × 101 timesteps = 4040 shortest-path
searches). Everything else together, opening the run, loading 405 `.npy` files, building the 101 cost
surfaces, argparse, writing JSON, came to under 4%. Add that function's own tottime to the two
`heapq` operations only it calls and the search plus its priority queue account for about 96% of the
run as self time. That's a bottleneck you can see from orbit.

### One trap: the profiler's clock lies

`cProfile` inflates the wall clock. It charges a small tax on every one of those 21 million calls, so
18.5 s is the instrumented time, and the same sweep runs faster with no profiler attached. That
doesn't dent the conclusion. You're reading the *share* of runtime, and 97% is 97% whether the wall
clock says 18 s or 12 s. The profiler's absolute seconds belong to the profiler. Quote the share,
and measure real wall-clock time separately when you get to the speedup below.

### The bar EB-11 has to clear

Write a short conclusion, a few sentences, that names four things:

1. the bottleneck function,
2. its `file:line`,
3. its share of runtime, and
4. the profile lines, pasted underneath as the evidence.

That written conclusion is the gate. Until it exists, EB-12 stays locked. The reason is the whole
lesson: you earn the right to parallelize by proving what's slow, so you never sink an afternoon into
a function that was already fast.

One more thing the profile tells you, and it sets up the next ticket: the hot path is pure-Python CPU
work, a `heapq` loop with no file read or lock in it, and the 40 sources are independent of each
other. That's the ideal shape for parallel work.

---

## EB-12: parallelize the route-finder

The sweep is embarrassingly parallel. Each evacuation source runs its own Dijkstra, independent of
every other source, nothing shared between them and nothing ordered. That's the ideal case for
handing chunks of sources out to worker processes.

Use processes, not threads. Here's why it has to be processes.

**The GIL.** CPython runs one thread of Python bytecode at a time, no matter how many threads you
spawn. For I/O-bound work threads still help, because a thread waiting on disk releases the lock. But
your bottleneck is pure-Python CPU: a `heapq` loop chewing through millions of pushes and pops.
Threads would just take turns on one core and buy you nothing. Separate processes each get their own
interpreter and their own GIL, so they run genuinely in parallel across cores. That's what
`concurrent.futures.ProcessPoolExecutor` gives you.

**The spawn gotchas.** macOS (and Windows) start worker processes with *spawn*, not *fork*. A spawned
worker boots a fresh interpreter and re-imports your module to find the function it's meant to run.
Three consequences you design around from the start:

- The worker function must be importable at module level: a top-level `def`, not a closure, not a
  local function, not a lambda. Spawn can't pickle those, and you'll get a `PicklingError` the moment
  you submit.
- Its arguments must be picklable, because they get serialized and shipped to the worker. Hand it
  plain arrays and numbers, not an open file handle or a live run object.
- The entry point needs an `if __name__ == "__main__":` guard. Without it, every spawned worker
  re-runs your top-level code on import and spawns its own workers: a fork bomb of processes. The
  guard is non-negotiable on spawn.

**Pool discipline.** Create the pool once per run, not once per task. Standing up a process is
expensive, a fresh interpreter and all your imports, and you pay that cost once per worker at the
start. A pool created inside the per-source loop would pay it 4040 times and run slower than serial.
Then hand each worker a whole chunk of sources at a time, so the dispatch overhead is amortized
across real work instead of paid per Dijkstra call.

**Determinism is the line you don't cross.** Worker completion order is nondeterministic; your output
must not be. Collect results into a slot keyed by source index rather than appending them as they
arrive: `executor.map` preserves input order for you, or use the source index as a dict key and
reassemble at the end. The parallel result must come out byte-identical to the serial result: same
numbers, same order, same file on disk. The full-sweep regression test from M4 (the one behind
`--run-slow`) is what proves it. Run it after parallelizing, it stays green, the numbers did not
move. (Companion: [reproducibility](../companion/index.html#reproducibility). A faster result that
changed the numbers is a broken result, so the parallel sweep has to land exactly on the serial
one.)

---

## Measure the speedup like a scientist

You made it faster. Now prove it, the same way you'd prove any result: controlled, repeated, and
reported as measured.

- Same machine, same data, same run. Change one variable, the worker count.
- Wall-clock time, serial (`--n-workers 1`) against N workers. Time it with `time` or
  `time.perf_counter` around the sweep, never the `cProfile` number, whose tax would swamp the
  comparison.
- More than one repetition per setting. A single timing is noise. Run each a few times and report the
  median or the range, so a warm cache or a background process doesn't masquerade as a result.
- Both facts go in the PR description: the measured speedup and the green regression suite. One
  without the other proves nothing. Faster but wrong is a regression. Correct but unmeasured is an
  unfinished ticket.

For a sense of scale, here's what the same sweep did on the build machine:

On the build machine, an Apple-silicon laptop with 4 performance and 6 efficiency cores, the median
of three paired runs gave 1.65x at 2 workers, 2.24x at 4, and 2.96x at 8, against a 12.3 s serial
sweep.

Notice the speedup comes in below the worker count. That's normal, and worth understanding rather
than chasing. Speedup plateaus under the core count for real reasons: modern laptops mix fast
performance cores with slower efficiency cores, so a 4-worker job can land two workers on the slow
ones; each worker pays a fixed startup cost; and all of them contend for the same memory bus.

Finding that plateau is information about your machine. If 8 workers barely beat 4, you've learned
this workload saturates around 4 cores on this hardware, which is a real measurement worth knowing
where the ceiling sits. Report the number you got.

(Companion: [the principles index](../companion/index.html#principles-index) maps every mess you met
this weekend to the principle it taught.)

---

## Definition of done

Mirrors EB-11 and EB-12 in [`docs/BACKLOG.md`](../BACKLOG.md):

**EB-11: find the heat (gate):**

- [ ] Pipeline profiled with `cProfile`; the bottleneck function named with its share of runtime, with
      the profile lines pasted as evidence.
- [ ] EB-12 does not start until this is written down. Measure before optimizing.

**EB-12: parallelize the route-finder:**

- [ ] Routes computed across sources with `concurrent.futures.ProcessPoolExecutor`; `--n-workers` now
      changes wall time; results ordered deterministically regardless of worker completion order.
- [ ] Measured speedup reported (serial vs N workers, wall-clock, same machine).
- [ ] Suite green; the numbers did not change. Both facts in the PR description.

- [ ] **DoD gate:** regression suite green + PR merged after review.

**Estimated time:** ~2 h (0.75 + 1.25).

---

## Wrapping up

When the PR is merged, the tutor updates `PROGRESS.md` and drafts the dated session-log entry in
`logs/`, and you read and edit it before it counts, the same ritual as every session. Then ask the
tutor to reveal `solution/06-profile-parallel` and read it as a comparison, never as a grade. A
different pool structure or a different chunking choice is a design decision to understand, not a
mistake to feel bad about.

*Stuck? Ask the tutor for a hint. It escalates in three levels (nudge → direction → walkthrough),
pulling from `.claude/skills/tutor/hints/M6.md`, and won't profile or parallelize it for you. Ask
for the hint rather than opening that file yourself; the escalation exists so you get the smallest
push that unsticks you. If the tutor confuses you at any point, this brief is self-sufficient:
everything you need to finish M6 is above.*
