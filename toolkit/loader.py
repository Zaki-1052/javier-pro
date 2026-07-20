# toolkit/loader.py — read burn frames off disk for the frozen paper path
"""Load burn frames from a run directory, for the paper-side reproduction.

Before the split this loader existed three times over — once in ``fire_stats``,
once in each analysis notebook — and the copies had drifted apart (different burn
thresholds baked in, some clipping the burn codes and some not). The split
collapsed them to one :func:`load_run_steps`, and every burn-frame consumer calls
it.

What it loads and who still needs it: :func:`load_run_steps` returns just the burn
frames, in timestep order, for the burn-cluster statistics. The frozen paper path
uses it — ``paper/run_stats.py``, ``paper/reproduce.ipynb``, and the regression
suite that pins Table 2. The toolkit's own stages no longer touch this module:
once the route finder was wired through ``pyrosim.run_pipeline`` (M5), it reads
whole grid states through :class:`pyrosim.SimRun` instead, and the per-timestep
``load_state`` helper that used to serve it was removed as dead code. What remains
here is deliberately the paper side's small, self-contained frame reader.

The run directory is always an explicit argument. Nothing here reads an
environment variable or reaches for a default path: callers resolve the location
and pass it in, so the same code runs against any run from any checkout.
"""

from __future__ import annotations

import glob
import os

import numpy as np

# Burn-state codes are {UNBURNED=0, BURNING=1, BURNED=2}; a stored frame should
# only ever hold those three values. Clipping guards against the occasional
# malformed dump without changing valid data.
_BURN_CODE_MIN = 0
_BURN_CODE_MAX = 2


def _steps_dir(data_dir) -> str:
    """Return the ``steps/`` sub-directory of a run directory."""
    return os.path.join(str(data_dir), "steps")


def load_run_steps(data_dir) -> list[np.ndarray]:
    """Load every burn frame from a run directory, in timestep order.

    Parameters
    ----------
    data_dir : path-like
        A run directory written by ``pyrosim`` (holds ``steps/t*_burn.npy``).

    Returns
    -------
    list of numpy.ndarray
        One burn-code frame per stored timestep, clipped to the valid code
        range, ordered by timestep.

    Raises
    ------
    FileNotFoundError
        If the directory holds no burn frames. A load failure on an individual
        frame is not caught here: a corrupt or missing file must surface, not be
        skipped past into a silently smaller run.
    """
    pattern = os.path.join(_steps_dir(data_dir), "t*_burn.npy")
    paths = sorted(glob.glob(pattern))
    if not paths:
        raise FileNotFoundError(
            f"no burn frames found under {data_dir!s} "
            "(expected files matching steps/t*_burn.npy)"
        )

    frames = []
    for path in paths:
        frame = np.load(path)
        frames.append(np.clip(frame, _BURN_CODE_MIN, _BURN_CODE_MAX))
    return frames
