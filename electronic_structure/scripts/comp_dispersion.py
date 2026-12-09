"""Dispersion and BSSE.

1. Ar2 potential energy curves (counterpoise corrected, aug-cc-pVTZ):
   HF, MP2, CCSD(T), PBE, PBE0, B3LYP, PBE0-D3(BJ), B3LYP-D3(BJ)
2. Water dimer interaction energy at MP2 with and without counterpoise
   correction for a ladder of basis sets, plus CCSD(T)/aug-cc-pVTZ (CP)

Writes data/dispersion.json
"""
import json, os
import numpy as np
from pyscf import gto, scf, dft, mp, cc
from pyscf.geomopt.geometric_solver import optimize

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'dispersion.json')
HARTREE_KJ = 2625.4996


def energy(mol, method):
    if method == 'HF':
        return scf.RHF(mol).run(conv_tol=1e-10).e_tot
    if method in ('MP2', 'CCSD(T)'):
        mf = scf.RHF(mol).run(conv_tol=1e-10)
        nfc = sum(5 if mol.atom_charge(i) == 18 else (1 if mol.atom_charge(i) > 2 else 0)
                  for i in range(mol.natm))
        if method == 'MP2':
            return mp.MP2(mf).set(frozen=nfc).run().e_tot
        c = cc.CCSD(mf).set(frozen=nfc).run()
        return c.e_tot + c.ccsd_t()
    xc, _, disp = method.lower().partition('-')
    mf = dft.RKS(mol, xc=xc); mf.grids.level = 5
    if disp:
        mf.disp = 'd3bj'
    return mf.kernel()


def ar2():
    methods = ['HF', 'MP2', 'CCSD(T)', 'PBE', 'PBE0', 'B3LYP', 'PBE0-D3BJ', 'B3LYP-D3BJ']
    Rs = np.round(np.arange(3.0, 6.51, 0.1), 2)
    out = {'R': Rs.tolist()}
    for m in methods:
        vals = []
        for R in Rs:
            dim = gto.M(atom=f'Ar 0 0 0; Ar 0 0 {R}', basis='aug-cc-pvtz', verbose=0)
            mon = gto.M(atom=f'Ar 0 0 0; ghost-Ar 0 0 {R}', basis='aug-cc-pvtz', verbose=0)
            e = energy(dim, m) - 2 * energy(mon, m)   # both monomers equivalent
            vals.append(e * HARTREE_KJ)
        out[m] = vals
        print(m, min(vals), flush=True)
    out['exptl'] = {'De_kJ': 1.19, 'Re_A': 3.76}
    return out


WATER_GUESS = '''O 0.000 0.000 0.000
H 0.960 0.000 0.000
H -0.240 0.930 0.000
O 2.910 0.000 0.000
H 3.260 0.000 0.760
H 3.260 0.000 -0.760'''


def water_dimer():
    mol = gto.M(atom=WATER_GUESS, basis='def2-tzvp', verbose=0)
    mf = dft.RKS(mol, xc='pbe0'); mf.disp = 'd3bj'
    eq = optimize(mf, maxsteps=100)
    xyz = eq.atom_coords(unit='Angstrom')
    sym = [eq.atom_symbol(i) for i in range(eq.natm)]
    lines = [f'{s} {x:.6f} {y:.6f} {z:.6f}' for s, (x, y, z) in zip(sym, xyz)]
    def frag(keep, ghost):
        out = []
        for i, l in enumerate(lines):
            if i in keep:
                out.append(l)
            elif ghost:
                out.append('ghost-' + l)
        return '; '.join(out)
    A, B = [0, 1, 2], [3, 4, 5]
    rows = []
    for b in ['cc-pvdz', 'aug-cc-pvdz', 'cc-pvtz', 'aug-cc-pvtz', 'cc-pvqz', 'aug-cc-pvqz']:
        e_ab = energy(gto.M(atom='; '.join(lines), basis=b, verbose=0), 'MP2')
        e_a = energy(gto.M(atom=frag(A, False), basis=b, verbose=0), 'MP2')
        e_b = energy(gto.M(atom=frag(B, False), basis=b, verbose=0), 'MP2')
        e_a_cp = energy(gto.M(atom=frag(A, True), basis=b, verbose=0), 'MP2')
        e_b_cp = energy(gto.M(atom=frag(B, True), basis=b, verbose=0), 'MP2')
        nb = gto.M(atom='; '.join(lines), basis=b, verbose=0).nao_nr()
        rows.append(dict(basis=b, nbasis=nb,
                         raw=(e_ab - e_a - e_b) * HARTREE_KJ,
                         cp=(e_ab - e_a_cp - e_b_cp) * HARTREE_KJ))
        print(rows[-1], flush=True)
    b = 'aug-cc-pvtz'
    e_ab = energy(gto.M(atom='; '.join(lines), basis=b, verbose=0), 'CCSD(T)')
    e_a = energy(gto.M(atom=frag(A, True), basis=b, verbose=0), 'CCSD(T)')
    e_b = energy(gto.M(atom=frag(B, True), basis=b, verbose=0), 'CCSD(T)')
    ref = (e_ab - e_a - e_b) * HARTREE_KJ
    oo = float(np.linalg.norm(xyz[0] - xyz[3]))
    return dict(geometry=lines, R_OO=oo, mp2=rows, ccsdt_avtz_cp=ref)


if __name__ == '__main__':
    data = json.load(open(OUT)) if os.path.exists(OUT) else {}
    if 'water_dimer' not in data:
        data['water_dimer'] = water_dimer()
        json.dump(data, open(OUT, 'w'), indent=1)
    data['ar2'] = ar2()
    json.dump(data, open(OUT, 'w'), indent=1)
