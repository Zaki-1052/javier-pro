<!-- kit/prompting-library.md — Javi's starter prompting library (M7 take-home; each entry: when → prompt → why it works) -->

# Prompting library — starter

Copy, adapt, keep the ones that earn their place. The durable pattern behind all of them:
**say what you want verified, name the files explicitly (`@`-mention them), and state the
acceptance criterion in the prompt.** (What's *not* here: magic keywords, role incantations,
output-format rituals — that era is over; see the companion's durable-vs-folklore section.)

## 1. Repo archaeology (before planning anything)

> Use a read-only subagent to map this repo: which files are actually alive (imported/executed
> on the main path), which are dead, and what the data flow is between the living ones. Output:
> a short markdown map — living / dead / flow — with one line of evidence per claim. Don't fix
> anything.

*Why:* research-before-plan; read-only means it can't "helpfully" change things; evidence per
claim makes the map checkable.

## 2. The PRD prompt

> Draft a PRD as PLAN.md for <goal>. Sections: goals, non-goals, target architecture,
> milestones, verification plan. Every goal must be testable — if a reviewer couldn't check it,
> rewrite it. List the decisions you had to assume; I'll confirm or correct before we proceed.

*Why:* non-goals and forced-assumption-listing are where AI architectural shortcuts get caught.

## 3. Critique my plan (or the AI's) — before approving

> Review @PLAN.md as a skeptical staff engineer. Find: vague goals, unstated assumptions,
> missing verification, and the step most likely to break existing results. Don't rewrite it —
> list the problems, most serious first.

*Why:* separating critique from rewrite keeps you the decision-maker; "most serious first"
prevents nitpick lists.

## 4. Pin the numbers (before any refactor)

> Write tolerance-based pytest regression tests that pin the numbers currently produced by
> @<script>: assert against the recorded values with np.testing.assert_allclose and an explicit
> rtol. The values come from <source of truth module>, never inline copies. Then show me the
> suite failing when I perturb a threshold, and green on the untouched tree.

*Why:* the fail-then-green demonstration proves the tests actually guard something.

## 5. The split plan (big refactors)

> [plan mode, /effort max] Plan the separation of @<repo> into <frozen paper repo> and
> <reusable toolkit>. For every file: keep / move / delete, with one reason each. The regression
> suite must stay green at every intermediate commit — sequence the moves so that's true.

*Why:* per-file dispositions and green-at-every-step turn "reorganize" into checkable steps.

## 6. Profile before optimizing

> Profile <pipeline invocation> with cProfile. Name the function that dominates cumulative time
> and its share. Paste the top-10 profile lines as evidence. Do not optimize anything yet.

*Why:* the explicit "don't optimize yet" stops the eager-fix reflex; evidence beats vibes.

## 7. Review my diff like you mean it

> Review this diff as a staff engineer who owns this code's correctness: `git diff main...HEAD`.
> At least one substantive design observation, not style nits. If numbers could change, say
> exactly which and why.

*Why:* asking for design-level review and naming the bar ("substantive") raises the review above
lint level.

## 8. Session end — write the trail

> Close the session: draft a dated log entry from logs/TEMPLATE.md — decisions with their *why*,
> dead ends, files touched, next actions specific enough to start cold. I'll edit it before it
> counts. Then update PROGRESS.md.

*Why:* the trail is what makes restarting cheap and the work reproducible; drafting is
delegable, the editing is yours.

## 9. When it's going wrong

Don't argue the model back on course — corrections accumulate and compound. Rewind
(double-Escape / `/rewind`) to the message where it went wrong and take the other path; or start
a fresh session seeded with: 

> Read @PROGRESS.md and the latest entry in logs/. Continue from "next actions" — ask me
> anything unclear before acting.

*Why:* a fresh context with a good handoff beats a polluted context with good intentions.
