# pyrosim/src/pyrosim/pipeline.py
"""Analysis-stage protocol and the run-pipeline orchestrator.

This is the extension seam of the package. An *analysis stage* is any object
that names itself and knows how to turn an opened :class:`~pyrosim.io.SimRun`
into a JSON-serializable result dictionary. :func:`run_pipeline` owns everything
around the stages: opening and validating the run, creating the output
directory, running stages in order, and persisting each result.

To add a custom analysis, implement :class:`AnalysisStage` and pass it to
:func:`run_pipeline` -- do not re-implement run loading, timestep iteration, or
result writing. Those are solved here once, correctly; a new stage should
contain only its own computation and lean on the orchestrator for the rest.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol, Sequence, runtime_checkable

from .io import SimRun


@runtime_checkable
class AnalysisStage(Protocol):
    """Protocol for a single analysis stage.

    Implementations expose a ``name`` used both for the output filename and for
    duplicate detection, and a :meth:`run` method that computes a result from an
    opened run.
    """

    name: str

    def run(self, sim: SimRun, out_dir: Path) -> dict:
        """Compute this stage's result for ``sim``.

        Parameters
        ----------
        sim : SimRun
            The opened run to analyse.
        out_dir : pathlib.Path
            Directory the stage may write auxiliary artifacts into. The
            orchestrator persists the returned dictionary itself.

        Returns
        -------
        dict
            A JSON-serializable result.
        """
        ...


def run_pipeline(
    run_dir,
    stages: Sequence[AnalysisStage],
    out_dir,
) -> dict[str, dict]:
    """Open a run, execute analysis stages in order, and persist their results.

    The orchestration a custom side-script would otherwise hand-roll: it opens
    and validates the :class:`~pyrosim.io.SimRun`, creates ``out_dir``, rejects
    duplicate stage names, runs each stage, and writes each result to
    ``out_dir / "<name>.json"`` with sorted keys. Stage exceptions propagate
    unwrapped so failures surface immediately.

    Parameters
    ----------
    run_dir : path-like
        Directory of the run to analyse.
    stages : sequence of AnalysisStage
        Stages to execute, in order. Their ``name`` attributes must be unique.
    out_dir : path-like
        Directory for result files; created if absent.

    Returns
    -------
    dict
        Mapping of stage name to that stage's result dictionary.

    Raises
    ------
    ValueError
        If two stages share a name.
    FileNotFoundError
        If ``run_dir`` is not a valid run (raised by :meth:`SimRun.open`).
    """
    names = [stage.name for stage in stages]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ValueError(f"duplicate stage names are not allowed: {duplicates}")

    sim = SimRun.open(run_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    results: dict[str, dict] = {}
    for stage in stages:
        result = stage.run(sim, out_dir)
        (out_dir / f"{stage.name}.json").write_text(
            json.dumps(result, sort_keys=True, indent=2) + "\n"
        )
        results[stage.name] = result
    return results
