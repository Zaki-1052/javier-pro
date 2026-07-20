<!-- docs/milestones/02-regression-license.md: M2 brief: regression tests as a refactoring license -->

# M2: Pin the science: the regression license

**Sprint 2 · tickets EB-05 (+ EB-06, optional) · ~1.5 h**
**Definition of done from this milestone on:** regression suite green **+** PR merged **+** tutor review passed.

> Standalone brief. If the tutor ever confuses you, this file is the whole milestone. Read it and work straight from it.

---

## Why this is the highest-payoff hour of the weekend

Right now the paper's numbers are protected by nothing but your own memory and nerve. `fire_stats.py`
prints its four Table 2 statistics next to the published values every run, and you *eyeball* the deltas.
That works until the run you forget to eyeball, or the refactor three weekends from now that quietly
shifts a number by 4%. Everything M3 through M6 asks you to do is dangerous under those conditions:
delete dead code, carve the tree into `paper/` and `toolkit/`, pull magic numbers out into CLI flags,
move a serial loop onto a process pool. Any of those can change a published number by accident, and
nothing today would stop it or even tell you.

A regression suite turns *"I hope I didn't break it"* into *"the suite is green, so I didn't."* That's
the entire trade. From the moment this suite passes, **green = permission to change anything.** The
faith-and-fear era of refactoring ends here. You get a refactoring *license*, and it's the single
most transferable habit in the bootcamp.

**The transfer is exact.** Before you split your real `analysis` repo next week, you pin its numbers
first. Same move, same reason. You don't reorganize a paper's code until a test can tell you the paper
still says what it said.

---

## EB-05: The regression suite (~1 h)

### What you're building

A `tests/` directory at the repo root, holding two files:

- **`conftest.py`**: the plumbing. It puts `analysis/utils/` on the import path so the tests import the
  *real* pipeline code, and it provides a session-scoped fixture that locates the generated run from the
  `EMBERLINE_DATA` environment variable.
- **`test_regression.py`**: the pins. It imports the compute functions out of `fire_stats.py`, runs the
  Table 2 pipeline over the loaded run, and asserts each result against `analysis/utils/published.py`.

You're pinning **the four Table 2 numbers**: the cluster count, the largest cluster's size in cells, the
mean cluster size, and the final burned fraction. Their canonical values already live in `published.py`
(`N_CLUSTERS`, `LARGEST_CLUSTER_CELLS`, `MEAN_CLUSTER_CELLS`, `FINAL_BURNED_FRACTION`), next to the
tolerance `RTOL`. That file is your one source of truth. Assert against it.

### The shape rules (this is the actual lesson)

- **Import the real compute functions; never copy code or numbers into the test.** The suite has to
  exercise the exact functions the pipeline runs. The instant you paste a literal `1996` or re-implement
  the cluster count in the test, you're pinning a *copy* that can silently drift from the code, which is
  the opposite of what a regression test is for. Import `fire_stats`, import `published`, and let both be
  the truth.
- **Assert against `published.py` with an explicit relative tolerance** for the floating-point numbers:
  `np.testing.assert_allclose(computed, published.MEAN_CLUSTER_CELLS, rtol=published.RTOL)`.
- **Use exact `==` for the integer counts.** A cluster count is discrete; a tolerance there would hide a
  real merge or split of two clusters into one. Counts are equal or they're wrong.
- **A missing `EMBERLINE_DATA` must fail hard and legibly, never skip.** A suite that skips when it can't
  find its data reports green while pinning *nothing*, which is worse than useless: green is supposed to
  mean the numbers still hold. If the variable is unset or the directory is missing, the fixture should
  fail with a message that tells the reader exactly which two commands fix it.
- **Structure the assertions so a red run names *which* number moved.** When you break something in M3,
  you want the failure to point straight at the mean cluster size, so you know what shifted the moment
  you see red.

### Why tolerances, in two sentences

Floating-point operations reorder across platforms and across refactors, so a sum accumulated in a
different order lands a few ULPs off the same true answer, and bit-exact equality would fail on a change
that isn't a change. `rtol` accepts the same number even when the bits differ: it passes genuine equality
and still fails a genuine shift, which is exactly the line a regression test needs to draw.

### Pin today's behavior, warts and all

The script thresholds the burn-probability map at `0.55` and drops clusters under `12` cells. Those are
magic numbers you'll rip out and turn into CLI arguments in M4. **Today**, though, they're what the
paper's numbers were computed with, so your test has to mirror the script's exact values. Don't reach for
a "better" choice. A regression test pins what the code actually does today. Improving the threshold is
M4's job; pinning it is this one.

### The break-then-fix proof (actually do this one)

A suite you've never watched fail is a suite you're trusting on faith. Prove it bites:

1. Run the suite green: `python -m pytest -q`. Read the tail: all green, `EMBERLINE_DATA` found.
2. In your test, temporarily change the burn threshold it computes at. Nudge the `0.55` your test mirrors
   to a nearby value, then rerun.
3. Watch the **size-based** assertions go red while the others hold. Read the failure: it should name the
   number that moved.
4. Revert your change. Rerun. Green again.

That four-step loop is what earns the license. If a threshold change *didn't* turn something red, your
suite isn't pinning what you think it is. Fix that before you go further.

### The first full PR cycle

This is the first pull request of the weekend, and the cycle itself is the lesson: branch → commit → push
→ PR → review → address → merge. Run these in your own terminal.

```
# 1. Branch off main (never commit the suite straight onto main)
git switch -c test/regression-suite

# 2. Stage and commit ONLY the suite (reverted to green — the break-proof change is not committed)
git add tests/
git commit -m "test: pin Table 2 regression numbers (EB-05)"

# 3. Push the branch and set its upstream
git push -u origin test/regression-suite
```

Then open the PR. Two equivalent ways, pick one:

```
# Option A — GitHub CLI
gh pr create --title "Pin Table 2 regression numbers" \
  --body "Regression suite pinning fire_stats.py's four Table 2 outputs against published.py. Green on the untouched tree; break-then-fix verified, then reverted. This is the refactoring license for M3 onward."
```

**Option B, the web UI:** the `git push` above prints a "Create a pull request" URL you can click, or open
`https://github.com/<your-username>/<your-repo>/compare/test/regression-suite?expand=1` and hit **Create
pull request**. Replace `<your-username>` and `<your-repo>` with your own. That repo is the private one
you pushed in M0.

Now the review. **The tutor reviews the actual diff like a staff engineer** (`git diff main...test/regression-suite`)
and will leave at least one substantive comment: a real design observation worth engaging with. Address it
(push a follow-up commit) or push back with a genuine technical argument. Don't rubber-stamp it and don't
quietly close it. Responding well to review is a skill you're practicing here, so treat it as one.
Approval is withheld until the comment is resolved one way or the other.

Once approved, merge. The **Merge pull request** button in the web UI is the friendly path, or
`gh pr merge --squash --delete-branch`. Then bring `main` up to date locally:

```
git switch main
git pull
```

Suite green **and** PR merged **and** review passed: that's the definition of done now, and it stays the
definition of done for every milestone after this.

---

## EB-06: Rebase side-quest (optional, ~0.5 h)

Optional, and genuinely low-stakes. This exists so you can watch the DAG *move* instead of reading about
it, the thing you said you find murky.

**What `practice/rebase` is.** A short throwaway branch shipped with the repo for exactly this exercise.
Nothing depends on it; nothing you do to it can hurt the bootcamp. It has three tiny commits forked off an
older point of `main`, and `main` has since gained one commit that touches the same line of `README.md`
prose. That's a deliberate, single-line collision waiting for you.

**The exercise:**

```
git switch practice/rebase
git log --graph --oneline --all      # BEFORE: see the fork — two lines of history diverging

git rebase main                      # replay your three commits on top of main; stops at the one conflict
# ... resolve the conflicted README line (see below) ...
git add README.md
git rebase --continue

git log --graph --oneline --all      # AFTER: your commits now sit on top of main — one straight line
```

**Resolve by synthesis.** The conflict is one line of README prose: `main` phrases the tagline one way,
your branch phrases it another. The right resolution keeps *both* ideas in one line. That's the whole
skill of conflict resolution: you read two intents and compose them. Grabbing "ours" or "theirs" wholesale
skips the actual work. (If it goes sideways at any point, `git rebase --abort` puts everything back exactly
as it was. Told you it was low-stakes.)

**What to look at.** Compare the two graphs. Your three commits are still there and still make the same
changes (*same patches*), but they've got **new SHAs**, and the old fork is gone from the picture. Ask why
the SHAs changed even though the diffs didn't: a commit's identity includes its parent, so replaying a
patch onto a new base gives you a *new commit* by definition. The originals still exist, just out of view;
`git reflog` still lists them.

Save the before and after `git log --graph --oneline` output into your session log with one sentence on
what moved and why the SHAs changed (that's EB-06's second acceptance criterion).

**Reference:** companion → [Git internals, drawn properly](../companion/index.html#git-internals). The
[merge vs. rebase](../companion/index.html#merge-vs-rebase) diagram mirrors this exact branch shape; the
[commit DAG](../companion/index.html#commit-dag), [branch-as-pointer](../companion/index.html#branch-pointer),
and [what HEAD is](../companion/index.html#what-is-head) panels explain why the graph and the SHAs move
the way they do.

---

## Definition of done

**EB-05 (required):**

- [ ] Pytest suite pins the numbers `fire_stats.py` currently produces, asserting against `published.py`
      with explicit tolerances (`np.testing.assert_allclose(..., rtol=...)`); no hardcoded copies of the
      values.
- [ ] Suite green on the untouched tree; deliberately breaking a threshold makes it fail (proved once,
      then reverted).
- [ ] Delivered via the full cycle: branch → PR → tutor review → merge. First PR of the weekend.
- [ ] **DoD gate:** regression suite green + PR merged + tutor review passed.

**EB-06 (optional):**

- [ ] `practice/rebase` rebased onto `main`; the one small conflict resolved with intent, understanding
      each choice.
- [ ] `git log --graph --oneline` output before and after saved into the session log, with one sentence on
      what moved and why the SHAs changed.

**Estimated time:** ~1.5 h (EB-05 ≈ 1 h; EB-06 ≈ 0.5 h, optional).

---

*Stuck? Ask the tutor for a hint. It escalates in three levels (nudge → direction →
walkthrough), pulling from `.claude/skills/tutor/hints/M2.md`, and won't write the suite for
you. Ask for the hint rather than opening that file yourself; the escalation exists so you get
the smallest push that unsticks you. If the tutor confuses you at any point, this brief is
self-sufficient: everything you need to finish M2 is above.*
