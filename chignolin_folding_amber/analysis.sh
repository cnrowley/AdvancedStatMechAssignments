#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch analysis.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (replace with your own)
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

# Clear any loaded software, then load what this job needs
module purge

module load StdEnv/2023 python/3.11 scipy-stack/2023b

# Switch on the environment made by install.sh (run "bash install.sh" once first).
# Compute nodes have no internet access, so nothing is installed here.
export PYTHONNOUSERSITE=1
source ~/simenv/bin/activate

# Run the analysis; it writes mdtraj.txt
python analysis.py
