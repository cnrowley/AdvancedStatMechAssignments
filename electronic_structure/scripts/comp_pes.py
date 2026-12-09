"""Potential energy surfaces for Lecture 6.

* H2O symmetric-stretch / bend 2D PES (PBE0/def2-SVP)
* n-butane C-C-C-C relaxed torsion scan (PBE0-D3(BJ)/def2-SVP)

Writes data/pes.json
"""
import json, os, tempfile
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from pyscf import gto, dft
from pyscf.geomopt.geometric_solver import optimize

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'pes.json')
HARTREE_KJ = 2625.4996


def water_grid():
    rs = np.linspace(0.80, 1.30, 21)
    angs = np.linspace(80, 150, 22)
    E = np.zeros((len(rs), len(angs)))
    dm = None
    for i, r in enumerate(rs):
        for j, a in enumerate(angs):
            th = np.deg2rad(a) / 2
            mol = gto.M(atom=f'O 0 0 0; H {r*np.sin(th)} {r*np.cos(th)} 0; '
                             f'H {-r*np.sin(th)} {r*np.cos(th)} 0', basis='def2-svp', verbose=0)
            mf = dft.RKS(mol, xc='pbe0')
            E[i, j] = mf.kernel(dm0=dm)
            dm = mf.make_rdm1()
    return dict(r=rs.tolist(), angle=angs.tolist(), E=E.tolist())


def butane_scan():
    m = Chem.AddHs(Chem.MolFromSmiles('CCCC'))
    AllChem.EmbedMolecule(m, randomSeed=3); AllChem.MMFFOptimizeMolecule(m)
    atom = [(a.GetSymbol(), p) for a, p in zip(m.GetAtoms(), m.GetConformer().GetPositions())]
    mol = gto.M(atom=atom, basis='def2-svp', verbose=0)
    out = []
    cur = mol
    for phi in range(180, -1, -15):
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
            f.write(f'$set\ndihedral 1 2 3 4 {phi}\n'); cfile = f.name
        mf = dft.RKS(cur, xc='pbe0'); mf.disp = 'd3bj'
        cur = optimize(mf, constraints=cfile, maxsteps=100)
        mf = dft.RKS(cur, xc='pbe0'); mf.disp = 'd3bj'
        out.append(dict(phi=phi, E=mf.kernel()))
        print(phi, out[-1]['E'], flush=True)
    return out


if __name__ == '__main__':
    data = {'water': water_grid()}
    json.dump(data, open(OUT, 'w'))
    data['butane'] = butane_scan()
    json.dump(data, open(OUT, 'w'))
