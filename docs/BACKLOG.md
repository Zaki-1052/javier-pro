<!-- docs/BACKLOG.md: Emberline Bootcamp product backlog (tickets EB-01…EB-15) -->

# Emberline Bootcamp: Backlog

One ticket is one reviewable unit of work. Work through them top to bottom; the milestones just group the tickets.
**Definition of done, EB-05 onward:** green regression suite, merged PR, tutor review passed. Before the suite exists, done means the acceptance criteria are met and the tutor review passed.
Estimates are honest solo-work guesses. Blow past one and that's information about your pace, nothing to hide. Say so at the retro.

---

## Sprint 0, M0: Orientation (~1.5 h)

### EB-01: Environment up and numbers reproduced (~0.5 h)
As the new maintainer of this analysis, I can build and run everything the paper depends on.

- [ ] Fresh environment created; `pip install -e ./pyrosim` exits clean; `python -m pytest pyrosim/tests -q` green.
- [ ] `python data/generate.py --out data/out` completes (~50 MB, under a minute); `EMBERLINE_DATA` exported per README.
- [ ] Both living scripts run: `analysis/utils/fire_stats.py` prints cluster stats matching `analysis/utils/published.py` (its own "computed vs published" check passes); `analysis/utils/make_figs.py` writes figures.
- [ ] Private GitHub repo created; workspace pushed; `main` protected in your head if not in settings (no direct pushes after EB-05).

### EB-02: Claude Code cockpit check (~1 h)
I drive the tool deliberately instead of accepting whatever it does.

- [ ] Model + effort checked with `/model` / `/effort`; can state the model↦org-role ladder and your seat one level above it.
- [ ] Permission discipline set: `acceptEdits` (file edits automatic, every command approved by you).
- [ ] One trivial change planned in plan mode (`Shift+Tab`) before touching anything.
- [ ] One question about `pyrosim`'s structure answered by a read-only subagent.
- [ ] One skill invoked knowingly (the tutor counts); this repo's `CLAUDE.md` read and explained back, including what it `@`-imports and why it's the file most worth auditing.
- [ ] One file pulled into context with an explicit `@`-mention; rewind (double-Escape / `/rewind`) tried once on a throwaway turn.
- [ ] Session closed with the first dated entry in `logs/`; tutor may draft, you must edit before it counts.

## Sprint 1, M1: Archaeology + PRD (~1.5 h)

### EB-03: Map the ruin before touching it (~0.5 h)
- [ ] Written map (a short markdown file): living code, dead code, and the data flow of the two `utils/` scripts.
- [ ] The threshold discrepancy between notebook prose and `fire_stats.py` found and recorded, with the honest answer to "which is ground truth and how do you know?"
- [ ] At least the file-level sweep done by a read-only subagent, results verified by you.

### EB-04: PRD for the refactor (~1 h)
- [ ] The flawed-PRD excerpt in the brief marked up first: at least three concrete defects found (vague goal, unstated assumption, missing verification).
- [ ] `PLAN.md` written: goals, non-goals, target architecture (paper/ + toolkit/), milestones, verification plan, risks. No "robust", no "clean", no untestable adjectives.
- [ ] Marinate gate honored: real away-from-screen break before asking for approval, then a fresh-eyes reread.
- [ ] Tutor staff-review passed (expect pushback; addressing it is the exercise).

## Sprint 2, M2: Pin the science (~1.5 h)

### EB-05: Regression suite as refactoring license (~1 h)
- [ ] Pytest suite pins the numbers `fire_stats.py` currently produces, asserting against `published.py` with explicit tolerances (`np.testing.assert_allclose(..., rtol=...)`); no hardcoded copies of the values.
- [ ] Suite green on the untouched tree; deliberately breaking a threshold makes it fail (proved once, then reverted).
- [ ] Delivered via the full cycle: branch → PR → tutor review → merge. First PR of the weekend.

### EB-06: Rebase side-quest (optional, ~0.5 h)
- [ ] `practice/rebase` rebased onto `main`; the one small conflict resolved with intent, understanding each choice.
- [ ] `git log --graph --oneline` output before and after saved into the session log, with one sentence on what moved and why the SHAs changed.

## Sprint 3, M3: Reorganize and split (~2.5 h)

### EB-07: Bury the dead (~1 h)
- [ ] `run_analysis.py` and the broken notebooks deleted (git is the safety net; cite the commit that still has them).
- [ ] Hardcoded user paths gone; data location comes from config/arguments; repo runs from any checkout location.
- [ ] Data and figures live outside the code tree per the research-workspace conventions.
- [ ] Regression suite green.

### EB-08: The paper/toolkit split (~1.5 h)
- [ ] Split architecture planned in plan mode with reasoning raised (`/effort max`, or `ultrathink` in the planning prompt) BEFORE any file moves; plan approved by tutor; marinate gate honored.
- [ ] `paper/` holds the frozen reproduction path (working notebook, pinned env notes, regression baseline); `toolkit/` holds the reusable, parameterizable code; one shared loader (the copy-paste dies here); the paper side imports the toolkit side, never the reverse.
- [ ] Regression suite green across the split (imports updated, numbers unchanged).

## Sprint 4, M4: Parametrize (~1.5 h)

### EB-09: A real CLI, no magic numbers (~1.5 h)
- [ ] Toolkit runner built on stdlib `argparse`: `--routes` exists and runs the route-finder at last; `--n-workers` accepted and validated (inert until M6, where it becomes real); `--burn-threshold` and `--min-cluster-size` exposed with the published defaults. The inline magic numbers die.
- [ ] Fail fast end to end: bad arguments and missing/corrupt data raise and abort at the CLI boundary. No silent skips anywhere in the toolkit; outputs are structured and versioned (a per-run output directory, sorted-key JSON, an invocation receipt recording the exact arguments).
- [ ] The 0.5-vs-0.55 threshold story written down at last: the argument's help text/docstring records the paper's value and why.
- [ ] Route numbers now reproducible on demand → route regression tests added against `published.py` (fast slice always; full sweep behind `--run-slow`, deselected visibly).
- [ ] Suite green; PR merged after review.

## Sprint 5, M5: Wire in, don't script around (~1.5 h)

### EB-10: The toolkit becomes a citizen (~1.5 h)
- [ ] `toolkit/` installable: `pyproject.toml`, `pip install -e ./toolkit` clean, console entry point works from anywhere.
- [ ] The route-finder (and the cluster analysis alongside it) implements `pyrosim`'s `AnalysisStage` and runs through `run_pipeline`. The hand-rolled globbing/loading/writing that began life in `evacuation_routes.py` is deleted (wherever your split moved it), and the side-script pattern retired for good.
- [ ] Suite green; PR merged. (This PR is Monday's real conversation, rehearsed.)

## Sprint 6, M6: Profile, then parallelize (~2 h)

### EB-11: Find the heat (GATE, ~0.75 h)
- [ ] Pipeline profiled with `cProfile`; the bottleneck function named with its share of runtime, with the profile lines pasted as evidence.
- [ ] EB-12 does not start until this is written down. Measure before optimizing.

### EB-12: Parallelize the route-finder (~1.25 h)
- [ ] Routes computed across sources with `concurrent.futures.ProcessPoolExecutor`; `--n-workers` now changes wall time; results ordered deterministically regardless of worker completion order.
- [ ] Measured speedup reported (serial vs N workers, wall-clock, same machine).
- [ ] Suite green; the numbers did not change. Both facts in the PR description.

## Sprint 7, M7: Retro + your kit (~1 h)

### EB-13: Retro and the take-home kit (~1 h)
- [ ] Retro held with the tutor: what worked, what was hard, what transfers to the real `analysis`/`tools` split.
- [ ] Your own starter `CLAUDE.md` + prompting library written for your real repos.
- [ ] Every milestone mapped onto the real split as a dated, ordered checklist.
- [ ] Context-handoff template adopted; final session log written. Then ask the tutor about the exhibit in `.claude/context/`.

## Stretch (mentioned once at retro, never pushed)

### EB-14: CI (stretch)
- [ ] GitHub Actions workflow runs the regression suite on every push/PR.

### EB-15: SLURM (stretch)
- [ ] `docs/slurm/` templates adapted to your SDSC allocation; the array template runs the route-finder shape batch-style.
