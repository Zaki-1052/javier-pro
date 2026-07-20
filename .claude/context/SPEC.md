<!-- SPEC.md — Emberline Bootcamp design spec (javier-pro) -->

# SPEC — Emberline Bootcamp

**Date:** 2026-07-17
**Authors:** Zakir (product owner) + Claude Fable (design)
**Status:** Approved 2026-07-17. Amended 2026-07-19 — decisions 11–13 added (§5) from Zakir's notes of 2026-07-18, approved with the execution plan.

---

## 1. Purpose

A self-driving tutorial repository that takes Javi — PhD researcher, strong Python scripter, industry outsider, installed Claude Code this week — through a complete junior→senior refactoring arc in one weekend (~11–13 h). He refactors a deliberately tangled synthetic research project while his own Claude Code instance acts as tutor, PM, and staff engineer.

The synthetic project mirrors his real situation one-to-one: a tangled paper repo that must be split into a frozen reproducible `paper/` and a reusable, parametrized, installable `toolkit/`; a newly added shortest-path method that is bolted on instead of wired in; hardcoded cores and thresholds; a missing runner flag; broken main-looking structure with the living code hiding in `utils/`. Every move he practices here is a move he must make on his real `analysis`/`tools` split next week.

**Privacy constraint:** built with zero access to Javi's real repositories. The domain is invented; only the *shape* of the problems is mirrored.

## 2. Learner profile

- Skilled: Python scripting, data analysis, numerical modeling. Derived and used Dijkstra's algorithm in his dissertation without formal CS training — the shortest-path method is the new thing he is adding to his forked upstream project.
- New to: modular design, packaging, testing, CLI design, PRDs, Scrum/Agile, Claude Code (installed this week; didn't know plan mode existed; was accidentally on Sonnet).
- Recently taught by Zakir (reinforce, don't re-introduce): branches, PRs, merging, HEAD. Confused by: rebase, the git DAG.
- Environment: Claude Code locally; SLURM available at SDSC but used less than his synchronous workstation; knows SLURM basics, not job arrays / dependency chains.
- Likely runtime conditions: may pick this up on an Opus-class model if the weekend slips, and will run with strict permissions — approving most or all commands manually, possibly more strictly than Zakir does. He is new and justly untrusting of AI autonomy; the design must assume both conditions.

## 3. Success criteria

By the end of the weekend Javi can:

1. Write a PRD (`PLAN.md`) before touching code, and explain why it prevents AI architectural shortcuts.
2. Pin existing scientific results with a regression test suite and use it as a refactoring license.
3. Execute a paper/toolkit separation-of-concerns split with tests staying green.
4. Design a CLI (no magic numbers, fail-fast validation) and explain bugs D/E/F in his real repo in those terms.
5. Wire new code into an existing package's established interfaces instead of scripting around it (Monday's conversation, pre-rehearsed).
6. Profile before optimizing, then parallelize a CPU-bound bottleneck and prove both speedup and unchanged numbers.
7. Run a branch → PR → review → merge cycle without prompting, and explain what rebase does to the DAG.
8. Drive Claude Code deliberately: model/effort selection, plan mode, subagents, skills, permission discipline, explicit `@`-file-mentions over vague gesturing, rewind-or-restart over arguing, ultrathink, ultracode workflows.
9. Explain why each principle in Zakir's `instructions.md` is good practice — from having collided with each one in the exercise.
10. Leave with his own starter `CLAUDE.md` + prompting library, and a mapped plan for the real `analysis`/`tools` split.
11. Maintain a dated, labeled decision trail — session logs, spec-first planning, handoff docs — and explain why the distilled markdown trail, not chat history, is the reproducible record of AI-assisted work.

## 4. Non-goals

- Not a Python course; no baby-stepping (he has a PhD and real scripting skill).
- Does not touch or reference Javi's real code.
- No hooks teaching (deferred by Zakir).
- CI is stretch-only: mentioned once at the retro, pursued only if he asks.
- SLURM is an appendix + templates, not a milestone (can't run SLURM locally; he knows basics).
- The tutor never autonomously refactors — Javi does the work.

## 5. Core design decisions (locked)

| # | Decision | Rationale |
|---|----------|-----------|
| 1 | Synthetic replica repo + thin companion page | No repo access (privacy); replica preserves transfer, page carries concepts |
| 2 | Invented domain: wildfire spread simulation ("Emberline") | Real research field, structurally identical to his work, safely distant from his field (confirmed by Zakir) |
| 3 | Self-driving tutor (repo-local skill + CLAUDE.md) over briefs that stand alone | Teaches AI usage by immersion; degrades gracefully to plain docs if the tutor layer confuses |
| 4 | Scope: PRD, split, parametrize, multithread + testing, git workflow, packaging. CI stretch, SLURM appendix | Zakir's selection; honest weekend |
| 5 | Shipped `solution/NN-*` checkpoint branches + `practice/rebase` branch | Recovery + comparison; the mechanism itself is git practice |
| 6 | Folder-level split inside one workspace repo | One git history; PRs and checkpoints stay coherent; the brief states real life = two repos, done later on his real code |
| 7 | Claude Code orientation is Milestone 0, setup folded in | He's one week into the tool; every later milestone reuses M0's features |
| 8 | Dijkstra route-finder is the narrative spine | It *is* his real new method: starts bolted-on/never-runs/serial → ends wired-in/flagged/tested/parallel |
| 9 | Human-in-the-loop over speed | Javi runs the load-bearing commands himself and reads full output in his own terminal. Claude Code's UI collapses command output, which is unacceptable where scientific accuracy matters; and auditing foundational code before granting AI autonomy is itself one of the lessons. In research, speed matters less than the human staying in the loop |
| 10 | The documentation trail is taught explicitly, as ritual | Spec-first planning and a dated session-log trail are among the most transferable AI-collaboration skills; chat history is not documentation. Scripted into the tutor's session rituals because most models won't do it by default — and because reproducibility of the *decision path* is as scientific a concern as reproducibility of the numbers |
| 11 | Model↦org-role ladder, taught explicitly (added 2026-07-19) | Sonnet = junior dev, Opus = senior engineer, Fable = staff engineer — and the human always works one level above the model: over Sonnet you review like a senior, over Opus you orchestrate like a staff engineer, over Fable you direct like a PM. Connects the companion's org-structure primer (§11.2) to model selection (§11.5, M0): a supervision heuristic, not just a model menu. Nuance taught with it: the tutor (Opus-class) *plays* PM/staff by scripted role; the ladder describes raw capability and how closely each tier's output must be audited |
| 12 | Design docs ship in-repo under `.claude/context/` (added 2026-07-19) | The tutor holds the full design — success criteria, planted-defect ledger, milestone map — via a distilled `TUTOR-CONTEXT.md` that the bootcamp `CLAUDE.md` `@`-imports; the full `SPEC.md`, `PLAN.md`, design-session log, and build-bootstrap CLAUDE.md ship alongside as pointers and become the M7 reveal, in-repo all along. Javi is told not to peek (README + tutor + Zakir's verbal handoff); a tutor that cannot drift outweighs the spoiler risk |
| 13 | Implementing session = Fable orchestrator with tiered subagents (added 2026-07-19) | Opus subagents for research/coding/reasoning-heavy authoring; Sonnet subagents for retrieval/exploration/verification/testing; claude-code-guide for feature facts; Workflow orchestration authorized. The orchestrator personally authors the load-bearing foundations and freezes each before fan-out consumes it. Standing instruction: genuine ambiguities go to Zakir via AskUserQuestion, never guessed. Verification self-run in an isolated scratchpad venv — a scoped execution grant mirroring §12's git grant |

## 6. The fictional project: Emberline

`pyrosim` — a lattice-based wildfire spread simulator, shipped as the clean "upstream fork" analog: a proper installable package (`pyproject.toml`, `pip install -e .`, console entry points, docstrings). Javi never refactors `pyrosim`; it plays the role of the forked project whose established interfaces he must learn to use.

Simulation output (produced by a seeded generator, not shipped as data): per-timestep chunked files of grid state — burn state, fuel load, wind field — shaped like large data (many small chunked files, familiar loading ergonomics) at a small real footprint (target ≤ ~50 MB generated).

The analysis layer computes:

- **Burn-cluster statistics** — connected components over burn maps, with thresholds (burn-probability cutoff, minimum cluster size). These are the magic numbers for the parametrization milestone.
- **Evacuation-route finding** — Dijkstra shortest paths over a time-varying cost surface, per source point. CPU-bound, embarrassingly parallel across sources: the profiling + multiprocessing target, and the "newly added method."
- **Published figures/numbers** — a small set of canonical outputs ("the paper's numbers") that the regression suite pins.

Determinism: seeded `numpy` generators end-to-end; regression assertions use tolerances (`pytest.approx` / `np.testing.assert_allclose` with explicit rtol) so results are stable across platforms. Generator run twice must produce identical outputs (verified by hash in Zakir's pass).

## 7. Planted defects

The starting `analysis/` tree is an authentic mess. Every defect is deliberate and mapped to a principle; the companion's principles index cross-links them. No defect may break determinism or block setup.

| ID | Defect | Real-world mirror / principle |
|----|--------|-------------------------------|
| D′ | Route-analysis stage exists but the runner has no `--routes` flag; the new method never actually runs | Javi's bug D; dead code paths, CLI completeness |
| E′ | `n_workers = 4` hardcoded | Javi's bug E; configuration over constants |
| F′ | Burn threshold + min cluster size as inline magic numbers, no CLI args | Javi's bug F; parametrization |
| S1 | `evacuation_routes.py` bolted-on side script: calls `pyrosim` functions but re-implements orchestration the package's entry points already provide | Javi's side-script-vs-wiring situation (Monday rehearsal); use established interfaces |
| S2 | Main-looking structure is dead: `run_analysis.py` imports renamed modules; notebooks are deprecated/broken; the living code is two overloaded scripts in `analysis/utils/` | Javi's real repo archaeology experience; research-before-plan |
| S3 | `try/except: print(...)` swallowing a real data-loading failure, pipeline continues with partial data | Fail fast, fail loud |
| S4 | Same load-and-clean function copy-pasted across two notebooks and one util script, with drift between copies | DRY |
| S5 | One ~120-line function mixing IO, compute, and plotting | SRP / separation of concerns |
| S6 | Hardcoded absolute paths (`/Users/.../fire_project/data`) | Portability, config |
| S7 | Undocumented decision drift: the util script's burn threshold differs from the value the notebook text claims, with no recorded reason (code is ground truth; the prose lies) | The missing decision trail — the cost of undocumented choices, felt firsthand (surfaced in M1 archaeology; resolved in M4 when the threshold becomes an explicit, documented argument) |
| S8+ | Builder's discretion, small set: e.g. mutable default argument, bare `except:`, pickle-everything results dump, results overwritten without versioning, inconsistent naming | Each mapped to a named principle in the index |

## 8. Repository layout

```
emberline-bootcamp/
├── README.md                     # 5-min orientation; setup; "open Claude Code and say start"
├── CLAUDE.md                     # binds Javi's Claude to the tutor role; hard rules
├── PROGRESS.md                   # tutor-maintained state; sessions resume cleanly
├── logs/                         # dated session-log trail: template + one worked example entry
├── .claude/
│   ├── context/                  # decision 12: TUTOR-CONTEXT.md (distilled, @-imported by CLAUDE.md)
│   │                             #   + SPEC.md, PLAN.md, design-session log, bootstrap CLAUDE.md —
│   │                             #   the tutor's ground truth and the in-repo M7 reveal (no peeking)
│   └── skills/tutor/
│       ├── SKILL.md              # orchestration: Scrum ceremonies, DoD gates, teaching moments
│       └── hints/M0.md … M7.md  # 3-level hints per milestone (nudge → direction → walkthrough)
├── docs/
│   ├── BACKLOG.md                # tickets EB-01…EB-15, acceptance criteria, definition of done
│   ├── milestones/00…07.md      # standalone briefs (work without the tutor)
│   ├── companion/index.html      # the companion page (single file, static, beautiful)
│   └── slurm/                    # appendix templates: array.sbatch, chain_afterok.sbatch, sync notes
├── pyrosim/                      # upstream package analog — clean, installable, NOT to be refactored
├── analysis/                     # the planted mess (defects table above)
│   ├── run_analysis.py           # dead main-looking entry (S2)
│   ├── notebooks/                # deprecated/broken (S2, S4)
│   ├── utils/                    # the two living, overloaded scripts
│   └── evacuation_routes.py      # bolted-on Dijkstra side script (S1, D′, E′)
└── data/
    └── generate.py               # seeded deterministic output generator (run in M0)
```

State after M3: `analysis/` is carved into top-level `paper/` (frozen: working notebooks, pinned env, regression baseline) and `toolkit/` (parametrized, becomes installable in M5). Brief states plainly: in real life these become two repos; here we practice the surgery, not the paperwork.

Shipped branches: `main`, `solution/01-archaeology-prd` … `solution/07-retro-kit` (reference end-states per milestone), `practice/rebase` (short throwaway history purpose-built for a low-stakes rebase).

## 9. Milestones

Estimates total ~11–13 h. M4+M5 can compress to ~2 h combined for a lighter path. Every milestone = ticket(s) in `BACKLOG.md`; **definition of done = regression suite green + PR merged + tutor review passed** (from M2 onward, once the suite exists).

### M0 — Claude Code orientation + Sprint 0 (~1.5 h) — tickets EB-01, EB-02

Setup: clone, create env, `pip install -e ./pyrosim`, run `data/generate.py`, run the working util scripts, see output. Create his own **private** GitHub repo and push the workspace to it (PR target for everything after). Tutor introduces Scrum vocabulary: backlog, ticket, acceptance criteria, definition of done, sprint, retro.

Claude Code missions (hands-on, not reading):

- Verify model and effort settings (Opus-class model, high effort) — the tutor states its model at session start; brief covers how to check and switch.
- **The model↦org-role ladder (decision 11):** Sonnet is a junior dev, Opus a senior engineer, Fable a staff engineer — and Javi always works one level above his model: reviewing Sonnet like a senior, orchestrating Opus like a staff engineer, directing Fable like a PM. The companion's org-structure primer gives the titles meaning; the practical takeaway is how much audit each tier's output needs.
- **Permission discipline as Zakir taught it:** approve every *command* explicitly while learning — not just git — but allow automatic file edits.
- Plan mode: plan a trivial change in plan mode before touching anything.
- Dispatch a read-only subagent to answer a question about `pyrosim`'s structure.
- Invoke a skill (the tutor itself demonstrates the concept).
- CLAUDE.md: what it is, how this repo's one shapes the session — and why it's the file most worth auditing: it is *always* in the context window, the single source of truth.
- **@-mentions:** reference files explicitly (`@path/to/file`) so they're pulled fully into context, instead of vaguely gesturing at "the config" and hoping a smaller model reads the whole thing. The bootcamp's own CLAUDE.md models the practice.
- **Never argue — rewind or restart:** when the model goes off the rails, arguing it back on course is the one move that never wins — every round of correction stays in context and compounds the confusion (worst on smaller models). Two clean exits instead. *Rewind* (double-escape steps back through the conversation) when the wrong turn was recent: edit the message where it went wrong and take the other path. *Restart* — a fresh session seeded with a handoff doc — when the context is deeply polluted or the 3-try rule has fired: three failed attempts means you want fresh context, not a patched-up argument (context-dependent, but that's the default). This is half of why the trail exists: `PROGRESS.md` and `logs/` are what make a fresh start cheap.
- **Ultrathink**: what it does, when to reach for it (big design decisions, large refactors).
- **Ultracode workflows**: what multi-agent orchestration is for (large refactors, audits, broad sweeps); conceptual here, exercised optionally at M3.
- The documentation trail: `PROGRESS.md` (state snapshot for resuming) vs. `logs/` (dated narrative of decisions, dead ends, and *why*). The first log entry closes session one — the tutor may draft it, but Javi reads and edits it before it counts; the reading is the point.
- Explicitly out of scope: hooks.

**Accuracy guardrail (build-time, binding):** every feature, flag, and behavior taught in M0 and the companion's AI section is verified against current Claude Code documentation via the claude-code-guide agent during implementation — nothing written from memory.

### M1 — Repo archaeology + the PRD (~1.5 h) — EB-03, EB-04

- **EB-03 Archaeology:** map what's real vs. dead in `analysis/` before planning anything. Deliverable: a short written map (living code, dead code, data flow of the two util scripts). Mirrors his real experience; makes research-before-plan visceral. Encouraged: use a read-only subagent for the sweep. The dig also surfaces S7 — a threshold whose code value contradicts what the notebook claims, with no recorded reason — the cost of a missing decision trail, felt before it's preached.
- **EB-04 PRD:** write `PLAN.md` for the refactor — goals, non-goals, target architecture, milestones. Tutor reviews it as a staff engineer and pushes back on vague goals ("robust" is not a requirement). Companion section "Why PRDs" uses this very document as the worked example. The brief includes a scripted critique exercise: a short, deliberately flawed PRD excerpt (vague goal, unstated assumption, no verification plan) that Javi marks up before writing his own — training him to read AI-drafted plans critically instead of approving them on vibes.

### M2 — Pin the science: regression tests (~1.5 h) — EB-05 (+EB-06 side-quest)

Write pytest regression tests that pin the current published numbers produced by the *working* util-script pipeline (tolerance-based). Lesson: tests as a refactoring license — from here on, green suite = permission to change anything. First full **branch → PR → tutor review → merge** cycle.

- **EB-06 (optional side-quest):** `practice/rebase` — rebase a short throwaway branch, watch the DAG move, diff before/after. Companion git-internals section is the reference.

### M3 — Reorganize and split (~2.5 h) — EB-07, EB-08

- **EB-07 Bury the dead:** delete dead code and broken notebooks (git is the safety net — nothing is ever lost), fix hardcoded paths, separate code from data per the research-workspace conventions (companion section: data/logs outside the repo, laptop↔HPC git-sync pattern, dependency repo as submodule so AI tools can read upstream source, `scripts/` a level above).
- **EB-08 The split:** carve into `paper/` (frozen, reproducible) and `toolkit/` (reusable). **Ultrathink exercised here:** he plans the split architecture in plan mode with ultrathink before executing. Optional ultracode demo: a read-only multi-agent audit of the pre-split tree. Regression suite must stay green across the split.

### M4 — Parametrize: fix D′/E′/F′ (~1.5 h) — EB-09

Build a real CLI for the toolkit with stdlib `argparse` (zero extra dependency, transfers to any environment; the brief notes `click` exists once you outgrow it): add the missing routes flag so the new method actually runs, `--n-workers`, threshold arguments, config over magic numbers, fail-fast input validation (S3 gets fixed here: errors raise, never print-and-continue).

Teaching frame: command-line arguments vs. the intro-CS interactive-stdin pattern (`input()` prompts) vs. TUIs. Why flags win for research pipelines: invocations are loggable and rerunnable (reproducibility), batch-compatible (a queued SLURM job cannot answer a prompt), composable in shell scripts, and self-documenting via `--help`. TUIs get a concept note — what they are and when they're appropriate (exploratory/interactive tools, never pipelines).

### M5 — Wire in, don't script around (~1.5 h) — EB-10

Make `toolkit/` a proper installable package (`pyproject.toml`, `pip install -e .`). Retire `evacuation_routes.py` by wiring the route-finder through `pyrosim`'s established interfaces/entry points. This is Monday's conversation, rehearsed: "your addition already speaks the package's language — wire it in."

### M6 — Profile, then parallelize (~2 h) — EB-11, EB-12

- **EB-11 Find the heat (gate):** profile the pipeline (stdlib `cProfile` baseline; builder may add a nicer viewer). **Acceptance criterion: name the bottleneck function and its share of runtime, with evidence.** EB-12 does not unlock without it. Encouraged: research subagent for profiling approaches.
- **EB-12 Parallelize:** multiprocess the Dijkstra route-finder across sources (`concurrent.futures.ProcessPoolExecutor`); processes vs. threads and the GIL for CPU-bound work; `--n-workers` now actually means something. DoD: measured speedup reported **and** regression suite green (numbers unchanged).

### M7 — Retro + build your own kit (~1 h) — EB-13

Sprint retro run by the tutor (what worked, what was hard, what transfers). Javi writes his own starter `CLAUDE.md` and prompting library for his real repos, and maps every milestone onto his real `analysis`/`tools` split as a concrete checklist. Tutor mentions — once, no push — the stretch tickets: **EB-14 CI** (GitHub Actions running pytest on push) and **EB-15 SLURM appendix** (adapt the shipped templates at SDSC).

The kit also includes adopting the context-handoff template Zakir already gave him and the session-log habit for his own projects. Then the final exhibit, revealed **after** the retro — never before, it spoils the planted defects: the tutor points Javi at `.claude/context/` (decision 12), where the bootcamp's own `SPEC.md`, `PLAN.md`, and design-session log have been sitting in-repo the whole weekend, feeding the tutor while he worked. The exercise he just finished was itself spec'd, decision-logged, and planned before a line of it was written; that reveal is the strongest available proof that the meta-layer is the point, and that the trail — not the chat that produced it — is the reproducible artifact.

## 10. Tutor skill specification

Role: PM / staff engineer, not lecturer, not solution dispenser.

Hard rules (encoded in `CLAUDE.md` + `SKILL.md`):

1. **Never write the solution.** Guide with questions and escalating hints from `hints/M*.md` — nudge → direction → guided walkthrough — only on request or visible stuckness.
2. **Hand commands, don't run them.** For anything state-changing or scientifically load-bearing — all git writes, env setup, installs, data generation, test runs whose output Javi should read — the tutor provides complete, literal, copy-pasteable commands for Javi to run in his own terminal and asks for the output back. Claude Code's interface collapses command output; per design decision 9, the human sees the full result. Read-only inspection (`ls`, `grep`, `git status/log/diff`) is fine.
3. **Plan before code, every ticket.** The tutor asks for his approach first; teaches plan mode by requiring it where flagged.
4. **DoD is non-negotiable:** regression suite green before any merge (from M2 on); PR reviewed like a real staff engineer — comments on the actual diff, at least one substantive observation, approval withheld until addressed.
5. **Solution branches revealed only after his merge** of that milestone, framed as comparison, not answer key.
6. **Maintain the trail.** Update `PROGRESS.md` at every ticket completion; at session end, close with a dated entry in `logs/` — the tutor may draft it, but Javi must read and edit it before it counts. Scripted ritual, not model instinct, so it survives on any model. Together these *demonstrate* context-handoff practice rather than lecturing about it.
7. **Session start ritual:** state model in use and its rung on the model↦org-role ladder, including what that makes Javi ("I'm on Opus — your senior engineer; that makes you the staff engineer today"); check `PROGRESS.md`; brief the current ticket; remind permission discipline (approve commands explicitly, auto-edit files OK) if early in the weekend.
8. **Teaching moments are scripted, not improvised** — the skill carries a table: M0 feature catalog, M1 plan mode + archaeology subagent, M3 ultrathink (+ optional ultracode demo), M6 research subagent, M7 retro + stretch mentions.
9. **Model-agnostic and permission-strict by design.** The skill must work equally well on an Opus-class model under maximally strict permission settings: teaching moments are scripted, the briefs carry the pedagogical load, and nothing assumes the tutor can execute its way out of ambiguity.
10. **Marinate at the big gates.** Before the PRD is approved (EB-04) and before the split plan executes (EB-08), the tutor requires a real away-from-screen break: get up, do something else, come back and reread with fresh eyes asking "what did we forget?" AI compresses the typing, not the thinking — Javi is the accountable party, and a rested human brain is part of the toolchain. Enforcement is social, not programmatic (deliberate): the tutor closes its turn and asks Javi to say he's back before proceeding — no timers, no hooks. He's an adult; the design makes the expectation unmissable and trusts him with his own discipline.

Context modeling: the bootcamp's `CLAUDE.md` `@`-imports the always-needed files (`PROGRESS.md`, `docs/BACKLOG.md`, and `.claude/context/TUTOR-CONTEXT.md` — the distilled design ground truth per decision 12) and *points* at on-demand ones (briefs, hints, companion, the full `SPEC.md` and design log in `.claude/context/`) — demonstrating import-vs-pointer context management in the very file that teaches it. The tutor therefore knows every planted defect and learning goal from its first turn; Javi is told (README + tutor reminder) that reading `.claude/context/` before the retro spoils his own exercise.

Degradation: if the tutor layer confuses or misfires, the milestone briefs in `docs/milestones/` are fully self-sufficient — README says so explicitly.

## 11. Companion page specification

One static HTML file (`docs/companion/index.html`), zero build step, opens from `file://`. Design bar: portfolio-grade — this page doubles as the proof-by-demonstration that AI tooling is worth Javi's time. Built with the frontend-design skill; light/dark aware; wide diagrams scroll in their own containers.

Sections (anchor-linked from milestone briefs):

1. **Why PRDs** — using the bootcamp's own `PLAN.md` exercise as the worked example; what a PRD prevents (AI architectural shortcuts, scope drift).
2. **Scrum + how software orgs work** — backlog, tickets, acceptance criteria, DoD, sprints, retro — mapped to what the bootcamp actually does; no enterprise cosplay. Plus a primer on org structure for someone who has never been inside one: what a PM does, staff/senior/junior engineers, code-review culture, and why senior engineers institutionalize human gates (review before merge, audit before autonomy) — the same reasoning behind this bootcamp's human-in-the-loop rules. The org chart then maps onto the models themselves (decision 11): Sonnet as junior dev, Opus as senior engineer, Fable as staff engineer — and the human's seat is always one level up, which makes "what a PM does" not trivia but Javi's literal role description whenever he runs the most capable models.
3. **Git internals, drawn properly** — commit DAG, branch-as-pointer, what HEAD is, merge vs. rebase side-by-side SVG diagrams (the redemption of the whiteboard drawing).
4. **Organizing a research workspace** — code vs. data/logs separation, laptop↔HPC sync via git, project folder anatomy (dependency repo as submodule for AI readability, `scripts/` placement), what stays out of the repo.
5. **AI-assisted development in 2026** — Claude Code feature map (models/effort — with the model↦org-role ladder cross-linked from §11.2 and "pick your rung, then take the seat above it" as the selection heuristic — plan mode, subagents, skills, permissions, ultrathink, ultracode workflows), CLAUDE.md anatomy, plan-then-implement, prompting-library starter, and durable-practice vs. prompt-folklore (which parts of a 2023-style prompt to keep and which to retire, and why). Plus **context management and the documentation trail**: why context windows end and sessions forget; handoff docs; synthesizing off-AI work (papers read, GUI steps, whiteboard decisions) back into the written trail so both AI and future-you can see it; how to read an AI-drafted plan critically; and why chat history is not documentation — the distilled markdown trail (spec → plan → session logs → PR descriptions) is the lab notebook of software work: scannable, printable, diff-able, and future-proof. No Obsidian conversion required. Two more habits close the section: explicit `@`-file-mentions — import what matters fully into context, never gesture vaguely and hope — with CLAUDE.md singled out as the always-in-context single source of truth that deserves the closest audit; and the away-from-keyboard discipline — on large projects, step away and marinate over the plan and architecture, then reread asking what's missing. Using AI is a responsibility: the human is the accountable party, and maintaining your own clarity is part of the job. And the escape hatches: when a session goes sideways, never argue — corrections accumulate in context and compound the confusion. Rewind (double-escape) and edit the message where it went wrong when the wrong turn was recent; start a fresh session from a handoff doc when the context is deeply polluted or the 3-try rule has fired. The two habits are one system: the documentation trail is exactly what makes abandoning a bad context cheap.
6. **The principles index** — every `instructions.md` principle (DRY, KISS, SRP, separation of concerns, fail fast, CQS, established interfaces, …) → the planted defect where he met it and the milestone where he fixed it.
7. **Appendix: SLURM beyond the basics** — job arrays, `afterok` dependency chains, parallel submissions, log hygiene; points at `docs/slurm/` templates for SDSC.

## 12. Build mechanism & the git constraint (resolved 2026-07-17)

The bootcamp needs a real git history (solution branches, practice/rebase). Zakir's standing rule: Claude never runs git write operations. Resolution:

**Canonical build — Zakir-run, Claude-authored.** The implementing session writes the complete content: base tree, per-milestone solution trees in a `build/solutions/M*/` staging area, and a literal, complete `build.sh` (no heredocs, no placeholders). **Zakir audits `build.sh` in his editor, then runs it himself.** The script: `git init`s `emberline-bootcamp/`, commits the base state to `main`, constructs each `solution/*` branch from its staged tree, builds `practice/rebase`, and removes the staging area from `main`. Zakir then pushes to a private GitHub repo and shares with Javi.

**Scoped git-write grant for the implementing session:** git write operations are permitted *only* inside `emberline-bootcamp/` or scratch copies of it, *only* for verification — test-running `build.sh`, confirming solution branches check out clean and pass their criteria — never as the canonical build, and never in `javier-pro/` itself (which is not a git repo). The scaffolding session (this one) performs no git writes at all.

**Build-process addendum (added 2026-07-19, decision 13).** The implementing session operates as a Fable orchestrator: Opus subagents for research, coding, and reasoning-heavy authoring; Sonnet subagents for retrieval, exploration, verification, and testing; the claude-code-guide agent for feature facts; multi-agent Workflow orchestration authorized. The orchestrator personally authors the load-bearing foundations — spec amendments, the pyrosim public-API design (including the analysis-stage runner seam that S1 re-implements and M5 wires into), the canonical-numbers module, the defect ledger, the companion anchor registry, `TUTOR-CONTEXT.md`, the bootcamp `CLAUDE.md`, the tutor `SKILL.md`, the M6 profiling story, the M7 retro kit, `build.sh`, and companion assembly — and freezes each before any subagent fan-out consumes it. Standing instruction: genuine ambiguities go to Zakir via AskUserQuestion rather than being guessed. Verification (venv creation, `pip install -e`, pytest, `generate.py` determinism double-runs, cProfile) is self-run in an isolated venv inside the session scratchpad — a scoped execution grant mirroring the git grant above (resolved with Zakir 2026-07-18). `build.sh` commits `.claude/context/` on every branch and never strips it (decision 12).

**`javier-pro/` workspace layout during the build:**

```
javier-pro/
├── CLAUDE.md            # bootstrap for the implementing session (points at SPEC + PLAN, states the git scope)
├── SPEC.md              # this document
├── PLAN.md              # implementation plan
├── docs/                # reference attachments: javier-handoff.md, instructions.md,
│                        #   skill.md (context-handoff template), zakir-CLAUDE.md (copy shared with Javi)
└── emberline-bootcamp/  # the artifact, built per this spec (contains its own build.sh)
```

## 13. Verification plan (Zakir's weekend pass)

1. Fresh clone of the built repo; follow README exactly as Javi would (env, install, generate).
2. Determinism: run `data/generate.py` twice → identical output hashes.
3. `main`: setup completes; working util scripts produce the canonical numbers; the planted defects are present and none block setup.
4. Each `solution/NN` branch: checks out clean, satisfies its milestone's acceptance criteria, regression suite green (from `solution/02` on).
5. `practice/rebase`: history is short, safe, and actually teaches something when rebased.
6. Companion page renders correctly in a browser (light + dark), diagrams legible.
7. Tutor skill loads in Claude Code from a fresh session in the repo; session-start ritual fires; hints stay hidden until asked.
8. Timebox sanity: skim each brief and judge the hour estimates against Javi's pace.

## 14. Risks & mitigations

| Risk | Mitigation |
|------|------------|
| Tutor fragility on Javi's setup (untestable here) | Briefs fully self-sufficient; README says "if the tutor confuses you, read the brief" |
| Regression numbers drift across platforms | Seeded generators; tolerance-based assertions; verified on Zakir's machine before handoff |
| Claude Code feature descriptions go stale/wrong | Build-time verification via claude-code-guide agent; M0 teaches "how to check" not just "what is" |
| Weekend overrun | M4+M5 compressible; side-quest/stretch clearly optional; PROGRESS.md makes multi-session resume painless |
| Solution branches spoil learning | Revealed post-merge only; named so they don't autocomplete accidentally |
| Domain accidentally near his field | Cleared by Zakir; swap-to-percolation fallback documented as trivial if ever needed |
| Javi runs on Opus with stricter permissions than designed for | Design decision 9 + tutor rule 9: hand-don't-run, scripted teaching moments, self-sufficient briefs, no capability assumptions |
| In-repo design docs (decision 12) spoil the planted defects if Javi peeks | Accepted trade-off: the no-peek framing is load-bearing — README warning, tutor reminder, Zakir's verbal handoff; the upside (a tutor that cannot drift from the design) outweighs the spoiler risk |

## 15. Open items

- Build mechanism — **resolved 2026-07-17** (§12): Zakir-audited, Zakir-run `build.sh`; scoped git-write grant for the implementing session's verification only.
- Handoff logistics (when Zakir shares the repo and what he tells Javi verbally — now including the `.claude/context/` no-peek instruction; the reveal docs themselves ship in-repo per decision 12) — outside this spec.
