"""Orbitals, electrostatic potential, charges and bond orders.

* H2O occupied MOs + LUMO on the molecular plane (HF/def2-SVP)
* acrolein LUMO and anisole HOMO (pi orbitals) on a plane 0.7 A above the
  molecular plane (PBE0/def2-SVP)
* acetone ESP on the plane of the heavy atoms (PBE0/def2-TZVP)
* Mulliken / Lowdin charges of acetone in several basis sets
* Mayer bond orders (PBE0/def2-TZVP) for N2, O2, F2, ethane, ethene, ethyne,
  butadiene, benzene

Geometries: RDKit embedding -> PBE0/def2-SVP optimization (geomeTRIC).
Writes data/orbitals.npz and data/analysis.json
"""
import json, os
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from pyscf import gto, scf, dft, lo
from pyscf.dft import numint
from pyscf.geomopt.geometric_solver import optimize

HERE = os.path.dirname(__file__)
OUTNPZ = os.path.join(HERE, '..', 'data', 'orbitals.npz')
OUTJS = os.path.join(HERE, '..', 'data', 'analysis.json')


def from_smiles(smi):
    m = Chem.AddHs(Chem.MolFromSmiles(smi))
    AllChem.EmbedMolecule(m, randomSeed=7)
    AllChem.MMFFOptimizeMolecule(m)
    c = m.GetConformer().GetPositions()
    return '; '.join(f'{a.GetSymbol()} {x:.5f} {y:.5f} {z:.5f}'
                     for a, (x, y, z) in zip(m.GetAtoms(), c))


def opt(atom, spin=0, basis='def2-svp'):
    mol = gto.M(atom=atom, basis=basis, spin=spin, verbose=0)
    mf = dft.RKS(mol, xc='pbe0') if spin == 0 else dft.UKS(mol, xc='pbe0')
    return optimize(mf, maxsteps=200)


def align(mol, heavy_only=True):
    """Put the (heavy-atom) plane in xy, centred at the origin."""
    c = mol.atom_coords(unit='Angstrom')
    idx = [i for i in range(mol.natm) if (mol.atom_charge(i) > 1 or not heavy_only)]
    cen = c[idx].mean(0)
    u, s, vt = np.linalg.svd(c[idx] - cen)
    R = vt                      # rows: principal axes, last = normal
    new = (c - cen) @ R.T
    atom = [(mol.atom_symbol(i), new[i]) for i in range(mol.natm)]
    return gto.M(atom=atom, basis=mol.basis, spin=mol.spin, verbose=0)


def plane_grid(xr, yr, z, n=200):
    x = np.linspace(*xr, n); y = np.linspace(*yr, n)
    X, Y = np.meshgrid(x, y)
    pts = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z)] / 0.529177210903
    return X, Y, pts


def orb_on_grid(mol, C, pts):
    ao = numint.eval_ao(mol, pts)
    return ao @ C


def mayer(mol, mf):
    S = mol.intor('int1e_ovlp')
    dm = mf.make_rdm1()
    if dm.ndim == 3:
        PS = [d @ S for d in dm]; fac = 2.0
    else:
        PS = [dm @ S]; fac = 1.0
    lab = mol.aoslice_by_atom()
    n = mol.natm; B = np.zeros((n, n))
    for a in range(n):
        for b in range(n):
            sa = slice(lab[a, 2], lab[a, 3]); sb = slice(lab[b, 2], lab[b, 3])
            B[a, b] = fac * sum((p[sa, sb] * p[sb, sa].T).sum() for p in PS)
    return B


if __name__ == '__main__':
    npz = {}; js = {}
    # --- water MOs
    th = np.deg2rad(104.52) / 2
    w = gto.M(atom=f'O 0 0 0; H {0.9572*np.sin(th)} {0.9572*np.cos(th)} 0; '
                   f'H {-0.9572*np.sin(th)} {0.9572*np.cos(th)} 0', basis='def2-svp', verbose=0)
    wf = scf.RHF(w).run()
    X, Y, pts = plane_grid((-2.2, 2.2), (-1.8, 2.4), 0.0)
    npz['w_X'], npz['w_Y'] = X, Y
    npz['w_mo'] = orb_on_grid(w, wf.mo_coeff[:, :6], pts).T.reshape(6, *X.shape)
    npz['w_eps'] = wf.mo_energy[:6]
    npz['w_atoms'] = w.atom_coords(unit='Angstrom')
    # out-of-plane MO (1b1 lone pair) on a perpendicular plane
    X2, Y2, pts2 = plane_grid((-2.2, 2.2), (-1.8, 2.4), 0.0)
    # --- acrolein LUMO, anisole HOMO
    for name, smi, which in [('acrolein', 'C=CC=O', 'lumo'), ('anisole', 'COc1ccccc1', 'homo'),
                             ('butadiene', 'C=CC=C', 'homo')]:
        m = align(opt(from_smiles(smi)))
        mf = dft.RKS(m, xc='pbe0').run()
        nocc = m.nelectron // 2
        k = nocc if which == 'lumo' else nocc - 1
        c = m.atom_coords(unit='Angstrom')
        xr = (c[:, 0].min() - 1.5, c[:, 0].max() + 1.5)
        yr = (c[:, 1].min() - 1.5, c[:, 1].max() + 1.5)
        X, Y, pts = plane_grid(xr, yr, 0.7, n=240)
        npz[name + '_X'], npz[name + '_Y'] = X, Y
        npz[name + '_orb'] = orb_on_grid(m, mf.mo_coeff[:, k:k+1], pts)[:, 0].reshape(X.shape)
        npz[name + '_atoms'] = c
        npz[name + '_Z'] = np.array([m.atom_charge(i) for i in range(m.natm)])
        js[name + '_eps_' + which] = float(mf.mo_energy[k])
        print(name, 'done', flush=True)
    # --- acetone: ESP and charges
    ac = align(opt(from_smiles('CC(C)=O')))
    js['acetone_charges'] = {}
    for b in ['sto-3g', '6-31g*', 'def2-svp', 'def2-tzvp', 'aug-cc-pvtz']:
        mb = ac.copy(); mb.basis = b; mb.build(verbose=0)
        mf = dft.RKS(mb, xc='pbe0').run()
        mull = mf.mulliken_pop(verbose=0)[1]
        S = mb.intor('int1e_ovlp')
        w_, v_ = np.linalg.eigh(S)
        S12 = (v_ * np.sqrt(w_)) @ v_.T
        dm_lo = S12 @ mf.make_rdm1() @ S12          # Lowdin: S^1/2 P S^1/2
        pop = np.zeros(mb.natm)
        for i, (_, _, p0, p1) in enumerate(mb.aoslice_by_atom()):
            pop[i] = np.trace(dm_lo[p0:p1, p0:p1])
        low = np.array([mb.atom_charge(i) for i in range(mb.natm)]) - pop
        js['acetone_charges'][b] = dict(symbols=[mb.atom_symbol(i) for i in range(mb.natm)],
                                         mulliken=mull.tolist(), lowdin=low.tolist(),
                                         nbasis=mb.nao_nr())
        print('acetone', b, mull[:4], flush=True)
    mb = ac.copy(); mb.basis = 'def2-tzvp'; mb.build(verbose=0)
    mf = dft.RKS(mb, xc='pbe0').run()
    c = mb.atom_coords(unit='Angstrom')
    X, Y, pts = plane_grid((c[:, 0].min() - 2.5, c[:, 0].max() + 2.5),
                           (c[:, 1].min() - 2.5, c[:, 1].max() + 2.5), 0.0, n=160)
    dm = mf.make_rdm1()
    V = np.zeros(len(pts))
    for i0 in range(0, len(pts), 2000):
        p = pts[i0:i0 + 2000]
        ints = mb.intor('int1e_grids', grids=p)
        V[i0:i0 + 2000] = -np.einsum('gij,ij->g', ints, dm)
    for a in range(mb.natm):
        d = np.linalg.norm(pts - mb.atom_coord(a), axis=1)
        V += mb.atom_charge(a) / np.maximum(d, 1e-6)
    rho = numint.eval_rho(mb, numint.eval_ao(mb, pts), dm)
    npz['ac_X'], npz['ac_Y'] = X, Y
    npz['ac_V'] = V.reshape(X.shape); npz['ac_rho'] = rho.reshape(X.shape)
    npz['ac_atoms'] = c; npz['ac_Z'] = np.array([mb.atom_charge(i) for i in range(mb.natm)])
    # --- Mayer bond orders
    js['mayer'] = {}
    for name, smi, spin, pairs in [
            ('N2', 'N#N', 0, [(0, 1)]), ('O2', 'O=O', 2, [(0, 1)]), ('F2', 'FF', 0, [(0, 1)]),
            ('ethane', 'CC', 0, [(0, 1)]), ('ethene', 'C=C', 0, [(0, 1)]),
            ('ethyne', 'C#C', 0, [(0, 1)]), ('butadiene', 'C=CC=C', 0, [(0, 1), (1, 2)]),
            ('benzene', 'c1ccccc1', 0, [(0, 1)])]:
        m = opt(from_smiles(smi), spin=spin)
        m = m.copy(); m.basis = 'def2-tzvp'; m.build(verbose=0)
        mf = (dft.RKS(m, xc='pbe0') if spin == 0 else dft.UKS(m, xc='pbe0')).run()
        B = mayer(m, mf)
        js['mayer'][name] = [float(B[i, j]) for i, j in pairs]
        print('mayer', name, js['mayer'][name], flush=True)
    np.savez_compressed(OUTNPZ, **npz)
    json.dump(js, open(OUTJS, 'w'), indent=1)
