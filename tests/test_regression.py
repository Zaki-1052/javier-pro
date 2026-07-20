# tests/test_regression.py — pin the paper's Table 2 numbers.
"""Regression tests: the science, pinned.

These tests reproduce the burn-cluster pipeline through the ``toolkit`` compute
functions and assert that it still produces the numbers in
``paper/published.py`` (the paper's Table 2). They import the real functions —
``loader.load_run_steps``, ``clusters.burn_prob_map``, ``clusters.cluster_stats``
— rather than shelling out to a script, so a failure points at a specific number
rather than a nonzero exit code.

The split moved this code — the loader and the statistics now live in
``toolkit/``, the published constants in ``paper/`` — but the numbers did not
move, and that is exactly what these tests guarantee. The suite is the license:

    green  = permission to refactor. The numbers still hold, so change anything.
    red    = a number moved. Either you broke the science, or you changed a value
             on purpose and now have to update the pin and say why.

Note on the 0.55 and 12 literals below: they are the burn-probability threshold
and minimum-cluster-size that the analysis uses *today* (carried as the defaults
in ``toolkit.clusters`` and in ``paper.published``). A regression test pins
today's behavior, so it passes those exact values explicitly. They become CLI
arguments at the parametrize milestone (M4); until then, pinning what the
pipeline uses is precisely correct.
"""

import numpy as np
import pytest

from toolkit import clusters, loader  # from repo root, via tests/conftest.py sys.path insert
from paper import published


def _table2_stats(frames):
    """Run the Table 2 pipeline over pre-loaded frames and return the numbers.

    Burn-probability map, threshold at 0.55, keep clusters of >= 12 cells, then
    the four reported statistics — exactly the published configuration, passed to
    the pure ``cluster_stats`` function.
    """
    prob = clusters.burn_prob_map(frames)
    return clusters.cluster_stats(
        prob,
        frames[-1],
        burn_threshold=0.55,  # published.BURN_THRESHOLD
        min_cluster_size=12,  # published.MIN_CLUSTER_SIZE
    )


@pytest.fixture(scope="session")
def frames(run_dir):
    """The run's burn frames, loaded once for the whole suite."""
    return loader.load_run_steps(run_dir)


@pytest.fixture(scope="session")
def stats(frames):
    """Table 2 statistics computed once from the loaded frames."""
    return _table2_stats(frames)


def test_cluster_count(stats):
    # Exact integer: a count is a count; a tolerance would hide a real merge/split.
    assert stats["n_clusters"] == published.N_CLUSTERS


def test_largest_cluster(stats):
    # Exact integer: cell counts are discrete.
    assert stats["largest_cluster_cells"] == published.LARGEST_CLUSTER_CELLS


def test_mean_cluster_size(stats):
    # A ratio of ints, so pin with an explicit relative tolerance rather than ==.
    np.testing.assert_allclose(
        stats["mean_cluster_cells"], published.MEAN_CLUSTER_CELLS, rtol=published.RTOL
    )


def test_final_burned_fraction(stats):
    np.testing.assert_allclose(
        stats["final_burned_fraction"],
        published.FINAL_BURNED_FRACTION,
        rtol=published.RTOL,
    )


def test_determinism_two_computations(frames):
    # The pipeline is pure over its inputs: same frames in, bit-identical numbers out.
    # Determinism means *exactly* equal, so this asserts equality with no tolerance.
    first = _table2_stats(frames)
    second = _table2_stats(frames)
    assert first == second
