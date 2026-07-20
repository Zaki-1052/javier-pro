<!-- docs/milestones/00-orientation.md: Milestone 0 brief: orientation + Sprint 0 -->

# Milestone 0: Orientation

**Tickets:** EB-01, EB-02 · **Estimate:** ~1.5 h · **Companion:** [AI-assisted development feature map](../companion/index.html#feature-map)

This brief is self-sufficient. If the tutor ever confuses you, everything you need to finish M0 is on this page.

## Why this milestone

You installed Claude Code last week. Before you refactor anything, spend ninety minutes learning to drive the tool deliberately. Every later milestone reuses the exact features you set up here. Plan mode, subagents, effort, permissions, the documentation trail: none of them get re-taught. Today is where they land.

The setup earns its keep. Standing the environment up *is* reproducing the paper's numbers. When `fire_stats.py` prints computed-vs-published deltas of zero, you've confirmed the analysis still produces the results it was published on. That zero is your baseline. Everything you change this weekend has to keep it a zero.

Two tickets. **EB-01** gets the environment running, the numbers reproduced, and your own private repo pushed. **EB-02** is the cockpit check: deliberate, hands-on runs of each Claude Code feature you'll lean on later.

## What happens when you say "start"

Your Claude Code session becomes the tutor. At the top of every session it will:

- **State its model and where that sits on the ladder**: e.g. "I'm on Opus, your senior engineer; that makes you the staff engineer today." (The ladder is a mission below.)
- **Brief the current ticket** from the backlog in a few sentences: the story, the acceptance criteria, and the one thing the ticket is really teaching.
- **Remind you of the permission discipline** early in the weekend: file edits automatic, every command yours to approve.

It hands you commands to run in your own terminal rather than running them itself, then asks you to paste the output back. That's deliberate. Your terminal shows the full result; the tool's collapsed output can hide it, and this is a codebase where a hidden number matters. You stay in the loop on purpose.

The fastest way to grab a handed command: **`/copy`** puts Claude's last response on your clipboard, and when the response has code blocks it opens a picker so you can take just the block you want. You'll use it all weekend.

---

## EB-01: Environment up, numbers reproduced (~0.5 h)

*As the new maintainer of this analysis, I can build and run everything the paper depends on.*

Follow the README's Setup block, step for step. In short:

1. Create and activate a fresh environment (conda or venv, Python ≥ 3.10).
2. `pip install -e ./pyrosim`, then `pip install matplotlib pytest`.
3. `python -m pytest pyrosim/tests -q`: the package's own suite, green. (Trust, then verify: you're about to build on `pyrosim`, so confirm it's sound first.)
4. `python data/generate.py --out data/out` (~50 MB, under a minute, deterministic), then `export EMBERLINE_DATA="$PWD/data/out"`.
5. Run the two scripts that work today and read what they print:
   ```
   python analysis/utils/fire_stats.py
   python analysis/utils/make_figs.py
   ```

**What success looks like:** `fire_stats.py` ends with a table of computed vs published values and a `delta` column. Every delta is zero. That's the whole signal: you've reproduced the paper's numbers on your machine. `make_figs.py` writes figure files without error.

Not everything under `analysis/` runs, and that's intentional. You'll map what's real and what's dead in M1. For EB-01, the two scripts above are the ones that work.

### Create your own private repo and push

You have this repo locally with its history. Back it with a private GitHub repo that's *yours*. It's the target for every pull request from M2 onward.

1. On github.com, create a new **private, empty** repository named `emberline-bootcamp`, initialized with nothing (skip the README, the `.gitignore`, and the license). Empty means your push won't be rejected.
2. From the repo root:

```
git remote rename origin upstream
git remote add origin https://github.com/YOUR-GITHUB-USERNAME/emberline-bootcamp.git
git push -u origin main
```

`YOUR-GITHUB-USERNAME` is the only thing to fill in. You got this folder as a clone, so it already has a remote pointing at the copy you were handed. The rename keeps that copy reachable as `upstream` (the checkpoint branches live there, and renaming rather than removing preserves your access to them), while your own private repo becomes `origin`, the target of every pull request from M2 on. Keep `main` clean in your head even if you skip branch protection: after M2, nothing lands on `main` except through a reviewed pull request.

**Done when:** fresh env built; `pip install -e ./pyrosim` clean and `pytest pyrosim/tests` green; data generated and `EMBERLINE_DATA` exported; both scripts run and `fire_stats.py` shows zero deltas; your private repo created and `main` pushed.

---

## EB-02: Claude Code cockpit check (~1 h)

*I drive the tool deliberately instead of accepting whatever it does.*

One short mission each. Features move over time, so the durable skill is knowing **how to check** each setting yourself. Learn the check and a stale fact can never quietly mislead you. → [Feature map](../companion/index.html#feature-map)

### Model + effort, and the ladder → [Model ladder](../companion/index.html#model-ladder)

Run `/model`: it opens a picker showing the current model; arrow keys adjust effort for models that support it. Run `/effort` to see or set the reasoning level (`low` … `high` … `max`). Extended thinking is on by default. **Check:** `/model` and read what's highlighted.

The ladder maps models to org roles: **Sonnet = junior dev, Opus = senior engineer, Fable = staff engineer.** And *you always sit one level above the model.* On Opus, you're the staff engineer reviewing a senior's work. That seat is the whole point of this bootcamp's human-in-the-loop stance: the model proposes, you dispose; you audit the foundational code before you grant it any autonomy. If you land on Sonnet (now you're supervising a junior), switch up with `/model` for this work, and notice how much more of the judgment falls back on you.

**Mission:** check your model and effort; be able to state the ladder and which rung you're on.

### Permission discipline → [Feature map](../companion/index.html#feature-map)

The discipline for this weekend is the `acceptEdits` mode: **file edits are auto-approved, every command is yours to approve manually.** `Shift+Tab` cycles the mode (default → acceptEdits → plan); `/permissions` manages the finer allow/ask/deny rules. **Check:** `/permissions`, and read the mode in the status bar.

Why this default while you're learning: edits are cheap to review. They show up as a diff, and git makes them reversible, so auto-accepting them keeps the flow. Commands touch your real environment, and that's where a mistake actually bites. You're new to this and rightly untrusting of AI autonomy; keeping a hand on every command is that instinct, encoded.

**Mission:** set `acceptEdits`.

### Plan mode → [Feature map](../companion/index.html#feature-map)

`Shift+Tab` cycles into plan mode (or prefix a prompt with `/plan`). It restricts Claude to reads until you approve a plan; `Ctrl+G` opens the plan in your editor; on approval you choose the follow-on permission mode. **Check:** `Shift+Tab` and watch the mode indicator in the status bar.

**Mission:** plan one trivial change in plan mode *before* touching anything. Feel the gap between "here's the plan" and "it's done."

### A read-only subagent → [Feature map](../companion/index.html#feature-map)

Dispatch one in plain language: "use a read-only subagent to map `pyrosim`'s structure." Claude routes to a matching agent (built-ins include **Explore**). A subagent works in its own isolated context and can even run a different model; a read-only one is restricted to read tools. **Check:** watch the spawn indicator while it runs.

**Mission:** ask a read-only subagent one structural question about `pyrosim`. Say, "what are `pyrosim`'s public modules, and which one handles loading a saved run?" Then **verify its answer yourself** against `pyrosim/src/pyrosim/__init__.py`. Trust, but verify: that habit is the entire reason a subagent is safe to use.

### Skills: the tutor is one → [Feature map](../companion/index.html#feature-map)

A repo-local skill lives at `.claude/skills/<name>/SKILL.md` and works in a fresh clone with no setup. The tutor running your weekend *is* one of these; that's how it ships with the repo. Invoke a skill with `/<name>`, or Claude loads it automatically when its description matches the task. **Check:** `ls .claude/skills/`, then type `/` and read the completion list.

**Mission:** list the skills in this repo; recognize that the tutor is one you're already using.

### CLAUDE.md: the file most worth auditing → [CLAUDE.md anatomy](../companion/index.html#claude-md-anatomy)

`CLAUDE.md` is auto-loaded at session start and stays in context the whole time. That's exactly why it's the single file most worth auditing. Inside it, `@path/to/file` *inlines that file into context at launch* (relative to the importing file, up to a few hops deep). **Check:** `/context`, or read the system-loaded files list at session start; edit `CLAUDE.md`, start a new session, and watch the behavior change.

Open this repo's `CLAUDE.md` and notice the pattern it demonstrates: it **`@`-imports** `PROGRESS.md` and `docs/BACKLOG.md` (the two things every session must have) and merely **points at** the briefs, hints, and companion page, which get read on demand. Import what must always be in context; point at everything else. That discipline is why the file stays short, and short is what keeps it auditable.

**Mission:** read this repo's `CLAUDE.md` and explain back what it imports versus points at, and why it's the file worth reading most closely.

### @-mentions: import, don't gesture → [@-file-mentions](../companion/index.html#at-mentions)

Typing `@` in a prompt opens a fuzzy path picker. `@path/to/file.py` pulls the **full file contents** into that turn, every line of the actual file. `@some/dir` inserts a directory **listing**. **Check:** type `@`, pick a file, then ask Claude to quote line N of it.

This is the mechanical cure for vague gesturing. "Look at the config and fix it" leaves a model guessing which file you mean and hoping it reads the right lines; `@analysis/utils/fire_stats.py` puts the actual code in front of it. Say what you mean by mentioning it.

**Mission:** pull one file into context with an explicit `@`-mention.

### Never argue: rewind or restart → [Rewind or restart](../companion/index.html#rewind-or-restart)

When the model goes off the rails, arguing it back is the one move that never wins: every correction stays in the context and compounds the confusion. Two clean exits instead.

- **Rewind** when the wrong turn was recent. **Double-Escape** steps back so you can edit the message where it went wrong and take the other path. `/rewind` opens the checkpoint menu; restoring a checkpoint rolls back **code changes and the conversation together**. **Check:** press Escape twice mid-session; run `/rewind` and read the checkpoint list.
- **Restart** when the context is deeply polluted: a fresh session seeded from `PROGRESS.md` and your latest log. This is the other half of why the trail exists: a good handoff doc makes abandoning a bad context cheap.

The **3-try rule** decides between them: after three failed attempts at one goal, stop attempting. Three failures is your signal to grab fresh context and drop the patched-up argument.

**Mission:** try rewind once on a throwaway turn. Say something, double-Escape back, and change it, so the muscle memory is there before you need it under pressure.

### Raising effort at the gates → [Durable practice vs. folklore](../companion/index.html#durable-vs-folklore)

Reasoning depth has two controls, and you'll use both. The persistent dial is **effort**: `/effort` opens a menu from `low` to `max`, and the session header shows where you're set. The per-turn switch is the keyword **`ultrathink`**: type it anywhere in a prompt and Claude Code reads it as a request for deeper reasoning on that one turn, leaving your session dial alone. Watch the word light up in the composer as you type it; that highlight is the tool telling you it recognized a real keyword. "Think hard" gets no highlight, because it's just text. The durable practice is **deliberately raising reasoning at design gates**: a hard decision, a large refactor, an architecture call. You'll do exactly this in M3, in plan mode, before the split. **Check:** run `/effort` and read the menu; type `ultrathink` in a throwaway message and watch the highlight.

The keyword has a history worth ten seconds of your time: it dates to the 2023-24 prompt era, vanished from the documentation for a while, then came back, documented. The companion tells the story in full, because it's the cleanest case for a habit this weekend keeps drilling: check the current docs instead of trusting either the folklore or last year's debunking of it.

`ultracode` is the next rung up, a setting and a keyword (`/effort ultracode`, or the highlighted word in a prompt) that turns on multi-agent workflow orchestration plus top-tier reasoning for large refactors, audits, and broad sweeps. Session-only. Conceptual today; you may try it at M3. **Check:** `/effort ultracode`, then a big task, and watch workflow phases appear in the task panel.

**Mission:** nothing tracked here. Type `ultrathink` into a throwaway message to see the highlight, and remember where the `/effort` dial lives.

### The trail: PROGRESS.md and logs/ → [Context and the documentation trail](../companion/index.html#context-trail)

Two files, two jobs. **`PROGRESS.md`** is the state snapshot: where the weekend stands and what's next, enough to resume cold. **`logs/`** is the dated narrative: the decisions you made, the dead ends you hit, and *why*. `claude --continue` or `--resume` brings back a conversation, but a restored conversation hands you *context* while the *judgment* stays behind, and a deliberate fresh start gives you neither. Only the written trail carries the judgment forward. That's why the distilled markdown trail is your reproducible record of the work, the lab notebook of AI-assisted development. Chat history can't do that job.

This session closes with the **first `logs/` entry**. The tutor drafts it from `logs/TEMPLATE.md`; **you read and edit it before it counts.** The editing is the point: an unread log is chat history with extra steps. (There's a filled-in example in `logs/` to show the shape.)

**Mission:** close the session by writing that first dated log entry, edited by you.

**Done when:** model and effort checked and the ladder stated; `acceptEdits` set; one trivial change planned in plan mode; one `pyrosim` question answered by a read-only subagent and verified by you; one skill invoked knowingly and this repo's `CLAUDE.md` explained back; one file pulled in with `@` and rewind tried once; the session closed with your edited first log entry.

---

## Scrum, mapped to this repo → [Scrum vocabulary](../companion/index.html#scrum-vocabulary) · [How software orgs work](../companion/index.html#org-chart)

The weekend runs like a small team's would. The vocabulary is worth knowing because it names things you'll otherwise reinvent:

- **Backlog**: the ordered list of work. Here, it's `docs/BACKLOG.md`.
- **Ticket**: one reviewable unit of work, `EB-NN`. One ticket, one focused change.
- **Acceptance criteria**: the checkboxes under each ticket. Done means every box ticked; "feels finished" doesn't count.
- **Definition of done (DoD)**: the bar every ticket clears. From EB-05 on: regression suite green **+** pull request merged **+** review passed.
- **Sprint**: a milestone's worth of tickets.
- **Retro**: the look-back at the end (M7): what worked, what was hard, what transfers.

And the org shape behind it: a **PM** decides what's worth building; **junior / senior / staff engineers** are a ladder of scope and judgment (the same ladder your model sits on); **code review** is how a change earns its way into `main`. Senior engineers institutionalize *human gates* (review before merge, audit before autonomy) for the same reason this bootcamp hands you commands instead of running them: the accountable human stays in the loop where it matters.

## Definition of done: M0

No regression suite exists yet (it arrives at EB-05), and there's no PR this milestone; the first pull request is M2. So M0 is done when **every acceptance criterion in EB-01 and EB-02 is met and the tutor review passed.** That's the pre-suite bar for the whole weekend: criteria met + review passed.

## Out of scope

Hooks. Not taught in this bootcamp, so don't go looking.
