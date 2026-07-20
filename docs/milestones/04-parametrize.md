<!-- docs/milestones/04-parametrize.md, M4 brief: a real CLI, no magic numbers, fail-fast, versioned outputs -->

# M4: Parametrize: a real CLI, no magic numbers

**Sprint 4 · ticket EB-09 (a real CLI) · ~1.5 h**
**Definition of done:** regression suite green **+** PR merged **+** tutor review passed.

> Standalone brief. If the tutor ever confuses you, this file is the whole milestone. Read it and
> work straight from it.

---

## Why this milestone is the most direct transfer in the weekend

Three bugs in your real repo **are** this milestone, shape for shape. You fix each one here on a
stand-in before you fix it for real next week:

- **The flag that doesn't exist, so the new method never runs.** The route finder (your Dijkstra,
  structurally) is fully written and never executes, because the runner grew every other stage a
  flag and never grew a `--routes`. Your route finder would run perfectly; nothing ever calls it.
  That's dead code too. M4 gives it its flag and it runs for the first time.
- **The hardcoded core count.** `N_WORKERS = 4  # my laptop`, baked into a source file, meaningless
  on any other machine. M4 turns it into `--n-workers`.
- **The buried threshold.** `burn_thresh = 0.55` and a `12`-cell minimum, inline magic numbers no
  caller can change without editing the source. M4 lifts them into `--burn-threshold` and
  `--min-cluster-size`.

One principle sits under all three: **configuration over constants.** A value that changes a
result belongs in the interface, not baked into the compute. (Companion:
[portability / config over constants](../companion/index.html#portability-config).) This is the
milestone where you build the interface that makes that true, and where the undocumented threshold
you dug up in M1 finally gets written down in the one place it can't get lost again.

---

## The teaching frame: why flags beat prompts and menus

Before you build it, get clear on why a command-line interface is the right shape for a research
pipeline, and why the two alternatives you might reach for fall short.

**Why `input()` prompts are wrong here.** The intro-CS pattern is to `input()` a value when you
need one: run the script, it stops and asks "burn threshold?", you type `0.55`, it continues. It
feels friendly and it's wrong for this. A prompt is a value that exists only in the moment you
typed it, and it vanishes the instant the run ends. Flags win on every axis that matters to science:

- **Loggable and rerunnable.** `python -m toolkit.cli --data … --burn-threshold 0.55 …` is a
  complete, self-contained record of the run. It sits in your shell history, pastes into a script,
  and reproduces the result exactly. A prompt leaves no trace of what you answered, the single
  worst property an analysis step can have. That's what motivates the **invocation receipt** below:
  the run should write down the exact arguments it ran with, so the record survives even the shell
  history being lost.
- **Batch-compatible.** A queued SLURM job runs hours after you've closed your laptop, with no
  terminal attached. It **cannot answer a prompt.** An `input()` in a batch job hangs forever or
  dies on EOF. Flags are the only inputs a scheduler can supply.
- **Composable.** Flags drop into shell loops and scripts: sweep five thresholds in a `for` loop,
  pipe the invocations into a job array. A prompt breaks the pipe.
- **Self-documenting.** `--help` lists every knob, its type, and its default. A prompt documents
  nothing until you read the source.

**Why a TUI is wrong here too.** A text user interface is a full-screen interactive app with menus
and live widgets, and it's a real, good tool for the right job: *exploratory, interactive* work
where a human is in the loop deciding what to look at next (think a data browser, a `htop`, a git
TUI). It's exactly wrong for a *pipeline*, for the same reason `input()` is: it assumes a human is
present to drive it, so it's neither loggable nor batchable. Build a TUI when the point is
exploration; build a CLI when the point is a rerunnable, scriptable, scheduler-friendly analysis.
This is the second.

**`argparse` over `click`, for now.** You'll build this on the standard library's `argparse`: zero
extra dependencies, present in every Python that exists, transfers to any cluster or container with
nothing to install. `click` and its cousins are genuinely nicer once an interface grows many
subcommands and shared options; they exist for the day you outgrow `argparse`. You're not there
yet, and reaching for a dependency you don't need is its own small defect. Start in the stdlib.

---

## EB-09: build the runner

You're replacing the dead `run_analysis.py` with one real `argparse` runner for the toolkit,
invoked as `python -m toolkit.cli …`. Design the interface yourself. The flag *spellings* below
that come straight from the backlog are fixed (they're the defect-killers); the rest of the shape
is yours to design. Six commitments define "done."

### 1. The four defect-killing flags

- `--routes` runs the evacuation-route stage. Its absence **is** the missing-flag bug; adding it
  is what makes your route finder run for the first time. Make the stages opt-in (a `--clusters` / `--routes` /
  `--figs` selection) and require at least one, so an empty invocation fails loudly instead of doing
  nothing in silence.
- `--n-workers`, accepted and **validated** (an integer ≥ 1); the hardcoded `N_WORKERS = 4` dies.
  Be honest about it, though: today it's **inert**. The route sweep still runs serially. Wiring
  `--n-workers` to actual parallel execution is the profiling milestone's job, not this one. It
  earns its place now as a validated part of the interface; it earns its *effect* later. Say so in
  its help text. A flag that silently does nothing is a trap; a flag that documents "reserved,
  lands at the profiling milestone" is an honest interface.
- `--burn-threshold` and `--min-cluster-size`, the two Table 2 magic numbers, now arguments with
  the published values as defaults (`0.55` and `12`). The magic numbers die: the compute reads
  these from the arguments, nothing is baked in.

### 2. Every knob is an argument, and every argument is validated

This goes past the three famous flags. Every value that changes a result becomes a flag with the
published default: the burn threshold, the minimum cluster size, the route slice's evaluation step,
the number of evacuation sources, and the source-placement seed. Their canonical values already
live in `paper/published.py` (`BURN_THRESHOLD`, `MIN_CLUSTER_SIZE`, `EVAL_STEP`, `N_ROUTE_SOURCES`,
`ROUTE_SEED`), so wire the defaults to that single source of truth rather than retyping the numbers.

Validation belongs in the interface itself. A count of workers or sources or a cluster size that
isn't a positive integer is meaningless; an evaluation step outside the run's real `[0, n_steps]`
range points at a frame that doesn't exist. `argparse`'s `type=` hook is where a value proves it's
usable *before* any work starts: a custom `type` that rejects a non-positive integer, a check that
the eval step lies inside the run's length. Reject bad values at parse time, before a crash lands
ten minutes into a route sweep.

### 3. Fail fast at the boundary: one sentence, nonzero exit, nothing half-written

This is where the silent skip-and-continue finally dies. The old pipeline wrapped its frame loading in
`try: … except Exception: print("warning: skipping …"); continue`, so a corrupt frame printed a
warning and the run pressed on with silently fewer frames, producing a confidently wrong number.
The rule this milestone enforces end to end: **bad input aborts; it never degrades.**

There are two boundaries and they fail differently, both loudly:

- **Bad arguments** (a `--data` directory that doesn't exist, an `--out` that isn't usable, an eval
  step out of range, a negative worker count) get caught at the CLI boundary and reported in **one
  clear sentence** with a nonzero exit, *before any output directory is created or any frame is
  read*. `argparse`'s `parser.error(...)` is built for exactly this: it prints `prog: error: <your
  message>` and exits nonzero. No traceback, no half-written run.
- **Bad data**, a frame that won't load, must **raise** and stop the run. The M3 loader already
  does the right thing (it lets a failed `np.load` surface instead of catching it); your job is to
  leave it alone rather than re-wrap it in a `try/except` that hides it again. A load failure is a
  loud, legible stop. You don't get to scroll past it. (Companion:
  [fail fast, fail loud](../companion/index.html#fail-fast).)

The test of this section: no bad input, of any kind, ever produces a partial result that *looks*
complete. It either produces the right answer or it stops and tells you why.

### 4. Versioned outputs, and a receipt of what produced them

Two reproducibility defects die here: the everything-pickle dump and the figures that overwrote
themselves every run. Replace both with structured, versioned output:

- **A per-run output directory** given by `--out`. Refuse to run into a directory that already holds
  files, so a run never overwrites an earlier run's results. The rule is simple: never clobber. A
  fresh directory per run is the cheapest version control there is.
- **Sorted-key JSON** instead of pickle. JSON is diffable, readable in any tool, and
  language-agnostic; `sort_keys=True` makes two runs' outputs compare cleanly line by line. Pickle
  is none of those and can't be trusted across environments.
- **An invocation receipt.** Alongside the results, write a small JSON file recording the exact
  arguments this run used. That's the loggable-invocation principle made durable: months later, the
  receipt in the output directory tells you precisely what produced these numbers, even if the shell
  history is long gone. (Companion:
  [the principles index](../companion/index.html#principles-index) cross-links every defect here to
  the principle it teaches.)

### 5. Write down the threshold: the M1 decision-trail debt, paid at last

In M1 you found the contradiction: the notebook prose says the burn threshold is `0.5`; the code truth is `0.55`,
carried with the comment `# 0.55 works better, ask me later`. Nobody ever asked; the reason was
never recorded. You've been carrying that debt since the archaeology dig. **M4 is where you pay it,
in the most durable place available: the interface itself.**

The `--burn-threshold` help text is documentation that *every future user reads*. It prints on
`--help`, it can never drift out of sync with the code the way a notebook cell did, and it's the
first thing anyone sees when they ask what the flag means. So the help text records three things:
the published value (`0.55`), that it's the value behind Table 2, and the honest history, that
early prose said `0.5`, the change to `0.55` predates this CLI, and it was never written down until
now. A decision that lives only in someone's head is a decision that will be re-litigated or, worse,
silently reverted. Written into the flag's help, it survives every future reader. (Companion:
[the undocumented-decision cost](../companion/index.html#decision-trail), the principle you felt in
M1 and close out here.)

### 6. Route numbers become pinnable: route regression joins the suite

Until this milestone the route finder couldn't run from the runner, so its numbers went unpinned;
the M2 suite pinned only the four Table 2 cluster stats. Now that `--routes` exists and the sweep is
reproducible on demand, the paper's route values get the same regression treatment. Add route tests
that assert the computed route metrics against `paper/published.py` (`MEAN_ROUTE_COST`,
`MAX_ROUTE_COST`, `MEAN_ROUTE_LENGTH`, and the over-time aggregates), same discipline as M2: import
the real compute, assert against `published.py`, explicit `rtol`.

There's a cost to manage, though. The **full** route sweep, one Dijkstra per source per
timestep, takes tens of seconds (~15–25 s). A test that slow in *every* run quietly taxes your
refactoring license: a suite you dread running is a suite you run less. So split it by speed:

- A **fast** route test, the single alarm-step slice, runs in the default suite every time
  (~0.2 s). It's cheap enough to stay in the tripwire.
- The **full** sweep is marked `slow` and **deselected by default**, behind an explicit opt-in
  (`pytest --run-slow`). Skipping and deselecting aren't the same thing: a skipped test still
  counts toward "green" while pinning nothing; a deselected test is *removed* from the run and shown
  in its own `deselected` count in the summary line, honestly smaller, never a silent skip dressed
  up as green. The opt-in sweep is part of the proof the profiling milestone will need (the
  parallelized sweep must still reproduce these exact numbers), so it stays available, just not on
  every run.

`argparse` for the CLI, `pytest`'s `addoption` + a registered marker + collection-time deselection
for the test split: both stdlib-and-pytest, nothing new to install.

---

## Definition of done

Mirrors EB-09 in [`docs/BACKLOG.md`](../BACKLOG.md):

- [ ] Toolkit runner built on stdlib `argparse`: `--routes` exists and runs the route-finder at
      last; `--n-workers` accepted and validated (inert until M6, where it becomes real);
      `--burn-threshold` and `--min-cluster-size` exposed with the published defaults. The inline
      magic numbers die.
- [ ] Fail fast end to end: bad arguments and missing/corrupt data raise and abort at the CLI
      boundary. No silent skips anywhere in the toolkit; outputs are structured and versioned (a
      per-run output directory, sorted-key JSON, an invocation receipt recording the exact
      arguments).
- [ ] The 0.5-vs-0.55 threshold story written down at last: the argument's help text/docstring
      records the paper's value and why.
- [ ] Route numbers now reproducible on demand → route regression tests added against `published.py`
      (fast slice always; full sweep behind `--run-slow`, deselected visibly).
- [ ] Suite green; PR merged after review.

**Estimated time:** ~1.5 h.

---

*Stuck? Ask the tutor for a hint. It escalates in three levels (nudge → direction → walkthrough)
and won't write the runner for you. If the tutor confuses you at any point, this brief is
self-sufficient: everything you need to finish M4 is above.*
