# pyrosim/src/pyrosim/__init__.py
"""pyrosim -- lattice wildfire spread simulation and evacuation-cost analysis.

Public API, grouped by module:

- :mod:`pyrosim.grid` -- :class:`GridState`, :func:`make_initial_state`, and the
  burn-state constants :data:`UNBURNED`, :data:`BURNING`, :data:`BURNED`.
- :mod:`pyrosim.spread` -- :class:`SpreadParams` and :func:`simulate`.
- :mod:`pyrosim.io` -- :func:`write_run` and :class:`SimRun`.
- :mod:`pyrosim.cost` -- :class:`CostParams` and :func:`build_cost_surface`.
- :mod:`pyrosim.pipeline` -- the extension seam: :class:`AnalysisStage` and
  :func:`run_pipeline`.
- :mod:`pyrosim.stages` -- :class:`BurnedAreaStage` and the :data:`BUILTIN`
  stage registry.

To add a custom analysis, implement :class:`AnalysisStage` and pass it to
:func:`run_pipeline` -- do not re-implement run loading, timestep iteration, or
result writing.
"""

from __future__ import annotations

from .cost import CostParams, build_cost_surface
from .grid import BURNED, BURNING, UNBURNED, GridState, make_initial_state
from .io import SimRun, write_run
from .pipeline import AnalysisStage, run_pipeline
from .spread import SpreadParams, simulate
from .stages import BUILTIN, BurnedAreaStage

__version__ = "1.4.2"

__all__ = [
    "__version__",
    "UNBURNED",
    "BURNING",
    "BURNED",
    "GridState",
    "make_initial_state",
    "SpreadParams",
    "simulate",
    "write_run",
    "SimRun",
    "CostParams",
    "build_cost_surface",
    "AnalysisStage",
    "run_pipeline",
    "BurnedAreaStage",
    "BUILTIN",
]
