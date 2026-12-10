#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch mc.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output=mc.out
#SBATCH --mem-per-cpu=8096MB
#SBATCH --job-name=monte_carlo
#SBATCH --ntasks=1
#SBATCH --nodes=1
#SBATCH --time=3:00:00

# Run the Monte Carlo program (compile it first: g++ mc.cpp -o mc.x -O2); the text after > is saved to a file instead of printed
./mc.x
