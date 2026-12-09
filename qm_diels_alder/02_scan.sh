#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch 02_scan.sh
# (lines starting with #SBATCH are read by the scheduler, not by the program)
# Edit --account to your own allocation. If the job is stopped for time or memory, raise --time or --mem.

#SBATCH --account=def-crowley-ab
#SBATCH --job-name=02_scan
#SBATCH --output=02_scan.log
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=06:00:00

# Load the software (see load_env.sh)
source load_env.sh

python 02_scan.py
