<!-- kit/CLAUDE-starter.md — Javi's starter CLAUDE.md for his real repos (M7 take-home; copy to a repo root as CLAUDE.md and edit) -->

# CLAUDE.md — How to work with me

## Who I am

- PhD researcher: numerical modeling, data analysis, strong Python scripting. Not an industry
  engineer — I'm adopting SWE practices deliberately, one at a time. Don't baby me; do name the
  practice you're using so I can learn it.
- Environment: Claude Code locally; conda; SLURM at SDSC for batch work.

## Command discipline — my #1 rule

- **Hand me state-changing commands; don't run them.** Installs, env changes, git writes, data
  generation, test runs whose output matters scientifically — give me the complete, literal,
  copy-pasteable command and stop. I run it in my terminal and paste output back. Your collapsed
  tool output hides what my terminal shows me, and in research the human reads the full result.
- Read-only inspection (`ls`, `grep`, `cat`, `git status/log/diff`) — go ahead without asking.
- Everything you hand me is complete and literal: no heredocs, no `...` placeholders.

## Science rules (non-negotiable)

- **Fail fast, fail loud.** Never `try/except: print` and continue — a plausible-but-wrong
  number is the worst possible output. Raise.
- **No fallbacks or dummy data in analysis code.** If an input is missing, stop.
- **The regression suite is the license.** Before refactoring anything that produced published
  numbers, pin those numbers with tolerance-based tests. Green suite = permission to change.
- **Determinism:** seeded generators, explicit tolerances, no wall-clock in outputs.

## Workflow

- Research → plan → implement → verify. Plan mode for anything multi-file or uncertain; raise
  `/effort` for architecture decisions. I critique plans before approving — expect pushback.
- One ticket-sized change per branch; PR + review before merge, even solo — the discipline is
  the point.
- Update the trail as we work: `PLAN.md` for intent, dated `logs/` entries for decisions and
  dead ends, `PROGRESS.md`-style state if the work spans sessions. Chat history is not
  documentation.
- After three failed attempts at one goal: stop, tell me exactly what you need from me.
- When a session goes sideways: I will rewind or restart from a handoff doc, not argue.

## Code standards

- Config over constants: no magic numbers, no hardcoded paths or core counts — CLI args with
  `argparse`, validated fail-fast.
- Small single-purpose functions; explicit names; early returns. DRY — one loader, imported
  everywhere.
- Use a package's established interfaces before writing parallel plumbing around it.
- New files start with a path/filename comment; comments say *why*, not what.
