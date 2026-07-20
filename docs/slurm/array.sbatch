# docs/slurm/array.sbatch
#
# Job-array template: one array task per evacuation-route source chunk (or per
# seed) instead of one job per source, submitted 24 times by hand. Everything
# below the #SBATCH block is generic, working SLURM/bash; only the analysis
# command at the very bottom is illustrative — swap in the real toolkit entry
# point once M4/M5 wire up its `--n-workers`/`--source-index`-style flags.
#
# Before the first submission, create the log directory — SLURM will not
# create missing output/error directories for you and the job will fail
# immediately if `logs/` doesn't exist:
#   mkdir -p logs
#
# Submit with:
#   sbatch array.sbatch
#
# Watch it:
#   squeue --me
#   sacct -j <jobid>_<taskid>

#SBATCH --job-name=emberline_routes
#SBATCH --account=YOUR_ALLOCATION       # find yours: sacctmgr show assoc user=$USER format=account
#SBATCH --partition=YOUR_PARTITION      # site-specific — list partitions with `sinfo -s`, then check your site's docs for which one your allocation may use
#SBATCH --array=0-23                    # one task per source/seed index, 0..23 inclusive (24 tasks total) — resize to match how many chunks you actually have
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --time=00:30:00
#SBATCH --output=logs/%x_%A_%a.out      # %x = job name, %A = array's shared job id, %a = this task's array index — always include both %A and %a or every task overwrites the same file
#SBATCH --error=logs/%x_%A_%a.err

set -euo pipefail

# Activate your environment here — adjust to how you installed the toolkit, e.g.:
#   conda activate emberline
#   source .venv/bin/activate

# $SLURM_ARRAY_TASK_ID is this task's index within --array (0..23 here).
# $SLURM_CPUS_PER_TASK mirrors the --cpus-per-task request above.
# Pass both through as explicit CLI flags rather than reading SLURM env vars
# deep inside the program — the same command then also runs unmodified outside
# SLURM (M4's fail-fast, no-magic-numbers lesson applies to batch args too).
python -m toolkit.cli routes \
    --source-index "$SLURM_ARRAY_TASK_ID" \
    --n-workers "$SLURM_CPUS_PER_TASK" \
    --out-dir "results/routes_task_${SLURM_ARRAY_TASK_ID}"
