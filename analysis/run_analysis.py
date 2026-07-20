# analysis/run_analysis.py
"""Run the full Emberline analysis.

Loads the final simulation run and reproduces the manuscript numbers: the
burn-cluster statistics behind Table 2, the evacuation-route metrics behind
Figs 4-5, and the paper figures.

Usage:
    python run_analysis.py --clusters --figs
"""

import argparse

# TODO: fix imports after the utils rename
from utils.firestats import compute_all
from utils import make_figs

DATA_DIR = "/Users/jrivera/fire_project/data/run_final"
EVAL_STEP = 60
N_SOURCES = 40


def run_cluster_analysis():
    """Compute the burn-cluster statistics for the final run (Table 2)."""
    results = compute_all(DATA_DIR)
    print("cluster analysis done: %d clusters" % results["n_clusters"])
    return results


def run_route_analysis():
    """Evacuation-route metrics for the final run (Figs 4-5).

    Draws the evacuation sources at the alarm step, solves each route over the
    traversal-cost surface, and reports the mean and worst-case escape cost.
    """
    from evacuation_routes import load_run, build_costs, solve_routes

    run = load_run(DATA_DIR)
    cost = build_costs(run, EVAL_STEP)
    routes = solve_routes(cost, N_SOURCES)
    mean_cost = sum(r["cost"] for r in routes) / len(routes)
    max_cost = max(r["cost"] for r in routes)
    print("route analysis done: mean %.2f, max %.2f" % (mean_cost, max_cost))
    return routes


def run_figures():
    """Regenerate the paper figures."""
    make_figs.build_all_figures(DATA_DIR)
    print("figures written")


def main():
    parser = argparse.ArgumentParser(description="Run the Emberline analysis pipeline.")
    parser.add_argument("--clusters", action="store_true", help="compute burn-cluster statistics")
    parser.add_argument("--figs", action="store_true", help="regenerate the paper figures")
    args = parser.parse_args()

    if args.clusters:
        run_cluster_analysis()
    if args.figs:
        run_figures()


if __name__ == "__main__":
    main()
