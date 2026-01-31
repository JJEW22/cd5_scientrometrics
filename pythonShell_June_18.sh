#!/bin/bash
#SBATCH --job-name=job_array
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --array=1-50
#SBATCH --time=06:00:00

# Commands to execute
echo sandwhich
echo {$SLURM_ARRAY_TASK_ID}
echo sandwhich
python ./ShapeCounting_update_June_18.py ${SLURM_ARRAY_TASK_ID} 50 7900000