"""H2+ potential energy curves.

* analytic minimal-basis LCAO (same integrals as h2plus.py used in Assignment 1)
* HF (exact for one electron, limited only by basis set) in STO-3G, cc-pVDZ,
  cc-pVTZ and aug-cc-pV5Z (effectively the exact curve)
* PBE and PBE0 in aug-cc-pVQZ -> self-interaction / delocalization error

Writes data/h2plus.json
"""
import json, os, sys
import numpy as np
from pyscf import gto, scf, dft

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'h2plus.json')
BOHR = 0.529177210903


def lcao(R):
    w = R
    S = np.exp(-w) * (1 + w + w * w / 3)
    J = np.exp(-2 * w) * (1 + 1 / w) - 1 / w
    K = -np.exp(-w) * (1 + w)
    Haa = -0.5 + J + 1 / R
    Hab = -S / 2 + K + S / R
    Ep = (Haa + Hab) / (1 + S)
    Em = (Haa - Hab) / (1 - S)
    return Ep, Em, S, J, K


def h2p(R, basis, method='hf'):
    mol = gto.M(atom=f'H 0 0 0; H 0 0 {R}', unit='Bohr', basis=basis,
                charge=1, spin=1, verbose=0)
    if method == 'hf':
        mf = scf.UHF(mol)
    else:
        mf = dft.UKS(mol, xc=method)
        mf.grids.level = 5
    mf.conv_tol = 1e-10
    return mf.kernel()


def main():
    Rs = np.round(np.concatenate([np.arange(0.8, 4.0, 0.1),
                                  np.arange(4.0, 10.01, 0.25)]), 3)
    data = {'R_bohr': Rs.tolist(), 'E_H': -0.5}
    Ep, Em, S, J, K = lcao(Rs)
    data['lcao_plus'] = Ep.tolist()
    data['lcao_minus'] = Em.tolist()
    data['S'] = S.tolist(); data['J'] = J.tolist(); data['K'] = K.tolist()
    for b in ['sto-3g', 'cc-pvdz', 'cc-pvtz', 'aug-cc-pv5z']:
        data['hf_' + b] = [h2p(R, b) for R in Rs]
        print(b, 'done', flush=True)
    # H atom energies (needed for dissociation limits in each basis)
    for b in ['sto-3g', 'cc-pvdz', 'cc-pvtz', 'aug-cc-pv5z', 'aug-cc-pvqz']:
        m = gto.M(atom='H 0 0 0', basis=b, spin=1, verbose=0)
        data['Hatom_hf_' + b] = scf.UHF(m).kernel()
    for xc in ['pbe', 'pbe0', 'b3lyp']:
        data['dft_' + xc] = [h2p(R, 'aug-cc-pvqz', xc) for R in Rs]
        m = gto.M(atom='H 0 0 0', basis='aug-cc-pvqz', spin=1, verbose=0)
        mf = dft.UKS(m, xc=xc); mf.grids.level = 5
        data['Hatom_' + xc] = mf.kernel()
        print(xc, 'done', flush=True)
    # LCAO minimum
    from scipy.optimize import minimize_scalar
    r = minimize_scalar(lambda x: lcao(x)[0], bounds=(1.5, 4), method='bounded')
    data['lcao_Re'] = r.x; data['lcao_De'] = -0.5 - r.fun
    json.dump(data, open(OUT, 'w'), indent=1)
    print('LCAO Re=%.3f bohr De=%.4f Eh' % (r.x, -0.5 - r.fun))


if __name__ == '__main__':
    main()
