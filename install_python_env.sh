#!/bin/bash
# install_python_env.sh: run ONCE on the login node, with   bash install_python_env.sh
#
# Creates a private Python environment (a "virtualenv") in ~/simenv with every
# Python package the assignments need:
#     scikit-learn, joblib      machine learning (ml_classifier, ml_melting_point)
#     mdtraj, MDAnalysis        trajectory analysis (chignolin_folding_amber, monte_carlo)
# numpy, scipy, pandas and matplotlib come from the scipy-stack module, and
# RDKit comes from the rdkit module, so they are not installed here.
#
# Why not "pip install --user"?  A package installed into ~/.local can clash with
# the cluster's own numpy ("numpy.dtype size changed" errors), and pip would try to
# build packages from source. Here we use the ready-made packages the Alliance
# provides (--no-index) inside a clean environment.
#
# Job scripts then switch it on with:   source ~/simenv/bin/activate

module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b gcc/12.3 rdkit/2023.09.3

export PYTHONNOUSERSITE=1                # ignore anything in ~/.local

virtualenv --no-download ~/simenv        # create the environment
source ~/simenv/bin/activate             # switch it on for the rest of this script
pip install --no-index --upgrade pip
pip install --no-index scikit-learn joblib mdtraj MDAnalysis

# Check that everything imports (this prints an error if a package is missing)
python -c "import numpy, pandas, matplotlib, sklearn, joblib, mdtraj, MDAnalysis, rdkit; print('all packages found; scikit-learn', sklearn.__version__, 'numpy', numpy.__version__)"
