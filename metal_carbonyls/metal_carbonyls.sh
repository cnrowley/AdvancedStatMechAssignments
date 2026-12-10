#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch metal_carbonyls.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output=metal_carbonyls.log
#SBATCH --mem-per-cpu=8096MB
#SBATCH --job-name=qm_carbonyl
#SBATCH --ntasks=8
#SBATCH --nodes=1
#SBATCH --time=3:00:00

# Clear any loaded software, then load what this job needs
module purge

module load StdEnv/2023  gcc/12.3  openmpi/4.1.5
module load orca/6.0.1

# Run ORCA (quantum chemistry); the text after > is saved to a file instead of printed
$EBROOTORCA/orca co.inp > co.out
$EBROOTORCA/orca cr-co6.inp > cr-co6.out
$EBROOTORCA/orca fe-co6.inp > fe-co6.out
$EBROOTORCA/orca mn-co6.inp > mn-co6.out
$EBROOTORCA/orca os-co6.inp > os-co6.out
$EBROOTORCA/orca ru-co6.inp > ru-co6.out
$EBROOTORCA/orca ti-co6.inp > ti-co6.out
$EBROOTORCA/orca v-co6.inp > v-co6.out
