# tests/conftest.py — shared setup for the Emberline regression suite.
"""Test configuration: import path + the run-directory fixture.

The regression tests pin the numbers the analysis pipeline produces. To do that
honestly they import the real compute functions out of ``toolkit/`` (and the
canonical values from ``paper/published.py``) rather than copying code or numbers.
Two things make that possible from here:

1. The repo root goes on ``sys.path`` below, so ``from toolkit import ...`` and
   ``from paper import published`` resolve to the actual pipeline code. Before the
   toolkit is packaged (a later milestone), a path insert is the honest way to
   import it; ``toolkit`` and ``paper`` are plain directories, imported as
   namespace packages with no ``__init__.py`` to maintain.
2. The ``run_dir`` fixture locates the generated simulation output the numbers
   are pinned against, read from the ``EMBERLINE_DATA`` environment variable.
"""

import os
import sys
from pathlib import Path

import pytest

# The repo root is one level up from this file (tests/conftest.py -> repo root).
# It holds toolkit/ and paper/; put it on sys.path so the suite imports the same
# code the pipeline runs, not a second copy that could drift.
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))


def pytest_addoption(parser):
    """Register --run-slow: opt in to the full route sweep (deselected by default)."""
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help=(
            "run tests marked `slow` (the full evacuation-route sweep, ~15-25 s). "
            "Deselected by default; opting in is part of the M6 definition-of-done "
            "proof and of scratch verification."
        ),
    )


def pytest_configure(config):
    """Register the `slow` marker so it is a declared, not an ad-hoc, mark."""
    config.addinivalue_line(
        "markers",
        "slow: full evacuation-route sweep (~15-25 s); deselected unless --run-slow is given.",
    )


def pytest_collection_modifyitems(config, items):
    """Deselect `slow`-marked tests unless --run-slow is passed.

    Deselection, not skipping, on purpose. A skipped test still counts toward a
    green run and can read as "passing"; a deselected test is removed from the run
    and shown in its own `deselected` count, so the default suite is honestly
    smaller and the full-sweep proof is a visible opt-in rather than a silent skip
    dressed up as green. `pytest --run-slow` flips every one back in.
    """
    if config.getoption("--run-slow"):
        return
    selected = []
    deselected = []
    for item in items:
        if item.get_closest_marker("slow") is not None:
            deselected.append(item)
        else:
            selected.append(item)
    if deselected:
        config.hook.pytest_deselected(items=deselected)
        items[:] = selected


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
            "simulation run whose numbers it pins (paper/published.py).\n"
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
