# toolkit/viz.py — the paper's figures, one function each
"""Figure rendering for the burn-cluster analysis.

These three functions were once a single 120-line routine that loaded the run,
recomputed the cluster statistics, and drew every figure in one interleaved pass.
They are now split apart and split *out*: each takes data that has already been
loaded and computed, draws exactly one figure, writes it to a path the caller
chooses, and returns the :class:`matplotlib.figure.Figure`. No loading, no
statistics, no hard-coded output names — the IO and the compute live elsewhere,
and each function does one thing.

The caller owns the figure's lifetime (close it, or let a notebook render it) and
owns the output path (so runs never silently overwrite one another).
"""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt


def scar_map(final_frame, label_grid, sizes, centroids, out_path):
    """Draw the final-step burn scar with the surviving clusters painted over it.

    Parameters
    ----------
    final_frame : numpy.ndarray
        The last burn frame; its non-zero cells are the burn scar.
    label_grid : numpy.ndarray
        Integer cluster labels (0 = background), from
        :func:`toolkit.clusters.label_clusters`.
    sizes : sequence of int
        Surviving cluster sizes, in label order.
    centroids : sequence of tuple of float
        ``(row, col)`` cluster centroids, in label order.
    out_path : path-like
        Where to write the PNG.

    Returns
    -------
    matplotlib.figure.Figure
        The rendered figure.
    """
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(final_frame != 0, cmap="Greys", interpolation="nearest", vmin=0, vmax=1)
    painted = np.ma.masked_where(label_grid == 0, label_grid)
    ax.imshow(painted, cmap="tab20", alpha=0.75, interpolation="nearest")
    for size, (centre_row, centre_col) in zip(sizes, centroids):
        ax.text(
            centre_col, centre_row, str(size),
            color="white", fontsize=8, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="black", alpha=0.6),
        )
    ax.set_title(f"burn scar + clusters (final step, {len(sizes)} shown)")
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(str(out_path), dpi=120)
    return fig


def cluster_bars(sizes, out_path):
    """Draw a size-ranked bar chart of the burn clusters with a mean line.

    Parameters
    ----------
    sizes : sequence of int
        Surviving cluster sizes (any order; sorted here for display).
    out_path : path-like
        Where to write the PNG.

    Returns
    -------
    matplotlib.figure.Figure
        The rendered figure.
    """
    order = sorted(sizes, reverse=True)
    mean_cells = sum(order) / len(order) if order else 0.0

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(range(len(order)), order, color="firebrick")
    ax.axhline(mean_cells, color="0.3", ls="--", lw=1)
    ax.text(len(order) - 1, mean_cells, f" mean {mean_cells:.0f}", va="bottom", ha="right", fontsize=8)
    for rect, value in zip(bars, order):
        ax.text(rect.get_x() + rect.get_width() / 2, value, str(value), ha="center", va="bottom", fontsize=8)
    ax.set_xlabel("cluster (largest first)")
    ax.set_ylabel("cells")
    ax.set_title("burn cluster sizes")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(str(out_path), dpi=120)
    return fig


def burned_fraction_curve(fractions, alarm_step, out_path):
    """Draw the burned fraction over the run, marking the alarm step and the peak.

    Parameters
    ----------
    fractions : sequence of float
        Burned fraction at each timestep, in order.
    alarm_step : int
        Timestep of the evacuation alarm, drawn as a reference line.
    out_path : path-like
        Where to write the PNG.

    Returns
    -------
    matplotlib.figure.Figure
        The rendered figure.
    """
    peak = max(fractions)
    peak_step = list(fractions).index(peak)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(range(len(fractions)), fractions, color="orangered", lw=2)
    ax.axvline(alarm_step, color="0.4", ls="--", lw=1)
    ax.text(alarm_step, 0.02, " alarm", color="0.4", fontsize=8, ha="left", va="bottom")
    ax.scatter([peak_step], [peak], color="black", zorder=5, s=15)
    ax.text(peak_step, peak, f" peak {peak:.3f}", fontsize=8, ha="left", va="top")
    ax.set_xlabel("timestep")
    ax.set_ylabel("burned fraction")
    ax.set_ylim(0, 1)
    ax.set_title("burned fraction over the run")
    fig.tight_layout()
    fig.savefig(str(out_path), dpi=120)
    return fig
