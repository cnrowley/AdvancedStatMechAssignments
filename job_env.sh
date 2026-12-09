# job_env.sh: sourced by the job scripts (do not run it with bash; use "source")
#
#     source ../job_env.sh package1 package2 ...
#
# It loads the cluster software and then makes a small, TEMPORARY Python environment
# for this job only, containing the packages you name. There is nothing to install
# beforehand, nothing is left in your home directory when the job ends, and it works
# on compute nodes (the packages come from the Alliance's prebuilt packages, no internet needed).

module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b gcc/12.3 rdkit/2023.09.3

# Ignore anything in ~/.local (an old "pip install --user" there breaks the cluster's numpy)
export PYTHONNOUSERSITE=1

# The temporary environment lives in the job's fast local scratch space ($SLURM_TMPDIR)
ENV_DIR=$(mktemp -d "${SLURM_TMPDIR:-${TMPDIR:-/tmp}}/env.XXXXXX")
virtualenv --no-download "$ENV_DIR" > /dev/null && source "$ENV_DIR/bin/activate" || { echo "Could not create the temporary Python environment"; return 1 2>/dev/null || exit 1; }
if [ $# -gt 0 ]; then
    pip install --no-index --quiet "$@" || { echo "Could not install: $*  (is the package name right?)"; return 1 2>/dev/null || exit 1; }
fi

# Let programs use all the cores the job asked for
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
