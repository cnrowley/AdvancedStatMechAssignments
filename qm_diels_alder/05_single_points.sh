#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch 05_single_points.sh
# (lines starting with #SBATCH are read by the scheduler, not by the program)
# Edit --account to your own allocation. If the job is stopped for time or memory, raise --time or --mem.

#SBATCH --account=def-crowley-ab
#SBATCH --job-name=05_single_points
#SBATCH --output=05_single_points.log
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00

# Load the software (see load_env.sh)
source load_env.sh

python 05_single_points.py
