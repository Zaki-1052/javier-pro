<!-- docs/milestones/03-reorganize-split.md: M3 brief: bury the dead, fix portability, split paper/toolkit -->

# M3: Reorganize and split

**Sprint 3 · tickets EB-07 (bury the dead), EB-08 (the split) · ~2.5 h**
**Definition of done:** regression suite green **+** PR merged **+** tutor review passed.

> Standalone brief. If the tutor ever confuses you, this file is the whole milestone. Read it and
> work straight from it.

---

## Why this milestone

This is the big one, and it's the exact move you'll make on your real repo next week. You've got a
paper that has to **freeze**: numbers pinned, reproducible forever, never touched again. And a
toolkit that has to **live**: reused, parameterized, eventually installed and run on new data. Right
now both are tangled together in one `analysis/` tree, with dead code, drifted copies, and an
absolute path to a machine that isn't yours. M3 carves the one tree into two, a frozen `paper/` and
a reusable `toolkit/`.

The hard part of this milestone is emotional. **Deleting code you spent months writing feels like
destroying evidence.** Git retires that feeling, and this weekend is where it goes away. You've got two
things the you-of-six-months-ago didn't:

- **Git is the safety net.** Nothing committed is ever lost. A deleted file lives on in history and
  comes back with one command. Git keeps a perfect copy while you move the file out of your working
  tree.
- **The M2 regression suite is the license.** Green means the paper's numbers still hold. From M2
  on, you delete and move code, then run the suite. Green says you were right; red says look again.
  The suite turns *"I hope I didn't break it"* into *"the suite is green, so I didn't."*

With both of those, bold deletion is safe and reversible. Feel that here, on a stand-in, so next
week you do it on your real code without flinching. The suite stays green through **every** step of
this milestone. That's the whole game.

---

## EB-07: Bury the dead (~1 h)

Three moves, in order: delete the dead, fix the paths, get the artifacts out of the code tree.

### Delete what your map declared dead

In M1 you wrote `docs/archaeology.md`: living code, dead code, the data flow. That map is now your
delete list. **Your call, your map; the suite decides whether you were right.** Don't re-derive
what's dead, you already did the dig. Delete the files your map named as dead, commit, and run the
suite. If it's green, nothing living depended on what you removed, which is the definition of dead
code. Let the suite sign off. Your nerves don't get a vote.

**Cite the commit. That's the discipline that makes deletion safe.** After you commit the deletion:

```
git log --oneline -1
```

That prints the SHA of the burial commit. The files aren't gone. They live in that commit's parent
and every commit before it, and `git show HEAD^:analysis/run_analysis.py` prints any of them
straight back to your terminal. **Name the burial commit in the PR description:** "removed the dead
runner and broken notebooks in `<sha>`; recover with `git show <sha>^:<path>`." That one line is what
turns an irreversible-feeling delete into a documented, one-command-reversible move. The trail
records where the body is buried; that's why you can bury it boldly.

### Kill the hardcoded user paths

The living scripts resolve their data directory like this:

```python
DATA_DIR = os.environ.get("EMBERLINE_DATA", "/Users/jrivera/fire_project/data/run_final")
```

An absolute path to one person's laptop, baked in as the fallback. On any other machine that
fallback is a landmine. It points at a directory that isn't there, and if some directory by that
name did happen to exist, you'd silently load the wrong data. The fix: **data location becomes an
explicit argument, end to end.** The code takes the run directory as a parameter (or a required
environment variable with **no** absolute fallback) and refuses to guess. Deleting the dead files
removes the worst offenders (the notebooks and the dead runner carried the raw path with no escape
hatch at all); the survivors' fallback defaults have to go too.

Verify it with one grep over the code you're keeping:

```
grep -rn "/Users/" <the tree you keep>
```

That `grep -rn "/Users/"` must come back **empty**. (At this point the tree you keep is still under
`analysis/` plus `tests/`; the `paper/`/`toolkit/` split happens in EB-08. Grep whatever survives.)
The regression suite already passes the run directory into the loader explicitly, so removing the
module-level default keeps it green. Confirm that.

### Get the artifacts out of the code tree

Generated simulation output, pickled result dumps, and rendered figures are artifacts of running
the code. They aren't source, and they don't belong in the repository. Code and data live in
separate places: the repo holds the code, and the data, logs, and figures live outside it, in a
directory the code is *pointed at* (you already do this: `--out data/out`,
`EMBERLINE_DATA=$PWD/data/out`). Make sure the generated-data directory, the figures directory, and
any results dump are gitignored.

The companion has the full research-workspace anatomy, and it's worth reading now, because this is
the layout you'll impose on your real repo next week.
[organizing a research workspace](../companion/index.html#research-workspace) covers where the
generated data and logs live relative to the code
([code vs. data separation](../companion/index.html#data-outside-repo)), where `scripts/` belongs (a
level *above* the package), and why the dependency repo goes in as a submodule so your AI tools can
read the upstream source ([project anatomy](../companion/index.html#workspace-anatomy)). It also
walks the laptop↔HPC git-sync pattern that this whole separation enables
([HPC sync](../companion/index.html#hpc-sync)).

**Suite green** closes EB-07.

---

## EB-08: The paper/toolkit split (~1.5 h)

This is the surgery. It has a required order: **plan under raised effort, marinate, then execute.**
Don't start moving files before the plan exists.

### First: plan the split in plan mode, reasoning raised

Two settings before you plan anything:

- **Enter plan mode.** `Shift+Tab` cycles the permission mode `default → acceptEdits → plan`; the
  status bar shows which one you're in. In plan mode Claude is **restricted to reads**: it can't
  edit a single file until you approve the plan. That restriction is the entire point. You're
  forcing the plan-before-code discipline the tool will otherwise skip straight past.
- **Raise the reasoning.** Set `/effort max` for the planning session, or type `ultrathink` in the
  planning prompt to escalate just that turn; both are real, documented controls you met in M0.
  Deliberately raising reasoning at a real design gate is the durable practice, and a tree
  restructuring where the regression suite has to stay green at every intermediate step is exactly
  that kind of gate. (Companion: [Claude Code feature map](../companion/index.html#feature-map).)

Now plan the split **against your own PRD's target architecture**: the `paper/`/`toolkit/` shape
*you* designed in M1. It's your plan, so hold yourself to it. The plan has to produce two concrete
things:

- **A per-file disposition.** For every file that survived EB-07, one line: keep, move to `paper/`,
  move to `toolkit/`, or split across both, plus one reason. The interesting case is the ~120-line
  figure builder that mixes IO, compute, and plotting in a single function. It gets **split apart**:
  IO to the loader, compute to the stats code, plotting to a figure helper. That's separation of
  concerns made physical. (Companion:
  [separation of concerns](../companion/index.html#separation-of-concerns).)
- **A sequence that keeps the suite green at every intermediate commit.** No big-bang commit where
  everything moves at once and the suite goes red in the middle. Order the moves so each commit is
  independently green: relocate a module and update everything that imports it, **including the
  test**, in the *same* commit.

### Then: the marinate gate

Before you execute the plan, **step away from the screen.** Genuinely: get up, get water, walk, do
something that isn't this repo. Then come back and reread the plan *cold*, asking one question:
**what did we forget?** AI compresses the typing. The thinking is still on you. You're the
accountable party for this restructuring, and a rested brain is part of the toolchain. The tutor
will close its turn and wait for you to say **"I'm back"** and what you found. There's no timer.
The discipline is yours. (Companion: [away-from-keyboard discipline](../companion/index.html#marinate).)

### Then: execute, holding the invariants

The exact module names are **yours**. Your PRD named them, and this brief won't second-guess them.
Here's what has to be true at the end, whatever you called things:

- **The regression suite pins the same numbers through the new paths.** Same values, new imports.
  Identical, down to the last digit. If a number moved, the split altered a computation somewhere;
  stop and find it before you go further.
- **Exactly one loader definition in the whole tree.** The copy-pasted `load_run_steps` dies here.
  Burying the notebooks in EB-07 already killed two of its three drifted copies; the split makes the
  one surviving loader the single canonical definition that *every* consumer imports. If you can
  `grep` two definitions of the same load function, you're not done.
- **The paper side imports the toolkit side, never the reverse.** The frozen reproduction depends on
  the reusable code; the reusable code knows nothing about any one paper. `from <toolkit> import …`
  inside `paper/` is correct. `from paper import …` inside `toolkit/` is a dependency inversion that
  chains your reusable library to one manuscript forever. Never do it.
- **One working notebook on the paper side that reproduces Table 2 and prints deltas of zero.**
  **Rebuilt clean from scratch.** The dead notebooks are buried; you don't exhume them. The new
  notebook is thin. It *calls* the toolkit functions (the same ones the regression suite pins) and
  compares against the published numbers. The logic lives in the toolkit; the cells just call it.

### Optional: the ultracode multi-agent demo (skippable, no loss)

If you're curious and on a model or account that supports it: `/effort ultracode` turns on
multi-agent orchestration for large audits and sweeps. Point it at a **read-only** audit of the
pre-split tree: "map every place the loader is defined and every place the thresholds appear, before
I move anything." It's just a demonstration of what multi-agent effort looks like on a real audit.
(Companion: [feature map](../companion/index.html#feature-map).) Entirely optional, account- and
model-dependent, and skipping it costs you nothing in this milestone.

---

## Definition of done

**EB-07 (bury the dead):**

- [ ] `run_analysis.py` and the broken notebooks deleted (git is the safety net; cite the commit that
      still has them).
- [ ] Hardcoded user paths gone; data location comes from config/arguments; repo runs from any
      checkout location.
- [ ] Data and figures live outside the code tree per the research-workspace conventions.
- [ ] Regression suite green.

**EB-08 (the split):**

- [ ] Split architecture planned in plan mode with reasoning raised (`/effort max`, or `ultrathink`
      in the planning prompt) BEFORE any file moves; plan approved by tutor; marinate gate honored.
- [ ] `paper/` holds the frozen reproduction path (working notebook, pinned env notes, regression
      baseline); `toolkit/` holds the reusable, parameterizable code; one shared loader (the
      copy-paste dies here); the paper side imports the toolkit side, never the reverse.
- [ ] Regression suite green across the split (imports updated, numbers unchanged).
- [ ] **DoD gate:** suite green + PR merged + tutor review passed.

**How to ship it:** one PR per ticket is the obvious default: bury in one reviewable diff, split in
the next, so each change gets reviewed on its own. One combined PR is fine if you and the tutor agree
the diff stays readable. Either way, the suite is green before anything merges.

**Estimated time:** ~2.5 h (EB-07 ≈ 1 h; EB-08 ≈ 1.5 h).

---

*Stuck? Ask the tutor for a hint. It escalates in three levels and won't do the surgery for you. If
the tutor confuses you at any point, this brief is self-sufficient: everything you need to finish M3
is above.*
