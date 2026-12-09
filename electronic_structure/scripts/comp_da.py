"""Diels-Alder reaction: 1,3-butadiene + ethene -> cyclohexene (bimolecular, neutral).

Replaces the SN2 case study in Lecture 7. Geometries and frequencies:
PBE0-D3(BJ)/def2-SVP (density fitted). Steps:

1. optimize s-trans butadiene, ethene and cyclohexene
2. TS: constrained optimization from a hand-built guess, then OptTS with an exact Hessian,
   frequencies (exactly one imaginary), and a displaced optimization toward the product
3. relaxed scan of the reaction coordinate = the two forming C-C bonds held at the same
   distance (the synchronous path), run outward and inward from the TS
4. thermochemistry (298.15 K, 1 atm) from the SVP frequencies
5. single points at the SVP geometries: PBE0-D3(BJ) in def2-SVP/TZVP/QZVP and
   HF, PBE, B3LYP, PBE0 (+/- D3), MP2, CCSD(T) in def2-TZVP

Atom order of the complex: butadiene C1-C4 (0-3), its H (4-9), ethene C (10, 11), its H (12-15);
forming bonds are C1-C(10) and C4-C(11).
Writes data/da.json
"""
import json, os, tempfile
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolTransforms as RT
from pyscf import gto, dft, scf, mp, cc
from pyscf.hessian import thermo
from pyscf.geomopt.geometric_solver import optimize

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'da.json')
HK = 2625.4996
BIA, BIB = (0, 10), (3, 11)      # forming bonds (0-based)


def mk(atom, basis='def2-svp'):
    return gto.M(atom=atom, basis=basis, verbose=0)


def rks(mol, xc='pbe0', disp='d3bj', fit=True, level=3):
    mf = dft.RKS(mol, xc=xc)
    if disp:
        mf.disp = disp
    if fit:
        mf = mf.density_fit()
    mf.grids.level = level; mf.conv_tol = 1e-10
    return mf


def opt(mol, **kw):
    return optimize(rks(mol), maxsteps=200, **kw)


def xyz(mol):
    c = mol.atom_coords(unit='Angstrom')
    return '\n'.join(f'{mol.atom_symbol(i)} {a:.7f} {b:.7f} {z:.7f}' for i, (a, b, z) in enumerate(c))


def dist(mol, i, j):
    c = mol.atom_coords(unit='Angstrom'); return float(np.linalg.norm(c[i] - c[j]))


def from_smiles(smi, seed=7):
    m = Chem.AddHs(Chem.MolFromSmiles(smi)); AllChem.EmbedMolecule(m, randomSeed=seed)
    AllChem.MMFFOptimizeMolecule(m)
    return m


def atoms_of(m, pos=None):
    pos = m.GetConformer().GetPositions() if pos is None else pos
    return [(a.GetSymbol(), p) for a, p in zip(m.GetAtoms(), pos)]


def ts_guess():
    """s-cis butadiene with ethene sitting above its termini, C...C about 2.2 A."""
    b = from_smiles('C=CC=C')
    RT.SetDihedralDeg(b.GetConformer(), 0, 1, 2, 3, 0.0)
    pos = b.GetConformer().GetPositions()
    hv = pos[:4]
    x = hv[3] - hv[0]; x /= np.linalg.norm(x)
    n = np.cross(hv[1] - hv[0], hv[2] - hv[0]); n /= np.linalg.norm(n)
    R = np.array([x, np.cross(n, x), n]); pos = (pos - hv.mean(0)) @ R.T
    half = np.linalg.norm(pos[0] - pos[3]) / 2
    h = 2.05
    ey = [('C', [-0.67, 0, h]), ('C', [0.67, 0, h]), ('H', [-1.24, 0.92, h + 0.25]),
          ('H', [-1.24, -0.92, h + 0.25]), ('H', [1.24, 0.92, h + 0.25]), ('H', [1.24, -0.92, h + 0.25])]
    return atoms_of(b, pos) + ey


def constrained(cur, r):
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
        f.write(f'$set\ndistance {BIA[0] + 1} {BIA[1] + 1} {r}\ndistance {BIB[0] + 1} {BIB[1] + 1} {r}\n')
    return opt(mk(xyz(cur)), constraints=f.name)


def freqs(mol):
    mf = rks(mol); e = mf.kernel()
    h = mf.Hessian().kernel()
    fr = thermo.harmonic_analysis(mol, h, imaginary_freq=True)
    fw = fr['freq_wavenumber']
    real_au = np.array([f for f, w in zip(fr['freq_au'], fw) if np.isreal(w) and np.real(w) > 0])
    th = thermo.thermo(mf, real_au, 298.15, 101325)
    return dict(E=float(e), ZPE=float(th['ZPE'][0]), H=float(th['H_tot'][0]), G=float(th['G_tot'][0]),
                freq=[(float(np.real(f)) if np.isreal(f) else -float(np.imag(f))) for f in fw],
                mode=np.real(fr['norm_mode'][0]).tolist())


def sp(mol, method, basis):
    m = mol.copy(); m.basis = basis; m.build(verbose=0)
    if method in ('hf', 'mp2', 'ccsd(t)'):
        mf = scf.RHF(m).density_fit() if method != 'ccsd(t)' else scf.RHF(m)
        mf.conv_tol = 1e-10; e = mf.kernel()
        if method == 'hf':
            return float(e)
        if method == 'mp2':
            p = mp.MP2(scf.RHF(m).run(conv_tol=1e-10)); p.frozen = mp2_frozen(m)    # one core orbital per C
            return float(p.kernel()[0] + p._scf.e_tot)
        c = cc.CCSD(mf); c.frozen = mp2_frozen(m)
        c.kernel(); return float(c.e_tot + c.ccsd_t())
    xc, disp = {'wb97m-v': ('wb97m_v', None), 'pbe-d3': ('pbe', 'd3bj'), 'b3lyp-d3': ('b3lyp', 'd3bj'), 'pbe0-d3': ('pbe0', 'd3bj'),
                'pbe0': ('pbe0', None), 'pbe': ('pbe', None), 'b3lyp': ('b3lyp', None)}[method]
    mf = rks(m, xc, disp, level=4)
    if xc == 'wb97m_v':                       # VV10 nonlocal correlation, coarse grid as in ORCA's default
        mf.nlc = 'vv10'; mf.nlcgrids.level = 1
    return float(mf.kernel())


def mp2_frozen(m):
    return sum(1 for i in range(m.natm) if m.atom_charge(i) == 6)


def run_sp(data, species, redo=()):
    def combo(res):        # E(TS) - E(btd) - E(eth) and E(prod) - E(btd) - E(eth)
        return res
    jobs = [('pbe0-d3', b) for b in ('def2-svp', 'def2-tzvp', 'def2-qzvp')] + \
           [(mth, 'def2-tzvp') for mth in ('hf', 'pbe', 'pbe-d3', 'b3lyp', 'b3lyp-d3', 'pbe0', 'wb97m-v', 'mp2', 'ccsd(t)')]
    data.setdefault('sp', {})
    for meth, b in jobs:
        if f'{meth}/{b}' in data['sp'] and f'{meth}/{b}' not in redo:
            continue
        res = {k: sp(m, meth, b) for k, m in species.items()}
        data['sp'][f'{meth}/{b}'] = res
        bar = (res['TS'] - res['butadiene'] - res['ethene']) * HK
        rxn = (res['cyclohexene'] - res['butadiene'] - res['ethene']) * HK
        print(f'sp {meth}/{b} barrier {bar:.1f} reaction {rxn:.1f}', flush=True)
        json.dump(data, open(OUT, 'w'), indent=1)


if __name__ == '__main__' and len(__import__('sys').argv) > 1 and __import__('sys').argv[1] == '--sp':
    # reuse the stored geometries; recompute only the single points named on the command line
    data = json.load(open(OUT))
    species = {k: mk(v) for k, v in data['geom'].items()}
    args = __import__('sys').argv[2:]
    if 'scan_tzvp' in args:                       # PBE0-D3(BJ)/def2-TZVP along the SVP scan path
        data['scan_tzvp'] = {}
        for s in data['scan']:
            data['scan_tzvp'][str(s['r'])] = sp(mk(s['xyz']), 'pbe0-d3', 'def2-tzvp')
            print('scan_tzvp', s['r'], data['scan_tzvp'][str(s['r'])], flush=True)
        json.dump(data, open(OUT, 'w'), indent=1)
        args = [a for a in args if a != 'scan_tzvp']
    run_sp(data, species, redo=tuple(args))
    print('done')
elif __name__ == '__main__':
    data = {}
    btd = opt(mk(atoms_of(from_smiles('C=CC=C'))))
    eth = opt(mk(atoms_of(from_smiles('C=C'))))
    chx = opt(mk(atoms_of(from_smiles('C1=CCCCC1'))))
    print('reactants/product optimized', flush=True)

    g0 = constrained(mk(ts_guess()), 2.2)
    print('guess relaxed', dist(g0, *BIA), dist(g0, *BIB), flush=True)
    ts = optimize(rks(g0), transition=True, hessian='first', maxsteps=100)
    th_ts = freqs(ts)
    assert sum(f < 0 for f in th_ts['freq']) == 1, th_ts['freq']
    print('TS', dist(ts, *BIA), dist(ts, *BIB), th_ts['freq'][:3], flush=True)

    # relaxed scan, both forming bonds tied together; outward then inward from the TS
    r_ts = 0.5 * (dist(ts, *BIA) + dist(ts, *BIB))
    scan = {}
    for rs in (np.round(np.arange(2.3, 3.01, 0.1), 2), np.round(np.arange(2.1, 1.49, -0.1), 2)):
        cur = ts
        for r in rs:
            cur = constrained(cur, float(r))
            e = float(rks(cur).kernel())
            scan[float(r)] = dict(r=float(r), E=e, xyz=xyz(cur), rA=dist(cur, *BIA), rB=dist(cur, *BIB))
            print('scan', r, e, flush=True)
    scan[round(r_ts, 3)] = dict(r=float(r_ts), E=th_ts['E'], xyz=xyz(ts), rA=dist(ts, *BIA), rB=dist(ts, *BIB))
    data['scan'] = sorted(scan.values(), key=lambda s: s['r'])

    # displaced optimization along the imaginary mode toward shorter C...C: does it reach cyclohexene?
    mode = np.array(th_ts['mode']).reshape(-1, 3); c0 = ts.atom_coords(unit='Angstrom')
    for sgn in (+1, -1):
        c1 = c0 + sgn * 0.2 * mode / np.abs(mode).max()
        m = mk('\n'.join(f'{ts.atom_symbol(i)} {a:.6f} {b:.6f} {z:.6f}' for i, (a, b, z) in enumerate(c1)))
        if 0.5 * (dist(m, *BIA) + dist(m, *BIB)) < r_ts:
            o = opt(m)
            data['irc_check'] = dict(E=float(rks(o).kernel()), rA=dist(o, *BIA), rB=dist(o, *BIB),
                                     E_cyclohexene=float(rks(chx).kernel()))
            print('displaced', data['irc_check'], flush=True)

    species = {'butadiene': btd, 'ethene': eth, 'TS': ts, 'cyclohexene': chx}
    data['geom'] = {k: xyz(m) for k, m in species.items()}
    data['ts_dist'] = dict(rA=dist(ts, *BIA), rB=dist(ts, *BIB))
    data['thermo'] = {}
    for k, m in species.items():
        data['thermo'][k] = th_ts if k == 'TS' else freqs(m)
        data['thermo'][k].pop('mode', None)
        print(k, data['thermo'][k]['E'], data['thermo'][k]['freq'][:3], flush=True)
    json.dump(data, open(OUT, 'w'), indent=1)
    run_sp(data, species)
    print('done')
