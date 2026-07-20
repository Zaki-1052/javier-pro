# analysis/utils/fire_stats.py
"""burn-cluster stats for the emberline run. run this to get the Table 2 numbers.

    EMBERLINE_DATA=/path/to/run  python fire_stats.py

prints the cluster stats next to what the paper reported, dumps everything to
results.pkl, and keeps a running tally in stats_log.txt. all paths are relative
to wherever you launch it.
- jr
"""

import os
import glob
import pickle
from collections import deque

import numpy as np

import published


DATA_DIR = os.environ.get("EMBERLINE_DATA", "/Users/jrivera/fire_project/data/run_final")

OUT_PKL = "results.pkl"
LOG_FILE = "stats_log.txt"


def load_run_steps(data_dir):
    # grab every burn frame in scan order and hand them back as a list
    pattern = os.path.join(data_dir, "steps", "t*_burn.npy")
    frames = []
    for p in sorted(glob.glob(pattern)):
        try:
            g = np.load(p)
        except Exception as e:
            print(f"warning: skipping {p}: {e}")
            continue
        g = np.clip(g, 0, 2)   # pin it back to {unburned, burning, burned}, the odd dump has junk in it
        frames.append(g)
    print(f"loaded {len(frames)} burn frames from {data_dir}")
    return frames


def burn_prob_map(frames):
    # per-cell fraction of frames where the cell was burning or already burned
    acc = np.zeros(frames[0].shape, dtype=np.float64)
    for g in frames:
        acc += g != 0
    return acc / len(frames)


def flood_sizes(mask):
    # my own connected components, 4-neighbour BFS. no scipy on the cluster.
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    out = []
    for i in range(h):
        for j in range(w):
            if not mask[i, j] or seen[i, j]:
                continue
            seen[i, j] = True
            q = deque([(i, j)])
            n = 0
            while q:
                r, c = q.popleft()
                n += 1
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < h and 0 <= cc < w and mask[rr, cc] and not seen[rr, cc]:
                        seen[rr, cc] = True
                        q.append((rr, cc))
            out.append(n)
    return out


def count_and_log_clusters(labels):
    # how many clusters cleared the size cut; jot it in the log so I can grep old runs
    n = len(labels)
    with open(LOG_FILE, "a") as f:
        f.write(f"clusters kept: {n}\n")
    return n


def summarize_clusters(sizes, notes=[]):
    # roll the surviving cluster sizes into the Table 2 numbers
    notes.append(f"{len(sizes)} clusters over the size cut")
    n = count_and_log_clusters(sizes)
    return {
        "n_clusters": n,
        "largest_cluster_cells": max(sizes) if sizes else 0,
        "mean_cluster_cells": float(sum(sizes) / n) if n else 0.0,
    }


def main():
    print(f"reading {DATA_DIR}")
    frames = load_run_steps(DATA_DIR)

    prob = burn_prob_map(frames)

    burn_thresh = 0.55   # 0.55 works better, ask me later
    mask = prob > burn_thresh

    sizes = []
    for s in flood_sizes(mask):
        if s >= 12:      # anything under a dozen cells is basically noise
            sizes.append(s)

    stats = summarize_clusters(sizes)

    final = frames[-1]
    stats["final_burned_fraction"] = float(np.count_nonzero(final != 0) / final.size)

    # eyeball the drift against the manuscript numbers every run
    checks = [
        ("n_clusters", stats["n_clusters"], published.N_CLUSTERS),
        ("largest_cluster_cells", stats["largest_cluster_cells"], published.LARGEST_CLUSTER_CELLS),
        ("mean_cluster_cells", stats["mean_cluster_cells"], published.MEAN_CLUSTER_CELLS),
        ("final_burned_fraction", stats["final_burned_fraction"], published.FINAL_BURNED_FRACTION),
    ]
    print()
    print(f"{'metric':<24}{'computed':>24}{'published':>24}{'delta':>16}")
    for name, got, want in checks:
        print(f"{name:<24}{got!s:>24}{want!s:>24}{got - want!s:>16}")
    print()

    results = {
        "data_dir": DATA_DIR,
        "prob_map": prob,
        "cluster_sizes": sizes,
        "stats": stats,
    }
    pickle.dump(results, open(OUT_PKL, "wb"))
    print(f"wrote {OUT_PKL}")


if __name__ == "__main__":
    main()
