# pyrosim/src/pyrosim/cli.py
"""Console entry points: ``pyrosim-simulate`` and ``pyrosim-analyze``.

``pyrosim-simulate`` runs the spread model and writes a run directory;
``pyrosim-analyze`` runs analysis stages over an existing run. Both are thin
wrappers over the library API so scripted invocations stay reproducible and
self-documenting via ``--help``.
"""

from __future__ import annotations

import argparse
from typing import Sequence

import numpy as np

from .grid import BURNING, UNBURNED, make_initial_state
from .io import write_run
from .pipeline import run_pipeline
from .spread import SpreadParams, simulate
from .stages import BUILTIN

_ANALYZE_EPILOG = (
    "To add a custom analysis, implement the AnalysisStage protocol "
    "(pyrosim.pipeline.AnalysisStage) and pass it to run_pipeline -- do not "
    "re-implement run loading, timestep iteration, or result writing."
)


def _build_simulate_parser() -> argparse.ArgumentParser:
    """Construct the argument parser for ``pyrosim-simulate``."""
    parser = argparse.ArgumentParser(
        prog="pyrosim-simulate",
        description="Run the wildfire spread model and write a run directory.",
    )
    parser.add_argument("--out", required=True, help="output run directory (must be empty or new)")
    parser.add_argument("--seed", required=True, type=int, help="random seed (the sole randomness source)")
    parser.add_argument(
        "--shape", nargs=2, type=int, default=[192, 192], metavar=("H", "W"), help="lattice shape"
    )
    parser.add_argument("--steps", type=int, default=120, help="number of simulation steps")
    parser.add_argument("--n-ignitions", type=int, default=3, help="number of ignition points")
    parser.add_argument("--p-base", type=float, default=None, help="override SpreadParams.p_base")
    parser.add_argument(
        "--wind-coupling", type=float, default=None, help="override SpreadParams.wind_coupling"
    )
    return parser


def simulate_main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``pyrosim-simulate`` console script."""
    args = _build_simulate_parser().parse_args(argv)

    overrides = {}
    if args.p_base is not None:
        overrides["p_base"] = args.p_base
    if args.wind_coupling is not None:
        overrides["wind_coupling"] = args.wind_coupling
    params = SpreadParams(**overrides)

    rng = np.random.default_rng(args.seed)
    initial = make_initial_state(
        (args.shape[0], args.shape[1]), n_ignitions=args.n_ignitions, rng=rng
    )
    states = list(simulate(initial, args.steps, params, rng))
    write_run(args.out, states, params=params, seed=args.seed)

    final = states[-1]
    burned_fraction = float(np.count_nonzero(final.burn != UNBURNED)) / (
        final.shape[0] * final.shape[1]
    )
    peak_burning = max(int(np.count_nonzero(state.burn == BURNING)) for state in states)
    print(
        f"Simulated a {final.shape[0]}x{final.shape[1]} lattice for {args.steps} steps "
        f"from {args.n_ignitions} ignition(s) with seed {args.seed}. "
        f"Final burned fraction {burned_fraction:.3f}; peak {peak_burning} cells burning at once. "
        f"Wrote {len(states)} timesteps to {args.out}."
    )
    return 0


def _build_analyze_parser() -> argparse.ArgumentParser:
    """Construct the argument parser for ``pyrosim-analyze``."""
    parser = argparse.ArgumentParser(
        prog="pyrosim-analyze",
        description="Run analysis stages over an existing pyrosim run.",
        epilog=_ANALYZE_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("run_dir", help="run directory produced by pyrosim-simulate")
    parser.add_argument("--out", required=True, help="output directory for stage results")
    parser.add_argument(
        "--stages",
        nargs="+",
        default=["burned_area"],
        metavar="NAME",
        help=f"analysis stages to run (default: burned_area); choices: {sorted(BUILTIN)}",
    )
    return parser


def analyze_main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``pyrosim-analyze`` console script."""
    parser = _build_analyze_parser()
    args = parser.parse_args(argv)

    stages = []
    for name in args.stages:
        if name not in BUILTIN:
            parser.error(f"unknown stage {name!r}; valid stages: {sorted(BUILTIN)}")
        stages.append(BUILTIN[name]())

    results = run_pipeline(args.run_dir, stages, args.out)

    print(f"Analyzed {args.run_dir}; wrote results to {args.out}.")
    for name, result in results.items():
        print(f"  [{name}] {result}")
    return 0
