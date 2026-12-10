#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch ethyne-monomer.sh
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
#SBATCH --job-name=ethyne-monomer
#SBATCH --ntasks=1
#SBATCH --nodes=1
#SBATCH --time=3:00:00

module  load gaussian

# Run Gaussian 16 (quantum chemistry); the text after > is saved to a file instead of printed
g16 < ethyne-monomer.gjf > ethyne-monomer.out
