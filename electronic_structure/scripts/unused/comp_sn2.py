"""F- + CH3Cl -> CH3F + Cl-  (same system as Assignment 1, Exercise 4)

PBE0/def2-TZVP: optimize the ion-molecule complexes, relaxed scan of the C-F
distance, transition-state optimization, frequencies and Gibbs energies.
Single points with def2-SVP, def2-TZVP, def2-TZVPD (diffuse) and aug-cc-pVTZ
show the effect of diffuse functions on an anionic reaction.

Writes data/sn2.json
"""
import json, os, tempfile
import numpy as np
from pyscf import gto, dft
from pyscf.hessian import thermo
from pyscf.geomopt.geometric_solver import optimize

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'sn2.json')
HARTREE_KJ = 2625.4996
XC, BAS = 'pbe0', 'def2-tzvp'

REACT = '''C -0.005455 0.000075 0.000294
Cl -1.505455 -0.000029 -0.000110
H 0.485694 0.893438 0.396846
H 0.485867 -0.789927 0.575757
H 0.486279 -0.103201 -0.971396
F 2.685291 -0.000029 -0.000121'''
PROD = '''C 0.86234869960256 0.00012654606504 0.00007835612748
Cl -2.21059444351564 -0.00028099516751 0.00068135206834
H 0.53935160459410 0.94593384114846 0.41970742299744
H 0.53896946185502 -0.83620343717133 0.60910937981072
H 0.53979707654408 -0.10920698484626 -1.02898593687181
F 2.36234860091987 -0.00004197002840 0.00067942586784'''


def mk(atom, charge=-1, basis=BAS, spin=0):
    return gto.M(atom=atom, basis=basis, charge=charge, spin=spin, verbose=0)


def rks(mol):
    mf = dft.RKS(mol, xc=XC) if mol.spin == 0 else dft.UKS(mol, xc=XC)
    mf.grids.level = 4; mf.conv_tol = 1e-10
    return mf


def opt(mol, **kw):
    return optimize(rks(mol), maxsteps=200, **kw)


def gibbs(mol):
    mf = rks(mol); e = mf.kernel()
    h = mf.Hessian().kernel()
    fr = thermo.harmonic_analysis(mol, h, imaginary_freq=True)
    freqs = fr['freq_wavenumber']
    # thermo() needs real frequencies; drop the imaginary mode for the TS
    real_au = np.array([f for f, w in zip(fr['freq_au'], freqs) if np.isreal(w) and np.real(w) > 0])
    th = thermo.thermo(mf, real_au, 298.15, 101325)
    return dict(E=e, G=th['G_tot'][0], H=th['H_tot'][0],
                freq=[(float(np.real(f)) if np.isreal(f) else -float(np.imag(f))) for f in freqs])


def xyz(mol):
    c = mol.atom_coords(unit='Angstrom')
    return '\n'.join(f'{mol.atom_symbol(i)} {x:.6f} {y:.6f} {z:.6f}' for i, (x, y, z) in enumerate(c))


def dist(mol, i, j):
    c = mol.atom_coords(unit='Angstrom'); return float(np.linalg.norm(c[i] - c[j]))


if __name__ == '__main__':
    data = {}
    rc = opt(mk(REACT)); pc = opt(mk(PROD))
    print('complexes done', flush=True)
    # relaxed scan of C-F (atoms 1 and 6, 1-based)
    # Start at the backside ion-dipole complex and only shorten C-F: stretching
    # it first lets F- slide off-axis into the H-bonded complex.
    scan = []
    cur = rc
    r0 = np.floor(dist(rc, 0, 5) * 20) / 20
    for r in np.round(np.arange(r0, 1.399, -0.05), 3):
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
            f.write(f'$set\ndistance 1 6 {r}\n')
            cfile = f.name
        cur = opt(mk(xyz(cur)), constraints=cfile)
        e = rks(cur).kernel()
        scan.append(dict(rCF=float(r), E=e, rCCl=dist(cur, 0, 1), xyz=xyz(cur)))
        print('scan', r, e, flush=True)
    data['scan'] = scan
    imax = int(np.argmax([s['E'] for s in scan]))
    ts = opt(mk(scan[imax]['xyz']), transition=True, hessian='first+last')
    nimag = sum(1 for f in gibbs(ts)['freq'] if f < 0)
    assert nimag == 1, f'TS search failed: {nimag} imaginary frequencies'
    print('TS done', flush=True)
    sep = {'F-': mk('F 0 0 0'), 'Cl-': mk('Cl 0 0 0'),
           'CH3Cl': opt(mk('''C 0 0 0; Cl 0 0 1.78; H 1.03 0 -0.36;
                               H -0.515 0.892 -0.36; H -0.515 -0.892 -0.36''', charge=0)),
           'CH3F': opt(mk('''C 0 0 0; F 0 0 1.38; H 1.03 0 -0.36;
                              H -0.515 0.892 -0.36; H -0.515 -0.892 -0.36''', charge=0))}
    species = {'RC': rc, 'TS': ts, 'PC': pc, **sep}
    data['geom'] = {k: xyz(m) for k, m in species.items()}
    data['thermo_tzvp'] = {}
    for k, m in species.items():
        if m.natm > 1:
            data['thermo_tzvp'][k] = gibbs(m)
        else:
            mf = rks(m); e = mf.kernel()
            th = thermo.thermo(mf, np.array([]), 298.15, 101325)
            data['thermo_tzvp'][k] = dict(E=e, G=th['G_tot'][0], H=th['H_tot'][0], freq=[])
        print(k, data['thermo_tzvp'][k]['freq'][:3], flush=True)
    data['sp'] = {}
    for b in ['def2-svp', 'def2-tzvp', 'def2-tzvpd', 'aug-cc-pvtz']:
        data['sp'][b] = {}
        for k, m in species.items():
            mm = m.copy(); mm.basis = b; mm.build(verbose=0)
            data['sp'][b][k] = rks(mm).kernel()
        print(b, data['sp'][b], flush=True)
    data['dist'] = {k: dict(rCF=dist(m, 0, 5), rCCl=dist(m, 0, 1))
                    for k, m in [('RC', rc), ('TS', ts), ('PC', pc)]}
    json.dump(data, open(OUT, 'w'), indent=1)
