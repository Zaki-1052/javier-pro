# pyrosim/tests/test_grid.py
"""Tests for grid state validation and initial-condition construction."""

from __future__ import annotations

import numpy as np
import pytest

from pyrosim.grid import (
    BURNED,
    BURNING,
    UNBURNED,
    GridState,
    make_initial_state,
)


def test_burn_state_constants_are_stable():
    assert (UNBURNED, BURNING, BURNED) == (0, 1, 2)


def _valid_fields(shape=(4, 5)):
    return dict(
        burn=np.zeros(shape, dtype=np.int8),
        fuel=np.ones(shape, dtype=np.float32),
        wind_u=np.zeros(shape, dtype=np.float32),
        wind_v=np.zeros(shape, dtype=np.float32),
    )


def test_gridstate_accepts_matching_fields():
    state = GridState(**_valid_fields())
    assert state.shape == (4, 5)


def test_gridstate_rejects_shape_mismatch():
    fields = _valid_fields()
    fields["fuel"] = np.ones((4, 6), dtype=np.float32)
    with pytest.raises(ValueError, match="share one shape"):
        GridState(**fields)


def test_gridstate_rejects_wrong_burn_dtype():
    fields = _valid_fields()
    fields["burn"] = np.zeros((4, 5), dtype=np.int16)
    with pytest.raises(ValueError, match="burn must be int8"):
        GridState(**fields)


def test_gridstate_rejects_wrong_fuel_dtype():
    fields = _valid_fields()
    fields["fuel"] = np.ones((4, 5), dtype=np.float64)
    with pytest.raises(ValueError, match="fuel must be float32"):
        GridState(**fields)


def test_gridstate_rejects_non_2d():
    fields = _valid_fields()
    fields["burn"] = np.zeros((4, 5, 2), dtype=np.int8)
    with pytest.raises(ValueError, match="must be 2-D"):
        GridState(**fields)


def test_make_initial_state_dtypes_and_shape():
    rng = np.random.default_rng(0)
    state = make_initial_state((32, 40), n_ignitions=3, rng=rng)
    assert state.shape == (32, 40)
    assert state.burn.dtype == np.int8
    assert state.fuel.dtype == np.float32
    assert state.wind_u.dtype == np.float32
    assert state.wind_v.dtype == np.float32


def test_make_initial_state_fuel_within_range():
    rng = np.random.default_rng(1)
    state = make_initial_state((32, 32), n_ignitions=2, rng=rng, fuel_range=(0.4, 1.0))
    assert state.fuel.min() >= np.float32(0.4)
    assert state.fuel.max() <= np.float32(1.0)


def test_make_initial_state_ignition_count():
    rng = np.random.default_rng(2)
    state = make_initial_state((32, 32), n_ignitions=5, rng=rng)
    assert int(np.count_nonzero(state.burn == BURNING)) == 5


def test_make_initial_state_is_deterministic():
    a = make_initial_state((24, 24), n_ignitions=3, rng=np.random.default_rng(7))
    b = make_initial_state((24, 24), n_ignitions=3, rng=np.random.default_rng(7))
    assert np.array_equal(a.burn, b.burn)
    assert np.array_equal(a.fuel, b.fuel)
    assert np.array_equal(a.wind_u, b.wind_u)
    assert np.array_equal(a.wind_v, b.wind_v)


def test_make_initial_state_rejects_bad_ignition_count():
    rng = np.random.default_rng(3)
    with pytest.raises(ValueError, match="at least 1"):
        make_initial_state((16, 16), n_ignitions=0, rng=rng)


def test_make_initial_state_rejects_too_many_ignitions():
    rng = np.random.default_rng(4)
    with pytest.raises(ValueError, match="exceeds"):
        make_initial_state((6, 6), n_ignitions=10_000, rng=rng)


def test_make_initial_state_rejects_bad_fuel_range():
    rng = np.random.default_rng(5)
    with pytest.raises(ValueError, match="fuel_range"):
        make_initial_state((16, 16), n_ignitions=1, rng=rng, fuel_range=(1.0, 0.4))
