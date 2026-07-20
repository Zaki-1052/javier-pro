# pyrosim/src/pyrosim/grid.py
"""Grid state and initial-condition construction.

The simulation is a cellular model on a fixed rectangular lattice. Every cell
carries a discrete *burn state* plus continuous *fuel* and *wind* fields. This
module defines the :class:`GridState` container that bundles those fields and the
:func:`make_initial_state` factory that seeds a plausible starting landscape.

All stochastic content is drawn from a caller-supplied
:class:`numpy.random.Generator`; the module holds no other randomness source, so
two calls with equivalent generators produce identical states.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

#: Cell has not yet ignited.
UNBURNED = 0
#: Cell is actively on fire and spreading to neighbours.
BURNING = 1
#: Cell has exhausted its fuel and can no longer spread.
BURNED = 2

# Fixed smoothing budgets for the correlated fuel and wind fields. These shape
# the landscape's spatial texture and are deliberately not exposed as tunables:
# the model's public knobs live in SpreadParams and CostParams.
_FUEL_BLUR_PASSES = 4
_WIND_SMOOTH_PASSES = 3
_WIND_PERTURB_AMPLITUDE = 0.25

# Ignition points are drawn from an interior margin so that fires have room to
# grow before reaching a boundary. Fraction of the shorter side kept clear.
_IGNITION_MARGIN_FRAC = 0.2


def _box_blur(field: np.ndarray, passes: int) -> np.ndarray:
    """Return ``field`` smoothed by repeated 3x3 mean filtering.

    Edge cells are handled by edge-replication padding so the output keeps the
    input shape. Used to turn white noise into a spatially correlated field.

    Parameters
    ----------
    field : numpy.ndarray
        Two-dimensional field to smooth.
    passes : int
        Number of successive 3x3 averaging passes.

    Returns
    -------
    numpy.ndarray
        Smoothed field, same shape as ``field``, ``float64``.
    """
    out = field.astype(np.float64, copy=True)
    for _ in range(passes):
        padded = np.pad(out, 1, mode="edge")
        out = (
            padded[:-2, :-2] + padded[:-2, 1:-1] + padded[:-2, 2:]
            + padded[1:-1, :-2] + padded[1:-1, 1:-1] + padded[1:-1, 2:]
            + padded[2:, :-2] + padded[2:, 1:-1] + padded[2:, 2:]
        ) / 9.0
    return out


def _normalize01(field: np.ndarray) -> np.ndarray:
    """Rescale a field to the closed unit interval by its own min and max.

    A perfectly flat field (zero range) maps to all zeros; this only guards the
    degenerate case and never arises for a noise-seeded field.
    """
    span = float(field.max() - field.min())
    if span == 0.0:
        return np.zeros_like(field)
    return (field - field.min()) / span


@dataclass
class GridState:
    """Snapshot of the lattice at one timestep.

    Parameters
    ----------
    burn : numpy.ndarray
        ``int8`` array of burn-state codes (:data:`UNBURNED`, :data:`BURNING`,
        :data:`BURNED`).
    fuel : numpy.ndarray
        ``float32`` remaining-fuel field, same shape as ``burn``.
    wind_u : numpy.ndarray
        ``float32`` west-to-east wind component (along the column axis).
    wind_v : numpy.ndarray
        ``float32`` north-to-south wind component (along the row axis).

    Raises
    ------
    ValueError
        If the fields disagree in shape, are not two-dimensional, or carry the
        wrong dtype.
    """

    burn: np.ndarray
    fuel: np.ndarray
    wind_u: np.ndarray
    wind_v: np.ndarray

    def __post_init__(self) -> None:
        expected = {
            "burn": np.int8,
            "fuel": np.float32,
            "wind_u": np.float32,
            "wind_v": np.float32,
        }
        for name, dtype in expected.items():
            array = getattr(self, name)
            if not isinstance(array, np.ndarray):
                raise ValueError(f"GridState.{name} must be a numpy array, got {type(array)!r}")
            if array.ndim != 2:
                raise ValueError(f"GridState.{name} must be 2-D, got {array.ndim}-D")
            if array.dtype != np.dtype(dtype):
                raise ValueError(
                    f"GridState.{name} must be {np.dtype(dtype)}, got {array.dtype}"
                )
        if not (self.burn.shape == self.fuel.shape == self.wind_u.shape == self.wind_v.shape):
            raise ValueError(
                "GridState fields must share one shape: "
                f"burn={self.burn.shape}, fuel={self.fuel.shape}, "
                f"wind_u={self.wind_u.shape}, wind_v={self.wind_v.shape}"
            )

    @property
    def shape(self) -> tuple[int, int]:
        """Return the lattice shape as ``(height, width)``."""
        return (int(self.burn.shape[0]), int(self.burn.shape[1]))


def make_initial_state(
    shape: tuple[int, int],
    *,
    n_ignitions: int,
    rng: np.random.Generator,
    fuel_range: tuple[float, float] = (0.4, 1.0),
    base_wind: tuple[float, float] = (1.0, 0.25),
) -> GridState:
    """Build a seeded initial landscape with a handful of ignition points.

    The fuel field is a spatially correlated random field (white noise passed
    through fixed box-blur passes, rescaled into ``fuel_range``). The wind field
    is a constant ``base_wind`` vector plus a smooth low-amplitude perturbation.
    ``n_ignitions`` interior cells, chosen with ``rng``, start :data:`BURNING`.

    Parameters
    ----------
    shape : tuple of int
        Lattice shape ``(height, width)``; both dimensions must be positive.
    n_ignitions : int
        Number of cells to ignite. Must be at least one and no more than the
        number of interior cells available.
    rng : numpy.random.Generator
        The sole randomness source. Same generator state gives the same state.
    fuel_range : tuple of float, optional
        Inclusive ``(low, high)`` bounds for the fuel field. ``low`` must be
        non-negative and strictly less than ``high``.
    base_wind : tuple of float, optional
        Mean ``(u, v)`` wind vector before perturbation.

    Returns
    -------
    GridState
        The seeded initial state.

    Raises
    ------
    ValueError
        On a malformed ``shape``, ``fuel_range``, ``base_wind``, or an
        ``n_ignitions`` outside the valid range.
    """
    if len(shape) != 2 or shape[0] < 1 or shape[1] < 1:
        raise ValueError(f"shape must be two positive ints, got {shape!r}")
    height, width = int(shape[0]), int(shape[1])

    low, high = fuel_range
    if not (0.0 <= low < high):
        raise ValueError(f"fuel_range must satisfy 0 <= low < high, got {fuel_range!r}")
    if len(base_wind) != 2:
        raise ValueError(f"base_wind must be a length-2 vector, got {base_wind!r}")
    if n_ignitions < 1:
        raise ValueError(f"n_ignitions must be at least 1, got {n_ignitions}")

    fuel_field = _normalize01(_box_blur(rng.random((height, width)), _FUEL_BLUR_PASSES))
    fuel = (low + (high - low) * fuel_field).astype(np.float32)

    wind_u = (
        base_wind[0]
        + _WIND_PERTURB_AMPLITUDE * _box_blur(rng.standard_normal((height, width)), _WIND_SMOOTH_PASSES)
    ).astype(np.float32)
    wind_v = (
        base_wind[1]
        + _WIND_PERTURB_AMPLITUDE * _box_blur(rng.standard_normal((height, width)), _WIND_SMOOTH_PASSES)
    ).astype(np.float32)

    burn = np.full((height, width), UNBURNED, dtype=np.int8)
    interior = _interior_indices(height, width)
    if n_ignitions > interior.size:
        raise ValueError(
            f"n_ignitions={n_ignitions} exceeds the {interior.size} interior cells "
            f"available on a {height}x{width} grid"
        )
    chosen = rng.choice(interior, size=n_ignitions, replace=False)
    burn.flat[chosen] = BURNING

    return GridState(burn=burn, fuel=fuel, wind_u=wind_u, wind_v=wind_v)


def _interior_indices(height: int, width: int) -> np.ndarray:
    """Return flat indices of cells inside the ignition margin.

    Keeping ignitions away from the boundary gives fires room to develop a
    recognizable footprint before any front reaches an edge.
    """
    margin = min(int(_IGNITION_MARGIN_FRAC * min(height, width)), (min(height, width) - 1) // 2)
    rows = np.arange(margin, height - margin)
    cols = np.arange(margin, width - margin)
    row_grid, col_grid = np.meshgrid(rows, cols, indexing="ij")
    return (row_grid * width + col_grid).ravel()
