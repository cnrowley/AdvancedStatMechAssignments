#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch analysis.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --output std.out
#SBATCH --mem-per-cpu=1024M 
#SBATCH --account=rrg-crowley-ac
#SBATCH --time=30:00
#SBATCH --job-name=folding_analysis

# Load the software and make a temporary Python environment with what this job needs
# (see job_env.sh; nothing has to be installed beforehand)
source ../job_env.sh mdtraj

# Run the analysis; it writes mdtraj.txt
python analysis.py
