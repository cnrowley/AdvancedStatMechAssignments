#!/bin/bash
# install_env.sh: run ONCE on the login node, with   bash install_env.sh
#
# Creates a private Python environment ~/pyscfenv with the quantum chemistry
# packages that diels_alder.py needs:
#     pyscf, pyscf-dispersion (the D3 correction), geometric (geometry optimiser)
# numpy, scipy and matplotlib come from the scipy-stack module, and RDKit (which
# builds the starting geometries) comes from the rdkit module.
#
# Packages are taken from the Alliance's prebuilt packages (--no-index). If pip
# says one of them cannot be found, ask your instructor or the Alliance support:
# do not install them with "pip install --user".

module purge
module load StdEnv/2023 python/3.11 scipy-stack/2023b gcc/12.3 rdkit/2023.09.3

export PYTHONNOUSERSITE=1                # ignore anything in ~/.local

virtualenv --no-download ~/pyscfenv
source ~/pyscfenv/bin/activate
pip install --no-index --upgrade pip
pip install --no-index pyscf pyscf-dispersion geometric

# Check that everything imports
python -c "import pyscf, geometric, rdkit, numpy; print('pyscf', pyscf.__version__, '- all packages found')"
