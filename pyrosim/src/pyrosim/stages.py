# pyrosim/src/pyrosim/stages.py
"""Built-in analysis stages.

Ships one stage, :class:`BurnedAreaStage`, which both produces a genuinely
useful burned-area time series and serves as the reference implementation of the
:class:`~pyrosim.pipeline.AnalysisStage` protocol for anyone writing their own.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .grid import BURNED, BURNING
from .io import SimRun


class BurnedAreaStage:
    """Summarize how much of the lattice burns over a run.

    Iterates the run once, counting burning and burned cells at every timestep.
    Writes the raw counts to ``burned_area_series.npy`` (shape ``(T, 2)``: column
    0 burning, column 1 burned) and returns headline scalars.

    Attributes
    ----------
    name : str
        Stage name, ``"burned_area"``.
    """

    name = "burned_area"

    def run(self, sim: SimRun, out_dir: Path) -> dict:
        """Compute burned-area statistics for ``sim``.

        Parameters
        ----------
        sim : SimRun
            The opened run to analyse.
        out_dir : pathlib.Path
            Directory the series file is written into.

        Returns
        -------
        dict
            Keys ``final_burned_fraction`` (fraction of cells that have ignited
            by the last timestep), ``peak_burning_cells`` (largest simultaneous
            burning count), and ``n_timesteps`` (number of snapshots).
        """
        height, width = sim.shape
        total_cells = height * width

        series = np.zeros((len(sim), 2), dtype=np.int64)
        for timestep, state in sim:
            series[timestep, 0] = int(np.count_nonzero(state.burn == BURNING))
            series[timestep, 1] = int(np.count_nonzero(state.burn == BURNED))

        np.save(out_dir / "burned_area_series.npy", series)

        final_affected = int(series[-1, 0] + series[-1, 1])
        return {
            "final_burned_fraction": final_affected / total_cells,
            "peak_burning_cells": int(series[:, 0].max()),
            "n_timesteps": len(sim),
        }


#: Registry of built-in stages, keyed by name, for CLI resolution.
BUILTIN: dict[str, type] = {BurnedAreaStage.name: BurnedAreaStage}
