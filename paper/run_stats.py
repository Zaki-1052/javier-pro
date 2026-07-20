# paper/run_stats.py — reproduce the paper's Table 2 numbers, headless
"""Recompute the burn-cluster statistics and check them against the paper.

This is the frozen paper side's reproduction check: it loads the run named by
``EMBERLINE_DATA``, recomputes Table 2 through the toolkit, and prints the
computed values next to the published ones with their deltas. If every delta is
zero, the analysis still reproduces the manuscript.

    export EMBERLINE_DATA="$PWD/data/out"
    python paper/run_stats.py

It is the headless twin of ``reproduce.ipynb`` — same numbers, no notebook. The
reusable command line (thresholds as flags, route stage, structured outputs)
arrives with the toolkit CLI in a later milestone; this stays a fixed, no-argument
reproduction of the published configuration.
"""

import os
import sys

import numpy as np

# Pre-packaging, the repo root (which holds toolkit/ and paper/) goes on the
# import path so both packages resolve from any working directory.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from toolkit import clusters, loader
from paper import published


def _load_data_dir():
    """Return the run directory from ``EMBERLINE_DATA`` or fail with instructions."""
    data_dir = os.environ.get("EMBERLINE_DATA")
    if not data_dir:
        raise SystemExit(
            "EMBERLINE_DATA is not set. Point it at a generated run and re-run:\n"
            "\n"
            "    python data/generate.py --out data/out\n"
            '    export EMBERLINE_DATA="$PWD/data/out"\n'
            "    python paper/run_stats.py"
        )
    if not os.path.isdir(data_dir):
        raise SystemExit(f"EMBERLINE_DATA={data_dir} is not an existing directory.")
    return data_dir


def main():
    data_dir = _load_data_dir()

    print(f"reading {data_dir}")
    frames = loader.load_run_steps(data_dir)
    print(f"loaded {len(frames)} burn frames")

    prob = clusters.burn_prob_map(frames)
    stats = clusters.cluster_stats(
        prob,
        frames[-1],
        burn_threshold=published.BURN_THRESHOLD,
        min_cluster_size=published.MIN_CLUSTER_SIZE,
    )

    checks = [
        ("n_clusters", stats["n_clusters"], published.N_CLUSTERS),
        ("largest_cluster_cells", stats["largest_cluster_cells"], published.LARGEST_CLUSTER_CELLS),
        ("mean_cluster_cells", stats["mean_cluster_cells"], published.MEAN_CLUSTER_CELLS),
        ("final_burned_fraction", stats["final_burned_fraction"], published.FINAL_BURNED_FRACTION),
    ]

    print()
    print(f"{'metric':<24}{'computed':>24}{'published':>24}{'delta':>16}")
    all_match = True
    for name, got, want in checks:
        print(f"{name:<24}{got!s:>24}{want!s:>24}{got - want!s:>16}")
        if not np.isclose(got, want, rtol=published.RTOL):
            all_match = False
    print()
    print(f"deltas all zero: {all_match}")

    if not all_match:
        raise SystemExit("computed numbers do not match the published values")


if __name__ == "__main__":
    main()
