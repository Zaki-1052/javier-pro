<!-- docs/retro.md — a filled-in retro, shipped as a model answer on the final checkpoint branch -->

# Retro — the weekend, honestly

*One page, three questions, written before reading anyone else's answers. Yours will differ —
that's the point of writing it yourself first.*

## What worked

- **The suite-first order.** Pinning the numbers before touching anything turned every scary
  refactor into a mechanical one. Red meant "stop, look"; green meant "keep moving." I stopped
  rereading diffs three times out of fear somewhere in the split, because the fear had a test.
- **Archaeology before planning.** The hour spent mapping what was actually alive saved a
  rewrite speced from dead notebooks. The written map kept earning: the PRD cited it, the
  burial commit cited it, the threshold documentation cited it.
- **Plan mode at high effort for the split.** Having to approve a per-file plan before any move
  — and stepping away from the screen before approving it — caught two sequencing mistakes that
  would have broken the suite mid-flight.
- **Handing the model commands instead of autonomy.** Reading full output in my own terminal
  caught things collapsed tool output would have hidden. Slower per step; faster per weekend.

## What was hard

- **Deleting still felt wrong,** even with git and a green suite. The reflex to keep a
  `_old.py` copy "just in case" showed up at every burial. It never survived contact with
  "name the commit that still has it."
- **The critique exercise.** Marking up a fluent, confident, wrong plan was harder than writing
  a good one — the flaws hide behind good prose. I now read my own plans with the same
  suspicion, which was presumably the trick being played on me.
- **Knowing when to stop parametrizing.** Every constant looks like it wants a flag once you
  start. The line that held: expose what the paper's numbers depend on and what a batch run
  needs; leave the rest as documented defaults.

## What transfers Monday

- The order itself: archaeology → PRD → pin the numbers → then surgery. My real repo gets this
  sequence before any code moves.
- The missing flag, the hardcoded core count, and the buried thresholds in my repo are the same
  three fixes this weekend's CLI made. I can now say why each fix is
  the smallest honest one, and write the regression test that guards it.
- The wire-in conversation: my addition already speaks the upstream package's language; the PR
  I bring is a stage implementation, not a side script.
- The trail habit: dated logs, a PLAN.md per real project, and a handoff doc whenever a session
  ends mid-thought. Chat history is not documentation; the markdown is.
