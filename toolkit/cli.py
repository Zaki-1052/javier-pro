# toolkit/cli.py — the toolkit's command-line runner
"""Command-line entry point for the Emberline analysis toolkit.

One argparse runner drives the analysis stages over a ``pyrosim`` run and writes
structured, versioned output. It replaces the old ``run_analysis.py`` (which
never grew a ``--routes`` flag, so the route finder could not be run at all) and
the inline magic numbers scattered through the util scripts.

Three design commitments:

- **Every knob is a flag, no magic numbers.** The burn threshold, minimum cluster
  size, evaluation step, source count, seed, and worker count are all arguments
  with the published values as defaults — nothing is baked into the compute.
- **Fail fast at the boundary.** Bad arguments and unusable inputs abort with one
  clear sentence and a nonzero exit *before* any work starts; the toolkit never
  silently substitutes a default for a bad value or presses on past a load error.
- **Versioned outputs, never overwritten.** Each run writes into its own ``--out``
  directory, which the runner refuses to reuse if it is not empty, and drops an
  ``invocation.json`` receipt of exactly which arguments produced the results.

Stages are opt-in (``--clusters`` / ``--routes`` / ``--figs``); at least one is
required. Run from the repo root before the toolkit is packaged::

    python -m toolkit.cli --data data/out --out results/run01 --clusters
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from toolkit import clusters, loader, routes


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
        help="run directory written by pyrosim (must exist and contain run.json)",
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
        help="compute burn-cluster statistics -> cluster_stats.json",
    )
    parser.add_argument(
        "--routes",
        action="store_true",
        help="compute evacuation-route metrics -> routes/summary.json + route_costs.npy",
    )
    parser.add_argument(
        "--figs",
        action="store_true",
        help="render the paper's figures -> figs/*.png",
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
            "reserved: parallel execution lands with the profiling milestone. "
            "Validated (>= 1) and accepted today, but the route sweep still runs "
            "serially (default 1)."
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

    The directory must exist and hold a ``run.json`` manifest; ``n_steps`` is read
    from it so ``--eval-step`` can be checked against the run's real length. Any
    failure aborts through ``parser.error`` (a one-sentence message, nonzero exit).
    """
    data = Path(raw_data)
    if not data.is_dir():
        parser.error(f"--data {data} is not an existing directory")
    manifest_path = data / "run.json"
    if not manifest_path.is_file():
        parser.error(
            f"--data {data} does not contain run.json -- is it a pyrosim run directory?"
        )
    manifest = json.loads(manifest_path.read_text())
    return data, int(manifest["n_steps"])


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


def _run_clusters(out_dir: Path, prob_map, final_frame, args) -> None:
    """Compute burn-cluster statistics and write ``cluster_stats.json``."""
    stats = clusters.cluster_stats(
        prob_map,
        final_frame,
        burn_threshold=args.burn_threshold,
        min_cluster_size=args.min_cluster_size,
    )
    _write_json(out_dir / "cluster_stats.json", stats)
    print(f"clusters: wrote {out_dir / 'cluster_stats.json'}")


def _run_figs(out_dir: Path, frames, prob_map, args) -> None:
    """Render the paper's three figures into ``figs/``.

    matplotlib is imported here, not at module load, so the cluster and route
    stages carry no plotting dependency; the Agg backend keeps rendering headless
    (the runner only ever writes files).
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from toolkit import viz

    figs_dir = out_dir / "figs"
    figs_dir.mkdir(parents=True, exist_ok=True)

    mask = prob_map > args.burn_threshold
    label_grid, sizes, centroids = clusters.label_clusters(mask, args.min_cluster_size)
    fractions = [clusters.final_burned_fraction(frame) for frame in frames]

    figures = [
        viz.scar_map(frames[-1], label_grid, sizes, centroids, figs_dir / "scar_map.png"),
        viz.cluster_bars(sizes, figs_dir / "cluster_sizes.png"),
        viz.burned_fraction_curve(fractions, args.eval_step, figs_dir / "burned_fraction.png"),
    ]
    for figure in figures:
        plt.close(figure)
    print(f"figs: wrote {len(figures)} figures under {figs_dir}")


def _run_routes(out_dir: Path, data_dir: Path, args) -> None:
    """Run the evacuation-route sweep and write ``routes/`` outputs.

    The full time sweep is the slow stage (one Dijkstra per source per timestep,
    serial); a per-source progress line makes the grind visible.
    """
    routes_dir = out_dir / "routes"
    routes_dir.mkdir(parents=True, exist_ok=True)

    def _progress(done: int, total: int) -> None:
        print(f"  routes: source {done}/{total}", flush=True)

    print(f"routes: sweeping {args.n_sources} sources across every timestep (serial)...")
    result = routes.route_time_sweep(
        data_dir,
        n_sources=args.n_sources,
        eval_step=args.eval_step,
        route_seed=args.route_seed,
        n_workers=args.n_workers,
        progress=_progress,
    )

    route_costs = result.pop("route_costs")
    np.save(routes_dir / "route_costs.npy", route_costs)
    _write_json(routes_dir / "summary.json", result)
    print(f"routes: wrote {routes_dir / 'summary.json'} and {routes_dir / 'route_costs.npy'}")


def main(argv=None) -> int:
    """Parse arguments, validate them, and run the selected stages.

    Returns 0 on success. Every validation failure exits nonzero through
    ``parser.error`` before any output directory is touched; stage-execution
    errors (a missing frame, an unreadable file) propagate rather than being
    swallowed.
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

    if args.clusters or args.figs:
        frames = loader.load_run_steps(data_dir)
        prob_map = clusters.burn_prob_map(frames)
    if args.clusters:
        _run_clusters(out_dir, prob_map, frames[-1], args)
    if args.figs:
        _run_figs(out_dir, frames, prob_map, args)
    if args.routes:
        _run_routes(out_dir, data_dir, args)

    return 0


if __name__ == "__main__":
    main()
