"""N2 dissociation: static correlation failure of single-reference methods.

RHF, UHF (broken symmetry), RMP2, RCCSD(T), RKS-PBE and CASSCF(6,6), all with
cc-pVDZ. Energies are reported relative to two N atoms (quartet) computed with
the matching open-shell method.

Writes data/n2.json
"""
import json, os
import numpy as np
from scipy.linalg import block_diag
from pyscf import gto, scf, mp, cc, mcscf, dft

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'n2.json')
B = 'cc-pvdz'


def atom_energies():
    a = gto.M(atom='N 0 0 0', basis=B, spin=3, verbose=0)
    uhf = scf.UHF(a).run(conv_tol=1e-10)
    rohf = scf.ROHF(a).run(conv_tol=1e-10)
    ump2 = mp.UMP2(uhf).set(frozen=1).run().e_tot
    uc = cc.UCCSD(uhf).set(frozen=1).run()
    uccsdt = uc.e_tot + uc.ccsd_t()
    pbe = dft.UKS(a, xc='pbe').run().e_tot
    return dict(HF=rohf.e_tot, UHF=uhf.e_tot, MP2=ump2, CCSDT=uccsdt, PBE=pbe), uhf


def bs_guess(mol, atom_uhf):
    da, db = atom_uhf.make_rdm1()
    # atom A: alpha-rich, atom B: beta-rich
    return np.array([block_diag(da, db), block_diag(db, da)])


if __name__ == '__main__':
    ea, atom_uhf = atom_energies()
    Rs = np.round(np.arange(0.85, 3.51, 0.05), 3)
    res = {k: [] for k in ['RHF', 'UHF', 'MP2', 'CCSDT', 'PBE', 'CASSCF']}
    mo_cas = None
    for R in Rs:
        mol = gto.M(atom=f'N 0 0 0; N 0 0 {R}', basis=B, verbose=0)
        rhf = scf.RHF(mol).run(conv_tol=1e-10)
        res['RHF'].append(rhf.e_tot - 2 * ea['HF'])
        u = scf.UHF(mol); u.conv_tol = 1e-10; u.max_cycle = 300
        e1 = u.kernel(dm0=bs_guess(mol, atom_uhf))
        e2 = scf.UHF(mol).run(conv_tol=1e-10).e_tot
        res['UHF'].append(min(e1, e2) - 2 * ea['UHF'])
        res['MP2'].append(mp.MP2(rhf).set(frozen=2).run().e_tot - 2 * ea['MP2'])
        try:
            c = cc.CCSD(rhf).set(frozen=2, max_cycle=200)
            c.kernel()
            if c.converged:
                res['CCSDT'].append(c.e_tot + c.ccsd_t() - 2 * ea['CCSDT'])
            else:
                res['CCSDT'].append(None)
        except Exception:
            res['CCSDT'].append(None)
        res['PBE'].append(dft.RKS(mol, xc='pbe').run().e_tot - 2 * ea['PBE'])
        mc = mcscf.CASSCF(rhf, 6, 6)
        if mo_cas is not None:
            mo = mcscf.project_init_guess(mc, mo_cas)
        else:
            mo = None
        mc.kernel(mo)
        mo_cas = mc.mo_coeff
        res['CASSCF'].append(mc.e_tot)
        print(R, [res[k][-1] for k in res], flush=True)
    # CASSCF asymptote: N2 at 8 A
    mol = gto.M(atom='N 0 0 0; N 0 0 8.0', basis=B, verbose=0)
    rhf = scf.RHF(mol).run()
    mc = mcscf.CASSCF(rhf, 6, 6); mc.kernel(mcscf.project_init_guess(mc, mo_cas))
    res['CASSCF'] = [e - mc.e_tot for e in res['CASSCF']]
    json.dump({'R': Rs.tolist(), 'basis': B, 'atoms': ea, **res,
               'exptl_De_Eh': 0.364}, open(OUT, 'w'), indent=1)
