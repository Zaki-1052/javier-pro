# pyrosim/tests/test_pipeline.py
"""Tests for the analysis-stage protocol and the run-pipeline orchestrator."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from pyrosim.grid import make_initial_state
from pyrosim.io import SimRun, write_run
from pyrosim.pipeline import run_pipeline
from pyrosim.spread import SpreadParams, simulate
from pyrosim.stages import BurnedAreaStage


def _write_tiny_run(tmp_path) -> Path:
    rng = np.random.default_rng(0)
    initial = make_initial_state((16, 16), n_ignitions=2, rng=rng)
    states = list(simulate(initial, 6, SpreadParams(), rng))
    run_dir = tmp_path / "run"
    write_run(run_dir, states, params=SpreadParams(), seed=0)
    return run_dir


def test_burned_area_stage_returns_documented_keys(tmp_path):
    run_dir = _write_tiny_run(tmp_path)
    out_dir = tmp_path / "out"
    results = run_pipeline(run_dir, [BurnedAreaStage()], out_dir)

    result = results["burned_area"]
    assert set(result) == {"final_burned_fraction", "peak_burning_cells", "n_timesteps"}
    assert result["n_timesteps"] == 7
    assert 0.0 <= result["final_burned_fraction"] <= 1.0
    assert isinstance(result["peak_burning_cells"], int)


def test_burned_area_stage_writes_json_and_series(tmp_path):
    run_dir = _write_tiny_run(tmp_path)
    out_dir = tmp_path / "out"
    run_pipeline(run_dir, [BurnedAreaStage()], out_dir)

    assert (out_dir / "burned_area.json").is_file()
    assert (out_dir / "burned_area_series.npy").is_file()

    written = json.loads((out_dir / "burned_area.json").read_text())
    assert written["n_timesteps"] == 7

    series = np.load(out_dir / "burned_area_series.npy", allow_pickle=False)
    assert series.shape == (7, 2)


def test_duplicate_stage_names_rejected(tmp_path):
    run_dir = _write_tiny_run(tmp_path)
    out_dir = tmp_path / "out"
    with pytest.raises(ValueError, match="duplicate stage names"):
        run_pipeline(run_dir, [BurnedAreaStage(), BurnedAreaStage()], out_dir)


class _ExplodingStage:
    name = "boom"

    def run(self, sim: SimRun, out_dir: Path) -> dict:
        raise RuntimeError("stage failed on purpose")


def test_stage_exception_propagates_unwrapped(tmp_path):
    run_dir = _write_tiny_run(tmp_path)
    out_dir = tmp_path / "out"
    with pytest.raises(RuntimeError, match="stage failed on purpose"):
        run_pipeline(run_dir, [_ExplodingStage()], out_dir)


def test_run_pipeline_rejects_bad_run_dir(tmp_path):
    with pytest.raises(FileNotFoundError):
        run_pipeline(tmp_path / "nope", [BurnedAreaStage()], tmp_path / "out")
