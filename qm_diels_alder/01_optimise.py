# 01_optimise.py
#
# Step 1: optimise the geometry of the three stable molecules, and compute their
# frequencies and thermochemistry:
#     butadiene + ethene  ->  cyclohexene
#
# Nothing here is a transition state, so a correct optimisation must give
# NO imaginary frequencies (a molecule at an energy minimum has none).
#
# Results:
#     geometries/butadiene.xyz, ethene.xyz, cyclohexene.xyz   the optimised structures
#     thermo.json                                             energies, frequencies, ZPE, H, G
#
# Usage:  python 01_optimise.py      (or: sbatch 01_optimise.sh)

from common import *

molecules = {'butadiene': 'C=CC=C',                      # name: SMILES text describing it
             'ethene': 'C=C',
             'cyclohexene': 'C1=CCCCC1'}

for name, smiles in molecules.items():
    # RDKit makes a rough starting geometry, PySCF optimises it
    mol = optimise(make_molecule(atom_list(from_smiles(smiles))))

    # Frequencies, from the second derivatives of the energy (the Hessian)
    result = frequencies(mol)
    result.pop('mode')                                   # the mode vector is not needed here
    n_imaginary = sum(f < 0 for f in result['freq'])
    assert n_imaginary == 0, f'{name} has imaginary frequencies: not a minimum!'

    write_xyz(path('geometries', name + '.xyz'), mol, f'{name} PBE0-D3(BJ)/def2-SVP  E = {result["E"]:.8f} Eh')
    save_result('thermo.json', name, result)
    print(f'{name}: energy {result["E"]:.8f} Hartree, lowest frequencies {result["freq"][:3]} cm-1', flush=True)

print('done')
