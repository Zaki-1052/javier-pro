# pyrosim/tests/test_io.py
"""Tests for the chunked run format: round-trip fidelity and determinism."""

from __future__ import annotations

import hashlib

import numpy as np
import pytest

from pyrosim.grid import make_initial_state
from pyrosim.io import SimRun, write_run
from pyrosim.spread import SpreadParams, simulate


def _simulate(seed, shape=(16, 16), steps=8):
    rng = np.random.default_rng(seed)
    initial = make_initial_state(shape, n_ignitions=2, rng=rng)
    return list(simulate(initial, steps, SpreadParams(), rng))


def _hash_dir(run_dir):
    digests = {}
    for path in sorted(run_dir.rglob("*")):
        if path.is_file():
            digests[str(path.relative_to(run_dir))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def test_write_open_round_trip_is_exact(tmp_path):
    states = _simulate(0)
    run_dir = tmp_path / "run"
    write_run(run_dir, states, params=SpreadParams(), seed=0)

    reopened = SimRun.open(run_dir)
    assert len(reopened) == len(states)
    assert reopened.n_steps == len(states) - 1
    assert reopened.shape == states[0].shape
    for timestep, loaded in reopened:
        original = states[timestep]
        assert np.array_equal(loaded.burn, original.burn)
        assert np.array_equal(loaded.fuel, original.fuel)
        assert np.array_equal(loaded.wind_u, original.wind_u)
        assert np.array_equal(loaded.wind_v, original.wind_v)
        assert loaded.burn.dtype == np.int8
        assert loaded.fuel.dtype == np.float32


def test_double_write_same_seed_is_byte_identical(tmp_path):
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"
    write_run(dir_a, _simulate(42), params=SpreadParams(), seed=42)
    write_run(dir_b, _simulate(42), params=SpreadParams(), seed=42)
    assert _hash_dir(dir_a) == _hash_dir(dir_b)


def test_non_empty_target_dir_refused(tmp_path):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "stray.txt").write_text("occupied")
    with pytest.raises(ValueError, match="not empty"):
        write_run(run_dir, _simulate(0), params=SpreadParams(), seed=0)


def test_open_missing_manifest_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="manifest"):
        SimRun.open(tmp_path / "does_not_exist")


def test_open_missing_timestep_file_raises(tmp_path):
    run_dir = tmp_path / "run"
    write_run(run_dir, _simulate(0, steps=5), params=SpreadParams(), seed=0)
    next(iter((run_dir / "steps").glob("t0003_*.npy"))).unlink()
    with pytest.raises(FileNotFoundError, match="missing timestep"):
        SimRun.open(run_dir)


def test_manifest_records_params_and_seed(tmp_path):
    run_dir = tmp_path / "run"
    write_run(run_dir, _simulate(3), params=SpreadParams(), seed=3)
    manifest = SimRun.open(run_dir).manifest
    assert manifest["seed"] == 3
    assert manifest["format_version"] == 1
    assert manifest["params"]["p_base"] == pytest.approx(0.28)


def test_timestep_out_of_range_raises(tmp_path):
    run_dir = tmp_path / "run"
    write_run(run_dir, _simulate(0, steps=5), params=SpreadParams(), seed=0)
    run = SimRun.open(run_dir)
    with pytest.raises(IndexError):
        run.timestep(len(run))
