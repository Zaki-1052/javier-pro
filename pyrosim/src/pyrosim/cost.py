# pyrosim/src/pyrosim/cost.py
"""Traversal-cost surface for evacuation route finding.

Downstream analysis treats the lattice as a weighted graph and searches for
least-cost evacuation paths. This module turns a :class:`~pyrosim.grid.GridState`
into a per-cell traversal cost: cheap through open, unburned, low-fuel terrain
and expensive through active fire. The surface is a pure function of its inputs
and is guaranteed strictly positive and finite, so it is safe to feed directly
to a Dijkstra-style search.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .grid import BURNED, BURNING, GridState


@dataclass(frozen=True)
class CostParams:
    """Weights composing the traversal-cost surface.

    Parameters
    ----------
    base_cost : float
        Constant floor added to every cell; keeps all costs strictly positive.
    fuel_weight : float
        Cost contributed per unit of remaining fuel (denser fuel is riskier to
        cross).
    burning_cost : float
        Hazard surcharge added to actively burning cells.
    burned_cost : float
        Residual surcharge added to burned-out cells (passable, but not free).
    wind_weight : float
        Cost contributed per unit of local wind speed.
    """

    base_cost: float = 1.0
    fuel_weight: float = 2.0
    burning_cost: float = 50.0
    burned_cost: float = 4.0
    wind_weight: float = 1.5


def build_cost_surface(state: GridState, params: CostParams = CostParams()) -> np.ndarray:
    """Compute the per-cell traversal cost for one grid snapshot.

    The cost of a cell is the sum of four non-negative terms plus a positive
    floor: ``base_cost + fuel_weight * fuel + hazard + wind_weight * wind_speed``,
    where ``hazard`` is ``burning_cost`` on burning cells, ``burned_cost`` on
    burned cells, and zero elsewhere, and ``wind_speed`` is the magnitude of the
    local wind vector.

    Parameters
    ----------
    state : GridState
        The grid snapshot to score.
    params : CostParams, optional
        Cost weights; defaults to :class:`CostParams`.

    Returns
    -------
    numpy.ndarray
        ``float64`` cost surface, same shape as the grid, strictly positive and
        finite.
    """
    fuel = state.fuel.astype(np.float64)
    wind_speed = np.hypot(state.wind_u.astype(np.float64), state.wind_v.astype(np.float64))

    hazard = np.zeros(state.shape, dtype=np.float64)
    hazard[state.burn == BURNING] = params.burning_cost
    hazard[state.burn == BURNED] = params.burned_cost

    return (
        params.base_cost
        + params.fuel_weight * fuel
        + hazard
        + params.wind_weight * wind_speed
    )
