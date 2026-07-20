<!-- docs/milestones/01-archaeology-prd.md: Milestone 1 brief covering repo archaeology (EB-03) and the PRD (EB-04) -->

# Milestone 1: Archaeology and the PRD

**Tickets:** EB-03 (map the ruin), EB-04 (write the PRD). **Estimate:** ~1.5 h.
**What this milestone really teaches:** you can't write a correct plan for a codebase you haven't
mapped. Hand an AI assistant that same codebase and tell it to "modernize this," and it'll plan
confidently from whichever file *looks* most authoritative, alive or not.

---

## Why this milestone

You already lived this. The paper came out of a repo that grew one script at a time, and by the
end the structure that *looks* like the project (the top-level runner, the notebooks with the
figures in them) wasn't where the living code was. The code that actually produced your numbers
had migrated into a couple of overloaded utility scripts, and the impressive-looking scaffolding
around it had quietly gone dead. You know this feeling. Next week you have to split that real repo
apart. This weekend you rehearse the move on a stand-in with the same shape.

Here's the failure this milestone inoculates you against. Open a session, point Claude Code at a
tangled `analysis/` tree, and say "plan a refactor." A capable model reads the most
official-looking file (the runner with the docstring and the argparse, or the notebook that
carries the paper's prose) and hands you a fluent, confident plan built on top of it. If that file
is dead code, the plan is fluent, confident, and wrong. It'll reproduce the wrong numbers and tell
you it preserved everything. Fluent and confident can still be flat wrong.

The defense is order. **Research → plan → implement → verify**, and the research is the part that
earns the plan its trust. Skip it and the plan is confident guessing. This milestone is the first
two words: map the ground for real, *then* write the plan. Nothing gets refactored today.
(Companion: [research → plan → implement → verify](../companion/index.html#plan-then-implement).)

---

## EB-03: Map the ruin before touching it (~30 min)

**Deliverable:** a short `docs/archaeology.md`, survey-length. It has to contain these five
sections:

1. **Living code:** the files that actually run and produce the paper's numbers. For each, one
   line on what it produces.
2. **Dead code:** files that *look* like they run but don't. Say what's wrong in one line each
   (enough that a reader knows why it's dead; you don't need to fix it).
3. **Data flow:** how data moves through the code that runs. At minimum, trace the two scripts in
   `analysis/utils/` from input to output. A small diagram is fine.
4. **The discrepancy:** at least one place where the prose, comments, or documentation disagree
   with what the code actually does. Record it, and rule on it: which is ground truth, and *how do
   you know?* State the reasoning, and show what convinced you.
5. **Method note:** how you did the sweep and how you verified it (see below).

### Method: a subagent sweeps, you verify

Do the file-level sweep (which files exist, which import what, which reference which) with a
**read-only subagent**. It fans out across a tree faster than you do, and it won't be the one
deciding what "looks important," which is exactly the bias you're trying to dodge.

Then verify every load-bearing claim **yourself**, against the source, with your own eyes. The
step earns its keep: a subagent can be confidently wrong in precisely the way an AI planning from
the wrong file is wrong, which is this whole milestone in miniature. Anything that'll steer your plan
(which files are alive, what each one produces, where the prose lies) you re-check by hand before
you write it down. **The subagent gives you a faster pair of eyes. The judgment stays yours.**

### Questions your map has to answer (answering them is the work; the brief won't)

- **Which files actually run?** In M0 you ran the two scripts in `analysis/utils/` and watched them
  print. But the tree also has a top-level runner (`run_analysis.py`) that looks like the entry
  point, and two notebooks that look like the analysis. Do they run, or just look like they do?
  *Run them* and read what comes back; that question settles itself in thirty seconds of terminal
  time.
- **What does each producing script produce, and how do you know those are the paper's numbers**
  rather than numbers that merely look right? "It printed some stats" isn't evidence. Something
  already in this tree knows what the published numbers are; use it. Say, in your map, how you
  established that a given script reproduces the manuscript rather than an approximation of it.
- **Where do the docs, comments, or prose disagree with the code, and when they do, which do you
  trust, and why?** Code executes; prose doesn't. That's a strong prior. It can still be wrong, so
  show your reasoning.

### A contradiction with no recorded reason is itself the finding

When you turn up a value or a claim that contradicts the code, and you go looking for *why* it was
changed (a comment, a commit message, a notebook cell) and find nothing, no recorded reason
anywhere: you've hit the important part. **That silence is the finding.** A decision that moved a
published number and was never written down is the single most expensive thing in a research repo,
because nobody (not you in six months, not a collaborator, not an AI reading the tree) can tell
whether it was deliberate or a bug. Write it down. Flag it. You'll resolve it later in the weekend,
when the value stops being a magic literal and becomes a documented argument. Feeling the cost now
is the point. (Companion: [the undocumented-decision cost](../companion/index.html#decision-trail).)

---

## EB-04: The PRD (~1 h)

A PRD (product requirements document) is the plan you write *before* code, so neither you nor the
AI gets to silently reinterpret the goal halfway through. In this milestone it's `PLAN.md`. But
before you write one, you're going to read one, critically.

### First: mark up a bad plan (do this before anything else)

Below is a first-draft PRD an AI assistant produced for *this exact refactor*. It reads clean and
confident. That's the trap: fluent prose can pass for a verified plan, and approving an AI-drafted
plan because it *sounds* right is precisely how architectural shortcuts get built into a project.
(Companion: [how to critique an AI-drafted plan](../companion/index.html#reading-ai-plans). While
you're there, read the short note on making models use plain names; it'll save you decoding
alphabet soup all weekend.)

> ## PRD: Analysis Modernization
>
> **Goal.** Refactor the analysis codebase to be robust, clean, and maintainable, following
> software engineering best practices throughout.
>
> **Approach.** The legacy `analysis/` directory has accumulated technical debt. We will
> rewrite it as a modern, well-structured package with clear separation of concerns. The
> notebooks contain the core analysis logic and will serve as the specification for the
> rewrite. Since the simulation is deterministic, results will match automatically.
>
> **Milestones.**
> 1. Rewrite the analysis as a clean package (day 1)
> 2. Improve code quality and add error handling (day 1)
> 3. Modernize `pyrosim` to current standards while we're in there (day 2)
> 4. Add tests (day 2, time permitting)
>
> **Success criteria.** The code is significantly cleaner and easier to maintain. All
> functionality is preserved.

**Your task:** find **at least three concrete defects.** For each one, *quote the line* and *name
the failure*: is it a vague goal, an unstated assumption, a missing verification plan, scope creep,
the wrong order of operations? Name it. Saying "it's vague" just hands the problem back. Compare:
"'Robust, clean, maintainable' is a goal no reviewer could check and no test could fail." That's a
critique someone can act on. The archaeology you just did is live ammunition here: one of these
defects is an assumption your map directly contradicts.

**Commit your critique to the tutor before you ask for its read.** The exercise trains *your* eye;
checking your list against the answer key first defeats the purpose. (Working without the tutor?
Write your markup down, in the file or a scratch note, before you open the L3 hint. Same rule, you
enforce it.)

### Then: write your own `PLAN.md`

A real PRD for this refactor. Required sections:

- **Goals:** what the refactor produces. Every goal has to be something a reviewer could *check*.
- **Non-goals:** what you're deliberately *not* doing. This fences the work in; the flawed excerpt
  above had no such fence, which is why it wandered into rewriting an upstream package.
- **Target architecture:** where the code lands. The shape is a frozen, reproducible `paper/` (the
  numbers, exactly as published) and a reusable `toolkit/` (the code, parameterized). Sketch the
  structure and state the rule about which side depends on which.
- **Milestones:** the ordered path from today's mess to that architecture. Order matters; one step
  protects the others.
- **Verification plan:** how you'll know, at each step, that the paper's numbers didn't move.
- **Risks:** what could go wrong, and what you'll do about each one.

**The one rule that kills most bad PRDs: no untestable adjectives.** "Robust," "clean,"
"maintainable," "modern" aren't requirements. A reviewer can't check them and a test can't fail
them, so the executor (human or AI) gets to reinterpret them into whatever's convenient. Every goal
you write has to be checkable. Here's the transformation you're doing to every line:

> "make it robust" → "`pip install -e ./toolkit` exits 0, and the regression suite passes from any
> working directory."

The first is a vibe. The second is a goal a reviewer can run. (Companion:
[why PRDs](../companion/index.html#why-prds).)

### The marinate gate (before you ask for approval)

Before you send the PRD to the tutor for review: **step away from the screen.** Genuinely. Get up,
get water, walk, do something that isn't this repo. Then come back and reread the PRD *cold*, asking
one question: **what did we forget?** AI compresses the typing. The thinking still takes what it
takes. You're the accountable party for this plan, and a rested brain is part of the toolchain. The
tutor will close its turn and wait for you to say **"I'm back"** before it reviews. No timer, no
nagging. The discipline is yours. (Companion:
[away-from-keyboard discipline](../companion/index.html#marinate).)

### The review

The tutor reviews the PRD like a staff engineer: it *will* push back, and it *will* withhold
approval until you've addressed the pushback. **Addressing the pushback is the exercise.** A plan
that survives a real review is the deliverable. A plan rubber-stamped on the first pass taught you
nothing, which is exactly the failure mode of a plan rubber-stamped by an eager AI.

---

## Definition of done

- [ ] Written map (`docs/archaeology.md`): living code, dead code, and the data flow of the two
      utils scripts.
- [ ] The threshold discrepancy between notebook prose and the code found and recorded, with the
      honest answer to "which is ground truth and how do you know?"
- [ ] At least the file-level sweep done by a read-only subagent, results verified by you.
- [ ] The flawed-PRD excerpt in the brief marked up first: at least three concrete defects found
      (vague goal, unstated assumption, missing verification).
- [ ] `PLAN.md` written: goals, non-goals, target architecture (paper/ + toolkit/), milestones,
      verification plan, risks. No "robust", no "clean", no untestable adjectives.
- [ ] Marinate gate honored: real away-from-screen break before asking for approval, then a
      fresh-eyes reread.
- [ ] Tutor staff-review passed (expect pushback; addressing it is the exercise).

---

*Stuck? Ask the tutor for a hint. It escalates in three levels and won't hand you the map. If the
tutor confuses you at any point, this brief is self-sufficient: everything you need to finish M1 is
above.*
