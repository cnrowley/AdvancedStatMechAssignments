# load_env.sh: sourced by every job script (do not run it yourself).
# Loads the software and makes a temporary Python environment with PySCF for this job
# (see ../job_env.sh). Nothing has to be installed beforehand.

source ../job_env.sh pyscf pyscf-dispersion geometric
