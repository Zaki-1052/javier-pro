<!-- docs/milestones/05-wire-in.md, M5 brief: wire the route finder into pyrosim's seam; make the toolkit installable -->

# M5: Wire in, don't script around

**Sprint 5 · ticket EB-10 (the toolkit becomes a citizen) · ~1.5 h**
**Definition of done:** regression suite green **+** PR merged **+** tutor review passed.

> Standalone brief. If the tutor ever confuses you, this file is the whole milestone. Read it and
> work straight from it.

---

## Why this is Monday's conversation, rehearsed

Say the situation plainly, because it's exactly the one waiting for you next week. Your route finder
began life as `evacuation_routes.py`, a script bolted onto the *side* of the analysis. At the M3
split you moved its Dijkstra into `toolkit/routes.py`, where it belongs. But the finder still does
something a side script does and a package citizen doesn't: **it re-implements the plumbing the
package already provides.** Open the sweep and you'll see it parse `run.json` by hand, load each
timestep off disk itself, loop the sources against the steps in its own code, and hand its results
back for the CLI to write out. Every one of those is orchestration `pyrosim` already solved.

Here's the uncomfortable part: **it works.** It runs, it produces the paper's Fig. 4 / Fig. 5
numbers, it shipped a result. Nothing is *broken*. That's exactly why the side-script pattern is so
easy to leave in place, and exactly why leaving it in place is the junior move. A duplicated
orchestration layer carries two costs a working script hides:

- **Every upstream improvement passes it by.** When `pyrosim` makes `SimRun` load lazily, validate a
  new manifest field, or handle a corrupt frame more gracefully, the whole ecosystem gets it for
  free. Except your side script, which re-implemented that layer and now silently lags the package
  it's built on.
- **Every bug in the duplicated plumbing is yours alone to own.** The manifest parse, the timestep
  loop, the file-writing: you wrote them, so you maintain them, debug them, and answer for them. The
  package maintainer wrote and tested that same logic once, for everyone. You've volunteered to
  maintain a second, worse copy.

"Wire in, don't script around" is the senior instinct that fixes both at once: **find the extension
seam the package already exposes, and plug your computation into it.** Then your code holds only the
part that's actually yours (the Dijkstra), and inherits everything else. (Companion:
[use established interfaces](../companion/index.html#established-interfaces), the principle you meet
here.)

That's Monday's conversation, rehearsed. When you propose your real new method to the maintainer of
your real upstream project, you want to be able to say: *"my addition already speaks your package's
language, here's the stage implementation,"* and hand over a small class that slots into their
pipeline. The posture you're avoiding is the opposite: *"here's a side script that re-does half of
what your package does."* The first is a contribution. The second is a fork waiting to rot. This
milestone is where you practice being the first kind of contributor.

---

## Find the seam: read the upstream docs *before* you write anything

The move that separates this from a rewrite is that **the seam is discoverable.** A well-built
package documents how it expects to be extended, so you *read* it instead of reverse-engineering it.
Before you touch a line of your own code, go read `pyrosim`'s own documentation for exactly this:

- **`pyrosim/README.md`**: the section titled *"Writing a custom analysis,"* including its worked
  example.
- **`pyrosim/src/pyrosim/pipeline.py`**: the module docstring and the two objects it documents.

`pyrosim`'s README states the contract in one sentence. Quote it into your notes, because it's the
whole milestone in a line:

> To add a custom analysis, implement `AnalysisStage` and pass it to `run_pipeline`. Do not
> re-implement run loading, timestep iteration, or result writing.

Now answer three questions **in writing** (a scratch file, a few lines each) before you code. This is
the same research-before-plan discipline as the archaeology dig. The reading is the point, and
writing the answers forces you to actually find them:

1. **What protocol does an extension implement?** Name it, and describe the shape it asks of your
   code: what your class must expose for the runner to accept it.
2. **What does the runner do for you?** List, concretely, every concern `run_pipeline` handles so
   that your code doesn't have to. (Read its docstring; it enumerates them.)
3. **What does your code stop doing?** Map each concern from question 2 onto a specific piece of your
   *current* route sweep that becomes redundant the moment you wire in.

If you answer question 3 honestly, you'll notice the punchline: **the three things the upstream
sentence tells you not to re-implement (run loading, timestep iteration, result writing) are exactly
the three things your sweep hand-rolls today.** The seam was designed for your situation. Wiring in
gives your code the shape it should have had all along.

---

## EB-10: the work

Four behaviors define "done." Design the details yourself; these are the commitments.

### 1. The toolkit becomes an installable package

Right now `toolkit/` is a folder you can only run as `python -m toolkit.cli` from the repo root. Make
it a real, installable Python package:

- A `pyproject.toml` for the toolkit, so `pip install -e ./toolkit` exits 0 on a clean environment.
- It declares its dependencies (including `pyrosim`, the package it analyses).
- A **console entry point**, a real command name, so that after install the runner works **from any
  directory**, not just the repo root. `emberline --help` from your home folder should print the
  usage.

This is what turns a pile of scripts into a *component* other code can depend on. (Companion:
[modularity & reusability](../companion/index.html#modularity): the toolkit stops being a private
script and becomes a thing with a name, a version, and a boundary.)

### 2. The analyses become stages, run through the upstream runner

Implement `pyrosim`'s `AnalysisStage` protocol for your computations (the route finder above all,
since it's the one hand-rolling orchestration, and the cluster analysis alongside it), then execute
them through `run_pipeline`. The runner opens the run, iterates the timesteps, creates the output
directory, and writes each stage's result. Your stage contains **only its own computation** and
leans on the runner for everything around it, exactly as the upstream docs describe.

### 3. Delete the hand-rolled plumbing

This is the deliverable, and it's a subtraction. Wiring in means deleting the old machinery, because
the runner now does its job:

- The by-hand `run.json` parse **goes**: the runner opens and validates the run for you.
- The per-timestep globbing and loading **goes**: you read snapshots through the run object the stage
  is handed, never off disk yourself.
- The CLI writing each stage's result JSON **goes**: the runner writes each result itself.

The test is blunt: **if your stage still opens `run.json` or globs the `steps/` directory, it's a
side script wearing a stage costume.** And watch for the code the deletion strands: a loader helper
that existed only to feed the old by-hand path is now dead code with no callers, so delete it too
(git is the safety net, as always). What *survives* is the part that was ever really yours: the
Dijkstra, the seeded source draw, the reduction to metrics, and the parameters that drive them (the
reserved `--n-workers` flag included, still inert, it earns its effect later).

### 4. Same numbers, through new plumbing

You changed *how* data reaches the algorithm. The algorithm itself is untouched, so the numbers must
not move. The regression suite (the fast slice every run, the full sweep behind `--run-slow`) stays
green across the rewire. That green suite is the entire proof of this milestone: **identical
published numbers, produced through the package's seam instead of your own plumbing.** If a number
shifts, the wiring changed something it shouldn't have (see the hints; ordering is where routes
numbers silently move).

---

## What "installable" actually buys you

The `pip install -e` step can feel like ceremony. But each property it gives you is one you'd lose as
a loose folder of scripts:

- **Imports that resolve from anywhere.** `import toolkit` works in a notebook in another directory,
  in a test runner, in a SLURM job's working dir, not just when you happen to be standing in the repo
  root with your `PYTHONPATH` lined up by luck.
- **A real command name.** `emberline …` instead of `python -m toolkit.cli …`: self-documenting,
  discoverable with `--help`, and stable even if you move the files.
- **Declared dependencies.** The `pyproject.toml` states what the toolkit needs to run, so a fresh
  environment can be built from it instead of from tribal knowledge.
- **The thing you can hand a colleague.** "`pip install -e ./toolkit`, then `emberline --help`" is a
  handoff. A folder of scripts with an implied working directory and an assumed `PYTHONPATH` is a
  support ticket. This is the artifact your real `tools` repo has to become.

(Companion: [the principles index](../companion/index.html#principles-index) cross-links each mess
you met this weekend to the principle it teaches; this milestone is the *established interfaces*
entry.)

---

## Definition of done

Mirrors EB-10 in [`docs/BACKLOG.md`](../BACKLOG.md):

- [ ] `toolkit/` installable: `pyproject.toml`, `pip install -e ./toolkit` clean, console entry point
      works from anywhere.
- [ ] The route-finder (and the cluster analysis alongside it) implements `pyrosim`'s `AnalysisStage`
      and runs through `run_pipeline`. The hand-rolled globbing/loading/writing that began life in
      `evacuation_routes.py` is deleted (wherever your split moved it), and the side-script pattern
      retired for good.
- [ ] Suite green (fast slice + `--run-slow` sweep, the numbers didn't move), PR merged after review.
      This PR is Monday's real conversation, rehearsed.

**Estimated time:** ~1.5 h.

---

*Stuck? Ask the tutor for a hint. It escalates in three levels (nudge → direction → walkthrough) and
won't wire it in for you. If the tutor confuses you at any point, this brief is self-sufficient:
everything you need to finish M5 is above.*
