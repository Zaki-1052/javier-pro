<!-- PLAN.md — Emberline Bootcamp implementation plan (executes SPEC.md) -->

# Emberline Bootcamp — Plan

## Context

`SPEC.md` (approved 2026-07-17) defines a self-driving tutorial repo that teaches Javi senior-level SWE practice by refactoring a synthetic wildfire-simulation analysis project, with his own Claude Code instance as tutor. This plan turns that spec into the built artifact `emberline-bootcamp/`.

**Executor:** a fresh autonomous Fable session in this workspace (bootstrapped by the root `CLAUDE.md`). **Zakir's role:** audit and run `build.sh`, then run the Verification section below. Timeline: Zakir verifies the weekend of Jul 18–19, hands off to Javi after.

Read `SPEC.md` in full before starting. Section references below (§) point there.

## Decisions

All locked with Zakir during design — do not reopen:

- Domain: wildfire spread sim ("Emberline"); Dijkstra route-finder is the narrative spine (§5.2, §5.8).
- Tutor skill + standalone briefs; briefs must work with no tutor (§5.3).
- Folder-level paper/toolkit split inside one repo (§5.6); shipped `solution/*` + `practice/rebase` branches (§5.5).
- Human-in-the-loop over speed: tutor hands commands, never runs state-changing ones; must work on Opus-class models under strict permissions (§5.9, §10.2, §10.9).
- CLI teaching library: stdlib `argparse`; brief covers args vs `input()`/TUI (§9 M4).
- Canonical build = Zakir-audited, Zakir-run `build.sh`; implementer git writes only for scratch verification inside `emberline-bootcamp/` (§12).
- CI and SLURM are stretch/appendix only (§4).
- Python floor: support ≥3.10. Parallelism: `concurrent.futures.ProcessPoolExecutor`, spawn-safe (works on macOS and Linux).
- Generated data ≤ ~50 MB, generator runtime ≤ ~1 min on a laptop, fully seeded (§6).
- Documentation-trail curriculum (§5.10, added 2026-07-17): `logs/` folder + scripted session-end log ritual (§10.6), S7 decision-drift defect, EB-04 flawed-PRD critique exercise, M7 context-handoff adoption + post-retro reveal.
- @-mentions + marinate gates (added 2026-07-17): M0 teaches explicit `@`-file-mentions and CLAUDE.md-as-single-source-of-truth (§9 M0, §11.5); tutor rule 10 mandates away-from-screen breaks at EB-04/EB-08; bootcamp `CLAUDE.md` `@`-imports `PROGRESS.md` + `docs/BACKLOG.md` and points at everything else (§10); M0 also teaches never-argue → rewind (double-escape) or fresh-session-with-handoff, tied to the 3-try rule (§9 M0, §11.5); marinate gates enforced socially (tutor waits for "I'm back"), not programmatically.
- Amendments (added 2026-07-19, from Zakir's notes of 2026-07-18): (1) model↦org-role ladder — Sonnet = junior, Opus = senior, Fable = staff; the human sits one level above — taught in M0, companion §11.2 + §11.5, and the tutor session-start ritual (§5.11). (2) Design docs ship in-repo at `.claude/context/`: distilled `TUTOR-CONTEXT.md` `@`-imported by the bootcamp `CLAUDE.md`; full amended `SPEC.md`, final `PLAN.md`, design-session log, and bootstrap CLAUDE.md as pointers; the M7 reveal points there; `build.sh` commits `.claude/context/` on every branch; no-peek framing in README + tutor + verbal handoff (§5.12). (3) Build process: Fable orchestrator with tiered subagents — Opus for reasoning/coding, Sonnet for retrieval/verification, claude-code-guide for facts, Workflows authorized; orchestrator-authored foundations frozen before fan-out; AskUserQuestion at genuine forks; verification self-run in a scratchpad venv (§5.13, §12).
- Deviation (2026-07-19): the implementing session is the planning session itself, carrying full design context — not a fresh bootstrap. Strictly more context; nothing else changes.
- Orchestration-review additions (2026-07-19): companion anchor registry frozen in Phase 0 (briefs in Phase 5 and the companion in Phase 6 both consume it); profiling-dominance tuning pulled from Edge cases into Phase 2 (EB-11 feasibility decided early, tuned via route-source count); `practice/rebase` scenario designed in Phase 4, EB-06 hint in Phase 5, `build.sh` only replays it.
- Second-half corrections (2026-07-19, Zakir at plan review — binding): (1) **No AI labeling schemes in learner-facing texts** — not just S-IDs; the letter-coded bug names (D′/E′/F′) go too. All scrubbed from briefs, BACKLOG, and hints; SPEC §7/§9 IDs are design-doc vocabulary only. (2) **Anti-AI voice pass** over every learner-facing text per `anti-ai-writing-style-guide.md` (Opus agents; zero em dashes, no negative parallelisms, banned-vocabulary list absolute); logs, plans, and AI-facing instructions keep their form. The correction itself is taught: companion note under `#reading-ai-plans` + build-log entry. (3) Both session logs (design + build) ship in `.claude/context/` as the M7 exhibit.
- Voice-pass ripple (2026-07-19): the C2 practice tagline loses its em dash — `*A weekend refactoring bootcamp. Bring your own coffee.*`; resolution `*A weekend refactoring bootcamp for one researcher. Bring your own coffee.*`. Updated in `rebase-scenario.md`, `solutions-plan.md`, all seven tree READMEs, and the EB-06 walkthrough in hints/M2. Conflict mechanics unchanged (same line, both commits touch it).
- M6 measurement record (2026-07-19, no-shortcuts standard): paired alternating serial/parallel design, 3 rounds of [1,4,1,2,1,8] workers, 90 s cooldowns, 150 s settle, `time.perf_counter` wall time of the routes-only CLI on canonical data. Medians 1.65× (2w), 2.24× (4w), 2.96× (8w) vs ~12.3 s serial; all 18 runs byte-identical outputs; serial drift 20.4% incl. a cold-cache first run, 6.7% excluding it. First benchmark attempt discarded: my own tree edits triggered IDE re-analysis that contaminated the measurement window; re-run on a frozen workspace.
- Fact-check finding (2026-07-19, binding on curriculum content): the 2023-era `ultrathink` prompt-keyword tiers are gone from current Claude Code docs — reasoning effort is a first-class setting (`/effort low…max`; `ultracode` is the multi-agent-orchestration effort level; extended thinking is on by default). The keyword still registers as a deeper-reasoning request in current harnesses (observed first-hand during this build session) but is undocumented. Adaptation: M0/M3/companion teach deliberate effort escalation via `/effort max` as the durable practice, and `ultrathink` becomes the worked exhibit in companion `#durable-vs-folklore`. SPEC §9 M0/M3 "ultrathink" wording is read as naming the concept, not the keystroke. Details in `build/notes/claude-code-facts.md` §3.
- **Superseded** (2026-07-19, Zakir correction + claude-code-guide re-verification): the finding above captured a transient docs window — `ultrathink` had been temporarily removed and is now restored and documented (model-config.md: recognized keyword, per-turn deeper reasoning, session effort unchanged; the composer highlights recognized keywords; `ultracode` = setting + keyword enabling workflow orchestration + xhigh; "think hard"-style phrases remain plain text). Curriculum corrected across facts file §3/§4, the M0 brief + hints, the M3 brief/BACKLOG/SKILL/TUTOR-CONTEXT (EB-08 now: reasoning raised via `/effort max` or `ultrathink`), and the companion exhibit, which now teaches the removed-then-restored story as the how-to-check case. SPEC §9 M0/M3 wording reads literally again. Standing instruction from Zakir: Claude-usage content is verified through the claude-code-guide agent, never a general-purpose one.

## Files

All paths under `emberline-bootcamp/` unless noted. Everything is new; "reuses" names the interface it builds on.

| Path | Change | Why |
|---|---|---|
| `pyrosim/pyproject.toml`, `pyrosim/src/pyrosim/*.py` | create | Clean upstream package: grid state, spread model, chunked per-timestep IO, cost-surface builder, console entry points, an analysis-stage runner API (the "just needs wiring" hook S1 targets) |
| `pyrosim/tests/` | create | Small unit suite proving the package itself is trustworthy |
| `data/generate.py` | create | Seeded deterministic generator; reuses `pyrosim` public API only |
| `analysis/utils/{fire_stats.py,make_figs.py}` | create | The two living, overloaded scripts (S2); produce the canonical "published numbers" |
| `analysis/run_analysis.py` | create | Dead main-looking entry: imports renamed modules (S2), missing `--routes` (D′) |
| `analysis/notebooks/*.ipynb` | create | Deprecated/broken notebooks with drifted copy-paste (S2, S4) |
| `analysis/evacuation_routes.py` | create | Bolted-on Dijkstra side script (S1, E′, F′); reuses `pyrosim` functions but re-implements its orchestration |
| `build/solutions/M1/ … M7/` | create | Per-milestone end-state trees (§9 acceptance criteria); each Mn starts from Mn−1 |
| `build/notes/claude-code-facts.md` | create | Phase-0 verified Claude Code facts consumed by M0 brief + companion §5; stripped by build.sh |
| `build/notes/{defect-ledger.md,anchors.md,pyrosim-api.md}` | create | Orchestrator-frozen foundations: defect→principle→milestone ledger, companion anchor registry, pyrosim public-API design; stripped by build.sh |
| `.claude/context/{TUTOR-CONTEXT.md,SPEC.md,PLAN.md,session-2026-07-17.md,bootstrap-CLAUDE.md}` | create | Decision 12: distilled tutor ground truth (`@`-imported) + full design docs as pointers and the in-repo M7 reveal; committed on every branch |
| `docs/BACKLOG.md` | create | Tickets EB-01…EB-15, acceptance criteria, DoD (§9) |
| `docs/milestones/00…07.md` | create | Standalone briefs; reuse backlog ticket IDs and companion anchors |
| `.claude/skills/tutor/SKILL.md`, `hints/M0…M7.md` | create | Tutor per §10 (hard rules 1–9, scripted teaching moments, 3-level hints) |
| `CLAUDE.md`, `README.md`, `PROGRESS.md` | create | Tutor binding + hard rules; 5-min orientation incl. "if the tutor confuses you, read the brief"; initial state |
| `logs/TEMPLATE.md` + one worked example entry | create | Session-log practice (§8, §10.6); template reuses the shape of `docs/skill.md`'s handoff template |
| `docs/companion/index.html` | create | §11, all seven sections; built with frontend-design skill |
| `docs/slurm/{array.sbatch,chain_afterok.sbatch,README.md}` | create | §11.7 appendix templates for SDSC |
| `build.sh` | create | §12 canonical build; stays untracked along with `build/` (git add excludes them); final step deletes `build/` |
| `javier-pro/PLAN.md` (this file) | modify | Check off phases as completed; log any deviation under Decisions |

## Steps

### Phase 0 — Bootstrap & fact verification
- [x] Read `SPEC.md` end to end; read `docs/instructions.md` (source for principles index) and `docs/javier-handoff.md`. *(2026-07-19)*
- [x] Write amendments (decisions 11–13) into `SPEC.md`; mirror under Decisions here. *(2026-07-19)*
- [x] Dispatch the `claude-code-guide` agent to verify every Claude Code fact M0/companion will teach: model + effort selection and the current model lineup naming the ladder's rungs (§5.11), plan mode, subagents, skills/slash commands, permission settings (auto-edit files vs manual command approval), ultrathink, ultracode workflows, CLAUDE.md mechanics including the `@` import syntax, @-file-mentions in prompts, and conversation rewind (double-escape) mechanics. Write verified facts, dated, to `build/notes/claude-code-facts.md`. **Wait for the agent to return before drafting any teaching content.** *(done 2026-07-19; incl. ultrathink-is-folklore finding, logged above)*
- [x] Stage `.claude/context/`: copy the amended `SPEC.md` + `docs/logs/session-2026-07-17.md` now; refresh with final `PLAN.md` + bootstrap CLAUDE.md in Phase 7; author `TUTOR-CONTEXT.md` in Phase 5 (§5.12). *(staged 2026-07-19; TUTOR-CONTEXT.md authored early, same day)*
- [x] Freeze the companion anchor registry (`build/notes/anchors.md`) — the fixed anchor set that briefs (Phase 5) and the companion (Phase 6) both consume. *(frozen 2026-07-19)*

### Phase 1 — `pyrosim` (clean upstream package)
- [x] Implement package + tests + entry points; include the analysis-stage runner API that M5's wiring targets. *(2026-07-19; API frozen in `build/notes/pyrosim-api.md`, Opus-implemented)*
- [x] Verify: `pip install -e ./pyrosim` clean; its unit tests pass; a tiny sim runs deterministically (same seed → identical output hash). *(37 tests green; double-run byte-identical)*

### Phase 2 — Data + canonical numbers
- [x] Implement `data/generate.py`; confirm double-run hash identity, size ≤ ~50 MB, runtime ≤ ~1 min. *(2026-07-19: 405 files, 48.45 MB, ~1 s, byte-identical)*
- [x] Fix the canonical "published numbers" (burn-cluster stats + route metrics) and record them in a single module later reused by both the utils scripts and the M2 regression suite — one source of truth. *(frozen in `build/notes/published.py` → ships as `analysis/utils/published.py`)*
- [x] Tune problem size until the route-finder is unambiguously ≥ ~70% of profiled runtime (`cProfile`), scaling route-source count rather than grid size; freeze the winning parameters in the canonical config (EB-11 feasibility — pulled forward from Edge cases). *(route analysis extended to the full time sweep: 40 sources × 101 steps, ~13 s serial, 99.3% route share, 4-worker 2.11× byte-identical — deviation from single-step design logged in the ledger)*

### Phase 3 — The planted mess
- [x] Build `analysis/` with every defect from §7 (D′ E′ F′ S1–S7 + chosen S8+ set); keep a private defect→principle ledger to seed `docs/` principles index. *(2026-07-19: S8 set = mutable default, bare except, pickle dump, unversioned overwrite, naming chaos ×2 axes, CQS violation; ledger at `build/notes/defect-ledger.md`)*
- [x] Verify: README setup path works on the mess as-shipped; utils pipeline reproduces canonical numbers; no defect blocks setup or determinism. *(independent whole-mess verification PASS: all 16 defect rows evidenced, all numbers exact, no meta-vocabulary leaks, learner path ~13.5 s)*

### Phase 4 — Solution trees M1→M7
- [x] Build `build/solutions/M1…M7` sequentially, each from the previous, satisfying its §9 acceptance criteria. *(M1–M5 gated in the first half; M6 completed + gated and M7 built + gated 2026-07-19 second half; diff confinement verified per milestone)*
- [x] Gate: regression suite green from M2 onward; M6 shows route-finder ≥ ~70% of profiled runtime pre-fix and a measured multi-worker speedup post-fix; M7 includes example learner `CLAUDE.md` + prompting-library starter. Per-milestone invariant: canonical-numbers module byte-identical across all trees. *(cProfile 97.1% pre-fix; measured medians 1.65×/2.24×/2.96× at 2/4/8 workers, 18/18 byte-identical outputs — see EB-12-speedup.md; published.py byte-identical across all 8 copies; suites green cold incl. `--run-slow`)*
- [x] Design the `practice/rebase` scenario: 3–4 commits, one small intended conflict; the EB-06 hint (Phase 5) walks it; `build.sh` (Phase 7) only replays it. *(first half: `build/notes/rebase-scenario.md`; P1–P3 staged; tagline updated to period form 2026-07-19)*

### Phase 5 — Curriculum layer
- [x] `docs/BACKLOG.md` (EB-01…EB-15), briefs `00…07`, tutor `SKILL.md` + hints (3 levels each), bootcamp `CLAUDE.md`, `README.md`, `PROGRESS.md`, `logs/` template + worked example; EB-04's flawed-PRD critique excerpt; M7 brief carries the context-handoff adoption and the post-retro reveal note. Bootcamp `CLAUDE.md` `@`-imports `PROGRESS.md` + `docs/BACKLOG.md` + `.claude/context/TUTOR-CONTEXT.md` (authored here — the distilled design ground truth, §5.12) and points at on-demand files; tutor rule 10 marinate gates scripted at EB-04 and EB-08; session-start ritual states the model's ladder rung (§5.11).
- [x] Cross-check: every brief's acceptance criteria match its solution tree; every teaching moment in §10.8 appears in exactly one scripted place; M0 content matches `claude-code-facts.md`. *(2026-07-19: 11-checker reduce workflow — 8 findings, 7 fixed (dead check command, missing M2 hints footer, ledger-internal S6 row, phantom handoff-template path, 3 short-form branch names, a plural label leak the first regex missed), 1 dismissed with cause; targeted re-checks CLEAN; label+voice gates green)*

### Phase 6 — Companion page + SLURM appendix
- [x] Build `docs/companion/index.html` with the frontend-design skill: seven §11 sections, git-DAG SVGs (branch-as-pointer, HEAD, merge vs rebase side-by-side), light/dark, `file://`-safe, wide content scrolls internally.
- [x] Write `docs/slurm/` templates + notes; link from companion §7 and the M7 brief. *(first half; voice-passed + anchor-verified second half)*

### Phase 7 — `build.sh` + scratch verification
- [x] Refresh `.claude/context/` with the final `PLAN.md` + bootstrap CLAUDE.md (copied as `bootstrap-CLAUDE.md`); write `build.sh`: refuse to run if `.git` exists; `git init`; commit base excluding `build/` and `build.sh` but including `.claude/context/` on every branch; construct each `solution/*` branch from its staged tree (one commit per milestone, descriptive messages, no Claude trailer); build `practice/rebase` (replaying the Phase-4 scenario); delete `build/`; print branch summary.
- [x] Scratch-verify (scoped git grant): copy `emberline-bootcamp/` to the session scratchpad, run `build.sh` there, check out every branch, run the suites, then delete the scratch copy. Fix and repeat until clean. **No git writes against the canonical tree.** *(the shipped state passes a cold build-and-verify cycle; evidence in the final report and session log)*
- [x] Update this file: all boxes checked, deviations logged. Leave the canonical `emberline-bootcamp/` un-inited for Zakir. *(verification note for step 4: `solution/01` predates the suite — it shows the archaeology map + PRD exemplar; run its check as reading, not pytest)*

## Edge cases

- **Cross-platform determinism:** seeded `np.random.Generator` only; no set/dict-order dependence in results; no timestamps in outputs; regression asserts use explicit `rtol`.
- **macOS spawn semantics:** all multiprocessing entry points `__main__`-guarded, worker args picklable — solution M6 must run on macOS *and* Linux.
- **Profiling clarity:** problem size tuned so the route-finder unambiguously dominates the profile; otherwise EB-11's acceptance criterion is un-meetable.
- **Broken-but-not-scary:** planted breakage fails with legible errors (ImportError, FileNotFoundError), never kernel crashes or hangs.
- **Solution drift:** later solutions must contain all earlier fixes — enforced by building each tree from the previous, never from `main`.
- **`practice/rebase`:** short (3–4 commits), no gnarly conflicts; one small intentional conflict is fine if the hint file walks through it.
- **build.sh safety:** relative paths only, bash + git only, idempotence guard, loud `set -euo pipefail` failure — Zakir audits it line by line, so zero cleverness.
- **Tutor under weak conditions:** skill must not reference tools/MCP servers Javi may lack; briefs alone must be sufficient to finish every milestone.
- **Fact drift:** `claude-code-facts.md` is dated; M0 teaches *how to check* each setting, not just its current value.

## Verification

Zakir runs these after the implementing session reports done. All from `javier-pro/`.

1. **Audit then build** — open `emberline-bootcamp/build.sh` in the editor, read fully, then:
   `cd emberline-bootcamp && bash build.sh 2>&1 | tee ../build-log.txt`
   Expect: branch summary listing `main`, `solution/01…07`, `practice/rebase`; exit 0; `build/` gone.
2. **Determinism** —
   `cd emberline-bootcamp && python data/generate.py --out ../verify/gen_a && python data/generate.py --out ../verify/gen_b && diff <(cd ../verify/gen_a && find . -type f -exec shasum {} + | sort -k2) <(cd ../verify/gen_b && find . -type f -exec shasum {} + | sort -k2) && echo DETERMINISTIC`
   `--out <dir>` is the mandated generator interface (implementer: build it so, creating the dir). Expect: `DETERMINISTIC`. `javier-pro/verify/` is disposable afterward.
3. **Fresh-learner path** — follow `README.md` exactly as Javi would (env, `pip install -e ./pyrosim`, generate, run utils scripts). Expect: canonical numbers printed; planted defects visible but nothing blocks.
4. **Solution branches** —
   `cd emberline-bootcamp && for b in $(git branch --list 'solution/*' --format='%(refname:short)'); do git checkout -q $b && python -m pytest -q 2>&1 | tail -1; done; git checkout -q main`
   Expect: green from `solution/02` on (01 predates the suite — implementer: note here what 01 shows instead).
5. **Companion page** — open `docs/companion/index.html` in a browser, toggle light/dark, check diagrams and anchors from two briefs.
6. **Tutor smoke test** — fresh Claude Code session inside `emberline-bootcamp/`: session-start ritual fires (states model, reads PROGRESS.md, briefs EB-01), hints stay hidden until asked, tutor hands commands instead of running them.
7. **Timebox skim** — read briefs 00–07 against §9 estimates; flag any that feel over budget for Javi's pace.
