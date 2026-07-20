# pyrosim/src/pyrosim/io.py
"""On-disk format for simulation runs: many small per-timestep files.

A run is a directory holding one ``run.json`` manifest and, under ``steps/``,
four small ``.npy`` arrays per timestep (burn, fuel, wind_u, wind_v). This
mirrors the ergonomics of large chunked scientific datasets while staying tiny,
and it loads lazily one timestep at a time through :class:`SimRun`.

Format decision (deliberate): plain ``.npy``, never ``.npz`` or pickle.
``numpy.savez`` writes a zip archive whose entries embed wall-clock
modification times, so two identical runs would differ byte for byte. ``.npy``
on primitive dtypes has no such non-determinism, and is always loaded with
``allow_pickle=False``. Manifests are serialized with sorted keys, so a given
seed reproduces an entire run directory bit for bit.
"""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Iterable, Iterator

import numpy as np

from .grid import GridState

#: Bumped only on an incompatible change to the on-disk layout.
FORMAT_VERSION = 1

_FIELDS = ("burn", "fuel", "wind_u", "wind_v")


def _step_path(run_dir: Path, timestep: int, field: str) -> Path:
    """Return the file path for one field of one timestep."""
    return run_dir / "steps" / f"t{timestep:04d}_{field}.npy"


def write_run(
    run_dir,
    states: Iterable[GridState],
    *,
    params,
    seed: int,
    extra_manifest: dict | None = None,
) -> Path:
    """Write a simulation run to ``run_dir`` as chunked per-timestep files.

    Parameters
    ----------
    run_dir : path-like
        Target directory. Created if absent; refused if it already exists and is
        non-empty, so a run never silently overwrites another.
    states : iterable of GridState
        The snapshots to store, in order, starting at ``t = 0``. Consumed lazily,
        so a generator from :func:`~pyrosim.spread.simulate` streams straight to
        disk.
    params : dataclass
        Spread parameters recorded in the manifest via
        :func:`dataclasses.asdict`.
    seed : int
        Seed recorded in the manifest for provenance.
    extra_manifest : dict, optional
        Additional key/value pairs merged into the manifest (e.g. analysis
        provenance). Keys override the defaults if they collide.

    Returns
    -------
    pathlib.Path
        The manifest path, ``run_dir / "run.json"``.

    Raises
    ------
    ValueError
        If ``run_dir`` exists and is non-empty, if ``params`` is not a
        dataclass, or if ``states`` is empty.
    """
    run_dir = Path(run_dir)
    if run_dir.exists() and any(run_dir.iterdir()):
        raise ValueError(f"run_dir {run_dir} already exists and is not empty; refusing to overwrite")
    if not is_dataclass(params):
        raise ValueError(f"params must be a dataclass instance, got {type(params)!r}")

    (run_dir / "steps").mkdir(parents=True, exist_ok=True)

    shape: tuple[int, int] | None = None
    n_states = 0
    for timestep, state in enumerate(states):
        if shape is None:
            shape = state.shape
        np.save(_step_path(run_dir, timestep, "burn"), state.burn)
        np.save(_step_path(run_dir, timestep, "fuel"), state.fuel)
        np.save(_step_path(run_dir, timestep, "wind_u"), state.wind_u)
        np.save(_step_path(run_dir, timestep, "wind_v"), state.wind_v)
        n_states += 1

    if shape is None:
        raise ValueError("states is empty; nothing to write")

    manifest = {
        "format_version": FORMAT_VERSION,
        "shape": [int(shape[0]), int(shape[1])],
        "n_steps": n_states - 1,
        "seed": int(seed),
        "params": asdict(params),
    }
    if extra_manifest is not None:
        manifest.update(extra_manifest)

    manifest_path = run_dir / "run.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return manifest_path


class SimRun:
    """Lazy reader over a run directory written by :func:`write_run`.

    Open a run with :meth:`open`, then index timesteps with :meth:`timestep` or
    iterate ``(t, state)`` pairs. Arrays load on demand, one timestep at a time,
    so a long run never has to fit in memory at once.

    Attributes
    ----------
    manifest : dict
        Parsed ``run.json`` contents.
    n_steps : int
        Number of simulation steps; the run stores ``n_steps + 1`` snapshots.
    shape : tuple of int
        Lattice shape ``(height, width)``.
    """

    def __init__(self, run_dir: Path, manifest: dict) -> None:
        self._run_dir = run_dir
        self.manifest = manifest
        self.n_steps = int(manifest["n_steps"])
        self.shape = (int(manifest["shape"][0]), int(manifest["shape"][1]))

    @classmethod
    def open(cls, run_dir) -> "SimRun":
        """Open and validate a run directory.

        Parameters
        ----------
        run_dir : path-like
            Directory previously written by :func:`write_run`.

        Returns
        -------
        SimRun
            A reader positioned over the run.

        Raises
        ------
        FileNotFoundError
            If the manifest is missing or any expected timestep file is absent.
        """
        run_dir = Path(run_dir)
        manifest_path = run_dir / "run.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"no run manifest at {manifest_path}")
        manifest = json.loads(manifest_path.read_text())

        run = cls(run_dir, manifest)
        for timestep in range(run.n_steps + 1):
            for field in _FIELDS:
                path = _step_path(run_dir, timestep, field)
                if not path.is_file():
                    raise FileNotFoundError(
                        f"run at {run_dir} is missing timestep file {path.name} "
                        f"(expected {run.n_steps + 1} timesteps)"
                    )
        return run

    def timestep(self, timestep: int) -> GridState:
        """Load and return the grid snapshot at index ``timestep``.

        Raises
        ------
        IndexError
            If ``timestep`` is outside ``0 .. n_steps``.
        """
        if not 0 <= timestep <= self.n_steps:
            raise IndexError(f"timestep {timestep} out of range 0..{self.n_steps}")
        return GridState(
            burn=self._load(timestep, "burn"),
            fuel=self._load(timestep, "fuel"),
            wind_u=self._load(timestep, "wind_u"),
            wind_v=self._load(timestep, "wind_v"),
        )

    def _load(self, timestep: int, field: str) -> np.ndarray:
        """Load one field array for one timestep, without pickle."""
        return np.load(_step_path(self._run_dir, timestep, field), allow_pickle=False)

    def __iter__(self) -> Iterator[tuple[int, GridState]]:
        """Yield ``(timestep, GridState)`` pairs in order."""
        for timestep in range(len(self)):
            yield timestep, self.timestep(timestep)

    def __len__(self) -> int:
        """Return the number of stored snapshots (``n_steps + 1``)."""
        return self.n_steps + 1
