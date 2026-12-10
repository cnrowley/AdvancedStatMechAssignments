#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch mp2-ccsd.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=rrg-crowley-ac
#SBATCH --output=mp2_ccsd.log
#SBATCH --mem-per-cpu=8096MB
#SBATCH --job-name=mp2_ccsd
#SBATCH --ntasks=8
#SBATCH --nodes=1
#SBATCH --time=24:00:00

# Clear any loaded software, then load what this job needs
module purge

module load StdEnv/2023  gcc/12.3  openmpi/4.1.5
module load orca/6.0.1

# Run ORCA (quantum chemistry); the text after > is saved to a file instead of printed
$EBROOTORCA/orca co2.inp > co2.out
$EBROOTORCA/orca ch4.inp > ch4.out
$EBROOTORCA/orca nh3.inp > nh3.out
$EBROOTORCA/orca h2o.inp > h2o.out
$EBROOTORCA/orca h2.inp > h2.out
$EBROOTORCA/orca o2.inp > o2.out
$EBROOTORCA/orca n2.inp > n2.out
$EBROOTORCA/orca co.inp > co.out
$EBROOTORCA/orca c2h4.inp > c2h4.out
$EBROOTORCA/orca c2h6.inp > c2h6.out

$EBROOTORCA/orca co2-ccsdt.inp > co2-ccsdt.out
$EBROOTORCA/orca ch4-ccsdt.inp > ch4-ccsdt.out
$EBROOTORCA/orca nh3-ccsdt.inp > nh3-ccsdt.out
$EBROOTORCA/orca h2o-ccsdt.inp > h2o-ccsdt.out
$EBROOTORCA/orca h2-ccsdt.inp > h2-ccsdt.out
$EBROOTORCA/orca o2-ccsdt.inp > o2-ccsdt.out
$EBROOTORCA/orca n2-ccsdt.inp > n2-ccsdt.out
$EBROOTORCA/orca co-ccsdt.inp > co-ccsdt.out
$EBROOTORCA/orca c2h4-ccsdt.inp > c2h4-ccsdt.out
$EBROOTORCA/orca c2h6-ccsdt.inp > c2h6-ccsdt.out
