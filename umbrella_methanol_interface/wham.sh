#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch wham.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output std.out
#SBATCH --mem-per-cpu=1024M 
#SBATCH --mail-type=ALL
#SBATCH --job-name=md
#SBATCH --ntasks=1
#SBATCH --nodes=1
#SBATCH --time=3:00:00

# Run WHAM: arguments are z range (0 to 35 A), number of bins, tolerance, temperature (K), then
# the metadata file made by printwham.py and the output file
./wham 0.0 35.0 150 0.001 298.15 1.0 wham.inp wham.out
