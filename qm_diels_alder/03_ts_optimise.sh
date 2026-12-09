#!/bin/bash
# Slurm job script. Submit it from this folder with:   sbatch 03_ts_optimise.sh scan/scan_rX.XX.xyz
# (lines starting with #SBATCH are read by the scheduler, not by the program)
# Edit --account to your own allocation. If the job is stopped for time or memory, raise --time or --mem.

#SBATCH --account=def-crowley-ab
#SBATCH --job-name=03_ts_optimise
#SBATCH --output=03_ts_optimise.log
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=03:00:00

# Load the software (see load_env.sh)
source load_env.sh

# The starting geometry is given after the script name when you submit, for example
#   sbatch 03_ts_optimise.sh scan/scan_r2.30.xyz
# Inside the script it is called $1.
if [ -z "$1" ]; then
    echo "Give the starting geometry: sbatch 03_ts_optimise.sh scan/scan_rX.XX.xyz"
    exit 1
fi
python 03_ts_optimise.py "$1"
