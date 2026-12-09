# 05_single_points.py
#
# Step 5: single-point energies with different methods and basis sets.
#
# A single point is ONE energy calculation at a geometry that is already fixed
# (here the PBE0-D3(BJ)/def2-SVP geometries of steps 1 and 3). We do it for the four
# species (butadiene, ethene, the transition state and cyclohexene) with many methods,
# so that the barrier and the reaction energy can be compared:
#     barrier         = E(TS) - E(butadiene) - E(ethene)
#     reaction energy = E(cyclohexene) - E(butadiene) - E(ethene)
# CCSD(T) is the most accurate method here and serves as the reference.
#
# Results: single_points.json (energies in Hartree). The list below is run in order, each
# result is saved as soon as it is ready, and entries already saved are skipped when the
# script is run again.
#
# Usage:  python 05_single_points.py                 (or: sbatch 05_single_points.sh)
#         python 05_single_points.py mp2/def2-tzvp   recompute only the entries you name

import sys
from common import *

# What to compute: (method, basis set). The DFT methods ending in -d3 include Grimme's D3(BJ) dispersion.
JOBS = [('pbe0-d3', b) for b in ('def2-svp', 'def2-tzvp', 'def2-qzvp')] + \
       [(method, 'def2-tzvp') for method in
        ('hf', 'pbe', 'pbe-d3', 'b3lyp', 'b3lyp-d3', 'pbe0', 'wb97m-v', 'mp2', 'ccsd(t)')]


def frozen_core_orbitals(m):
    """Number of core orbitals to leave out of the correlation treatment:
    one 1s orbital per carbon atom (atomic number 6)."""
    return sum(1 for i in range(m.natm) if m.atom_charge(i) == 6)


def single_point(mol, method, basis):
    """Energy (Hartree) of a fixed geometry with the given method and basis set."""
    m = mol.copy()
    m.basis = basis
    m.build(verbose=0)

    # Wavefunction methods: Hartree-Fock, MP2 and CCSD(T)
    if method in ('hf', 'mp2', 'ccsd(t)'):
        mf = scf.RHF(m).density_fit() if method != 'ccsd(t)' else scf.RHF(m)
        mf.conv_tol = 1e-10
        e = mf.kernel()
        if method == 'hf':
            return float(e)
        if method == 'mp2':
            p = mp.MP2(scf.RHF(m).run(conv_tol=1e-10))
            p.frozen = frozen_core_orbitals(m)
            return float(p.kernel()[0] + p._scf.e_tot)   # correlation energy + HF energy
        c = cc.CCSD(mf)
        c.frozen = frozen_core_orbitals(m)
        c.kernel()
        return float(c.e_tot + c.ccsd_t())               # CCSD plus the perturbative (T) triples

    # Density functional methods: (functional, dispersion correction)
    functionals = {'wb97m-v': ('wb97m_v', None),
                   'pbe': ('pbe', None), 'pbe-d3': ('pbe', 'd3bj'),
                   'pbe0': ('pbe0', None), 'pbe0-d3': ('pbe0', 'd3bj'),
                   'b3lyp': ('b3lyp', None), 'b3lyp-d3': ('b3lyp', 'd3bj')}
    xc, dispersion = functionals[method]
    mf = dft_calculation(m, xc, dispersion, grid_level=4)
    if xc == 'wb97m_v':                                  # this functional includes a nonlocal (VV10) term
        mf.nlc = 'vv10'
        mf.nlcgrids.level = 1
    return float(mf.kernel())


species = {name: read_xyz(path('geometries', name.lower() + '.xyz'))
           for name in ('butadiene', 'ethene', 'TS', 'cyclohexene')}
redo = sys.argv[1:]                                      # names given on the command line are recomputed

for method, basis in JOBS:
    key = f'{method}/{basis}'
    if key in load_results('single_points.json') and key not in redo:
        continue
    energies = {name: single_point(m, method, basis) for name, m in species.items()}
    save_result('single_points.json', key, energies)     # saved after every method, in case the job stops
    barrier = (energies['TS'] - energies['butadiene'] - energies['ethene']) * HARTREE_TO_KJ
    reaction = (energies['cyclohexene'] - energies['butadiene'] - energies['ethene']) * HARTREE_TO_KJ
    print(f'{key}: barrier {barrier:.1f} kJ/mol, reaction energy {reaction:.1f} kJ/mol', flush=True)

print('done')
