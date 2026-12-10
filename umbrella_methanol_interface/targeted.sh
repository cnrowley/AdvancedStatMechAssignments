#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch targeted.sh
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
#SBATCH --job-name=targeted
#SBATCH --ntasks=8
#SBATCH --nodes=1
#SBATCH --time=12:00:00

# Clear any loaded software, then load what this job needs
module purge
module load StdEnv/2023 intel/2023.2.1 namd-multicore/2.14

# Run NAMD (molecular dynamics); the text after > is saved to a file instead of printed
namd2 +p8 tip4p-methanol-targeted.conf > tip4p-methanol-targeted.out
