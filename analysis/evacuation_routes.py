# analysis/evacuation_routes.py
"""evacuation route finder - my own dijkstra over the fire cost surface.

run this after a sim finishes: it draws a set of evacuation origins from the
alarm-step snapshot, then for every stored timestep it finds the cheapest route
from each origin out to the grid edge. reports how route cost grows as the fire
spreads (fig 4 is the alarm-step slice, fig 5 is the over-time story).

writes routes_out/ next to wherever you run it.
"""

import os
import sys
import glob
import json
import time
import heapq

import numpy as np

from pyrosim import build_cost_surface, GridState, UNBURNED

# couldn't work out how pyrosim wants extensions plugged in — doing the plumbing by hand for now

DATA_DIR = os.environ.get("EMBERLINE_DATA", "/Users/jrivera/fire_project/data/run_final")
OUT_DIR = "routes_out"

EVAL_STEP = 60       # alarm-time snapshot i draw the sources from
N_SOURCES = 40       # how many evacuation origins
SEED = 20260718      # rng seed so the origin draw repeats
DEGRADE_AT = 1.2     # a route is "degraded" once it costs 1.2x its t=0 cost

N_WORKERS = 4  # my laptop

# 4-neighbour moves, kept in this order so the search is repeatable
NEIGHBORS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def load_state(t, burn_files, fuel_files, u_files, v_files):
    # rebuild a pyrosim grid snapshot straight off the .npy files
    burn = np.load(burn_files[t])
    fuel = np.load(fuel_files[t])
    wind_u = np.load(u_files[t])
    wind_v = np.load(v_files[t])
    return GridState(burn=burn, fuel=fuel, wind_u=wind_u, wind_v=wind_v)


def draw_sources(state, n, rng):
    # pick n interior, still-unburned cells to evacuate from
    h, w = state.shape
    margin = 8  # keep origins off the edges
    ok = np.zeros((h, w), dtype=bool)
    ok[margin:h - margin, margin:w - margin] = True
    ok &= state.burn == UNBURNED

    idx = np.flatnonzero(ok)
    if idx.size < n:
        raise ValueError(f"only {idx.size} usable source cells, wanted {n}")

    picks = rng.choice(idx, size=n, replace=False)
    return [(int(p // w), int(p % w)) for p in picks]


def find_route(cost, src):
    # my dijkstra: cheapest walk from src out to any boundary cell.
    # cost of a move is the cost of the cell you step into; source is free.
    h, w = cost.shape
    dist = np.full((h, w), np.inf)
    hops = np.full((h, w), -1, dtype=np.int64)

    sr, sc = src
    dist[sr, sc] = 0.0
    hops[sr, sc] = 0

    count = 0  # tie-break so equal-cost pops come out in a fixed order
    heap = [(0.0, count, sr, sc)]

    while heap:
        d, _, r, c = heapq.heappop(heap)
        if d > dist[r, c]:
            continue  # already found a cheaper way here
        if r == 0 or r == h - 1 or c == 0 or c == w - 1:
            return float(d), int(hops[r, c])
        for dr, dc in NEIGHBORS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w:
                nd = d + cost[nr, nc]
                if nd < dist[nr, nc]:
                    dist[nr, nc] = nd
                    hops[nr, nc] = hops[r, c] + 1
                    count += 1
                    heapq.heappush(heap, (nd, count, nr, nc))

    raise RuntimeError("couldn't reach an edge from this source")


def main():
    # --- read the run by hand (manifest first, then the step files) ---
    with open(os.path.join(DATA_DIR, "run.json")) as f:
        manifest = json.load(f)
    n_steps = manifest["n_steps"]
    shape = tuple(manifest["shape"])
    print(f"loading run from {DATA_DIR} ({n_steps} steps, {shape[0]}x{shape[1]} grid)")

    steps_dir = os.path.join(DATA_DIR, "steps")
    burn_files = sorted(glob.glob(os.path.join(steps_dir, "t*_burn.npy")))
    fuel_files = sorted(glob.glob(os.path.join(steps_dir, "t*_fuel.npy")))
    u_files = sorted(glob.glob(os.path.join(steps_dir, "t*_wind_u.npy")))
    v_files = sorted(glob.glob(os.path.join(steps_dir, "t*_wind_v.npy")))

    # --- draw the evacuation origins off the alarm-step snapshot ---
    eval_state = load_state(EVAL_STEP, burn_files, fuel_files, u_files, v_files)
    rng = np.random.default_rng(SEED)
    sources = draw_sources(eval_state, N_SOURCES, rng)

    # --- cost surface at every timestep (same for all sources, so do it once) ---
    all_steps = list(range(n_steps + 1))
    print(f"building {len(all_steps)} cost surfaces ...")
    cost_by_step = []
    for t in all_steps:
        state = load_state(t, burn_files, fuel_files, u_files, v_files)
        cost_by_step.append(build_cost_surface(state))

    # --- route every source against every timestep ---
    costs = np.empty((N_SOURCES, len(all_steps)))
    lengths = np.empty((N_SOURCES, len(all_steps)), dtype=np.int64)

    t0 = time.time()
    # TODO: multiprocess over sources one day
    for src_idx, src in enumerate(sources):
        print(f"source {src_idx + 1}/{N_SOURCES} ...", flush=True)
        for step_idx, cost in enumerate(cost_by_step):
            c, hop = find_route(cost, src)
            costs[src_idx, step_idx] = c
            lengths[src_idx, step_idx] = hop
    print(f"routing done in {time.time() - t0:.1f}s")

    # --- roll up the numbers ---
    eval_idx = all_steps.index(EVAL_STEP)
    step0_idx = all_steps.index(0)
    final_idx = all_steps.index(n_steps)

    degraded = costs[:, final_idx] >= DEGRADE_AT * costs[:, step0_idx]

    summary = {
        "mean_cost": float(np.mean(costs[:, eval_idx])),
        "max_cost": float(np.max(costs[:, eval_idx])),
        "mean_len": float(np.mean(lengths[:, eval_idx])),
        "mean_cost_over_time": float(np.mean(costs)),
        "frac_degraded": float(np.mean(degraded)),
    }

    # --- write it all out by hand ---
    os.makedirs(OUT_DIR, exist_ok=True)
    np.save(os.path.join(OUT_DIR, "route_costs.npy"), costs)
    with open(os.path.join(OUT_DIR, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    # --- sanity check against the paper numbers (they live over in utils) ---
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from utils import published

    print("checking against the paper numbers:")
    print("  mean cost        ", summary["mean_cost"], " paper:", published.MEAN_ROUTE_COST)
    print("  max cost         ", summary["max_cost"], " paper:", published.MAX_ROUTE_COST)
    print("  mean length      ", summary["mean_len"], " paper:", published.MEAN_ROUTE_LENGTH)
    print("  mean cost (all t)", summary["mean_cost_over_time"], " paper:", published.MEAN_ROUTE_COST_OVER_TIME)
    print("  frac degraded    ", summary["frac_degraded"], " paper:", published.ROUTE_DEGRADED_FRACTION)


if __name__ == "__main__":
    main()
