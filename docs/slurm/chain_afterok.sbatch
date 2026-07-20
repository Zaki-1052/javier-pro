# docs/slurm/chain_afterok.sbatch
#
# Two-stage pipeline SUBMITTER: generate -> analyze, chained with
# --dependency=afterok so the analysis stage never starts on missing or
# half-written data. Despite the .sbatch extension (kept for naming symmetry
# with array.sbatch), this file is a bash script you run directly — it calls
# `sbatch` twice itself; it is not itself submitted with `sbatch`.
#
# Run with:
#   mkdir -p logs
#   bash chain_afterok.sbatch

set -euo pipefail

mkdir -p logs   # both jobs below write here; SLURM will not create it for you

# --- Job A: generate data ---
# --parsable makes sbatch print only the numeric job ID (instead of the default
# "Submitted batch job NNNN"), so it can be captured straight into a variable.
JOBID_A=$(sbatch --parsable \
    --job-name=emberline_generate \
    --account=YOUR_ALLOCATION \
    --partition=YOUR_PARTITION \
    --ntasks=1 \
    --cpus-per-task=1 \
    --time=00:10:00 \
    --output=logs/%x_%j.out \
    --error=logs/%x_%j.err \
    --wrap="python data/generate.py --out data/generated")

echo "Submitted generate job: ${JOBID_A}"

# --- Job B: analyze data, gated on A finishing successfully ---
# afterok:JOBID  -> start B only if A exits 0 (success) — what a real pipeline stage wants.
# afterany:JOBID -> start B once A finishes at all, success or failure — for cleanup/notify steps.
# singleton      -> wait for any earlier job with the SAME --job-name and user to finish, no job ID needed — for serializing reruns, not for chaining stages.
JOBID_B=$(sbatch --parsable \
    --job-name=emberline_analyze \
    --account=YOUR_ALLOCATION \
    --partition=YOUR_PARTITION \
    --dependency=afterok:${JOBID_A} \
    --ntasks=1 \
    --cpus-per-task=4 \
    --time=00:30:00 \
    --output=logs/%x_%j.out \
    --error=logs/%x_%j.err \
    --wrap="python -m toolkit.cli analyze --routes --n-workers 4 --in data/generated --out results")

echo "Submitted analyze job: ${JOBID_B} (queued, waiting on ${JOBID_A} via afterok)"
echo "Track both:                       squeue --me"
echo "Inspect either after it finishes: sacct -j <jobid>"
