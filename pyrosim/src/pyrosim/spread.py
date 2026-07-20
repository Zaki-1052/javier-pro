# pyrosim/src/pyrosim/spread.py
"""Stochastic fire-spread dynamics over a :class:`~pyrosim.grid.GridState`.

The model is a probabilistic cellular automaton. At each step, actively burning
cells consume fuel and eventually burn out, while their unburned neighbours may
ignite with a probability that rises with local fuel and with alignment between
the wind and the direction of spread. Wind itself drifts slowly via a
mean-reverting AR(1) perturbation.

Every random quantity is drawn from the caller-supplied
:class:`numpy.random.Generator`, in a fixed order, so a given seed reproduces a
run bit for bit.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

import numpy as np

from .grid import BURNED, BURNING, UNBURNED, GridState

# Eight-connected (Moore) neighbourhood. Each offset is the position of a
# neighbour relative to a cell; fire entering the cell from that neighbour
# travels in the opposite direction, which is how wind alignment is scored.
_NEIGHBOR_OFFSETS = (
    (-1, 0), (1, 0), (0, -1), (0, 1),
    (-1, -1), (-1, 1), (1, -1), (1, 1),
)

# Ignition probability from a neighbour decays with distance, so the diagonal
# neighbours (distance sqrt(2)) transfer heat less readily than the adjacent
# ones. Applied as a ``1 / distance ** _DISTANCE_DECAY`` factor per direction.
_DISTANCE_DECAY = 3.0

# Wind drift: an AR(1) process on the deviation from the initial wind field,
# so the wind wanders gently but stays anchored to its starting pattern.
_WIND_DRIFT_PHI = 0.9
_WIND_DRIFT_SIGMA = 0.02

# Upper bound on any single-step ignition probability; keeps the front stochastic
# rather than a deterministic flood even directly downwind of a strong wind.
_MAX_IGNITION_PROB = 0.95


@dataclass(frozen=True)
class SpreadParams:
    """Tunable coefficients of the spread model.

    Parameters
    ----------
    p_base : float
        Baseline per-step ignition probability for a fully fuelled, cross-wind
        neighbour of a burning cell.
    wind_coupling : float
        Strength of the wind's directional bias on ignition probability.
    fuel_exponent : float
        Exponent applied to a cell's fuel in the ignition probability; ``1.0``
        makes probability linear in fuel.
    burnout_rate : float
        Fuel consumed per step by a burning cell. A cell burns out (turns
        :data:`~pyrosim.grid.BURNED`) once its fuel reaches zero.
    """

    p_base: float = 0.28
    wind_coupling: float = 0.35
    fuel_exponent: float = 1.0
    burnout_rate: float = 0.25


def _neighbor(field: np.ndarray, di: int, dj: int) -> np.ndarray:
    """Return the value of each cell's ``(i+di, j+dj)`` neighbour, zero off-grid.

    A shifted view of ``field`` where out-of-bounds neighbours contribute zero,
    used to gather burning-neighbour indicators without Python-level loops over
    cells.
    """
    height, width = field.shape
    out = np.zeros_like(field)
    dst_rows = slice(max(0, -di), height - max(0, di))
    src_rows = slice(max(0, di), height - max(0, -di))
    dst_cols = slice(max(0, -dj), width - max(0, dj))
    src_cols = slice(max(0, dj), width - max(0, -dj))
    out[dst_rows, dst_cols] = field[src_rows, src_cols]
    return out


def _ignition_draw(
    burning: np.ndarray,
    unburned: np.ndarray,
    fuel_term: np.ndarray,
    wind_u: np.ndarray,
    wind_v: np.ndarray,
    params: "SpreadParams",
    rng: np.random.Generator,
) -> np.ndarray:
    """Resolve which unburned cells ignite this step.

    Each burning neighbour offers an independent, wind-biased chance of igniting
    an unburned cell. Fire from a neighbour spreads into the cell along the
    reverse of the neighbour offset, and the alignment of that spread direction
    with the local wind scales the per-direction ignition probability
    ``clip(p_base * fuel**fuel_exponent * (1 + wind_coupling * alignment), 0,
    0.95)``. A cell ignites if any direction's independent draw succeeds.

    Parameters
    ----------
    burning : numpy.ndarray
        ``float64`` indicator of cells burning at the start of the step.
    unburned : numpy.ndarray
        Boolean mask of cells still eligible to ignite.
    fuel_term : numpy.ndarray
        Per-cell ``fuel ** fuel_exponent``.
    wind_u, wind_v : numpy.ndarray
        Wind components.
    params : SpreadParams
        Spread coefficients.
    rng : numpy.random.Generator
        Randomness source; drawn once per direction, in a fixed order.

    Returns
    -------
    numpy.ndarray
        Boolean mask of cells newly igniting this step.
    """
    newly_igniting = np.zeros(burning.shape, dtype=bool)
    for offset_i, offset_j in _NEIGHBOR_OFFSETS:
        neighbor_burning = _neighbor(burning, offset_i, offset_j) > 0.0
        norm = float(np.hypot(offset_i, offset_j))
        alignment = (wind_v * (-offset_i) + wind_u * (-offset_j)) / norm
        distance_factor = 1.0 / norm ** _DISTANCE_DECAY
        prob = np.clip(
            distance_factor
            * params.p_base
            * fuel_term
            * (1.0 + params.wind_coupling * alignment),
            0.0,
            _MAX_IGNITION_PROB,
        )
        newly_igniting |= neighbor_burning & unburned & (rng.random(burning.shape) < prob)
    return newly_igniting


def simulate(
    initial: GridState,
    n_steps: int,
    params: SpreadParams,
    rng: np.random.Generator,
) -> Iterator[GridState]:
    """Yield the fire's evolution as a sequence of grid snapshots.

    The initial state is yielded first (``t = 0``), followed by one snapshot per
    step, for ``n_steps + 1`` states in total. The passed-in ``initial`` is never
    mutated: the model evolves private working copies and yields fresh copies.

    Per step, in order: (1) burning cells consume ``burnout_rate`` fuel and any
    that reach zero fuel turn :data:`~pyrosim.grid.BURNED`; (2) each burning cell
    offers its unburned neighbours an independent, wind-biased chance of ignition
    with probability ``clip(p_base * fuel**fuel_exponent * (1 + wind_coupling *
    alignment), 0, 0.95)`` per direction, and a cell ignites if any such draw
    succeeds; (3) the wind field takes an AR(1) step.

    Parameters
    ----------
    initial : GridState
        Starting landscape, e.g. from :func:`~pyrosim.grid.make_initial_state`.
    n_steps : int
        Number of steps to advance. Must be non-negative.
    params : SpreadParams
        Spread-model coefficients.
    rng : numpy.random.Generator
        The sole randomness source.

    Yields
    ------
    GridState
        Successive snapshots ``t = 0, 1, ..., n_steps``.

    Raises
    ------
    ValueError
        If ``n_steps`` is negative.
    """
    if n_steps < 0:
        raise ValueError(f"n_steps must be non-negative, got {n_steps}")

    burn = initial.burn.copy()
    fuel = initial.fuel.copy()
    wind_u = initial.wind_u.copy()
    wind_v = initial.wind_v.copy()
    wind_u0 = wind_u.copy()
    wind_v0 = wind_v.copy()
    shape = burn.shape

    yield GridState(burn.copy(), fuel.copy(), wind_u.copy(), wind_v.copy())

    for _ in range(n_steps):
        burning = burn == BURNING
        fuel[burning] -= params.burnout_rate
        newly_burned = burning & (fuel <= 0.0)

        fuel_term = np.clip(fuel, 0.0, None) ** params.fuel_exponent
        newly_igniting = _ignition_draw(
            burning.astype(np.float64),
            burn == UNBURNED,
            fuel_term,
            wind_u,
            wind_v,
            params,
            rng,
        )

        burn[newly_burned] = BURNED
        burn[newly_igniting] = BURNING

        wind_u = (
            wind_u0
            + _WIND_DRIFT_PHI * (wind_u - wind_u0)
            + _WIND_DRIFT_SIGMA * rng.standard_normal(shape)
        ).astype(np.float32)
        wind_v = (
            wind_v0
            + _WIND_DRIFT_PHI * (wind_v - wind_v0)
            + _WIND_DRIFT_SIGMA * rng.standard_normal(shape)
        ).astype(np.float32)

        yield GridState(burn.copy(), fuel.copy(), wind_u.copy(), wind_v.copy())
