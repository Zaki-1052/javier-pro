# toolkit/cli.py — the toolkit's command-line runner
"""Command-line entry point for the Emberline analysis toolkit.

One argparse runner selects analysis stages and drives them over a ``pyrosim``
run. The stages — burn-cluster statistics, evacuation routes, the paper's figures
— are ``pyrosim.AnalysisStage`` implementations, and the runner executes them
through ``pyrosim.run_pipeline``. It re-implements no orchestration of its own:
the package opens and validates the run, runs the stages in order, and writes each
stage's result to ``<name>.json``. That is the milestone's lesson — the toolkit is
a citizen of the package, not a side-script around it.

Three design commitments:

- **Every knob is a flag, no magic numbers.** The burn threshold, minimum cluster
  size, evaluation step, source count, seed, and worker count are all arguments
  with the published values as defaults — nothing is baked into the compute.
- **Fail fast at the boundary.** Bad arguments and unusable inputs abort with one
  clear sentence and a nonzero exit *before* any work starts; ``--data`` is
  validated by opening it as a ``pyrosim.SimRun`` (a missing manifest or missing
  timestep file raises here, not mid-run).
- **Versioned outputs, never overwritten.** Each run writes into its own ``--out``
  directory, which the runner refuses to reuse if it is not empty, and drops an
  ``invocation.json`` receipt of exactly which arguments produced the results.

Stages are opt-in (``--clusters`` / ``--routes`` / ``--figs``); at least one is
required. Once ``pip install -e ./toolkit`` has run, invoke the console script
from anywhere::

    emberline --data data/out --out results/run01 --clusters

or, from the repo root without installing, the module form::

    python -m toolkit.cli --data data/out --out results/run01 --clusters

Output layout under ``--out``: ``clusters.json`` (cluster stats), ``routes.json``
plus ``route_costs.npy`` (route metrics and the raw sweep matrix), ``figs.json``
plus ``figs/*.png`` (figures), and always ``invocation.json``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyrosim import SimRun, run_pipeline

from toolkit import clusters, routes


def _positive_int(text: str) -> int:
    """An argparse ``type`` for an integer that must be at least 1."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected an integer, got {text!r}")
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be >= 1, got {value}")
    return value


def _build_parser() -> argparse.ArgumentParser:
    """Construct the runner's argument parser (defaults are the published values)."""
    parser = argparse.ArgumentParser(
        prog="emberline",
        description=(
            "Run the Emberline burn-cluster and evacuation-route analysis over a "
            "pyrosim run, writing structured, versioned outputs."
        ),
    )

    parser.add_argument(
        "--data",
        required=True,
        metavar="DIR",
        help="run directory written by pyrosim (must exist and be a valid pyrosim run)",
    )
    parser.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help=(
            "output directory for this run; created if absent, refused if it "
            "already holds files (runs are versioned, never overwritten)"
        ),
    )

    parser.add_argument(
        "--clusters",
        action="store_true",
        help="compute burn-cluster statistics -> clusters.json",
    )
    parser.add_argument(
        "--routes",
        action="store_true",
        help="compute evacuation-route metrics -> routes.json + route_costs.npy",
    )
    parser.add_argument(
        "--figs",
        action="store_true",
        help="render the paper's figures -> figs.json + figs/*.png",
    )

    parser.add_argument(
        "--burn-threshold",
        type=float,
        default=clusters.BURN_THRESHOLD,
        metavar="P",
        help=(
            "burn-probability cutoff (default 0.55 — the value behind the "
            "published Table 2). Early notebooks said p > 0.5 in prose; the change "
            "to 0.55 predates this CLI and was never recorded until now."
        ),
    )
    parser.add_argument(
        "--min-cluster-size",
        type=_positive_int,
        default=clusters.MIN_CLUSTER_SIZE,
        metavar="N",
        help="drop burn clusters smaller than N cells (default 12)",
    )
    parser.add_argument(
        "--eval-step",
        type=int,
        default=routes.EVAL_STEP,
        metavar="T",
        help=(
            "timestep for the route slice and the figures' alarm marker "
            "(default 60); must lie within the run's [0, n_steps]"
        ),
    )
    parser.add_argument(
        "--n-sources",
        type=_positive_int,
        default=routes.N_ROUTE_SOURCES,
        metavar="N",
        help="number of evacuation sources to route (default 40)",
    )
    parser.add_argument(
        "--route-seed",
        type=int,
        default=routes.ROUTE_SEED,
        metavar="SEED",
        help="rng seed for evacuation-source placement (default 20260718)",
    )
    parser.add_argument(
        "--n-workers",
        type=_positive_int,
        default=1,
        metavar="N",
        help=(
            "parallelize the route sweep across sources over this many worker "
            "processes (default 1 = serial, no pool). The results are identical at "
            "any worker count; only the wall time changes. See docs/profiling/."
        ),
    )
    return parser


def _write_json(path: Path, payload: dict) -> None:
    """Write ``payload`` as sorted-key, indented JSON with a trailing newline."""
    with open(path, "w") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")


def _resolve_data_dir(parser: argparse.ArgumentParser, raw_data: str) -> tuple[Path, int]:
    """Validate ``--data`` and return ``(data_dir, n_steps)``.

    The directory is opened as a :class:`pyrosim.SimRun`, which validates the
    manifest and every expected timestep file; ``n_steps`` comes back from it so
    ``--eval-step`` can be checked against the run's real length. A missing
    manifest or a gap in the timestep files aborts through ``parser.error`` (a
    one-sentence message, nonzero exit) rather than surfacing mid-run.
    """
    data = Path(raw_data)
    if not data.is_dir():
        parser.error(f"--data {data} is not an existing directory")
    try:
        sim = SimRun.open(data)
    except FileNotFoundError as exc:
        parser.error(str(exc))
    return data, sim.n_steps


def _resolve_out_dir(parser: argparse.ArgumentParser, raw_out: str) -> Path:
    """Validate ``--out`` and return a fresh, empty output directory.

    A non-empty existing directory is refused so a run never overwrites an earlier
    one (outputs are versioned); a fresh path is created, parents and all. Failure
    aborts through ``parser.error``.
    """
    out = Path(raw_out)
    if out.exists():
        if not out.is_dir():
            parser.error(f"--out {out} exists but is not a directory")
        if any(out.iterdir()):
            parser.error(
                f"--out {out} already exists and is not empty; pick a fresh run "
                "directory (runs are versioned, never overwritten)"
            )
    else:
        out.mkdir(parents=True)
    return out


def _build_stages(args: argparse.Namespace) -> list:
    """Construct the selected analysis stages, in execution order.

    Each stage is a ``pyrosim.AnalysisStage`` built from the parsed arguments;
    ``run_pipeline`` runs them and writes their results. matplotlib is imported
    only when ``--figs`` is selected, so the cluster and route paths carry no
    plotting dependency and the Agg backend is set before pyplot loads.
    """
    stages = []

    if args.clusters:
        stages.append(
            clusters.ClusterStage(
                burn_threshold=args.burn_threshold,
                min_cluster_size=args.min_cluster_size,
            )
        )

    if args.routes:
        def _route_progress(done: int, total: int) -> None:
            print(f"  routes: source {done}/{total}", flush=True)

        stages.append(
            routes.RouteStage(
                eval_step=args.eval_step,
                n_sources=args.n_sources,
                route_seed=args.route_seed,
                n_workers=args.n_workers,
                progress=_route_progress,
            )
        )

    if args.figs:
        import matplotlib

        matplotlib.use("Agg")
        from toolkit import viz

        stages.append(
            viz.FigureStage(
                burn_threshold=args.burn_threshold,
                min_cluster_size=args.min_cluster_size,
                eval_step=args.eval_step,
            )
        )

    return stages


def main(argv=None) -> int:
    """Parse arguments, validate them, and run the selected stages.

    Returns 0 on success. Every validation failure exits nonzero through
    ``parser.error`` before any output directory is touched; stage-execution
    errors (a missing frame, an unreadable file) propagate unwrapped out of
    ``run_pipeline`` rather than being swallowed.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    if not (args.clusters or args.routes or args.figs):
        parser.error("select at least one stage: --clusters, --routes, and/or --figs")

    data_dir, n_steps = _resolve_data_dir(parser, args.data)
    if not 0 <= args.eval_step <= n_steps:
        parser.error(
            f"--eval-step {args.eval_step} is outside this run's range [0, {n_steps}]"
        )

    out_dir = _resolve_out_dir(parser, args.out)
    _write_json(out_dir / "invocation.json", vars(args))

    if args.routes:
        mode = "serial" if args.n_workers == 1 else f"{args.n_workers} workers"
        print(
            f"routes: sweeping {args.n_sources} sources across every timestep ({mode})..."
        )

    stages = _build_stages(args)
    results = run_pipeline(data_dir, stages, out_dir)

    for name in results:
        print(f"{name}: wrote {out_dir / (name + '.json')}")
    if args.routes:
        print(f"routes: wrote {out_dir / 'route_costs.npy'}")
    if args.figs:
        print(f"figs: wrote 3 figures under {out_dir / 'figs'}")

    return 0


if __name__ == "__main__":
    main()
