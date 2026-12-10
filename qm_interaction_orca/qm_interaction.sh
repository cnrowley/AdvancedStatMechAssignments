#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch qm_interaction.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output=qm_interaction.log
#SBATCH --mem-per-cpu=8096MB
#SBATCH --job-name=qm_interaction
#SBATCH --ntasks=8
#SBATCH --nodes=1
#SBATCH --time=3:00:00

# Clear any loaded software, then load what this job needs
module purge

module load StdEnv/2023  gcc/12.3  openmpi/4.1.5
module load orca/6.0.1

# Run ORCA (quantum chemistry); the text after > is saved to a file instead of printed
$EBROOTORCA/orca ar.inp > ar.out
$EBROOTORCA/orca co2.inp > co2.out
$EBROOTORCA/orca co2_monomer.inp > co2_monomer.out
$EBROOTORCA/orca h2o_dimer.inp > h2o_dimer.out
$EBROOTORCA/orca h2o_monomer.inp > h2o_monomer.out
$EBROOTORCA/orca nacl.inp > nacl.out
