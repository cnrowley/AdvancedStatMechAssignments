# diels_alder.py
#
# The Diels-Alder reaction of 1,3-butadiene with ethene to make cyclohexene:
#
#       CH2=CH-CH=CH2  +  CH2=CH2   ->   cyclohexene
#
# It is a neutral reaction between two molecules (bimolecular) with a real
# barrier, and its reaction coordinate can be followed with a scan.
#
# This script does the whole calculation with the Python quantum chemistry
# package PySCF. The steps are:
#
#   1. Optimise the geometry of the reactants (butadiene, ethene) and the product.
#   2. Find the transition state (TS): build a guess, relax it with the two
#      forming C-C bonds held fixed, then run a TS optimisation. Check that it has
#      exactly ONE imaginary frequency.
#   3. Relaxed scan of the reaction coordinate: both forming C-C bonds are held at
#      the same distance r and r is stepped outward and inward from the TS.
#   4. Check the TS: displace it a little along its imaginary mode and optimise.
#      Does it fall down to cyclohexene?
#   5. Thermochemistry at 298.15 K and 1 atm from the frequencies.
#   6. Single-point energies with other methods and basis sets, so that you can
#      compare them with the reference CCSD(T).
#
# Geometries and frequencies use PBE0-D3(BJ)/def2-SVP (a good, cheap level).
#
# Atom numbering (0-based) of the reactant complex and the TS:
#     butadiene carbons 0-3, its hydrogens 4-9
#     ethene carbons 10 and 11, its hydrogens 12-15
#     the two bonds that form are C0-C10 and C3-C11
#
# Usage:
#     python diels_alder.py                  the whole calculation (takes hours)
#     python diels_alder.py --sp [names]     later: redo or add single points only,
#                                            re-using the geometries already stored
#                                            (see the end of this file)
# Results are written to da_results.json in this folder.

import sys
import json
import os
import tempfile

import numpy as np
from rdkit import Chem                                   # builds starting geometries from SMILES text
from rdkit.Chem import AllChem, rdMolTransforms as RT
from pyscf import gto, dft, scf, mp, cc                  # the quantum chemistry package
from pyscf.hessian import thermo                         # frequencies and thermochemistry
from pyscf.geomopt.geometric_solver import optimize      # geometry optimiser (geomeTRIC)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'da_results.json')   # results file
HARTREE_TO_KJ = 2625.4996                                # 1 Hartree in kJ/mol
BOND_A, BOND_B = (0, 10), (3, 11)                        # the two forming C-C bonds (atom numbers, 0-based)


# ---------------------------------------------------------------------------
# Small helper functions
# ---------------------------------------------------------------------------

def make_molecule(atoms, basis='def2-svp'):
    """Turn a list of atoms (or an xyz-format text) into a PySCF molecule."""
    return gto.M(atom=atoms, basis=basis, verbose=0)


def dft_calculation(mol, xc='pbe0', dispersion='d3bj', density_fitting=True, grid_level=3):
    """Set up a DFT calculation: functional xc, with Grimme's D3(BJ) dispersion correction.
    Density fitting makes it much faster at almost no loss of accuracy."""
    mf = dft.RKS(mol, xc=xc)                             # restricted Kohn-Sham DFT
    if dispersion:
        mf.disp = dispersion
    if density_fitting:
        mf = mf.density_fit()
    mf.grids.level = grid_level                          # size of the integration grid
    mf.conv_tol = 1e-10                                  # how tightly the SCF must converge
    return mf


def optimise(mol, **kwargs):
    """Optimise the geometry at PBE0-D3(BJ)/def2-SVP (extra options go to the optimiser)."""
    return optimize(dft_calculation(mol), maxsteps=200, **kwargs)


def to_xyz(mol):
    """The geometry of a molecule as text, one 'element x y z' line per atom (Angstrom)."""
    coords = mol.atom_coords(unit='Angstrom')
    return '\n'.join(f'{mol.atom_symbol(i)} {x:.7f} {y:.7f} {z:.7f}' for i, (x, y, z) in enumerate(coords))


def distance(mol, i, j):
    """Distance in Angstrom between atoms i and j."""
    c = mol.atom_coords(unit='Angstrom')
    return float(np.linalg.norm(c[i] - c[j]))


def from_smiles(smiles, seed=7):
    """A starting 3D geometry from a SMILES string (for example 'C=CC=C' is butadiene).
    RDKit makes the structure and cleans it up with a simple force field."""
    m = Chem.AddHs(Chem.MolFromSmiles(smiles))           # add the hydrogens
    AllChem.EmbedMolecule(m, randomSeed=seed)            # make 3D coordinates
    AllChem.MMFFOptimizeMolecule(m)                      # rough clean-up
    return m


def atom_list(m, positions=None):
    """List of (element, position) for an RDKit molecule, optionally with new positions."""
    positions = m.GetConformer().GetPositions() if positions is None else positions
    return [(a.GetSymbol(), p) for a, p in zip(m.GetAtoms(), positions)]


# ---------------------------------------------------------------------------
# Step 2: the transition state
# ---------------------------------------------------------------------------

def ts_guess():
    """A hand-built starting guess for the TS: s-cis butadiene (both double bonds on the
    same side) with the ethene molecule lying above its two end carbons, about 2.2 A away.
    The guess only has to be roughly right; the optimiser does the rest."""
    butadiene = from_smiles('C=CC=C')
    RT.SetDihedralDeg(butadiene.GetConformer(), 0, 1, 2, 3, 0.0)    # force the s-cis shape
    pos = butadiene.GetConformer().GetPositions()
    heavy = pos[:4]                                                 # the four carbons
    # Rotate the molecule so that the carbon chain lies in the xy plane with the
    # two end carbons on the x axis; ethene can then be placed along z above them.
    x = heavy[3] - heavy[0]
    x /= np.linalg.norm(x)
    n = np.cross(heavy[1] - heavy[0], heavy[2] - heavy[0])
    n /= np.linalg.norm(n)
    rotation = np.array([x, np.cross(n, x), n])
    pos = (pos - heavy.mean(0)) @ rotation.T
    h = 2.05                                                        # height of ethene above the plane
    ethene = [('C', [-0.67, 0, h]), ('C', [0.67, 0, h]),
              ('H', [-1.24, 0.92, h + 0.25]), ('H', [-1.24, -0.92, h + 0.25]),
              ('H', [1.24, 0.92, h + 0.25]), ('H', [1.24, -0.92, h + 0.25])]
    return atom_list(butadiene, pos) + ethene


def constrained_optimisation(start, r):
    """Optimise the geometry while holding BOTH forming C-C bonds at the same distance r.
    The constraints are written to a small text file in the format geomeTRIC reads
    (atom numbers there start at 1, hence the + 1)."""
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
        f.write(f'$set\ndistance {BOND_A[0] + 1} {BOND_A[1] + 1} {r}\n'
                f'distance {BOND_B[0] + 1} {BOND_B[1] + 1} {r}\n')
    return optimise(make_molecule(to_xyz(start)), constraints=f.name)


def frequencies(mol):
    """Energy, frequencies and thermochemistry of an optimised geometry.
    Imaginary frequencies are returned as NEGATIVE numbers (cm-1)."""
    mf = dft_calculation(mol)
    e = mf.kernel()                                      # the electronic energy
    hessian = mf.Hessian().kernel()                      # second derivatives of the energy
    result = thermo.harmonic_analysis(mol, hessian, imaginary_freq=True)
    freq_cm = result['freq_wavenumber']
    # real vibrations only, in atomic units, for the thermochemistry
    real_au = np.array([f for f, w in zip(result['freq_au'], freq_cm) if np.isreal(w) and np.real(w) > 0])
    th = thermo.thermo(mf, real_au, 298.15, 101325)      # 298.15 K, 1 atm
    return dict(E=float(e),                              # electronic energy (Hartree)
                ZPE=float(th['ZPE'][0]),                 # zero-point energy
                H=float(th['H_tot'][0]),                 # enthalpy
                G=float(th['G_tot'][0]),                 # Gibbs free energy
                freq=[(float(np.real(f)) if np.isreal(f) else -float(np.imag(f))) for f in freq_cm],
                mode=np.real(result['norm_mode'][0]).tolist())   # lowest mode (the imaginary one for a TS)


# ---------------------------------------------------------------------------
# Step 6: single-point energies with other methods
# ---------------------------------------------------------------------------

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


def run_single_points(data, species, redo=()):
    """Compute every method/basis set below for each species and store the energies in
    data['sp'] (kept in da_results.json). Entries already stored are skipped unless named in redo."""
    jobs = [('pbe0-d3', b) for b in ('def2-svp', 'def2-tzvp', 'def2-qzvp')] + \
           [(method, 'def2-tzvp') for method in
            ('hf', 'pbe', 'pbe-d3', 'b3lyp', 'b3lyp-d3', 'pbe0', 'wb97m-v', 'mp2', 'ccsd(t)')]
    data.setdefault('sp', {})
    for method, basis in jobs:
        key = f'{method}/{basis}'
        if key in data['sp'] and key not in redo:
            continue
        energies = {name: single_point(m, method, basis) for name, m in species.items()}
        data['sp'][key] = energies
        # barrier = E(TS) - E(butadiene) - E(ethene);  reaction energy = E(cyclohexene) - E(butadiene) - E(ethene)
        barrier = (energies['TS'] - energies['butadiene'] - energies['ethene']) * HARTREE_TO_KJ
        reaction = (energies['cyclohexene'] - energies['butadiene'] - energies['ethene']) * HARTREE_TO_KJ
        print(f'single point {key}: barrier {barrier:.1f} kJ/mol, reaction energy {reaction:.1f} kJ/mol', flush=True)
        json.dump(data, open(OUT, 'w'), indent=1)        # save after every method, in case the job stops


# ---------------------------------------------------------------------------
# The main program
# ---------------------------------------------------------------------------

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--sp':
    # "python diels_alder.py --sp" : redo or add single points only. The geometries come from
    # da_results.json (made by an earlier full run). Names after --sp (for example "mp2/def2-tzvp")
    # are recomputed even if already stored; the word scan_tzvp also redoes the scan at def2-TZVP.
    data = json.load(open(OUT))
    species = {name: make_molecule(xyz) for name, xyz in data['geom'].items()}
    names = sys.argv[2:]
    if 'scan_tzvp' in names:                             # PBE0-D3(BJ)/def2-TZVP along the SVP scan path
        data['scan_tzvp'] = {}
        for point in data['scan']:
            data['scan_tzvp'][str(point['r'])] = single_point(make_molecule(point['xyz']), 'pbe0-d3', 'def2-tzvp')
            print('scan_tzvp', point['r'], data['scan_tzvp'][str(point['r'])], flush=True)
        json.dump(data, open(OUT, 'w'), indent=1)
        names = [n for n in names if n != 'scan_tzvp']
    run_single_points(data, species, redo=tuple(names))
    print('done')

elif __name__ == '__main__':
    data = {}                                            # everything we compute is collected here

    # Step 1: the reactants and the product
    butadiene = optimise(make_molecule(atom_list(from_smiles('C=CC=C'))))
    ethene = optimise(make_molecule(atom_list(from_smiles('C=C'))))
    cyclohexene = optimise(make_molecule(atom_list(from_smiles('C1=CCCCC1'))))
    print('reactants and product optimised', flush=True)

    # Step 2: the transition state.
    # (a) relax the hand-built guess with both forming bonds held at 2.2 A
    guess = constrained_optimisation(make_molecule(ts_guess()), 2.2)
    print('guess relaxed; forming bonds', distance(guess, *BOND_A), distance(guess, *BOND_B), flush=True)
    # (b) optimise to the saddle point, calculating the exact Hessian at the first step
    ts = optimize(dft_calculation(guess), transition=True, hessian='first', maxsteps=100)
    ts_thermo = frequencies(ts)
    # a true transition state has exactly ONE imaginary (negative) frequency
    assert sum(f < 0 for f in ts_thermo['freq']) == 1, ts_thermo['freq']
    print('TS found; forming bonds', distance(ts, *BOND_A), distance(ts, *BOND_B),
          'lowest frequencies', ts_thermo['freq'][:3], flush=True)

    # Step 3: relaxed scan along the reaction coordinate r (both bonds equal), starting at the
    # TS and going outward (toward the reactants), then inward (toward the product).
    r_ts = 0.5 * (distance(ts, *BOND_A) + distance(ts, *BOND_B))
    scan = {}
    for r_values in (np.round(np.arange(2.3, 3.01, 0.1), 2), np.round(np.arange(2.1, 1.49, -0.1), 2)):
        current = ts                                     # each point starts from the previous geometry
        for r in r_values:
            current = constrained_optimisation(current, float(r))
            energy = float(dft_calculation(current).kernel())
            scan[float(r)] = dict(r=float(r), E=energy, xyz=to_xyz(current),
                                  rA=distance(current, *BOND_A), rB=distance(current, *BOND_B))
            print('scan point r =', r, 'energy', energy, flush=True)
    scan[round(r_ts, 3)] = dict(r=float(r_ts), E=ts_thermo['E'], xyz=to_xyz(ts),
                                rA=distance(ts, *BOND_A), rB=distance(ts, *BOND_B))
    data['scan'] = sorted(scan.values(), key=lambda s: s['r'])

    # Step 4: does the TS lead to the product? Displace every atom a little along the imaginary
    # mode (the direction that shortens the forming bonds) and optimise. It should fall to cyclohexene.
    mode = np.array(ts_thermo['mode']).reshape(-1, 3)
    coords0 = ts.atom_coords(unit='Angstrom')
    for sign in (+1, -1):                                # try both directions; keep the one that shortens the bonds
        displaced = coords0 + sign * 0.2 * mode / np.abs(mode).max()
        m = make_molecule('\n'.join(f'{ts.atom_symbol(i)} {x:.6f} {y:.6f} {z:.6f}'
                                    for i, (x, y, z) in enumerate(displaced)))
        if 0.5 * (distance(m, *BOND_A) + distance(m, *BOND_B)) < r_ts:
            relaxed = optimise(m)
            data['irc_check'] = dict(E=float(dft_calculation(relaxed).kernel()),
                                     rA=distance(relaxed, *BOND_A), rB=distance(relaxed, *BOND_B),
                                     E_cyclohexene=float(dft_calculation(cyclohexene).kernel()))
            print('displaced optimisation', data['irc_check'], flush=True)

    # Step 5: geometries and thermochemistry of all four species
    species = {'butadiene': butadiene, 'ethene': ethene, 'TS': ts, 'cyclohexene': cyclohexene}
    data['geom'] = {name: to_xyz(m) for name, m in species.items()}
    data['ts_dist'] = dict(rA=distance(ts, *BOND_A), rB=distance(ts, *BOND_B))
    data['thermo'] = {}
    for name, m in species.items():
        data['thermo'][name] = ts_thermo if name == 'TS' else frequencies(m)
        data['thermo'][name].pop('mode', None)          # the mode vector is not needed any more
        print(name, 'energy', data['thermo'][name]['E'], 'lowest frequencies', data['thermo'][name]['freq'][:3], flush=True)
    json.dump(data, open(OUT, 'w'), indent=1)

    # Step 6: single points with other methods
    run_single_points(data, species)
    print('done')
