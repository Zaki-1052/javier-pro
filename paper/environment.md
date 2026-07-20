<!-- paper/environment.md — pinned environment for the frozen reproduction -->

# Reproduction environment

The paper's numbers in `published.py` were last reproduced under:

| Component  | Version |
|------------|---------|
| Python     | 3.13.9  |
| numpy      | 2.5.1   |
| matplotlib | 3.11.1  |

The analysis also depends on the local `pyrosim` package (`pip install -e ./pyrosim`),
which supplies the grid state and cost surface the loader and route finder read.

## Why this is pinned

This is the frozen side of the split: its one job is to reproduce the published
figures and Table 2 exactly, forever. The burn-cluster statistics come out of
floating-point reductions over the simulation output, and numpy's reduction
internals can change between releases — enough to move a mean in the last decimal
places, which is exactly what the regression suite is watching for. Recording the
versions that produced the manuscript numbers means a future reader can tell a
real regression from a library upgrade, and can recreate the exact environment
before trusting a delta. The reusable `toolkit/` is free to track newer libraries;
the paper side stays put.
