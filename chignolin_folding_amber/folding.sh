#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch folding.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (replace with your own)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --gres=gpu:2
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --output std.out
#SBATCH --mem-per-cpu=1024M 
#SBATCH --account=rrg-crowley-ac
#SBATCH --time=24:00:00
#SBATCH --job-name=folding

# Clear any loaded software, then load what this job needs
module purge
module load nixpkgs/16.09  gcc/7.3.0  cuda/9.2.148  openmpi/3.1.2

module load amber/18.10-18.11

# Run Amber pmemd on the GPU; its output goes to the file named after -o (mdout.nvt)
${AMBERHOME}/bin/pmemd.cuda -O -p protein_hmr.prmtop -i md-nvt.in -x mdcrd.netcdf -c restrt.eq -o mdout.nvt
