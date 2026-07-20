<!-- docs/milestones/07-retro-kit.md: M7 brief on the retro, the take-home kit, and the last exhibit -->

# M7: Retro + build your own kit

**Sprint 7 · ticket EB-13 (retro and the take-home kit) · ~1 h**
**Definition of done:** the retro is written, the kit is written, the final log is edited by you, PR merged after tutor review.

> Standalone brief. If the tutor ever confuses you, this file is the whole milestone. Read it and
> work straight from it.

---

## Why this milestone: what you actually built

Everything is merged. The suite is green. The route finder runs in parallel and proves it didn't
change a number. You could stop here with a clean toy repo you'll never touch again.

The point was always the transfer. The repo was a rehearsal room. What you actually built this weekend is a
set of practices: pin before you refactor, plan before you code, hand the human the command, keep
the trail, audit before you grant autonomy. The code you cleaned up, `pyrosim` and `toolkit/`,
stays in that repo. The habits live in you, loosely for now, still attached to the specific tickets
where you met them. **This milestone is where they get named and made portable.** The retro names
them. The kit is how they travel to Monday's real repo.

Every human gate you practiced (review before merge, audit before autonomy,
a break before a big irreversible plan) is something senior engineers set up on purpose, for a
reason you can now feel instead of take on faith (companion:
[why orgs institutionalize human gates](../companion/index.html#human-gates)). The retro is where
you say, in your own words, which ones earned their cost.

---

## The retro (EB-13)

Run it with the tutor, three questions, in this order:

1. **What worked?** Which practices earned their friction.
2. **What was hard?** Where the discipline fought you, and whether it was worth it.
3. **What transfers Monday?** Name the concrete practice you'll carry, in your real repo's terms.

The one rule that makes this worth doing: **write your own answers first, as a short one-page
markdown, before the tutor says a word.** Fill it in after hearing someone else's read and you get a
retro that reflects their memory. Yours is the one that's useful. It's built from the moments *you*
felt, and those are the ones that will fire again next week.

Two more things, both about honesty:

- **Honest beats flattering.** "The critique exercise was harder than writing the plan and I'm not
  sure I'd catch it in the wild" is worth ten lines of "everything went great." The retro that
  helps future-you admits where the discipline didn't fully take.
- **Going over estimate is data.** If M3 took you three hours against a ~2.5 h guess, that's a real
  signal about your pace on splits, so write it down as a fact. Padding the story to hit the
  estimate throws away the only calibration you're going to get.

After you've written yours, the tutor gives its read and you compare. The differences are the
interesting part, same as every solution branch this weekend.

---

## The kit: three artifacts, written by you

Three files you take with you. You write each one first, then after merge you compare against the
reference versions on the `solution/07-retro-kit` branch, the same compare-don't-grade move as every
milestone. Don't peek first. The value is in writing your own, then seeing where a staff engineer
drew the line differently.

### 1. Your starter `CLAUDE.md`

The one you'll drop into your real `analysis` repo root. It sits in the context window of *every*
session, which is exactly why it's the file most worth auditing, so the bar is **short enough to
audit in one sitting** (companion:
[CLAUDE.md anatomy](../companion/index.html#claude-md-anatomy)). Make it earn every line:

- **Imports vs pointers.** Import the handful of files that must always be loaded; *point* at
  everything read on demand. This repo's own `CLAUDE.md` models it, and yours should too.
- **Only rules you'd actually enforce.** A rule you wave through the first time it's inconvenient is
  worse than no rule, because it teaches the model your rules are negotiable. Write the ones you
  mean.
- **Facts the model can't infer:** your environment, your conventions, and your seat on the ladder
  (you sit one rung above whatever model you're driving; companion:
  [the model ladder](../companion/index.html#model-ladder)). Skip the wish list of virtues and name
  the specific things a fresh session would otherwise get wrong.

### 2. Your prompting library

A handful of prompts you actually used this weekend and would use again. Real ones, straight from
the work. The durable pattern behind a good entry, and the whole reason it works:
**name the files explicitly with `@`-mentions, and state the acceptance criterion inside the
prompt.** Say what would prove the result correct, in the prompt, before the model starts
(companion: [the prompting-library starter](../companion/index.html#prompting-library)). What stays
out: magic keywords, role incantations, output-format rituals. That era is over, and the
companion's [durable-vs-folklore](../companion/index.html#durable-vs-folklore) section has the
receipts for why. Keep the prompts that name a file and a check; retire the ones that recite a
spell.

### 3. The real-split mapping

Every milestone of this weekend, rewritten as one line of a **dated, ordered checklist** against
your actual `analysis`/`tools` split. This is what turns "I did a bootcamp" into "here is my plan
for next week." Hold it to three things:

- **Dated and ordered, or it's a wish list.** A checklist without a sequence and target dates is a
  mood board. Give each step a place in line.
- **Each bootcamp milestone → one concrete action on your real repos.** Spell it out:
  *"add the flag that runs the new method; expose the threshold and worker count as validated
  arguments."* "Parametrize" on its own won't cut it. Name your real bugs **D, E, and F** where
  they land (the M4 step, where they always did).
- **Two honest differences from the bootcamp.** Your split is *two real repos*, so the paperwork
  the folder-level rehearsal skipped (new repo, remotes, the fork wired in as a submodule so AI
  tools can read upstream source) goes on the checklist where it lands. And your upstream is *your
  fork*, where this weekend used `pyrosim`.

---

## Adopt the handoff habit

You already have the context-handoff template Zakir gave you, and `logs/TEMPLATE.md` in this repo
is the same shape, ready to copy. This is the milestone where you **adopt** it. Copy it into your real repos as a standing habit, so
any session that ends mid-thought leaves a resume doc the next one starts from cold (companion:
[handoff docs](../companion/index.html#handoff-docs)).

Its first real use is **now, on this repo.** Close the weekend with the session-end ritual you've
run all along: the tutor drafts a dated entry into `logs/`, its decisions and their *why*, the dead
ends, what you'd tell yourself if you picked this up in a month, and **you edit it before it
counts.** The editing is the whole point; an unread log is chat history with extra steps. That
final log is the last brick in the trail that made this weekend resumable. The trail is what you
reproduce the weekend from, the way a lab notebook is. Scrollback can't do that (companion:
[context and the trail](../companion/index.html#context-trail)).

---

## Stretch: named once, then dropped

Two tickets exist if you ever want them; neither is part of finishing the weekend, and neither gets
pushed:

- **EB-14: CI.** A GitHub Actions workflow that runs the regression suite on every push, so the
  tripwire fires without you remembering to pull it.
- **EB-15: SLURM.** The `docs/slurm/` templates adapt to your SDSC allocation; the array template
  is the exact shape of your parallel route sweep (companion:
  [SLURM beyond the basics](../companion/index.html#slurm-appendix)).

Both are there when you want them. That's the last you'll hear of them.

---

## The last thing

There is one folder in this repo you have never opened: `.claude/context/`. It has been here since
the first commit. You were told at the very start that it would keep until the end, and this is the
end.

Don't open it yet.

> When the retro is closed and the final log is written, ask the tutor: *what's in
> `.claude/context/`?* Don't look first, ask.

---

## Definition of done

Mirrors EB-13 in [`docs/BACKLOG.md`](../BACKLOG.md):

- [ ] Retro held with the tutor: what worked, what was hard, what transfers to the real
      `analysis`/`tools` split.
- [ ] Your own starter `CLAUDE.md` + prompting library written for your real repos.
- [ ] Every milestone mapped onto the real split as a dated, ordered checklist.
- [ ] Context-handoff template adopted; final session log written. Then ask the tutor about the
      exhibit in `.claude/context/`.
- [ ] **DoD gate:** PR merged after tutor review; the suite is still green because you changed no
      analysis code, so confirm it rather than assume.

**Estimated time:** ~1 h.

---

*Stuck? Ask the tutor for a hint. It escalates in three levels (nudge → direction → walkthrough)
and won't write your kit for you. If the tutor confuses you at any point, this brief is
self-sufficient: everything you need to finish M7 is above.*
