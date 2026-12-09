#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch diels_alder.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (replace with your own)
#   --cpus-per-task how many CPU cores the one program may use (PySCF uses them all)
#   --mem           total memory (the CCSD(T) calculations need the most)
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
# The time and memory below are estimates: if the job is stopped for either, raise them.
# Run "bash install_env.sh" once on the login node before the first submission.

#SBATCH --account=def-crowley-ab
#SBATCH --job-name=diels_alder
#SBATCH --output=diels_alder.log
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00

# Clear any loaded software, then load what this job needs
module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b gcc/12.3 rdkit/2023.09.3

# Use the environment made by install_env.sh; ignore packages in ~/.local
export PYTHONNOUSERSITE=1
source ~/pyscfenv/bin/activate

# Tell PySCF how many cores it may use (the number requested above)
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

# Run the calculation. Progress is printed to diels_alder.log; results are saved in da_results.json.
python diels_alder.py
