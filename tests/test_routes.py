# tests/test_routes.py — pin the paper's evacuation-route numbers (Fig. 4 / Fig. 5).
"""Regression tests for the evacuation-route analysis, and the CLI end to end.

Until this milestone the route finder could not be run from the runner at all
(there was no ``--routes`` flag), so its numbers went unpinned. Now that the CLI
exposes it, the paper's route values get the same regression treatment as the
burn-cluster stats: assert the computed numbers against ``paper/published.py``.

Two speeds, deliberately split:

- :func:`test_route_slice_metrics` pins the Fig. 4 alarm-step slice through
  ``routes.route_metrics`` — one cost surface, one Dijkstra per source. It is
  fast (~0.2 s) and runs in the default suite.
- :func:`test_route_sweep_full` pins all five Fig. 4 + Fig. 5 numbers through the
  full ``routes.route_time_sweep`` — one Dijkstra per source *per timestep*. That
  is the slow path (~15-25 s), so it is marked ``slow`` and **deselected by
  default**. Run it with::

      pytest --run-slow

  which is part of the M6 definition-of-done proof (the parallelised sweep must
  still reproduce these exact numbers) and of scratch verification. Deselection is
  a visible count difference in the summary line, never a silent skip.
- :func:`test_parallel_matches_serial` is the M6 determinism guard: it runs a
  reduced sweep serially and over two worker processes and asserts the two results
  are byte-identical, so parallelising the route finder cannot perturb the science.
  Fewer sources keep it fast (~3 s), so it runs in the default suite; the
  full-count numbers stay pinned by ``test_route_sweep_full``.

``test_cli_end_to_end`` drives ``toolkit.cli.main`` itself: a real cluster run
into a temp directory whose JSON must match the published numbers, plus proof
that a second run into the now-populated directory is refused (outputs are
versioned, never overwritten).
"""

import json

import numpy as np
import pytest

from toolkit import cli, routes  # from repo root, via tests/conftest.py sys.path insert
from paper import published


def test_route_slice_metrics(run_dir):
    """Fig. 4 alarm-step slice: mean/max route cost and mean length vs the paper."""
    metrics = routes.route_metrics(
        run_dir,
        n_sources=published.N_ROUTE_SOURCES,
        eval_step=published.EVAL_STEP,
        route_seed=published.ROUTE_SEED,
    )
    np.testing.assert_allclose(
        metrics["mean_route_cost"], published.MEAN_ROUTE_COST, rtol=published.RTOL
    )
    np.testing.assert_allclose(
        metrics["max_route_cost"], published.MAX_ROUTE_COST, rtol=published.RTOL
    )
    # A mean of integer path lengths: a clean, stable value, pinned exactly.
    assert metrics["mean_route_length"] == published.MEAN_ROUTE_LENGTH


@pytest.mark.slow
def test_route_sweep_full(run_dir):
    """Full sweep: all five published route numbers, including the Fig. 5 aggregates."""
    metrics = routes.route_time_sweep(
        run_dir,
        n_sources=published.N_ROUTE_SOURCES,
        eval_step=published.EVAL_STEP,
        route_seed=published.ROUTE_SEED,
    )
    np.testing.assert_allclose(
        metrics["mean_route_cost"], published.MEAN_ROUTE_COST, rtol=published.RTOL
    )
    np.testing.assert_allclose(
        metrics["max_route_cost"], published.MAX_ROUTE_COST, rtol=published.RTOL
    )
    assert metrics["mean_route_length"] == published.MEAN_ROUTE_LENGTH
    np.testing.assert_allclose(
        metrics["mean_route_cost_over_time"],
        published.MEAN_ROUTE_COST_OVER_TIME,
        rtol=published.RTOL,
    )
    np.testing.assert_allclose(
        metrics["route_degraded_fraction"],
        published.ROUTE_DEGRADED_FRACTION,
        rtol=published.RTOL,
    )


def test_parallel_matches_serial(run_dir):
    """The parallel sweep is byte-identical to the serial one — only wall time differs.

    The core M6 guarantee: fanning the per-source Dijkstra work out over worker
    processes must not perturb a single bit of the result. Run the same reduced
    sweep (fewer sources, to stay fast) serially and over two workers, and assert
    the raw cost matrices are exactly equal and every scalar metric matches to the
    bit — no tolerance. Reduced ``n_sources`` keeps this in the default suite; the
    full-count numbers are pinned by :func:`test_route_sweep_full` under
    ``--run-slow``.
    """
    sweep_kwargs = dict(
        n_sources=6,
        eval_step=published.EVAL_STEP,
        route_seed=published.ROUTE_SEED,
    )
    serial = routes.route_time_sweep(run_dir, n_workers=1, **sweep_kwargs)
    parallel = routes.route_time_sweep(run_dir, n_workers=2, **sweep_kwargs)

    # The raw sweep matrix must be identical bit for bit, not merely close: the
    # whole point is that worker count is invisible in the output.
    assert np.array_equal(parallel["route_costs"], serial["route_costs"])
    assert parallel["route_costs"].tobytes() == serial["route_costs"].tobytes()

    # Every scalar metric therefore matches exactly — asserted with ==, no rtol.
    for key in (
        "mean_route_cost",
        "max_route_cost",
        "mean_route_length",
        "mean_route_cost_over_time",
        "route_degraded_fraction",
    ):
        assert parallel[key] == serial[key]


def test_cli_end_to_end(run_dir, tmp_path):
    """The CLI runs the cluster stage through the pipeline and refuses to overwrite.

    Asserts the M5 output layout: the cluster stage now runs as a
    ``pyrosim.AnalysisStage`` through ``run_pipeline``, which writes the result to
    ``clusters.json`` (named for the stage) rather than the old
    ``cluster_stats.json``. The ``invocation.json`` receipt still lands beside it.
    """
    out = tmp_path / "run01"

    exit_code = cli.main(["--data", str(run_dir), "--out", str(out), "--clusters"])
    assert exit_code == 0

    # New layout: run_pipeline writes <stage-name>.json, and the CLI still drops
    # its invocation receipt.
    assert (out / "invocation.json").is_file()
    stats = json.loads((out / "clusters.json").read_text())
    assert stats["n_clusters"] == published.N_CLUSTERS
    assert stats["largest_cluster_cells"] == published.LARGEST_CLUSTER_CELLS
    np.testing.assert_allclose(
        stats["mean_cluster_cells"], published.MEAN_CLUSTER_CELLS, rtol=published.RTOL
    )
    np.testing.assert_allclose(
        stats["final_burned_fraction"], published.FINAL_BURNED_FRACTION, rtol=published.RTOL
    )

    # The directory now holds outputs; a second run into it must fail fast, not
    # clobber the first run's results.
    with pytest.raises(SystemExit):
        cli.main(["--data", str(run_dir), "--out", str(out), "--clusters"])
