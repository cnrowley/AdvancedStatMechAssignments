#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch products.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output=products.log
#SBATCH --mem-per-cpu=4000MB
#SBATCH --job-name=da-products
#SBATCH --ntasks=4
#SBATCH --nodes=1
#SBATCH --time=1:00:00

# Clear any loaded software, then load what this job needs
module purge

module load StdEnv/2023  gcc/12.3  openmpi/4.1.5
module load orca/6.0.1

# Run ORCA (quantum chemistry); the text after > is saved to a file instead of printed
$EBROOTORCA/orca cyclohexene.inp > cyclohexene.out
