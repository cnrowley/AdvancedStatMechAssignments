# load_env.sh: sourced by the job scripts (do not run it yourself).
# It loads the software modules and activates the Python environment made by install_env.sh.

module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b gcc/12.3 rdkit/2023.09.3

# Use the environment made by install_env.sh; ignore packages in ~/.local
export PYTHONNOUSERSITE=1
source ~/pyscfenv/bin/activate

# Tell PySCF how many cores it may use (the number requested in the job script)
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
