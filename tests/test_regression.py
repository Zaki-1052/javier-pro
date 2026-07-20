# tests/test_regression.py — pin the paper's Table 2 numbers.
"""Regression tests: the science, pinned.

These tests reproduce the exact pipeline in ``analysis/utils/fire_stats.py`` and
assert that it still produces the numbers in ``analysis/utils/published.py``
(the paper's Table 2). They import the real compute functions — ``load_run_steps``,
``burn_prob_map``, ``flood_sizes`` — rather than shelling out to the script, so a
failure points at a specific number rather than a nonzero exit code.

The license framing (this is the whole reason the suite exists):

    green  = permission to refactor. The numbers still hold, so change anything.
    red    = a number moved. Either you broke the science, or you changed a value
             on purpose and now have to update the pin and say why.

From here on, "the suite is green" is what lets the next milestone tear the code
apart with confidence. Nothing else grants that license.

Note on the 0.55 and 12 literals below: they are the burn-probability threshold
and minimum-cluster-size that ``fire_stats.main()`` hardcodes inline *today*. A
regression test pins today's behavior, so it must mirror those exact values — not
a "better" choice. They stop being literals at the parametrize milestone (M4),
where they become CLI arguments with the published values as defaults; until then,
hardcoding what the script hardcodes is precisely correct.
"""

import numpy as np
import pytest

import fire_stats  # from analysis/utils, via tests/conftest.py sys.path insert
import published


def _table2_stats(frames):
    """Run fire_stats' Table 2 pipeline over pre-loaded frames and return the numbers.

    Mirrors ``fire_stats.main()`` step for step: burn-probability map, threshold at
    0.55, keep clusters of >= 12 cells, then the four reported statistics. Deliberately
    does not call ``summarize_clusters`` — that helper writes a log file as a side
    effect; the pure compute functions are what we pin.
    """
    prob = fire_stats.burn_prob_map(frames)
    mask = prob > 0.55  # fire_stats.main(): burn_thresh = 0.55
    sizes = [s for s in fire_stats.flood_sizes(mask) if s >= 12]  # >= 12: drop noise clusters
    final = frames[-1]
    return {
        "n_clusters": len(sizes),
        "largest_cluster_cells": max(sizes),
        "mean_cluster_cells": float(sum(sizes) / len(sizes)),
        "final_burned_fraction": float(np.count_nonzero(final != 0) / final.size),
    }


@pytest.fixture(scope="session")
def frames(run_dir):
    """The run's burn frames, loaded once for the whole suite."""
    return fire_stats.load_run_steps(run_dir)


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
