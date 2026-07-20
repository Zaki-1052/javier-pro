# EB-11 — Find the heat (profiling the route sweep)

**Gate:** name the bottleneck function and its share of runtime, with evidence,
*before* touching parallelism. This is that evidence.

## What I profiled

The full route sweep, run serially (`--n-workers 1`), over the canonical run, with
stdlib `cProfile`. I dumped the stats to a file and then read them back sorted by
cumulative time — that keeps the profiler's own output out of the run's stdout and
lets me re-sort without re-running:

```
python -m cProfile -o routes.prof -m toolkit.cli \
    --data "$EMBERLINE_DATA" --out results/profile01 --routes --n-workers 1

python -c "import pstats; pstats.Stats('routes.prof').strip_dirs().sort_stats('cumulative').print_stats(12)"
```

(`strip_dirs()` just shortens the file paths to basenames so the table fits.)

## The profile (top 12 by cumulative time)

```
         21035779 function calls (21028350 primitive calls) in 18.531 seconds

   Ordered by: cumulative time
   List reduced from 1298 to 12 due to restriction <12>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
    146/1    0.001    0.000   18.531   18.531 {built-in method builtins.exec}
        1    0.000    0.000   18.531   18.531 <frozen runpy>:201(run_module)
        1    0.000    0.000   18.530   18.530 <frozen runpy>:65(_run_code)
        1    0.000    0.000   18.530   18.530 cli.py:1(<module>)
        1    0.000    0.000   18.337   18.337 cli.py:256(main)
        1    0.000    0.000   18.329   18.329 pipeline.py:55(run_pipeline)
        1    0.001    0.001   18.322   18.322 routes.py:451(run)
        1    0.001    0.001   18.225   18.225 routes.py:286(_route_cost_matrix)
       40    0.026    0.001   18.019    0.450 routes.py:199(_solve_one_source)
     4040   14.572    0.004   17.992    0.004 routes.py:115(dijkstra_route)
 10105055    2.464    0.000    2.464    0.000 {built-in method _heapq.heappop}
 10665404    0.840    0.000    0.840    0.000 {built-in method _heapq.heappush}
```

## The bottleneck

**`dijkstra_route` (`routes.py:115`) is the bottleneck: 17.992 s of 18.531 s
cumulative — 97.1% of the run.** It's called 4040 times, which is exactly the
shape of the work: 40 evacuation sources × 101 timesteps = 4040 shortest-path
searches. If I add its own body time (`tottime` 14.572 s) to the two heap
operations it calls into nothing else does (`heappop` 2.464 s, `heappush`
0.840 s), the search and its priority queue account for 17.876 s — 96.5% of the
run as *self* time, not just cumulative. Everything else is noise: opening the run
and loading 405 `.npy` files, building the 101 cost surfaces, argparse, JSON
writing — all of it together is under 4%.

Two things worth saying plainly:

- **cProfile inflates the wall time.** 18.5 s here is the *instrumented* time
  (the profiler charges a bit for all 21 million calls); the same serial sweep
  runs faster uninstrumented. That doesn't matter — I'm reading *shares*, and the
  share is unambiguous.
- **This is CPU work, not I/O.** The hot function is a pure-Python loop with
  `heapq` pushes and pops. There's no file read or lock in the hot path, so this
  is a compute bottleneck, and the 40 sources are independent of one another.

## Conclusion

The route search is ~97% of the runtime, it's pure-Python CPU work, and it's
embarrassingly parallel across the 40 sources — so the one optimization worth
making is to fan the per-source Dijkstra out across processes. That's EB-12.
