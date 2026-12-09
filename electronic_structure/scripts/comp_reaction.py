"""Reaction energies vs method and basis set.

1. C2H4 + H2 -> C2H6 : electronic reaction energy for HF, PBE, PBE0, MP2,
   CCSD, CCSD(T) in cc-pVXZ (X = D, T, Q) at PBE0/cc-pVTZ geometries, plus the
   PBE0/cc-pVTZ thermal correction to get Delta H(298 K).
2. N2 + 3 H2 -> 2 NH3 : PBE0/def2-TZVP enthalpies (for Worksheet 6)

Writes data/reaction.json
"""
import json, os
import numpy as np
from pyscf import gto, scf, dft, mp, cc
from pyscf.hessian import thermo
from pyscf.geomopt.geometric_solver import optimize

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'reaction.json')
HARTREE_KJ = 2625.4996

START = {
 'H2': 'H 0 0 0; H 0 0 0.74',
 'C2H4': '''C 0 0 0.667; C 0 0 -0.667; H 0 0.923 1.237; H 0 -0.923 1.237;
            H 0 0.923 -1.237; H 0 -0.923 -1.237''',
 'C2H6': '''C 0 0 0.766; C 0 0 -0.766; H 1.018 0 1.158; H -0.509 0.882 1.158;
            H -0.509 -0.882 1.158; H -1.018 0 -1.158; H 0.509 0.882 -1.158;
            H 0.509 -0.882 -1.158''',
 'N2': 'N 0 0 0; N 0 0 1.10',
 'NH3': '''N 0 0 0.117; H 0 0.940 -0.273; H 0.814 -0.470 -0.273;
           H -0.814 -0.470 -0.273''',
}


def opt_and_thermo(name, basis, xc='pbe0'):
    mol = gto.M(atom=START[name], basis=basis, verbose=0)
    mf = dft.RKS(mol, xc=xc); mf.grids.level = 4
    mol_eq = optimize(mf, maxsteps=100)
    mf = dft.RKS(mol_eq, xc=xc); mf.grids.level = 4
    e = mf.kernel()
    h = mf.Hessian().kernel()
    freq = thermo.harmonic_analysis(mol_eq, h)
    th = thermo.thermo(mf, freq['freq_au'], 298.15, 101325)
    return mol_eq, dict(E_el=e, ZPE=th['ZPE'][0], H_tot=th['H_tot'][0],
                        G_tot=th['G_tot'][0],
                        freq=[float(x) for x in np.real(freq['freq_wavenumber'])])


def energies(mol_eq, basis):
    mol = mol_eq.copy(); mol.basis = basis; mol.build(verbose=0)
    out = {'nbasis': mol.nao_nr()}
    mf = scf.RHF(mol); mf.conv_tol = 1e-10; out['HF'] = mf.kernel()
    for xc, lab in [('pbe', 'PBE'), ('pbe0', 'PBE0'), ('b3lyp', 'B3LYP')]:
        d = dft.RKS(mol, xc=xc); d.grids.level = 4; out[lab] = d.kernel()
    pt = mp.MP2(mf).set(frozen=ncore(mol)); out['MP2'] = mf.e_tot + pt.kernel()[0]
    if basis == 'cc-pvqz':          # CCSD(T)/QZ is too expensive here; use the MP2 increment
        return out
    c = cc.CCSD(mf).set(frozen=ncore(mol)); c.kernel()
    out['CCSD'] = mf.e_tot + c.e_corr
    out['CCSD(T)'] = mf.e_tot + c.e_corr + c.ccsd_t()
    return out


def ncore(mol):
    return sum(1 for a in range(mol.natm) if mol.atom_charge(a) > 2)


if __name__ == '__main__':
    data = {'hydrogenation': {}, 'ammonia': {}}
    geoms = {}
    for n in ['H2', 'C2H4', 'C2H6']:
        geoms[n], th = opt_and_thermo(n, 'cc-pvtz')
        data['hydrogenation'][n] = {'thermo_pbe0_tz': th}
        print(n, th['E_el'], flush=True)
    for b in ['sto-3g', 'cc-pvdz', 'cc-pvtz', 'cc-pvqz']:
        for n in ['H2', 'C2H4', 'C2H6']:
            data['hydrogenation'][n][b] = energies(geoms[n], b)
            print(n, b, data['hydrogenation'][n][b], flush=True)
            json.dump(data, open(OUT, 'w'), indent=1)
    for n in ['H2', 'N2', 'NH3']:
        _, th = opt_and_thermo(n, 'def2-tzvp')
        data['ammonia'][n] = th
        print(n, th, flush=True)
    data['exptl'] = {'hydrogenation_dH298': -136.3, 'ammonia_dH298': -91.8}
    json.dump(data, open(OUT, 'w'), indent=1)
