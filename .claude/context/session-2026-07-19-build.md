<!-- docs/logs/session-2026-07-19-build.md — build session log: Emberline Bootcamp implementation -->

# Session Log — 2026-07-19 — Emberline Bootcamp build

**Participants:** Zakir (product owner) + Claude Fable (orchestrator) + tiered subagents (Opus authoring, Sonnet verification, claude-code-guide facts)
**Outcome:** all phases complete. Seven solution trees gated; curriculum, companion, and tutor layer cross-checked by an 11-checker reduce; design docs shipped in-repo; the shipped state passes a cold build-and-verify cycle of `build.sh`. Four Zakir corrections landed mid-flight and are themselves curriculum now.

## Summary

The first half ran freeze-before-fan-out through the dependency spine (verified facts → pyrosim → canonical numbers → planted mess → serial solution-tree chain) and was checkpointed for compaction. The second half opened with a three-explorer audit of everything the first half built, then finished M6 with a properly designed benchmark, built M7, authored the M6 curriculum, ran a 47-agent voice pass over every learner-facing text, and corrected a shipped factual error about Claude Code's thinking keywords. Every numeric artifact still reproduces the frozen published values exactly, at every transformation.

## Decision trail (decision → why; the reason this log exists)

1. **Amendments written before any building** → the documentation trail is the product's own lesson; Zakir's notes of 07-18 entered SPEC §5 as decisions 11–13, dated.
2. **Per-timestep `.npy`, never `.npz`** → zip entries embed wall-clock timestamps; byte-identical double runs are a hard requirement.
3. **Route analysis extended to the full time sweep** (40 sources × 101 steps, ~13 s serial) → a 0.18 s pipeline made profile-then-parallelize toy-like; the sweep is scientifically motivated and keeps the frozen step-60 slice values bit-identical.
4. **Degraded-route threshold 1.2, published fraction 0.075** → the drafted 2× threshold produced a degenerate zero; the definition ships beside the number.
5. **Two-era fiction for the mess** (notebooks at 0.5/min-size 10; utils at 0.55/12) → one coherent backstory carries the copy-paste drift, the dead notebooks, and the threshold contradiction.
6. **Ledger corrected to as-built** → rebuilding the living logic at the M3 split killed most of the small-defect set a milestone early; ledger, tutor context, and backlog reconciled to reality.
7. **M0 git flow is clone-based** → Javi receives a clone; renaming `origin`→`upstream` preserves the checkpoint branches' remote-tracking refs.
8. **Full-snapshot tree staging + Phase-7 backfill** → trees stay directly runnable through Phase 4; identical curriculum files land in all seven at finalization.
9. **`.gitignore` in the base tree** → the first ticket pushes to GitHub; without it `git add -A` sweeps 48 MB of generated data.
10. **build.sh: staged-file copies, no sed, no heredocs, explicit per-branch blocks** → Zakir audits line by line on macOS bash 3.2.
11. **Checkpoint correction (Zakir): no measurement shortcuts** → benchmarks finish with proper methodology, no pre-authorized thresholds; the number is what it is, methodology stated.
12. **Post-compaction relaunch opened with a full audit** (Zakir's directive) → three read-only explorers over curriculum, code trees, and companion/build.sh. All hard invariants held (published.py byte-identity ×8, determinism, defect presence, zero fact-hallucinations in M0, zero dangling anchors). Real findings: internal label codes leaking into learner texts, brief↔backlog criteria drift, curriculum voice inside exemplar docstrings.
13. **Correction (Zakir): no AI labeling schemes in anything a human reads** → the letter-coded bug names went too, along with the numbered defect codes; concrete descriptions replace them everywhere learner-facing. Spec-internal IDs remain design vocabulary only. The correction is taught to Javi up front (companion note under the reading-AI-plans section) rather than hidden.
14. **Correction (Zakir): learner-facing prose gets an anti-AI voice pass** per `anti-ai-writing-style-guide.md`; logs, plans, and AI-facing instructions keep their form → ran as a 47-agent workflow (Opus rewriter + Sonnet verifier per file, serial README port chain through the seven trees). 895 prose em dashes to zero; code fences, inline code, anchors, and link targets byte-frozen and machine-verified; the practice-branch tagline moved to period form with the conflict mechanics intact.
15. **The self-kill incident** → mid-session I mistook my own resumed process (`claude -r`) plus artifacts from turns lost at a resume seam for a second, conflicting session, asked about it, and killed the PID — my own. Zakir resumed and named it: confused by my own reflection. Recorded because it is the curriculum's own lesson (verify what a signal actually is before destructive action) demonstrated by the builder.
16. **First benchmark attempt discarded** → my tree edits triggered IDE re-analysis that ate cores mid-measurement; a contaminated parallel run is indistinguishable from poor scaling. Re-ran with a hard workspace freeze during measurement.
17. **The M6 speedup record** → paired alternating design, 3 rounds of [1, 4, 1, 2, 1, 8] workers, 90 s cooldowns, 150 s settle, wall-clock of the routes-only CLI on canonical data. Medians: 1.65× (2 workers), 2.24× (4), 2.96× (8) against a ~12.3 s serial sweep; all 18 runs byte-identical outputs; serial spread 20.4% including a visible cold-cache first run, 6.7% without it. The 4-performance + 6-efficiency core topology explains the plateau; it ships as measured.
18. **M6 gated, M7 built and gated** → M6 diff-confined to exactly its delta; M7 adds only the retro kit and the model retro; suites green cold with the full sweep; published numbers byte-identical across all eight copies.
19. **Correction (Zakir + claude-code-guide re-verification): `ultrathink` is real and documented** → the phase-0 docs sweep hit a transient window in which the keyword had been temporarily removed; it is restored and documented (recognized keyword, per-turn deeper reasoning, session effort dial unchanged, composer highlights it; `ultracode` = setting + keyword enabling workflow orchestration + top-tier reasoning). Facts file, M0 brief and hints, M3 brief/backlog/skill/tutor-context, and the companion exhibit all corrected; the exhibit now teaches the removed-then-restored story as the reason you check current docs over both folklore and stale debunkings. Standing instruction: Claude-usage content is verified through the claude-code-guide agent, never a general-purpose one.
20. **Both session logs ship in `.claude/context/`** (Zakir) → the design log and this one are the retro exhibit together: spec'd, planned, built, audited, corrected.
21. **The cross-check reduce ran as an 11-checker workflow** (one per milestone + tutor-consistency + fact-traceability + companion cross-links) → 8 findings: a setup check command that fails on the shipped tree, a missing stuck-footer in one brief, an internally inconsistent ledger row, a reference to a file that ships only in the build workspace, three short-form branch names, and a pluralized label leak the first regex missed (also present in the take-home kit). Seven fixed, one dismissed with cause (a hint names a file its own design note says is fine to name). The label pattern was hardened and the full sweep re-run clean; targeted re-checks returned clean.
22. **Finalization** → `/copy` taught in the M0 brief (facts file gained a verified entry); C2/P2 practice READMEs staged from the final canonical README (one tagline line each); `.claude/context/` refreshed with the final plan, both session logs, and the bootstrap CLAUDE.md; identical curriculum backfilled into all seven trees and verified by diff; residue swept; the whole folder copied to scratch, built with `build.sh`, and every branch verified (suites, notebook, context presence, exclusions, the designed rebase conflict).

## Changes

- `SPEC.md` (amended §5/§8–§15, first half), `PLAN.md` (decisions incl. three second-half corrections, phases 0–4 checked), `CONTEXT.md`, this log.
- `emberline-bootcamp/`: pyrosim (37 tests), `data/generate.py` (405 files / 48.45 MB / byte-identical, aggregate `0445e1a2…`), `analysis/` mess (16 defects), all seven `build/solutions/` trees gated, `docs/` (BACKLOG, briefs 00–07, companion, slurm), `.claude/` (CLAUDE.md, tutor SKILL + hints M0–M7, context/ incl. `bootstrap-CLAUDE.md`), `README.md`, `PROGRESS.md`, `logs/`, `build.sh`, `build/notes/` contracts (facts file corrected §3/§4; solutions-plan reconciled as-built).

## Verified numbers (frozen; full precision in `build/notes/published.py` and `EB-12-speedup.md`)

Clusters 2 / 1996 / 1450.0 / 0.3367241753472222; routes 121.6394733892677 / 285.7994903228537 / 30.9; sweep 122.21677688478586 / 0.075 — reproduced exactly by the mess, the suite, the split, the CLI, the stages, and the parallel sweep. Profile: `dijkstra_route` 97.1%. Speedup medians 1.65× / 2.24× / 2.96× at 2/4/8 workers; 18/18 runs byte-identical (`c7216565…`).

## Open items

All build-side work is closed. What remains is Zakir's: audit `build.sh` in the editor and run it; PLAN.md Verification 1–7 (determinism double-run, fresh-learner path, per-branch suites, companion in a browser light+dark, tutor smoke test, timebox skim); keep ~200 MB disk free for the double-generate check; push and hand off with the no-peek framing. He also reserved a fuller `/copy` treatment for a separate session.
