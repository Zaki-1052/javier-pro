# pyrosim/tests/test_cost.py
"""Tests for the traversal-cost surface: positivity, hazard ordering, purity."""

from __future__ import annotations

import numpy as np

from pyrosim.cost import CostParams, build_cost_surface
from pyrosim.grid import BURNING, UNBURNED, GridState, make_initial_state
from pyrosim.spread import SpreadParams, simulate


def _mid_run_state(seed=0):
    rng = np.random.default_rng(seed)
    initial = make_initial_state((32, 32), n_ignitions=3, rng=rng)
    states = list(simulate(initial, 12, SpreadParams(), rng))
    return states[-1]


def test_cost_surface_is_strictly_positive_and_finite():
    surface = build_cost_surface(_mid_run_state())
    assert surface.dtype == np.float64
    assert np.all(surface > 0.0)
    assert np.all(np.isfinite(surface))


def test_cost_surface_is_pure():
    state = _mid_run_state()
    first = build_cost_surface(state)
    second = build_cost_surface(state)
    assert np.array_equal(first, second)


def test_burning_cell_costs_more_than_unburned():
    shape = (3, 3)
    fields = dict(
        burn=np.full(shape, UNBURNED, dtype=np.int8),
        fuel=np.full(shape, 0.5, dtype=np.float32),
        wind_u=np.zeros(shape, dtype=np.float32),
        wind_v=np.zeros(shape, dtype=np.float32),
    )
    fields["burn"][1, 1] = BURNING
    surface = build_cost_surface(GridState(**fields))
    assert surface[1, 1] > surface[0, 0]


def test_cost_params_weights_apply():
    shape = (2, 2)
    state = GridState(
        burn=np.full(shape, UNBURNED, dtype=np.int8),
        fuel=np.zeros(shape, dtype=np.float32),
        wind_u=np.zeros(shape, dtype=np.float32),
        wind_v=np.zeros(shape, dtype=np.float32),
    )
    surface = build_cost_surface(state, CostParams(base_cost=2.5))
    assert np.allclose(surface, 2.5)
