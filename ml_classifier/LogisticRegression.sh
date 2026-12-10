#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch LogisticRegression.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output std.out
#SBATCH --mem-per-cpu=8192M
#SBATCH --mail-type=ALL
#SBATCH --job-name=LogisticRegression
#SBATCH --ntasks=1
#SBATCH --nodes=1
#SBATCH --time=24:00:00

# Load the software and make a temporary Python environment with what this job needs
# (see job_env.sh; nothing has to be installed beforehand)
source ../job_env.sh scikit-learn joblib

# Run a Python script; the text after > is saved to a file instead of printed
python LogisticRegression.py > LogisticRegression.out
