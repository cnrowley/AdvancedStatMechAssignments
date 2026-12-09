#!/bin/bash
#SBATCH --account=def-crowley-ab
#SBATCH --job-name=make_report
#SBATCH --output=make_report.log
#SBATCH --ntasks=1
#SBATCH --mem-per-cpu=2048M
#SBATCH --time=0:30:00

# Builds report.pdf: the main figures and tables from every assignment.
# Run from the top folder of the assignments (the one containing make_report.py):
#       sbatch make_report.sh                  everything
#       sbatch make_report.sh assignment1      only the pages of Assignment 1
# When it finishes, report.pdf is in this folder and make_report.log says what happened.
# Change the --account line above to your own allocation.

module purge
module load StdEnv/2023
module load python/3.11 scipy-stack/2023b      # provides numpy and matplotlib

python make_report.py "$@"
