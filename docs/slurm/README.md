<!-- docs/slurm/README.md -->
# SLURM appendix: batch templates for Emberline

You already know the SLURM basics: `sbatch`, `squeue`, a simple job script.
This appendix picks up at the next step: a run outgrows your synchronous
workstation and you want SDSC to run it many times over, or run a chain of
stages, unattended. Two templates sit next to this file:

- **`array.sbatch`**: run the same command many times over an index.
- **`chain_afterok.sbatch`**: run two stages back to back, the second gated
  on the first succeeding.

Both are complete and literal. Copy them, then edit only the labeled
`YOUR_ALLOCATION` / `YOUR_PARTITION` substitution points.

## When to reach for a job array

Reach for `array.sbatch` when the work is **embarrassingly parallel**: many
independent units, no communication between them, each one cheap enough that
it doesn't need a full node. The evacuation-route finder has exactly this
shape. Dijkstra from each source point is independent of every other source,
so rather than one job per source (or one big serial loop), you submit a
single array job and let SLURM fan it out. A sweep over random seeds for a
robustness check fits the same mold. When "many small independent units"
describes your workload, that's your cue to write an array job.

## When to chain with `afterok`

Reach for `chain_afterok.sbatch` when stage two only means anything if stage
one actually succeeded. The canonical case is generate → analyze: analysis
that reads half-written or missing data is worse than analysis that never
ran. `afterok` encodes that dependency in the scheduler, so you're not
babysitting the queue and hand-submitting stage two once stage one finishes.
The template's inline comments spell out how `afterok` differs from
`afterany` (runs regardless of success) and `singleton` (serializes reruns of
the *same* job name rather than chaining different stages).

## Log hygiene

Both templates write to a single `logs/` directory, using `%x` (job name),
`%A`/`%j` (job id), and `%a` (array task id) in the filename. That naming
does real work. Without a unique name per run, a second submission silently
overwrites the first run's output, and you lose the record of what actually
happened. It's the same reproducibility principle behind the regression suite
and the dated `logs/` session trail elsewhere in this bootcamp, applied to
batch logs. Run `mkdir -p logs` once before your first submission. SLURM
won't create a missing output directory for you, and the job fails
immediately if it's absent.

## Why CLI flags matter in batch

A queued SLURM job has no terminal attached to answer an `input()` prompt. If
your pipeline can only be driven interactively, it can't run in batch at all.
That's exactly why M4 has you build the toolkit's interface as `argparse`
flags.

## Adapting these templates at SDSC

1. **Find your account and partition.** These two lines are the only
   genuinely site-specific parts, which is why both templates leave them as
   labeled substitution points instead of guessing:
   - Account: `sacctmgr show assoc user=$USER format=account`
   - Partition: `sinfo -s` lists what's available; check your allocation's
     docs for which partition(s) it can actually use.
2. **Start with tiny walltimes** while you're still shaking out a new job
   script. A 5–10 minute `--time` fails fast and cheap if something's wrong,
   instead of surfacing the bug at the end of a multi-hour reservation.
3. **Watch and inspect runs:**
   - `squeue --me`: what's currently queued or running under your account.
   - `sacct -j <jobid>`: what happened to a job after it finished (exit code,
     run time, resources used). Your first stop when a run fails.

## Keeping your laptop and SDSC in sync

These templates assume the code you're running at SDSC is the same code
you've been iterating on locally. For the laptop↔HPC git-sync pattern that
keeps the two lined up, see the companion page:
[Organizing a research workspace: HPC sync](../companion/index.html#hpc-sync).
