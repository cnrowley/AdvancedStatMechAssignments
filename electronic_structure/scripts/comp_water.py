"""Water: basis-set survey, SCF convergence trace, Koopmans IP, Mulliken
charges, MP2 correlation energy convergence, harmonic frequencies.

Writes data/water.json
"""
import json, os, time
import numpy as np
from pyscf import gto, scf, mp, dft
from pyscf.hessian import thermo

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'water.json')

# experimental equilibrium geometry r = 0.9572 A, angle = 104.52 deg
th = np.deg2rad(104.52) / 2
r = 0.9572
GEOM = f'O 0 0 0; H 0 {r*np.sin(th):.6f} {r*np.cos(th):.6f}; H 0 {-r*np.sin(th):.6f} {r*np.cos(th):.6f}'

BASES = ['sto-3g', '3-21g', '6-31g', '6-31g*', '6-31g**', '6-31++g**',
         '6-311g**', 'cc-pvdz', 'aug-cc-pvdz', 'cc-pvtz', 'aug-cc-pvtz',
         'cc-pvqz', 'cc-pv5z', 'def2-svp', 'def2-tzvp', 'def2-qzvp']


def survey():
    rows = []
    for b in BASES:
        mol = gto.M(atom=GEOM, basis=b, verbose=0)   # spherical (5d/7f), as ORCA
        t0 = time.time()
        mf = scf.RHF(mol); mf.conv_tol = 1e-10
        ehf = mf.kernel()
        t_hf = time.time() - t0
        t0 = time.time()
        pt = mp.MP2(mf).set(frozen=1)
        ecorr = pt.kernel()[0]
        t_mp2 = time.time() - t0
        q = mf.mulliken_pop(verbose=0)[1]
        homo = mf.mo_energy[mol.nelectron // 2 - 1]
        rows.append(dict(basis=b, nbasis=mol.nao_nr(), nprim=int(mol.npgto_nr()),
                         E_hf=ehf, E_mp2corr=ecorr, q_O=float(q[0]), q_H=float(q[1]),
                         homo=float(homo), t_hf=t_hf, t_mp2=t_mp2))
        print(b, mol.nao_nr(), ehf, ecorr, q[0], flush=True)
    return rows


def scf_trace():
    mol = gto.M(atom=GEOM, basis='cc-pvtz', verbose=0)
    mf = scf.RHF(mol)
    mf.init_guess = 'hcore'    # poor guess so the convergence is visible
    mf.conv_tol = 1e-10
    mf.diis = False            # plain Roothaan iterations with damping
    mf.damp = 0.3
    mf.max_cycle = 200
    trace = []
    def cb(env):
        trace.append(dict(cycle=env['cycle'], E=float(env['e_tot']),
                          eps=[float(x) for x in env['mo_energy'][:5]]))
    mf.callback = cb
    mf.kernel()
    # DIIS for comparison
    mf2 = scf.RHF(mol); mf2.init_guess = 'hcore'; mf2.conv_tol = 1e-10
    tr2 = []
    mf2.callback = lambda env: tr2.append(float(env['e_tot']))
    mf2.kernel()
    return trace, tr2


def freqs():
    out = {}
    from pyscf.geomopt.geometric_solver import optimize
    for label, make in [('HF/cc-pVTZ', lambda m: scf.RHF(m)),
                        ('PBE0/cc-pVTZ', lambda m: dft.RKS(m, xc='pbe0')),
                        ('MP2/cc-pVTZ', None)]:
        mol = gto.M(atom=GEOM, basis='cc-pvtz', verbose=0)
        if make is None:
            mf = scf.RHF(mol).run()
            mp2 = mp.MP2(mf)
            mol_eq = optimize(mp2, maxsteps=50)
            mf = scf.RHF(mol_eq).run(); mp2 = mp.MP2(mf).run()
            # MP2 analytic hessian not available in all versions -> finite diff
            hess = numerical_hessian(mol_eq, 'mp2')
            res = thermo.harmonic_analysis(mol_eq, hess)
        else:
            mf = make(mol)
            mol_eq = optimize(mf, maxsteps=50)
            mf = make(mol_eq); mf.kernel()
            hess = mf.Hessian().kernel()
            res = thermo.harmonic_analysis(mol_eq, hess)
        c = mol_eq.atom_coords(unit='Angstrom')
        rOH = np.linalg.norm(c[1] - c[0])
        v1, v2 = c[1] - c[0], c[2] - c[0]
        ang = np.degrees(np.arccos(v1 @ v2 / np.linalg.norm(v1) / np.linalg.norm(v2)))
        out[label] = dict(freq=sorted([float(x) for x in np.real(res['freq_wavenumber'])]),
                          rOH=float(rOH), angle=float(ang))
        print(label, out[label], flush=True)
    out['exptl_harmonic'] = [1648.5, 3832.2, 3942.5]   # harmonic (we) values
    out['exptl_fundamental'] = [1594.7, 3657.1, 3755.9]
    return out


def numerical_hessian(mol, method, h=1e-3):
    """Finite-difference Hessian from analytic MP2 gradients (Bohr units)."""
    from pyscf import grad
    x0 = mol.atom_coords().copy()
    n = x0.size
    H = np.zeros((n, n))
    def g(x):
        m = mol.set_geom_(x.reshape(-1, 3), unit='Bohr', inplace=False)
        mf = scf.RHF(m).run(conv_tol=1e-11)
        p = mp.MP2(mf).run()
        return p.nuc_grad_method().kernel().ravel()
    for i in range(n):
        xp = x0.ravel().copy(); xp[i] += h
        xm = x0.ravel().copy(); xm[i] -= h
        H[i] = (g(xp) - g(xm)) / (2 * h)
    H = 0.5 * (H + H.T)
    na = mol.natm
    return H.reshape(na, 3, na, 3).transpose(0, 2, 1, 3)


if __name__ == '__main__':
    data = {'geometry': GEOM}
    data['survey'] = survey()
    tr, tr2 = scf_trace()
    data['scf_trace'] = tr
    data['scf_trace_diis'] = tr2
    data['freqs'] = freqs()
    data['exptl_IP_eV'] = 12.62
    json.dump(data, open(OUT, 'w'), indent=1)
