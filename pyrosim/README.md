# pyrosim

`pyrosim` is a small, dependency-light toolkit for simulating wildfire spread on
a rectangular lattice and analysing the results. A run is a probabilistic
cellular model: cells carry a burn state plus fuel and wind fields, fire spreads
to neighbours with a wind-biased probability, and burning cells consume fuel
until they burn out. Simulation output is written as many small per-timestep
files, and analysis runs as composable *stages* over a stored run.

The package is fully deterministic: every random quantity is drawn from a
`numpy.random.Generator` you supply, so a given seed reproduces a run — and every
byte of its output directory — exactly.

## Installation

```bash
pip install -e .
```

The only runtime dependency is NumPy (Python 3.10+). Two console scripts are
installed: `pyrosim-simulate` and `pyrosim-analyze`.

## Quickstart

From the command line:

```bash
# Simulate a 192x192 landscape for 120 steps and write a run directory.
pyrosim-simulate --out runs/demo --seed 7

# Analyse it; results land in results/demo/.
pyrosim-analyze runs/demo --out results/demo
```

From Python:

```python
import numpy as np
from pyrosim import make_initial_state, simulate, SpreadParams, write_run

rng = np.random.default_rng(7)
initial = make_initial_state((192, 192), n_ignitions=3, rng=rng)
states = simulate(initial, n_steps=120, params=SpreadParams(), rng=rng)
write_run("runs/demo", states, params=SpreadParams(), seed=7)
```

Read a run back one timestep at a time:

```python
from pyrosim import SimRun, build_cost_surface

run = SimRun.open("runs/demo")
for t, state in run:
    cost = build_cost_surface(state)   # per-cell traversal cost, Dijkstra-safe
    ...
```

## Writing a custom analysis

The analysis layer is built to be extended. An analysis *stage* is any object
with a `name` and a `run(sim, out_dir) -> dict` method; `run_pipeline` handles
everything around it — opening and validating the run, iterating timesteps,
creating the output directory, and writing each result to `<name>.json`.

**To add a custom analysis, implement `AnalysisStage` and pass it to
`run_pipeline` — do not re-implement run loading, timestep iteration, or result
writing.** Those concerns are solved once, in the orchestrator; a stage should
contain only its own computation.

```python
from pathlib import Path
from pyrosim import SimRun, run_pipeline, build_cost_surface

class MeanCostStage:
    name = "mean_cost"

    def run(self, sim: SimRun, out_dir: Path) -> dict:
        # Lean on SimRun for iteration; compute only what is yours.
        totals = [float(build_cost_surface(state).mean()) for _, state in sim]
        return {"mean_cost_final": totals[-1], "mean_cost_peak": max(totals)}

run_pipeline("runs/demo", [MeanCostStage()], out_dir="results/demo")
```

The built-in `BurnedAreaStage` (in `pyrosim.stages`) is a complete, minimal
reference implementation of the same pattern.

## Output format

A run directory contains:

- `run.json` — manifest: format version, grid shape, step count, seed, and the
  spread parameters. Serialized with sorted keys; no timestamps.
- `steps/tNNNN_{burn,fuel,wind_u,wind_v}.npy` — four small arrays per timestep.

Files are plain `.npy` (never `.npz` or pickle) precisely so that two identical
runs are byte-for-byte identical on disk — a property the test suite checks by
hashing an entire run directory twice.

## Development

```bash
pip install -e ".[test]"
pytest
```
