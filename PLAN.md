# PLAN — refactoring the Emberline analysis

Written after the archaeology dig (`docs/archaeology.md`), before touching code. This is the
contract for the refactor: what I'm changing `analysis/` into, what I'm deliberately not doing,
and how I'll know at each step that the paper's numbers didn't move.

## Goal

Turn today's `analysis/` — two living scripts, one hand-run side script, a dead runner, and two
broken notebooks — into two things:

1. **`paper/`** — a frozen reproduction path. One working notebook plus `published.py` and a
   pinned environment note. Success test: from a fresh checkout, the notebook runs top to bottom
   and prints computed-vs-published deltas of zero for every Table 2 and Fig 4–5 number.
2. **`toolkit/`** — the analysis code as an importable, argument-driven, installed package.
   Success tests: `pip install -e ./toolkit` exits 0; the console entry point runs from any
   working directory; the burn-cluster and route thresholds, worker count, and data location are
   all command-line arguments with no numeric literals left in the source paths; and the numbers
   it produces are pinned by an automated test suite.

Hard precondition on all of it: **every published number is pinned by a regression test before
any file moves.** The suite is the license to refactor — if it's green after a change, the change
was safe; if it's red, I broke a number and stop.

## Non-goals

- **No changes to `pyrosim`.** It's the upstream package; I use its interfaces, I don't edit it.
- **No new science.** Same threshold (0.55), same min cluster size (12), same Dijkstra cost
  model, same seeds. This is a restructuring, not a re-analysis. The numbers at the end must equal
  the numbers at the start.
- **No CI this weekend.** Tests run locally. A GitHub Actions runner is a later, separate task.
- **Not the real two-repo split.** In real life `paper/` and `toolkit/` become two repositories.
  Here they're two top-level folders in one history, so the checkpoints and diffs stay legible.
  This weekend practices the surgery; the repository paperwork comes later on the real project.

## Target architecture

```
paper/                     frozen; reproduces the published numbers, nothing more
  reproduce.ipynb          the one working notebook (loads via toolkit, prints deltas)
  published.py             the paper's numbers as constants (moved from analysis/utils, byte-identical)
  environment.md           pinned python / numpy / matplotlib versions

toolkit/                   the reusable code — imported by paper/ AND driven by its own CLI
  loader.py                the single run loader (the three drifted copies collapse to this one)
  clusters.py              prob map + BFS components + cluster stats, as argument-taking functions
  routes.py                source draw + Dijkstra + time sweep
  viz.py                   figure functions, split out of the 120-line make_figs monolith
  cli.py                   argparse runner (added at the parametrize milestone)
  pyproject.toml           makes it installable (added at the wire-in milestone)
```

Rules the structure has to satisfy, each checkable:

- **One loader, zero copies.** After the split, `grep -r "def load_run_steps"` (and its notebook
  variants) returns exactly one definition. The copy-paste drift that produced the 0.5-vs-0.55
  confusion cannot recur if there's only one place to load data.
- **No user-specific paths in source.** `grep -r "/Users/"` over `paper/` and `toolkit/` returns
  nothing. Data location is passed in — an argument at the CLI, read from `EMBERLINE_DATA` only at
  the entry point, never a default baked into a module.
- **Data and outputs live outside the code tree.** The run directory, figures, and result files
  are not committed; the code takes their location as input.
- **`paper/` imports `toolkit/`, never the reverse.** The frozen side depends on the reusable
  side; the reusable side stands alone.

## Milestones

Each is one branch → PR → review → merge. The suite is green before every merge from milestone 1
onward.

1. **Pin the numbers.** Write the pytest regression suite that asserts `fire_stats.py`'s current
   cluster outputs against `published.py` with an explicit `rtol`. *Gate:* suite green on the
   untouched tree, and flipping the threshold makes it go red (proved once, then reverted).
2. **Reorganize and split.** Delete the dead runner and both broken notebooks (git keeps them in
   history), fix the hardcoded paths, then carve the survivors into `paper/` and `toolkit/` with
   the single shared loader. *Gate:* regression suite still green across the split; no `/Users/`
   path anywhere; one loader definition.
3. **Parametrize.** Build the `argparse` CLI: `--routes` (so the route-finder finally runs from
   the runner), `--n-workers`, `--burn-threshold` and `--min-cluster-size` (defaults 0.55 / 12,
   with the paper's value and its history written into the help text), fail-fast validation on bad
   input, versioned run-directory outputs. *Gate:* route numbers now reproducible on demand, so
   route regression tests join the suite; suite green.
4. **Wire in, don't script around.** Retire `evacuation_routes.py` by implementing the
   route-finder as a `pyrosim` `AnalysisStage` run through `run_pipeline`, deleting the hand-rolled
   loading/iteration/writing. *Gate:* `pip install -e ./toolkit` exits 0; the route regression
   tests stay green (same numbers, new plumbing).
5. **Profile, then parallelize.** Profile the pipeline with `cProfile`, name the bottleneck with
   its runtime share as evidence, then parallelize the route-finder across sources with
   `ProcessPoolExecutor` so `--n-workers` changes wall time. *Gate:* named bottleneck written down
   before any optimization; measured serial-vs-parallel speedup reported; suite green — results
   byte-identical regardless of worker count.

## Verification plan

- **Regression suite is the spine.** It exists before milestone 2 and is green before every merge.
  No merge on red.
- **Determinism holds throughout.** `data/generate.py` run twice into two directories produces
  identical file hashes; every regression assertion uses an explicit `rtol`, not an exact float
  compare, so results are stable across machines.
- **Route numbers get pinned the moment they're runnable.** As soon as the CLI can run the
  route-finder (milestone 3), the Fig 4–5 numbers go into the suite against `published.py`; before
  that they're checked by running the side script by hand and reading its printed deltas.
- **The end state is proved, not asserted.** The final milestone reports a measured wall-clock
  speedup *and* a green suite in the same PR — the numbers did not change, and here is the timing
  that shows the parallelism did something.

## Risks

- **A number drifts during the move and I don't notice.** This is the whole reason the suite comes
  first: no structural change lands before the numbers are pinned, and nothing merges on a red
  suite. Mitigation is ordering, not vigilance.
- **The route script re-plumbs work `pyrosim` already does, and rewriting it blind breaks the
  numbers.** `pyrosim` has an extension seam (`AnalysisStage` + `run_pipeline`) the side script
  ignored. I wire the route-finder into that seam at milestone 4, *after* its numbers are pinned by
  the suite — so the rewrite is verified against a fixed target, not done on faith.
- **The 0.5-vs-0.55 ambiguity gets carried forward silently.** It gets resolved on the record at
  milestone 3: the published value and the reason for it become the documented default of a real
  argument, and the stale prose is gone with the notebooks.
