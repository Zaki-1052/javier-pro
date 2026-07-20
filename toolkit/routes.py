# toolkit/routes.py — evacuation route finding over the fire cost surface
"""Evacuation-route metrics: least-cost escape routes as the fire spreads.

The route finder is a hand-rolled 4-connected Dijkstra over ``pyrosim``'s
traversal-cost surface — the same shortest-path method the paper introduced. For
a set of seeded source cells it finds the cheapest route out to the grid edge.
Two entry points share those primitives:

- :func:`route_metrics` scores one snapshot — the sources drawn at ``eval_step``,
  solved against that single cost surface — and returns the Fig. 4 slice. It is
  fast (one cost surface, one Dijkstra per source) and is what the fast route
  regression test pins.
- :func:`route_time_sweep` solves every source against the cost surface at *every*
  stored timestep, so it also yields the Fig. 5 over-time aggregates. It is the
  slow path (one Dijkstra per source *per step*).

Note the shape of :func:`route_time_sweep`: it opens the run by hand — parsing
``run.json``, loading each timestep through :func:`toolkit.loader.load_state`,
building every cost surface, looping sources against steps itself. ``pyrosim``
already provides that orchestration through ``SimRun`` and ``run_pipeline``; this
still re-implements it. The loop is also serial: the sweep takes an ``n_workers``
argument for interface stability, but ignores it beyond validation and runs one
source at a time. Wiring this through the package's extension seam, and turning
``n_workers`` into a real parallel execution, are later milestones (M5 and M6).
"""

from __future__ import annotations

import heapq
import json
import os

import numpy as np

from pyrosim import UNBURNED, build_cost_surface

from toolkit import loader

# Frozen route-analysis configuration (the paper's Fig. 4 / Fig. 5 values),
# carried as defaults.
EVAL_STEP = 60
N_ROUTE_SOURCES = 40
ROUTE_SEED = 20260718

# A route counts as "degraded" once its final-step cost reaches this multiple of
# its step-0 cost.
DEGRADED_RATIO = 1.2

# Evacuation sources are drawn from the interior, at least this many cells in
# from every edge.
SOURCE_MARGIN = 8

# 4-connected neighbourhood in a fixed order, so the search — and therefore the
# returned path length — is deterministic.
_NEIGHBORS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))


def route_sources(state_at_eval, n_sources: int, rng: np.random.Generator) -> list[tuple[int, int]]:
    """Draw ``n_sources`` distinct interior, currently-unburned evacuation sources.

    Eligible cells sit at least :data:`SOURCE_MARGIN` cells from every edge and
    are ``UNBURNED`` in ``state_at_eval``. Selection is uniform without
    replacement using the supplied generator, so the draw is reproducible.

    Parameters
    ----------
    state_at_eval : pyrosim.GridState
        Grid snapshot at the evaluation step.
    n_sources : int
        Number of sources to draw.
    rng : numpy.random.Generator
        The sole randomness source.

    Returns
    -------
    list of tuple of int
        ``(row, col)`` source cells.

    Raises
    ------
    ValueError
        If fewer than ``n_sources`` eligible cells exist.
    """
    height, width = state_at_eval.shape
    eligible = np.zeros((height, width), dtype=bool)
    eligible[SOURCE_MARGIN : height - SOURCE_MARGIN, SOURCE_MARGIN : width - SOURCE_MARGIN] = True
    eligible &= state_at_eval.burn == UNBURNED

    flat_indices = np.flatnonzero(eligible)
    if flat_indices.size < n_sources:
        raise ValueError(
            f"only {flat_indices.size} eligible source cells, need {n_sources}"
        )

    chosen = rng.choice(flat_indices, size=n_sources, replace=False)
    return [(int(idx // width), int(idx % width)) for idx in chosen]


def dijkstra_route(cost: np.ndarray, source: tuple[int, int]) -> tuple[float, int]:
    """Least-cost evacuation route from ``source`` to the nearest boundary cell.

    Hand-rolled 4-connected Dijkstra over the traversal-cost surface. The cost of
    moving into a cell is that cell's cost; the source itself is free. The search
    stops the moment any boundary cell is settled, so the target is whichever
    boundary cell is cheapest to reach. Ties are broken by a monotonic push
    counter, so the settled order — and the returned path length — is fully
    deterministic.

    This is deliberately a pure-Python loop, the analysis pipeline's CPU-bound
    hot spot; it is not vectorised.

    Parameters
    ----------
    cost : numpy.ndarray
        ``float64`` strictly-positive traversal-cost surface.
    source : tuple of int
        ``(row, col)`` start cell, assumed interior.

    Returns
    -------
    tuple of (float, int)
        Total route cost (sum of the cost of each entered cell, including the
        boundary cell) and path length in steps.

    Raises
    ------
    RuntimeError
        If no boundary cell is reachable from the source.
    """
    height, width = cost.shape
    dist = np.full((height, width), np.inf, dtype=np.float64)
    steps = np.full((height, width), -1, dtype=np.int64)

    src_row, src_col = source
    dist[src_row, src_col] = 0.0
    steps[src_row, src_col] = 0

    counter = 0
    heap = [(0.0, counter, src_row, src_col)]

    while heap:
        cur_dist, _, cur_row, cur_col = heapq.heappop(heap)
        if cur_dist > dist[cur_row, cur_col]:
            continue  # stale heap entry, already improved
        if cur_row in (0, height - 1) or cur_col in (0, width - 1):
            return float(cur_dist), int(steps[cur_row, cur_col])
        for d_row, d_col in _NEIGHBORS_4:
            n_row, n_col = cur_row + d_row, cur_col + d_col
            if 0 <= n_row < height and 0 <= n_col < width:
                new_dist = cur_dist + cost[n_row, n_col]
                if new_dist < dist[n_row, n_col]:
                    dist[n_row, n_col] = new_dist
                    steps[n_row, n_col] = steps[cur_row, cur_col] + 1
                    counter += 1
                    heapq.heappush(heap, (new_dist, counter, n_row, n_col))

    raise RuntimeError("no boundary cell was reachable from the source")


def route_metrics(
    run_dir,
    n_sources: int = N_ROUTE_SOURCES,
    eval_step: int = EVAL_STEP,
    route_seed: int = ROUTE_SEED,
) -> dict:
    """Evacuation-route metrics for a single snapshot (the Fig. 4 slice).

    Draws ``n_sources`` sources from the ``eval_step`` snapshot and solves each
    one's escape route against that step's cost surface — one cost surface, one
    Dijkstra per source. This is the fast companion to :func:`route_time_sweep`:
    it reproduces exactly that function's ``eval_step`` slice (same seeded
    sources, same cost surface, same search) without paying for the full
    every-timestep sweep, which makes it the natural call for the alarm-step
    numbers and for a route regression test that has to stay quick.

    Parameters
    ----------
    run_dir : path-like
        A run directory written by ``pyrosim``.
    n_sources : int
        Number of evacuation sources, drawn at ``eval_step``.
    eval_step : int
        Timestep at which sources are drawn and routed.
    route_seed : int
        Seed for the source draw.

    Returns
    -------
    dict
        ``mean_route_cost``, ``max_route_cost`` and ``mean_route_length`` over the
        drawn sources at ``eval_step``.
    """
    eval_state = loader.load_state(run_dir, eval_step)
    rng = np.random.default_rng(route_seed)
    sources = route_sources(eval_state, n_sources, rng)

    cost = build_cost_surface(eval_state)
    costs = np.empty(n_sources, dtype=np.float64)
    lengths = np.empty(n_sources, dtype=np.int64)
    for src_idx, source in enumerate(sources):
        route_cost, route_length = dijkstra_route(cost, source)
        costs[src_idx] = route_cost
        lengths[src_idx] = route_length

    return {
        "mean_route_cost": float(np.mean(costs)),
        "max_route_cost": float(np.max(costs)),
        "mean_route_length": float(np.mean(lengths)),
    }


def route_time_sweep(
    run_dir,
    n_sources: int = N_ROUTE_SOURCES,
    eval_step: int = EVAL_STEP,
    route_seed: int = ROUTE_SEED,
    degraded_ratio: float = DEGRADED_RATIO,
    n_workers: int = 1,
    progress=None,
) -> dict:
    """Evacuation-route metrics tracked across the whole fire evolution.

    Draws ``n_sources`` sources once from the ``eval_step`` snapshot, then solves
    every source's escape route against the cost surface at *every* stored
    timestep, so the analysis can report how escape difficulty grows as the fire
    spreads. The ``eval_step`` slice reproduces the single-instant Fig. 4 numbers;
    the over-time aggregates are Fig. 5.

    The run is opened by hand here (manifest parse, per-timestep load, cost-surface
    construction, the source/step loop) rather than through ``pyrosim``'s
    ``SimRun`` / ``run_pipeline``, and the loop is serial — both are addressed in
    later milestones. Writing the metrics anywhere is left to the caller.

    Parameters
    ----------
    run_dir : path-like
        A run directory written by ``pyrosim``.
    n_sources : int
        Number of evacuation sources, drawn at ``eval_step``.
    eval_step : int
        Timestep at which sources are drawn and the reported slice is taken.
    route_seed : int
        Seed for the source draw.
    degraded_ratio : float
        Degradation multiple applied to each source's step-0 cost.
    n_workers : int
        Reserved worker count. Validated to be ``>= 1`` and otherwise unused: the
        sweep runs the source loop serially. It exists now so the call signature
        (and the CLI flag that feeds it) is stable; the M6 profiling milestone is
        where it becomes a real ``ProcessPoolExecutor`` fan-out over sources.
    progress : callable, optional
        Called ``progress(done, total)`` after each source is finished, for a
        long-running caller (the CLI) to report per-source progress. The compute
        stays free of any I/O policy — the callback decides what, if anything, to
        print.

    Returns
    -------
    dict
        The five scalar Fig. 4 / Fig. 5 metrics — ``mean_route_cost``,
        ``max_route_cost``, ``mean_route_length`` (the ``eval_step`` slice),
        ``mean_route_cost_over_time`` (mean route cost across all sources and all
        steps) and ``route_degraded_fraction`` (fraction of sources whose
        final-step cost is at least ``degraded_ratio`` times their step-0 cost) —
        plus ``route_costs``, the full ``(n_sources, n_steps + 1)`` float64 matrix
        of per-source, per-step route costs the metrics reduce from, so a caller
        can persist the raw sweep alongside the summary.

    Raises
    ------
    ValueError
        If ``n_workers`` is less than 1.
    """
    if n_workers < 1:
        raise ValueError(f"n_workers must be >= 1, got {n_workers}")

    # Parse the manifest by hand — pyrosim.SimRun already validates and exposes
    # this, but the route finder still plumbs it itself.
    with open(os.path.join(str(run_dir), "run.json")) as manifest_file:
        manifest = json.load(manifest_file)
    n_steps = int(manifest["n_steps"])

    eval_state = loader.load_state(run_dir, eval_step)
    rng = np.random.default_rng(route_seed)
    sources = route_sources(eval_state, n_sources, rng)

    steps = list(range(n_steps + 1))
    # Each cost surface is shared by every source, so build them once up front.
    cost_by_step = [build_cost_surface(loader.load_state(run_dir, t)) for t in steps]

    costs = np.empty((n_sources, len(steps)), dtype=np.float64)
    lengths = np.empty((n_sources, len(steps)), dtype=np.int64)
    for src_idx, source in enumerate(sources):
        for step_idx, cost in enumerate(cost_by_step):
            route_cost, route_length = dijkstra_route(cost, source)
            costs[src_idx, step_idx] = route_cost
            lengths[src_idx, step_idx] = route_length
        if progress is not None:
            progress(src_idx + 1, n_sources)

    eval_idx = steps.index(eval_step)
    step0_idx = steps.index(0)
    final_idx = steps.index(n_steps)

    degraded = costs[:, final_idx] >= degraded_ratio * costs[:, step0_idx]

    return {
        "mean_route_cost": float(np.mean(costs[:, eval_idx])),
        "max_route_cost": float(np.max(costs[:, eval_idx])),
        "mean_route_length": float(np.mean(lengths[:, eval_idx])),
        "mean_route_cost_over_time": float(np.mean(costs)),
        "route_degraded_fraction": float(np.mean(degraded)),
        "route_costs": costs,
    }
