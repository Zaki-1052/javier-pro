# tests/conftest.py — shared setup for the Emberline regression suite.
"""Test configuration: import path + the run-directory fixture.

The regression tests pin the numbers the *working* util-script pipeline produces.
To do that honestly they import the real compute functions out of
``analysis/utils/fire_stats.py`` (and the canonical values from ``published.py``
that lives beside it) rather than copying code or numbers. Two things make that
possible from here:

1. ``analysis/utils`` goes on ``sys.path`` below, so ``import fire_stats`` and
   ``import published`` resolve to the actual pipeline code.
2. The ``run_dir`` fixture locates the generated simulation output the numbers
   are pinned against, read from the ``EMBERLINE_DATA`` environment variable.
"""

import os
import sys
from pathlib import Path

import pytest

# The repo root is two levels up from this file (tests/conftest.py -> repo root).
# analysis/utils holds fire_stats.py and published.py; put it on sys.path so the
# suite imports the same code the pipeline runs, not a second copy that could drift.
REPO_ROOT = Path(__file__).resolve().parents[1]
UTILS_DIR = REPO_ROOT / "analysis" / "utils"
sys.path.insert(0, str(UTILS_DIR))


# The instruction printed on a misconfigured run: the exact two commands that fix it.
_SETUP_HINT = (
    "    python data/generate.py --out data/out\n"
    '    export EMBERLINE_DATA="$PWD/data/out"\n'
    "\n"
    "then re-run the suite."
)


@pytest.fixture(scope="session")
def run_dir():
    """Path to the simulation run the regression numbers are pinned against.

    Read from ``EMBERLINE_DATA``. An unset variable or a missing directory is a
    hard, explained failure — never a skip and never a fallback. A regression
    suite that skips when it cannot find its data reports green while pinning
    nothing, which is worse than useless: the whole point of the suite is that
    green means the numbers still hold.
    """
    raw = os.environ.get("EMBERLINE_DATA")
    if not raw:
        pytest.fail(
            "EMBERLINE_DATA is not set, so the regression suite cannot find the\n"
            "simulation run whose numbers it pins (analysis/utils/published.py).\n"
            "Generate the run and point the suite at it:\n"
            "\n"
            f"{_SETUP_HINT}",
            pytrace=False,
        )
    run = Path(raw)
    if not run.is_dir():
        pytest.fail(
            f"EMBERLINE_DATA points at {run!s}, which is not an existing directory.\n"
            "Generate the run and export the path to it:\n"
            "\n"
            f"{_SETUP_HINT}",
            pytrace=False,
        )
    return run
