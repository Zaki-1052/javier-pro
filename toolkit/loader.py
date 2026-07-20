# toolkit/loader.py — the one place a run is read off disk
"""Load simulation output from a run directory.

Before the split this loader existed three times over — once in ``fire_stats``,
once in each analysis notebook — and the copies had drifted apart (different burn
thresholds baked in, some clipping the burn codes and some not). There is now a
single loader, and every consumer calls it.

Two entry points, one for each shape the analysis needs:

- :func:`load_run_steps` returns just the burn frames, in timestep order, for the
  burn-cluster statistics.
- :func:`load_state` rebuilds one full :class:`pyrosim.GridState` (burn, fuel,
  wind) for the route-cost surface.

The run directory is always an explicit argument. Nothing here reads an
environment variable or reaches for a default path: callers resolve the location
and pass it in, so the same code runs against any run from any checkout.
"""

from __future__ import annotations

import glob
import os

import numpy as np

from pyrosim import GridState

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


def load_state(data_dir, timestep: int) -> GridState:
    """Rebuild the full grid state at one timestep as a :class:`pyrosim.GridState`.

    Loads the four per-cell fields stored for the timestep (burn, fuel, and the
    two wind components) and hands back the same ``GridState`` container the
    simulator produces, so the cost-surface builder can be fed straight from disk.

    Parameters
    ----------
    data_dir : path-like
        A run directory written by ``pyrosim``.
    timestep : int
        Index of the snapshot to load.

    Returns
    -------
    pyrosim.GridState
        The reconstructed snapshot.
    """
    steps = _steps_dir(data_dir)
    burn = np.load(os.path.join(steps, f"t{timestep:04d}_burn.npy"))
    fuel = np.load(os.path.join(steps, f"t{timestep:04d}_fuel.npy"))
    wind_u = np.load(os.path.join(steps, f"t{timestep:04d}_wind_u.npy"))
    wind_v = np.load(os.path.join(steps, f"t{timestep:04d}_wind_v.npy"))
    return GridState(burn=burn, fuel=fuel, wind_u=wind_u, wind_v=wind_v)
