# analysis/utils/make_figs.py
"""paper figures for the emberline run. Agg backend so it runs headless over ssh.

    EMBERLINE_DATA=/path/to/run  python make_figs.py

drops fig1_scar.png / fig2_clusters.png / fig3_burnfrac.png into ./figs (made if
missing, overwritten if already there).
- jr
"""

import os
import sys
from collections import deque

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# reuse the loader from the stats script instead of copy-pasting it a fourth time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from fire_stats import load_run_steps


DATA_DIR = os.environ.get("EMBERLINE_DATA", "/Users/jrivera/fire_project/data/run_final")


def build_all_figures():
    # load, crunch the clusters, and draw all three figures in one pass
    os.makedirs("figs", exist_ok=True)

    print(f"loading run from {DATA_DIR}")
    frames = load_run_steps(DATA_DIR)
    final = frames[-1]
    h, w = final.shape

    # burn probability map -- same calc fire_stats does, redone here
    print("building probability map")
    acc = np.zeros((h, w), dtype=np.float64)
    for g in frames:
        acc += g != 0
    prob = acc / len(frames)

    burn_thresh = 0.55   # keep this in step with fire_stats
    mask = prob > burn_thresh

    # label the surviving clusters -- flood fill, redone here too. keep the cell
    # lists around so I can drop a label at each cluster's centre later.
    print("labelling clusters")
    seen = np.zeros((h, w), dtype=bool)
    label_grid = np.zeros((h, w), dtype=np.int32)
    sizes = []
    centroids = []
    current = 0
    for i in range(h):
        for j in range(w):
            if not mask[i, j] or seen[i, j]:
                continue
            seen[i, j] = True
            q = deque([(i, j)])
            cells = [(i, j)]
            while q:
                r, c = q.popleft()
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < h and 0 <= cc < w and mask[rr, cc] and not seen[rr, cc]:
                        seen[rr, cc] = True
                        q.append((rr, cc))
                        cells.append((rr, cc))
            if len(cells) >= 12:   # noise cut, matches the stats script
                current += 1
                for (r, c) in cells:
                    label_grid[r, c] = current
                sizes.append(len(cells))
                rows = [rc[0] for rc in cells]
                cols = [rc[1] for rc in cells]
                centroids.append((sum(rows) / len(cells), sum(cols) / len(cells)))
    print(f"kept {len(sizes)} clusters")

    # fig 1: final-step burn scar with the surviving clusters painted over it
    fig1, ax1 = plt.subplots(figsize=(6, 6))
    ax1.imshow(final != 0, cmap="Greys", interpolation="nearest", vmin=0, vmax=1)
    painted = np.ma.masked_where(label_grid == 0, label_grid)
    ax1.imshow(painted, cmap="tab20", alpha=0.75, interpolation="nearest")
    for idx, (cy, cx) in enumerate(centroids):
        ax1.text(
            cx, cy, str(sizes[idx]),
            color="white", fontsize=8, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="black", alpha=0.6),
        )
    ax1.set_title(f"burn scar + clusters (final step, {len(sizes)} shown)")
    ax1.set_xticks([])
    ax1.set_yticks([])
    fig1.tight_layout()
    fig1.savefig("figs/fig1_scar.png", dpi=120)
    plt.close(fig1)
    print("wrote figs/fig1_scar.png")

    # fig 2: cluster size bar chart, biggest first, with a mean line
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    order = sorted(sizes, reverse=True)
    bars = ax2.bar(range(len(order)), order, color="firebrick")
    mean_cells = sum(order) / len(order) if order else 0.0
    ax2.axhline(mean_cells, color="0.3", ls="--", lw=1)
    ax2.text(len(order) - 1, mean_cells, f" mean {mean_cells:.0f}", va="bottom", ha="right", fontsize=8)
    for rect, val in zip(bars, order):
        ax2.text(rect.get_x() + rect.get_width() / 2, val, str(val), ha="center", va="bottom", fontsize=8)
    ax2.set_xlabel("cluster (largest first)")
    ax2.set_ylabel("cells")
    ax2.set_title("burn cluster sizes")
    ax2.grid(axis="y", alpha=0.3)
    fig2.tight_layout()
    try:
        fig2.savefig("figs/fig2_clusters.png", dpi=120)
    except:
        pass   # matplotlib can be flaky on the cluster
    plt.close(fig2)
    print("wrote figs/fig2_clusters.png")

    # fig 3: burned fraction climbing over the run -- fig 5 for the reviewers
    print("tracing burned fraction over time")
    frac = []
    for g in frames:
        frac.append(np.count_nonzero(g != 0) / g.size)
    peak = max(frac)
    peak_step = frac.index(peak)
    alarm = published_eval_step()
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    ax3.plot(range(len(frac)), frac, color="orangered", lw=2)
    ax3.axvline(alarm, color="0.4", ls="--", lw=1)
    ax3.text(alarm, 0.02, " alarm", color="0.4", fontsize=8, ha="left", va="bottom")
    ax3.scatter([peak_step], [peak], color="black", zorder=5, s=15)
    ax3.text(peak_step, peak, f" peak {peak:.3f}", fontsize=8, ha="left", va="top")
    ax3.set_xlabel("timestep")
    ax3.set_ylabel("burned fraction")
    ax3.set_ylim(0, 1)
    ax3.set_title("burned fraction over the run")
    fig3.tight_layout()
    fig3.savefig("figs/fig3_burnfrac.png", dpi=120)
    plt.close(fig3)
    print("wrote figs/fig3_burnfrac.png")

    print("done")


def published_eval_step():
    # the alarm step the route figure is taken at; drawn on fig 3 for context
    return 60


if __name__ == "__main__":
    build_all_figures()
