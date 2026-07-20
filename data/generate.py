# data/generate.py
"""Regenerate the simulation output the paper's analysis runs on.

Runs the canonical Emberline wildfire simulation and writes it to disk as a
chunked per-timestep run directory (the same format the analysis pipeline
loads). Every parameter below the CLI is a fixed module constant: the run is
fully seeded, so two invocations with the same ``--out`` layout produce
byte-identical output. Nothing here reads the wall clock or draws unseeded
randomness.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from pyrosim import (
    UNBURNED,
    SimRun,
    SpreadParams,
    make_initial_state,
    simulate,
    write_run,
)

# --- Canonical run configuration (frozen; the paper's numbers derive from these) ---
SEED = 20260717
SHAPE = (192, 192)
N_STEPS = 100
N_IGNITIONS = 3


def _parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Regenerate the canonical Emberline simulation output.",
    )
    parser.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="Output run directory to create. Must not already exist and be non-empty.",
    )
    return parser.parse_args(argv)


def _prepare_out_dir(out: Path) -> None:
    """Create ``out`` (with parents), refusing a non-empty existing directory."""
    if out.exists():
        if not out.is_dir():
            raise SystemExit(f"error: --out {out} exists and is not a directory")
        if any(out.iterdir()):
            raise SystemExit(
                f"error: --out {out} already exists and is not empty; "
                f"choose a fresh directory so a run never overwrites another"
            )
    out.mkdir(parents=True, exist_ok=True)


def _summarize(out: Path) -> None:
    """Print a short deterministic summary of the run just written."""
    run = SimRun.open(out)
    final = run.timestep(run.n_steps)
    burned_fraction = float(np.count_nonzero(final.burn != UNBURNED) / final.burn.size)

    files = [p for p in out.rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in files)

    print(
        f"wrote run to {out}\n"
        f"  grid {run.shape[0]}x{run.shape[1]}, {run.n_steps} steps "
        f"({len(run)} stored states)\n"
        f"  final burned fraction: {burned_fraction:.6f}\n"
        f"  files: {len(files)}\n"
        f"  total size: {total_bytes / 1e6:.2f} MB"
    )


def main(argv=None) -> None:
    args = _parse_args(argv)
    out = Path(args.out)
    _prepare_out_dir(out)

    rng = np.random.default_rng(SEED)
    initial = make_initial_state(SHAPE, n_ignitions=N_IGNITIONS, rng=rng)
    params = SpreadParams()
    states = simulate(initial, n_steps=N_STEPS, params=params, rng=rng)
    write_run(out, states, params=params, seed=SEED)

    _summarize(out)


if __name__ == "__main__":
    main()
