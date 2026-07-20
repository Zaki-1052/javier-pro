# toolkit/routes.py — evacuation route finding over the fire cost surface
"""Evacuation-route metrics: least-cost escape routes as the fire spreads.

The route finder is a hand-rolled 4-connected Dijkstra over ``pyrosim``'s
traversal-cost surface — the same shortest-path method the paper introduced. For
a set of seeded source cells it finds the cheapest route out to the grid edge.

The route sweep runs as a :class:`~pyrosim.AnalysisStage`. :class:`RouteStage`
implements that protocol and is executed through ``pyrosim.run_pipeline``: the
package opens and validates the run, hands the stage a :class:`pyrosim.SimRun`,
and persists the returned metrics. The stage therefore contains only route
computation — it reads timesteps through ``SimRun`` and never parses ``run.json``,
globs the ``steps/`` directory, or writes result JSON itself. Everything the old
side-script used to hand-roll now lives once, correctly, in the package's seam.

Three entry points share the Dijkstra primitives:

- :class:`RouteStage` is the pipeline citizen: ``run(sim, out_dir)`` sweeps every
  source against every stored timestep, writes the raw ``route_costs.npy`` matrix
  into ``out_dir``, and returns the five scalar Fig. 4 / Fig. 5 metrics for
  ``run_pipeline`` to write as ``routes.json``.
- :func:`route_time_sweep` is the same full sweep as a plain function for callers
  that want the metrics (and the raw matrix) in memory without the pipeline —
  used by the slow route regression test. It opens the run through ``SimRun`` and
  reuses the stage's compute helpers.
- :func:`route_metrics` scores one snapshot — the sources drawn at ``eval_step``,
  solved against that single cost surface — and returns the Fig. 4 slice. It is
  fast (one cost surface, one Dijkstra per source) and is what the fast route
  regression test pins.

The sweep parallelises across sources. :func:`_route_cost_matrix` builds every
timestep's cost surface once in the parent process, then — for ``n_workers > 1`` —
fans the per-source Dijkstra work out over a
:class:`~concurrent.futures.ProcessPoolExecutor`. The cost surfaces cross the
process boundary once per worker (through the pool ``initializer``, not once per
source task), the sources are split into one contiguous chunk per worker, the pool
is created once per run, and each source's results are written back into the output
matrix at its own index. So the output is byte-identical at any worker count, and
identical to the serial path; only the wall time changes. ``n_workers=1``
short-circuits to that serial path and never spawns a pool. See
:file:`docs/profiling/EB-11-profile.md` for the profile that motivated this and
:file:`docs/profiling/EB-12-speedup.md` for the measured speedup and its ceiling.
"""

from __future__ import annotations

import heapq
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from pyrosim import UNBURNED, SimRun, build_cost_surface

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


def _draw_sources(sim: SimRun, n_sources: int, eval_step: int, route_seed: int) -> list[tuple[int, int]]:
    """Draw the seeded evacuation sources from the ``eval_step`` snapshot.

    Reads the snapshot through :class:`pyrosim.SimRun` rather than loading the
    timestep files by hand, then delegates the actual draw to
    :func:`route_sources`.
    """
    eval_state = sim.timestep(eval_step)
    rng = np.random.default_rng(route_seed)
    return route_sources(eval_state, n_sources, rng)


# --- Per-source route solving: one shared kernel, serial and parallel drivers ---
#
# The compute is a Dijkstra per (source, timestep). It is embarrassingly parallel
# across sources: every source is solved against the same stack of cost surfaces
# with no shared state, so the only thing the parallel path must get right is
# getting the surfaces to the workers cheaply and stitching the per-source rows
# back together in source order. The kernel below is shared by both paths — the
# serial loop calls it directly, each worker calls it on its chunk — so the
# numbers cannot drift between them.


def _solve_one_source(cost_by_step, source: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    """Solve one source's escape route against every timestep's cost surface.

    The innermost compute unit, called identically on the serial path and inside
    each worker process. Pure: it reads only its arguments and returns fresh
    arrays, so the result is independent of where it runs.

    Returns
    -------
    tuple of numpy.ndarray
        ``(costs_row, lengths_row)``, each ``(n_steps + 1,)`` — this source's
        per-timestep route cost (``float64``) and path length (``int64``).
    """
    n_cols = len(cost_by_step)
    costs_row = np.empty(n_cols, dtype=np.float64)
    lengths_row = np.empty(n_cols, dtype=np.int64)
    for step_idx, cost in enumerate(cost_by_step):
        route_cost, route_length = dijkstra_route(cost, source)
        costs_row[step_idx] = route_cost
        lengths_row[step_idx] = route_length
    return costs_row, lengths_row


#: Per-worker handle on the cost surfaces, populated once by the pool initializer
#: so the ~30 MB stack crosses each process boundary a single time rather than
#: riding along with every source task.
_WORKER_COST_BY_STEP: list | None = None


def _init_route_worker(cost_by_step) -> None:
    """``ProcessPoolExecutor`` initializer: stash the cost surfaces in the worker.

    Runs once per worker process at startup. The surfaces arrive through
    ``initargs`` — pickled a single time per worker — and are held in a module
    global the worker reads on every task, so no task payload re-ships them. This
    is the measured-cheaper option: passing the stack per source task instead
    would re-pickle ~30 MB for each of the 40 sources.
    """
    global _WORKER_COST_BY_STEP
    _WORKER_COST_BY_STEP = cost_by_step


def _solve_source_chunk(indexed_sources) -> list:
    """Worker entry point: solve one contiguous chunk of sources.

    Reads the cost surfaces the initializer stored in :data:`_WORKER_COST_BY_STEP`
    and solves each source in the chunk, tagging every result with the source's
    global index so the parent can reassemble the matrix in source order. Defined
    at module level and picklable by reference, so it survives the ``spawn`` start
    method used on macOS and Windows.

    Parameters
    ----------
    indexed_sources : sequence of tuple
        ``(src_idx, (row, col))`` pairs — the global source index paired with the
        source cell.

    Returns
    -------
    list of tuple
        ``(src_idx, costs_row, lengths_row)`` for each source in the chunk.
    """
    if _WORKER_COST_BY_STEP is None:
        raise RuntimeError("route worker started without cost surfaces (initializer did not run)")
    return [
        (src_idx, *_solve_one_source(_WORKER_COST_BY_STEP, source))
        for src_idx, source in indexed_sources
    ]


def _chunk_bounds(n_items: int, n_chunks: int) -> list[tuple[int, int]]:
    """Split ``range(n_items)`` into ``n_chunks`` contiguous, near-equal blocks.

    Returns ``(start, stop)`` half-open bounds; the first ``n_items % n_chunks``
    blocks are one item longer. Contiguous blocks (rather than round-robin) keep
    each worker's slice a simple range and make the partition trivially exhaustive.
    """
    base, extra = divmod(n_items, n_chunks)
    bounds = []
    start = 0
    for i in range(n_chunks):
        stop = start + base + (1 if i < extra else 0)
        bounds.append((start, stop))
        start = stop
    return bounds


def _route_cost_matrix(sim: SimRun, sources, n_workers: int = 1, progress=None) -> tuple[np.ndarray, np.ndarray]:
    """Solve every source against the cost surface at every stored timestep.

    Builds one cost surface per timestep from the snapshots ``sim`` yields — once,
    in the parent process — then solves a Dijkstra per (source, timestep). This is
    the sweep's compute core, shared by :class:`RouteStage` and
    :func:`route_time_sweep`.

    With ``n_workers == 1`` the sources are solved serially in this process. With
    ``n_workers > 1`` they are fanned out over a
    :class:`~concurrent.futures.ProcessPoolExecutor`: the cost surfaces are handed
    to the workers once each via the pool ``initializer``, the sources are split
    into one contiguous chunk per worker, and the pool is created exactly once.
    Either way each source's rows are written into the output matrices at its own
    index, so the returned arrays are byte-identical across worker counts.

    Parameters
    ----------
    sim : pyrosim.SimRun
        The opened run; timesteps are read through it, never off disk by hand.
    sources : sequence of tuple of int
        The ``(row, col)`` evacuation sources.
    n_workers : int
        Number of worker processes. ``1`` runs serially in-process (no pool is
        spawned). Must be ``>= 1`` (validated by the callers).
    progress : callable, optional
        Called ``progress(done, total)`` as sources complete. Serially this fires
        once per source; in parallel it fires once per finished worker chunk — the
        finest granularity available when a whole chunk returns at once — so
        ``done`` advances in chunk-sized steps. The compute stays free of any I/O
        policy: the callback decides what, if anything, to print.

    Returns
    -------
    tuple of numpy.ndarray
        ``(costs, lengths)``, each ``(n_sources, n_steps + 1)`` — per-source,
        per-step route cost (``float64``) and path length (``int64``).
    """
    cost_by_step = [build_cost_surface(sim.timestep(t)) for t in range(sim.n_steps + 1)]

    n_sources = len(sources)
    costs = np.empty((n_sources, len(cost_by_step)), dtype=np.float64)
    lengths = np.empty((n_sources, len(cost_by_step)), dtype=np.int64)

    if n_workers == 1:
        for src_idx, source in enumerate(sources):
            costs[src_idx], lengths[src_idx] = _solve_one_source(cost_by_step, source)
            if progress is not None:
                progress(src_idx + 1, n_sources)
        return costs, lengths

    indexed = list(enumerate(sources))
    n_chunks = min(n_workers, n_sources)
    chunks = [indexed[start:stop] for start, stop in _chunk_bounds(n_sources, n_chunks)]

    done = 0
    with ProcessPoolExecutor(
        max_workers=n_chunks,
        initializer=_init_route_worker,
        initargs=(cost_by_step,),
    ) as executor:
        for solved in executor.map(_solve_source_chunk, chunks):
            for src_idx, costs_row, lengths_row in solved:
                costs[src_idx] = costs_row
                lengths[src_idx] = lengths_row
            done += len(solved)
            if progress is not None:
                progress(done, n_sources)
    return costs, lengths


def _summarize_sweep(
    costs: np.ndarray,
    lengths: np.ndarray,
    eval_step: int,
    degraded_ratio: float,
) -> dict:
    """Reduce the per-source, per-step route matrices to the five scalar metrics.

    The matrices are indexed by timestep directly (column ``t`` is timestep ``t``,
    columns run ``0 .. n_steps``), so the ``eval_step`` slice is column
    ``eval_step``, step 0 is column ``0``, and the final step is the last column.

    Returns
    -------
    dict
        ``mean_route_cost``, ``max_route_cost``, ``mean_route_length`` (the
        ``eval_step`` slice), ``mean_route_cost_over_time`` (mean across all
        sources and steps) and ``route_degraded_fraction`` (fraction of sources
        whose final-step cost is at least ``degraded_ratio`` times their step-0
        cost).
    """
    final_step = costs.shape[1] - 1
    degraded = costs[:, final_step] >= degraded_ratio * costs[:, 0]
    return {
        "mean_route_cost": float(np.mean(costs[:, eval_step])),
        "max_route_cost": float(np.max(costs[:, eval_step])),
        "mean_route_length": float(np.mean(lengths[:, eval_step])),
        "mean_route_cost_over_time": float(np.mean(costs)),
        "route_degraded_fraction": float(np.mean(degraded)),
    }


class RouteStage:
    """Evacuation-route analysis as a ``pyrosim`` pipeline stage.

    Implements the :class:`pyrosim.AnalysisStage` protocol: it names itself
    ``"routes"`` and turns an opened :class:`pyrosim.SimRun` into the paper's
    Fig. 4 / Fig. 5 route metrics. ``run_pipeline`` owns the orchestration —
    opening the run, creating the output directory, writing ``routes.json`` — so
    this class re-implements none of it. The only file it writes itself is the raw
    ``route_costs.npy`` sweep matrix, an auxiliary artifact the summary JSON
    reduces from.

    Attributes
    ----------
    name : str
        Stage name, ``"routes"`` — the ``routes.json`` output filename and the
        duplicate-detection key.

    Parameters
    ----------
    eval_step : int
        Timestep at which sources are drawn and the reported Fig. 4 slice is taken.
    n_sources : int
        Number of evacuation sources to draw.
    route_seed : int
        Seed for the source draw.
    n_workers : int
        Number of worker processes for the source sweep. ``1`` (the default) runs
        serially in-process; ``> 1`` fans the per-source Dijkstra work out over a
        ``ProcessPoolExecutor``. Validated to be ``>= 1``. The result is identical
        at any worker count — only the wall time changes.
    progress : callable, optional
        Called ``progress(done, total)`` as sources complete — per source when
        serial, per finished worker chunk when parallel.
    degraded_ratio : float
        Degradation multiple applied to each source's step-0 cost.

    Raises
    ------
    ValueError
        If ``n_workers`` is less than 1.
    """

    name = "routes"

    def __init__(
        self,
        eval_step: int = EVAL_STEP,
        n_sources: int = N_ROUTE_SOURCES,
        route_seed: int = ROUTE_SEED,
        n_workers: int = 1,
        progress=None,
        degraded_ratio: float = DEGRADED_RATIO,
    ) -> None:
        if n_workers < 1:
            raise ValueError(f"n_workers must be >= 1, got {n_workers}")
        self.eval_step = eval_step
        self.n_sources = n_sources
        self.route_seed = route_seed
        self.n_workers = n_workers
        self.progress = progress
        self.degraded_ratio = degraded_ratio

    def run(self, sim: SimRun, out_dir: Path) -> dict:
        """Sweep evacuation routes for ``sim`` and return the five route metrics.

        Draws the seeded sources from the ``eval_step`` snapshot, solves each one
        against every stored timestep's cost surface, writes the raw
        ``(n_sources, n_steps + 1)`` cost matrix to ``out_dir / "route_costs.npy"``,
        and returns the scalar Fig. 4 / Fig. 5 metrics. ``run_pipeline`` writes the
        returned dict to ``out_dir / "routes.json"``.

        Parameters
        ----------
        sim : pyrosim.SimRun
            The opened run to analyse.
        out_dir : pathlib.Path
            Directory the raw sweep matrix is written into.

        Returns
        -------
        dict
            The five scalar route metrics (see :func:`_summarize_sweep`).
        """
        sources = _draw_sources(sim, self.n_sources, self.eval_step, self.route_seed)
        costs, lengths = _route_cost_matrix(
            sim, sources, n_workers=self.n_workers, progress=self.progress
        )
        np.save(Path(out_dir) / "route_costs.npy", costs)
        return _summarize_sweep(costs, lengths, self.eval_step, self.degraded_ratio)


def route_time_sweep(
    run_dir,
    n_sources: int = N_ROUTE_SOURCES,
    eval_step: int = EVAL_STEP,
    route_seed: int = ROUTE_SEED,
    degraded_ratio: float = DEGRADED_RATIO,
    n_workers: int = 1,
    progress=None,
) -> dict:
    """Full evacuation-route sweep as a plain function (no pipeline, no writing).

    The same computation :class:`RouteStage` performs, exposed for callers that
    want the metrics and the raw cost matrix returned in memory rather than
    written to an output directory — the slow route regression test, notebooks, a
    REPL. It opens the run through :meth:`pyrosim.SimRun.open` and reuses the
    stage's compute helpers, so it does no hand-rolled loading either.

    Parameters
    ----------
    run_dir : path-like
        A run directory written by ``pyrosim``.
    n_sources, eval_step, route_seed, degraded_ratio, n_workers, progress
        As for :class:`RouteStage`.

    Returns
    -------
    dict
        The five scalar metrics from :func:`_summarize_sweep`, plus
        ``route_costs`` — the full ``(n_sources, n_steps + 1)`` float64 matrix the
        metrics reduce from, so a caller can inspect the raw sweep.

    Raises
    ------
    ValueError
        If ``n_workers`` is less than 1.
    """
    if n_workers < 1:
        raise ValueError(f"n_workers must be >= 1, got {n_workers}")

    sim = SimRun.open(run_dir)
    sources = _draw_sources(sim, n_sources, eval_step, route_seed)
    costs, lengths = _route_cost_matrix(sim, sources, n_workers=n_workers, progress=progress)
    result = _summarize_sweep(costs, lengths, eval_step, degraded_ratio)
    result["route_costs"] = costs
    return result


def route_metrics(
    run_dir,
    n_sources: int = N_ROUTE_SOURCES,
    eval_step: int = EVAL_STEP,
    route_seed: int = ROUTE_SEED,
) -> dict:
    """Evacuation-route metrics for a single snapshot (the Fig. 4 slice).

    Draws ``n_sources`` sources from the ``eval_step`` snapshot and solves each
    one's escape route against that step's cost surface — one cost surface, one
    Dijkstra per source. This is the fast companion to the full sweep: it
    reproduces exactly the sweep's ``eval_step`` slice (same seeded sources, same
    cost surface, same search) without paying for the every-timestep pass, which
    makes it the natural call for the alarm-step numbers and for a route
    regression test that has to stay quick.

    Like the sweep, it reads the snapshot through :class:`pyrosim.SimRun`; nothing
    here parses the manifest or globs the run directory.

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
    sim = SimRun.open(run_dir)
    eval_state = sim.timestep(eval_step)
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
