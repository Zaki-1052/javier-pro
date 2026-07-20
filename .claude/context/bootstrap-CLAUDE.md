<!-- CLAUDE.md — javier-pro: bootstrap for the Emberline Bootcamp implementing session -->

# CLAUDE.md — javier-pro

This workspace builds the **Emberline Bootcamp**, a self-driving tutorial repo for Javi (see `docs/javier-handoff.md` for who he is). Zakir's global `~/.claude/CLAUDE.md` applies in full, with the single scoped exception below.

## Session bootstrap — do this first

Required context, imported fully — not left to be grepped:

@SPEC.md
@PLAN.md

1. `SPEC.md` is the contract; do not deviate from locked decisions without asking.
2. Work through `PLAN.md` phase by phase and keep it updated as phases complete (mark done, note deviations).
3. Reference material in `docs/` — deliberately *pointers*, not imports (import what must always be in context; point at what's read on demand). Read as needed, never modify:
   - `javier-handoff.md` — the collaboration context.
   - `instructions.md` — Zakir's GPT-era coding-assistant prompt; source material for the companion page's principles index and the durable-practice-vs-folklore section.
   - `skill.md` — the context-handoff skill template Zakir gave Javi.
   - `zakir-CLAUDE.md` — the CLAUDE.md copy Zakir shared with Javi.

## Git scope — the one exception to the global rule

- Git write operations are permitted **only** inside `emberline-bootcamp/` (or scratch copies of it), **only** to test-run `build.sh` and verify that solution branches check out clean and satisfy their milestone criteria.
- The **canonical** repo is built by Zakir running `emberline-bootcamp/build.sh` after auditing it in his editor. Your job is to make that script complete, literal, and correct — not to run the canonical build yourself.
- `javier-pro/` itself is not a git repo; run no git operations at its level.

## Binding build guardrails (from SPEC.md — enforced, not advisory)

- **Feature accuracy:** every Claude Code feature, flag, or behavior taught in M0 or the companion page is verified via the `claude-code-guide` agent before it is written down. Nothing from memory.
- **Companion page:** built with the `frontend-design` skill; portfolio-grade bar; single static HTML file, light/dark aware, works from `file://`.
- **Determinism:** seeded generators end-to-end; tolerance-based regression assertions; running `data/generate.py` twice must produce identical outputs.
- **Human-in-the-loop design** (SPEC §5 decision 9, tutor rules 2 and 9): the tutor hands Javi commands rather than running them, and must work on an Opus-class model under maximally strict permissions.
- **No placeholders anywhere** — briefs, hints, solutions, and companion content ship complete.
