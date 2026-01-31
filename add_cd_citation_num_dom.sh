#!/bin/bash
#SBATCH --job-name=job_array
#SBATCH --cpus-per-task=10
#SBATCH --mem=32G
#SBATCH --array=1-10
#SBATCH --time=04:00:00

readonly CHUNKS=10
readonly TOTAL_NUMBER=50

# Commands to execute
python ./add_cd_citation_num_dom.py ${SLURM_ARRAY_TASK_ID} ${CHUNKS} ${TOTAL_NUMBER}
