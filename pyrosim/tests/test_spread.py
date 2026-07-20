# pyrosim/tests/test_spread.py
"""Tests for the fire-spread dynamics: determinism and physical monotonicity."""

from __future__ import annotations

import numpy as np
import pytest

from pyrosim.grid import BURNED, BURNING, UNBURNED, make_initial_state
from pyrosim.spread import SpreadParams, simulate


def _run(seed, shape=(24, 24), steps=15, n_ignitions=3):
    rng = np.random.default_rng(seed)
    initial = make_initial_state(shape, n_ignitions=n_ignitions, rng=rng)
    return list(simulate(initial, steps, SpreadParams(), rng))


def test_simulate_yields_n_steps_plus_one_states():
    states = _run(0, steps=15)
    assert len(states) == 16


def test_same_seed_reproduces_every_step():
    a = _run(11)
    b = _run(11)
    assert len(a) == len(b)
    for sa, sb in zip(a, b):
        assert np.array_equal(sa.burn, sb.burn)
        assert np.array_equal(sa.fuel, sb.fuel)
        assert np.array_equal(sa.wind_u, sb.wind_u)
        assert np.array_equal(sa.wind_v, sb.wind_v)


def test_different_seed_differs_somewhere():
    a = _run(11)
    b = _run(12)
    assert not np.array_equal(a[-1].burn, b[-1].burn)


def test_initial_state_not_mutated():
    rng = np.random.default_rng(3)
    initial = make_initial_state((24, 24), n_ignitions=3, rng=rng)
    burn_before = initial.burn.copy()
    fuel_before = initial.fuel.copy()
    list(simulate(initial, 10, SpreadParams(), rng))
    assert np.array_equal(initial.burn, burn_before)
    assert np.array_equal(initial.fuel, fuel_before)


def test_fuel_is_monotonically_non_increasing():
    states = _run(5, steps=20)
    for earlier, later in zip(states, states[1:]):
        assert np.all(later.fuel <= earlier.fuel + np.float32(1e-6))


def test_burn_state_only_advances():
    states = _run(6, steps=20)
    for earlier, later in zip(states, states[1:]):
        assert np.all(later.burn >= earlier.burn)


def test_burn_states_stay_in_valid_set():
    states = _run(7, steps=20)
    for state in states:
        assert np.all(np.isin(state.burn, (UNBURNED, BURNING, BURNED)))


def test_negative_steps_rejected():
    rng = np.random.default_rng(0)
    initial = make_initial_state((16, 16), n_ignitions=1, rng=rng)
    with pytest.raises(ValueError, match="non-negative"):
        list(simulate(initial, -1, SpreadParams(), rng))
