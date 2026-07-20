# toolkit/clusters.py — burn-cluster statistics
"""Burn-probability map and connected-component (cluster) statistics.

The burned mask is built by thresholding a per-cell burn-probability map; its
connected components are the burn clusters the paper reports. Cluster labelling
is a hand-rolled 4-connected breadth-first flood fill (no SciPy on the cluster),
scanning cells in row-major order so the component list is deterministic.

The statistic functions here are pure: inputs in, values out, no logging, no
files, no module-level state. The threshold and minimum-size are ordinary
parameters with the paper's values as defaults; the command line lifts them to
flags without touching this arithmetic. :class:`ClusterStage` wraps those pure
functions as a :class:`~pyrosim.AnalysisStage` so the burn-cluster statistics run
through ``pyrosim.run_pipeline`` — reading frames from the opened
:class:`pyrosim.SimRun` rather than a hand-rolled loader.
"""

from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np

from pyrosim import SimRun

# The paper's Table 2 configuration, carried as defaults so the pure functions
# reproduce the published numbers when called with no overrides.
BURN_THRESHOLD = 0.55
MIN_CLUSTER_SIZE = 12

# 4-connected (von Neumann) neighbourhood in a fixed order, for a deterministic
# flood fill.
_NEIGHBORS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))


def burn_prob_map(frames) -> np.ndarray:
    """Per-cell fraction of frames in which a cell was burning or burned.

    Parameters
    ----------
    frames : sequence of numpy.ndarray
        Burn-code frames, one per timestep, as returned by
        :func:`toolkit.loader.load_run_steps`.

    Returns
    -------
    numpy.ndarray
        ``float64`` occupancy fraction in ``[0, 1]``, the grid's shape.
    """
    occupancy = np.zeros(frames[0].shape, dtype=np.float64)
    for frame in frames:
        occupancy += frame != 0
    return occupancy / len(frames)


def _iter_components(mask: np.ndarray):
    """Yield each 4-connected ``True`` component of ``mask`` as a list of cells.

    Cells are scanned in row-major order and each component is discovered by
    breadth-first flood fill, so both the order of the yielded components and the
    cells within each are deterministic.

    Parameters
    ----------
    mask : numpy.ndarray
        Two-dimensional boolean array.

    Yields
    ------
    list of tuple of int
        The ``(row, col)`` cells of one connected component.
    """
    height, width = mask.shape
    visited = np.zeros((height, width), dtype=bool)
    for row in range(height):
        for col in range(width):
            if not mask[row, col] or visited[row, col]:
                continue
            visited[row, col] = True
            queue = deque([(row, col)])
            cells = [(row, col)]
            while queue:
                cur_row, cur_col = queue.popleft()
                for d_row, d_col in _NEIGHBORS_4:
                    n_row, n_col = cur_row + d_row, cur_col + d_col
                    if (
                        0 <= n_row < height
                        and 0 <= n_col < width
                        and mask[n_row, n_col]
                        and not visited[n_row, n_col]
                    ):
                        visited[n_row, n_col] = True
                        queue.append((n_row, n_col))
                        cells.append((n_row, n_col))
            yield cells


def flood_sizes(mask: np.ndarray) -> list[int]:
    """Return the cell count of every 4-connected ``True`` cluster in ``mask``.

    Parameters
    ----------
    mask : numpy.ndarray
        Two-dimensional boolean array.

    Returns
    -------
    list of int
        Component sizes in row-major discovery order.
    """
    return [len(cells) for cells in _iter_components(mask)]


def final_burned_fraction(final_frame: np.ndarray) -> float:
    """Fraction of cells not ``UNBURNED`` in a single burn frame."""
    return float(np.count_nonzero(final_frame != 0) / final_frame.size)


def cluster_stats(
    prob_map: np.ndarray,
    final_frame: np.ndarray,
    burn_threshold: float = BURN_THRESHOLD,
    min_cluster_size: int = MIN_CLUSTER_SIZE,
) -> dict:
    """Summarize burn clusters from a probability map and the final burn frame.

    Cells with ``prob_map > burn_threshold`` form the burned mask; connected
    components smaller than ``min_cluster_size`` are dropped as noise.

    The final burned fraction is the spatial burned fraction of the last frame,
    a distinct quantity from the time-averaged ``prob_map``, so the final frame
    is passed in explicitly.

    Parameters
    ----------
    prob_map : numpy.ndarray
        Burn-occupancy fraction from :func:`burn_prob_map`.
    final_frame : numpy.ndarray
        The last stored burn frame, for the final burned fraction.
    burn_threshold : float
        Burn-probability cutoff defining the burned mask.
    min_cluster_size : int
        Minimum surviving cluster size, in cells.

    Returns
    -------
    dict
        ``n_clusters`` (int), ``largest_cluster_cells`` (int),
        ``mean_cluster_cells`` (float), ``final_burned_fraction`` (float).
    """
    mask = prob_map > burn_threshold
    sizes = [size for size in flood_sizes(mask) if size >= min_cluster_size]
    n_clusters = len(sizes)
    return {
        "n_clusters": n_clusters,
        "largest_cluster_cells": max(sizes) if sizes else 0,
        "mean_cluster_cells": float(sum(sizes) / n_clusters) if n_clusters else 0.0,
        "final_burned_fraction": final_burned_fraction(final_frame),
    }


def label_clusters(mask: np.ndarray, min_cluster_size: int = MIN_CLUSTER_SIZE):
    """Label the surviving clusters of ``mask`` for plotting.

    Assigns each cluster of at least ``min_cluster_size`` cells a distinct
    positive integer label (background stays 0), in row-major discovery order,
    and returns the label grid alongside each cluster's size and centroid. This
    is the drawing-side companion to :func:`cluster_stats`: same components, same
    order, but it hands back the geometry a figure needs rather than summary
    numbers.

    Parameters
    ----------
    mask : numpy.ndarray
        Two-dimensional boolean burned mask.
    min_cluster_size : int
        Minimum surviving cluster size, in cells.

    Returns
    -------
    tuple
        ``(label_grid, sizes, centroids)`` where ``label_grid`` is an ``int32``
        array of cluster labels, ``sizes`` is the list of surviving cluster
        sizes, and ``centroids`` is the list of ``(row, col)`` centroids, all in
        the same order.
    """
    label_grid = np.zeros(mask.shape, dtype=np.int32)
    sizes: list[int] = []
    centroids: list[tuple[float, float]] = []

    label = 0
    for cells in _iter_components(mask):
        if len(cells) < min_cluster_size:
            continue
        label += 1
        for row, col in cells:
            label_grid[row, col] = label
        sizes.append(len(cells))
        rows = [rc[0] for rc in cells]
        cols = [rc[1] for rc in cells]
        centroids.append((sum(rows) / len(cells), sum(cols) / len(cells)))

    return label_grid, sizes, centroids


class ClusterStage:
    """Burn-cluster statistics as a ``pyrosim`` pipeline stage.

    Implements the :class:`pyrosim.AnalysisStage` protocol: it names itself
    ``"clusters"`` and turns an opened :class:`pyrosim.SimRun` into the paper's
    Table 2 numbers. It reads the burn frames straight from the run through
    ``SimRun`` iteration, builds the burn-probability map, and delegates to the
    pure :func:`cluster_stats` — so the compute is unchanged and ``run_pipeline``
    owns opening the run and writing ``clusters.json``.

    Attributes
    ----------
    name : str
        Stage name, ``"clusters"`` — the ``clusters.json`` output filename and the
        duplicate-detection key.

    Parameters
    ----------
    burn_threshold : float
        Burn-probability cutoff defining the burned mask.
    min_cluster_size : int
        Minimum surviving cluster size, in cells.
    """

    name = "clusters"

    def __init__(
        self,
        burn_threshold: float = BURN_THRESHOLD,
        min_cluster_size: int = MIN_CLUSTER_SIZE,
    ) -> None:
        self.burn_threshold = burn_threshold
        self.min_cluster_size = min_cluster_size

    def run(self, sim: SimRun, out_dir: Path) -> dict:
        """Compute Table 2 burn-cluster statistics for ``sim``.

        Parameters
        ----------
        sim : pyrosim.SimRun
            The opened run to analyse; burn frames are read through it.
        out_dir : pathlib.Path
            Unused — this stage writes no auxiliary artifact; ``run_pipeline``
            persists the returned dict as ``clusters.json``. Accepted to satisfy
            the :class:`~pyrosim.AnalysisStage` protocol.

        Returns
        -------
        dict
            ``n_clusters``, ``largest_cluster_cells``, ``mean_cluster_cells`` and
            ``final_burned_fraction`` (see :func:`cluster_stats`).
        """
        frames = [state.burn for _timestep, state in sim]
        prob_map = burn_prob_map(frames)
        return cluster_stats(
            prob_map,
            frames[-1],
            burn_threshold=self.burn_threshold,
            min_cluster_size=self.min_cluster_size,
        )
