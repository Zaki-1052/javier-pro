# Archaeology: what's actually in `analysis/`

Written before planning anything. The goal here is only to map the ground: what runs, what's
dead, and how the data moves through the parts that run. No refactoring, no opinions about the
target yet — just the survey.

Ground rule I held to: the code is the only thing I trust. Comments, prose, and file names are
evidence, not fact, and where they disagree with the code I went with the code.

## Living code (this is what produces the paper)

Three files run. Two run on their own; one only runs when you invoke it by hand.

### `utils/fire_stats.py` — the burn-cluster stats (Table 2)

Runs with `python analysis/utils/fire_stats.py` once `EMBERLINE_DATA` is exported. Data flow
inside it:

1. `load_run_steps()` globs `steps/t*_burn.npy` in sorted order, loads each frame, and clips it
   to `{0,1,2}`.
2. `burn_prob_map()` reduces the frame stack to a per-cell fraction: how often each cell was
   burning-or-burned across the run.
3. Threshold at `burn_thresh = 0.55` (hardcoded, line 101) → boolean burn mask.
4. `flood_sizes()` is a hand-rolled 4-neighbour BFS flood fill (a `deque`, no scipy) that returns
   the size of every connected burned component.
5. Keep only components with `>= 12` cells (hardcoded, line 106); everything smaller is dropped
   as noise.
6. `summarize_clusters()` rolls the survivors into `n_clusters`, `largest_cluster_cells`,
   `mean_cluster_cells`; final burned fraction is taken from the last frame.
7. It then prints computed-vs-published deltas against `utils/published.py` and pickles
   everything to `results.pkl`.

**This is the file that reproduces Table 2.** Run as shipped it prints deltas of zero against
`published.py` (`N_CLUSTERS = 2`, `LARGEST_CLUSTER_CELLS = 1996`, `MEAN_CLUSTER_CELLS = 1450.0`,
`FINAL_BURNED_FRACTION = 0.336724…`). That is the whole reason it matters: it is the executable
definition of the published cluster numbers.

Smells noted in passing (not fixing now, just logging): `load_run_steps` swallows a load failure
with `try/except … print(warning); continue` — a corrupt frame would silently change the numbers
instead of stopping; `summarize_clusters(sizes, notes=[])` has a mutable default; there's a
`count_and_log_clusters()` that returns a count *and* appends to `stats_log.txt` as a side
effect; results land in an everything-in-one-dict `results.pkl`. The thresholds (0.55, 12) are
inline literals with no way to set them without editing the source.

### `utils/make_figs.py` — the paper figures

Runs with `python analysis/utils/make_figs.py`. Uses the Agg backend so it works headless. It
imports `load_run_steps` from `fire_stats` (so the loader itself is *not* duplicated here — the
comment on line 21 says as much). But it then **re-implements the probability map and the flood
fill inline** to get cluster centroids for labelling — so the cluster computation is duplicated
between the two scripts, at the same 0.55 / 12 constants.

Everything lives in one ~120-line `build_all_figures()`: it loads frames (IO), recomputes cluster
stats (compute), and styles and writes all three PNGs (`figs/fig1_scar.png`, `fig2_clusters.png`,
`fig3_burnfrac.png`) in a single pass. The figures overwrite in place every run (no versioning),
and the `fig2` save is wrapped in a bare `except: pass`. The alarm step drawn on fig 3 comes from
a local `published_eval_step()` returning 60.

### `evacuation_routes.py` — the route-finder (Figs 4–5), run by hand only

Not wired into anything. You run it directly: `python analysis/evacuation_routes.py`. It grinds
for about 12–13 s on my machine, all of it in the Dijkstra loop. Data flow:

1. Hand-parses `run.json` for `n_steps`/`shape`, then hand-globs `steps/t*_{burn,fuel,wind_u,wind_v}.npy`.
2. Draws 40 interior, still-unburned evacuation sources off the alarm-step (t=60) snapshot with a
   seeded RNG (`SEED = 20260718`).
3. Builds a `pyrosim` cost surface for **every** stored timestep (101 of them: t=0…100) via
   `pyrosim.build_cost_surface`.
4. `find_route()` is a hand-rolled `heapq` Dijkstra from each source out to the nearest grid edge.
5. Serial double loop: 40 sources × 101 timesteps = ~4040 solves. Rolls up mean/max/mean-length
   route cost at t=60, mean cost over all time, and the fraction of routes that degrade past 1.2×
   their t=0 cost.
6. Hand-writes `routes_out/route_costs.npy` + `summary.json`, then checks against `published.py`.

**This reproduces the Fig 4–5 numbers** (`MEAN_ROUTE_COST = 121.639…`, `MAX_ROUTE_COST = 285.799…`,
`MEAN_ROUTE_LENGTH = 30.9`, `MEAN_ROUTE_COST_OVER_TIME = 122.217…`, `ROUTE_DEGRADED_FRACTION = 0.075`).

Two things stand out. First, it *does* call into `pyrosim` for the science (`build_cost_surface`,
`GridState`, `UNBURNED`) but re-implements all the plumbing around it — run loading, timestep
iteration, output writing — by hand. The comment on line 23 admits it: "couldn't work out how
pyrosim wants extensions plugged in — doing the plumbing by hand for now." (`pyrosim` does have
that seam: `run_pipeline` + `AnalysisStage`, with `BurnedAreaStage` as a worked example. This
script ignores it.) Second, there's a `N_WORKERS = 4  # my laptop` module constant (line 33) and
a `# TODO: multiprocess over sources one day` (line 129) — but the loop is serial and never reads
`N_WORKERS`. It's a dead knob.

## Dead code (looks like the entry point; isn't)

### `run_analysis.py` — the dead "main"

This is the file you'd *think* is the entry point — it has the argparse, the docstring, the
`run_cluster_analysis` / `run_route_analysis` / `run_figures` structure. It does not run. Line 15
is `from utils.firestats import compute_all`, and there is no `firestats` module — it was renamed
`fire_stats` (and there's no `compute_all` in it either). So every invocation dies immediately
with `ModuleNotFoundError: No module named 'utils.firestats'`. Because that import sits at the top
of the file, even `python analysis/run_analysis.py --help` dies before argparse ever runs.

Two more findings in the same file:

- The argparse only offers `--clusters` and `--figs`. `run_route_analysis()` exists but **no flag
  reaches it** — the route stage is unreachable from the runner even if you fixed the import. (Its
  body also imports `load_run, build_costs, solve_routes` from `evacuation_routes`, none of which
  exist there — so it's doubly dead.) This is the "the new method never actually runs" problem,
  sitting in the dead file.
- `DATA_DIR` is a hardcoded absolute path (`/Users/jrivera/…`, line 18) with no env escape hatch.

### `notebooks/burn_cluster_analysis.ipynb` and `notebooks/figures_final_v2.ipynb`

Both are era-1 and both are dead on arrival. They hardcode a raw absolute data path
(`/Users/jrivera/fire_project/data/run_final`) with **no** `EMBERLINE_DATA` escape hatch, so the
first load cell fails with `FileNotFoundError` on any other machine. Each notebook carries its own
copy-pasted `load_run_steps` — and the copies have drifted from each other and from the util
script: the cluster notebook discovers files with `os.listdir`, the figures notebook with `glob`
+ an `.astype(float)` cast, and neither clips like the util loader does. Both use
`burnThreshold = 0.5`, and the cluster notebook uses `min_size = 10`. The figures notebook also
loads a `route_costs.npy` from the data dir, which the route script actually writes to
`routes_out/` — another stale path.

## Data flow (the parts that run)

```
data/generate.py  --out <run dir>          (seeded; writes run.json + steps/t####_{burn,fuel,wind_u,wind_v}.npy)
        │
        ▼
   EMBERLINE_DATA=<run dir>                 (env var the living code reads; README exports it)
        │
        ├──► utils/fire_stats.py ─► load frames ─► prob map ─► threshold 0.55 ─► BFS clusters ─►
        │        keep ≥12 ─► Table 2 stats ─► check vs published.py ─► results.pkl / stats_log.txt
        │
        ├──► utils/make_figs.py ─► (reuses fire_stats.load_run_steps) ─► recompute prob map + clusters
        │        ─► draw fig1/fig2/fig3 ─► figs/
        │
        └──► evacuation_routes.py (hand-run) ─► hand-load run.json + steps ─► draw 40 sources @ t=60 ─►
                 pyrosim cost surfaces ×101 ─► serial Dijkstra 40×101 ─► roll up ─► routes_out/ ─►
                 check vs published.py
```

`published.py` is the shared source of truth for the numbers; all three living scripts compare
against it. Nothing writes it; it's constants.

## The discrepancy (record this — it's the point of the dig)

**The notebook prose and the code disagree on the burn threshold, and there is no recorded reason
anywhere.**

- `burn_cluster_analysis.ipynb`, markdown cell, verbatim: *"We take p > 0.5 as burned, as in
  Section 3.2. Anything below that is treated as unburned and dropped before clustering."* Its
  code uses `burnThreshold = 0.5` to match.
- `utils/fire_stats.py`, the code that produced the published Table 2, uses `burn_thresh = 0.55`.
  Its only annotation is `# 0.55 works better, ask me later`.

**Which is ground truth, and how do I know?** The code, at 0.55. Two independent reasons: (1) the
notebook can't run at all (dead absolute path), so it never produced a published number;
(2) `fire_stats.py` at 0.55 reproduces `published.py` exactly — its computed-vs-published deltas
are zero. 0.5 is era-1 prose that was never updated when the value changed. So the paper's numbers
are the 0.55 numbers, and the prose in Section 3.2 (as quoted in the notebook) is stale.

There is a second, quieter version of the same drift: the notebook's minimum cluster size is 10,
the util scripts use 12. Same shape of problem — an old value left behind with no note.

I could not find a recorded reason for either change (0.5→0.55, 10→12) in any comment, notebook
cell, or file. That's the real finding: a decision that moved the published numbers was made and
never written down. **Flagged to be resolved when the threshold becomes a real, documented
argument** (that's the parametrize milestone) — at which point the paper's value and the reason
for it get written into the help text, and this ambiguity dies.

## Method note

The file-level sweep — which files exist, which import what, which are referenced by the others —
was done with a read-only subagent so I wasn't the one deciding what "looks important." Every
claim above that matters — the rename that kills `run_analysis.py`, the 0.5-vs-0.55 split, the two
scripts that actually reproduce the numbers, the dead `--routes` path — I then re-checked by hand
against the source. Trust the sweep to find things fast; verify each load-bearing claim yourself
before you write it down. The subagent is a faster pair of eyes, not a second author.
