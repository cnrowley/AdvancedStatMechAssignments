#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch folding.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (already set to the course allocation)
#   --gres=gpu:1    one GPU (pmemd.cuda uses a single GPU and one CPU core)
#   --mem           memory
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --gres=gpu:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --output std.out
#SBATCH --mem=8G
#SBATCH --account=rrg-crowley-ac
#SBATCH --time=24:00:00
#SBATCH --job-name=folding

# Clear any loaded software, then load what this job needs
module purge
module load StdEnv/2023 gcc/12.3 openmpi/4.1.5 cuda/12.2
module load amber/22.5-23.5

# Run Amber pmemd on the GPU; its output goes to the file named after -o (mdout.nvt)
${AMBERHOME}/bin/pmemd.cuda -O -p protein_hmr.prmtop -i md-nvt.in -x mdcrd.netcdf -c restrt.eq -o mdout.nvt
