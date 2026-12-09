#!/bin/bash
# install.sh: run ONCE on the login node, with   bash install.sh
#
# Creates a private Python environment (a "virtualenv") in ~/md_env that holds
# the trajectory-analysis packages MDTraj and MDAnalysis.
#
# Why not simply "pip install mdanalysis"?  On the Alliance clusters pip would try
# to build the package from source and fail (it asks for an old numpy that does
# not exist for the cluster's Python). Instead we use the ready-made packages
# that the Alliance provides ("wheels"), with --no-index. numpy, scipy and
# matplotlib come from the scipy-stack module, so they are not installed here.

module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b

virtualenv --no-download ~/md_env      # create the environment
source ~/md_env/bin/activate           # switch it on for the rest of this script
pip install --no-index --upgrade pip
pip install --no-index mdtraj MDAnalysis

# Check that both import correctly
python -c "import mdtraj, MDAnalysis; print('mdtraj', mdtraj.__version__, '- MDAnalysis', MDAnalysis.__version__)"
