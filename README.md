<!-- README.md: Emberline Bootcamp: 5-minute orientation -->

# Emberline Bootcamp

*A weekend refactoring bootcamp. Bring your own coffee.*

You've inherited the analysis repo behind a published wildfire-spread paper. The numbers are
right. The code is a mess, the familiar kind. Over one weekend (~11–13 focused hours,
8 milestones) you'll carve it into a frozen, reproducible `paper/` and a reusable, tested,
installable `toolkit/`. Your own Claude Code instance runs the room as PM and staff engineer,
and every move you make maps 1:1 onto a split you'll recognize.

## Setup (10 minutes, once)

```bash
# 1. a fresh environment (conda or venv, python ≥ 3.10)
conda create -n emberline python=3.12 -y && conda activate emberline

# 2. the upstream simulator package (you will USE it, never refactor it), then the toolkit itself
pip install -e ./pyrosim
pip install pytest
pip install -e ./toolkit   # the analysis toolkit, installable as of M5 — brings numpy + matplotlib and adds the `emberline` command

# 3. trust, then verify
python -m pytest pyrosim/tests -q

# 4. regenerate the simulation data the paper analyzed (~50 MB, under a minute, deterministic)
python data/generate.py --out data/out
export EMBERLINE_DATA="$PWD/data/out"

# 5. run the toolkit's CLI — compute the burn-cluster stats into a fresh, versioned run dir
emberline --data data/out --out results/run01 --clusters

# ...and confirm the frozen paper path still reproduces Table 2 (prints computed-vs-published deltas)
python paper/run_stats.py
```

`emberline` is the toolkit's console entry point, installed by `pip install -e ./toolkit` in step 2;
once installed it runs from any directory, not just the repo root. The runner drives
`pyrosim.run_pipeline`, so each stage writes its own `<stage>.json`: it produces sorted-key
`clusters.json` plus an `invocation.json` receipt under `results/run01/` (add `--routes` for
`routes.json` + `route_costs.npy`, `--figs` for `figs/`; `--help` lists every flag). If
`paper/run_stats.py` ends with computed-vs-published deltas of zero, you're good: you just
reproduced the paper's numbers.

## Start

Open Claude Code in this folder and say **/tutor start**. Your session becomes the tutor. It states its
model, briefs your first ticket, and runs the weekend the way a real team does: backlog, reviews,
definition of done. It hands you the commands to run yourself, so you stay in the loop on
purpose. Create a **private** GitHub repo early (the tutor walks you through it). Every
milestone after the second ships as a pull request.

## Map

```
docs/BACKLOG.md        the tickets (EB-01…EB-15), acceptance criteria, definition of done
docs/milestones/       one brief per milestone — each works entirely without the tutor
docs/companion/        the concept reference (open index.html in a browser; briefs link into it)
pyrosim/               clean upstream package — read it, use it, don't refactor it
paper/                 frozen reproduction path — notebook + the published numbers
toolkit/               the reusable analysis package (installable; `emberline` CLI)
tests/                 the regression suite — green = license to refactor
data/generate.py       deterministic data generator (step 4 above)
PROGRESS.md, logs/     the trail — the tutor maintains these with you
```

## Three honest warnings

1. **If the tutor ever confuses you, read the brief.** `docs/milestones/` stands on its own.
   The tutor's a convenience layer you can walk away from any time.
2. **The `solution/*` branches are checkpoints for comparison.** The tutor reveals each one
   after you merge its milestone. Check one out early and the only person you cheat is the one
   this weekend is for.
3. **Don't read `.claude/context/`.** It's the design behind this repo, and the tutor reveals it
   at the retro. Read it Saturday morning and you spoil your own weekend. It'll keep.
