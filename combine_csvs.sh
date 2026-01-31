#!/bin/bash
#SBATCH --job-name=job_array
#SBATCH --cpus-per-task=14
#SBATCH --mem=32G
#SBATCH --time=06:00:00

# Commands to execute
python ./combine_csvs.py
