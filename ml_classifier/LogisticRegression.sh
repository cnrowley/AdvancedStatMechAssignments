#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch LogisticRegression.sh
# Lines starting with #SBATCH are read by the scheduler, not by the program. They ask for:
#   --account       the allocation to charge (replace with your own)
#   --ntasks / --nodes   how many CPU cores / nodes
#   --mem-per-cpu   memory per core
#   --time          maximum run time (hours:minutes:seconds); the job is stopped after this
#   --output        file that receives the job's messages
#   --job-name      the name shown by squeue

#SBATCH --account=def-crowley-ab
#SBATCH --output std.out
#SBATCH --mem-per-cpu=8192M
#SBATCH --mail-type=ALL
#SBATCH --job-name=LogisticRegression
#SBATCH --ntasks=1
#SBATCH --nodes=1
#SBATCH --time=24:00:00

# Clear any loaded software, then load what this job needs
module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b gcc/12.3 rdkit/2023.09.3

# Use the environment made by "bash install_python_env.sh" (run once on the login
# node), and ignore any packages in ~/.local, which can clash with the cluster's numpy.
export PYTHONNOUSERSITE=1
source ~/simenv/bin/activate

# Run a Python script; the text after > is saved to a file instead of printed
python LogisticRegression.py > LogisticRegression.out
