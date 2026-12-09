# common.py
#
# Helper functions shared by all the step scripts (01_..., 02_..., and so on).
# You do not run this file. Each step script starts with "from common import *",
# which makes everything below available to it.
#
# The calculations use the Python quantum chemistry package PySCF.
# Geometries and frequencies use PBE0-D3(BJ)/def2-SVP: a good, cheap level.
#
# Atom numbering (0-based) of the reactant complex, the scan and the transition state:
#     butadiene carbons 0-3, its hydrogens 4-9
#     ethene carbons 10 and 11, its hydrogens 12-15
#     the two bonds that form are C0-C10 and C3-C11

import os
import json

import numpy as np
from rdkit import Chem                                   # builds starting geometries from SMILES text
from rdkit.Chem import AllChem, rdMolTransforms as RT
from pyscf import gto, dft, scf, mp, cc                  # the quantum chemistry package
from pyscf.hessian import thermo                         # frequencies and thermochemistry
from pyscf.geomopt.geometric_solver import optimize      # geometry optimiser (geomeTRIC)

HERE = os.path.dirname(os.path.abspath(__file__))        # the folder this file is in
HARTREE_TO_KJ = 2625.4996                                # 1 Hartree in kJ/mol
BOND_A, BOND_B = (0, 10), (3, 11)                        # the two forming C-C bonds (atom numbers, 0-based)


def path(*parts):
    """Full path of a file or folder inside this directory (folders are created when needed)."""
    p = os.path.join(HERE, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


# ---------------------------------------------------------------------------
# Reading and writing geometries (.xyz files)
# ---------------------------------------------------------------------------
# An .xyz file is plain text: the number of atoms, a comment line, then one line
# "element x y z" per atom (distances in Angstrom). Every molecule viewer reads them.

def to_xyz(mol):
    """The geometry of a molecule as text, one 'element x y z' line per atom (Angstrom)."""
    coords = mol.atom_coords(unit='Angstrom')
    return '\n'.join(f'{mol.atom_symbol(i)} {x:.7f} {y:.7f} {z:.7f}' for i, (x, y, z) in enumerate(coords))


def write_xyz(filename, mol, comment=''):
    """Save a molecule as an .xyz file."""
    with open(filename, 'w') as f:
        f.write(f'{mol.natm}\n{comment}\n{to_xyz(mol)}\n')


def read_xyz(filename):
    """Read an .xyz file and return a PySCF molecule."""
    lines = open(filename).read().splitlines()
    return make_molecule('\n'.join(lines[2:2 + int(lines[0])]))


def save_result(filename, key, value):
    """Store value under the name key in a .json results file (the file is made if needed)."""
    filename = path(filename)
    data = json.load(open(filename)) if os.path.exists(filename) else {}
    data[key] = value
    json.dump(data, open(filename, 'w'), indent=1)


def load_results(filename):
    """Read a .json results file (an empty dictionary if it does not exist yet)."""
    filename = path(filename)
    return json.load(open(filename)) if os.path.exists(filename) else {}


# ---------------------------------------------------------------------------
# Setting up and running calculations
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


def reactant_complex(height=2.9):
    """A hand-built starting geometry: s-cis butadiene (both double bonds on the same side)
    with the ethene molecule lying above its two end carbons, 'height' Angstrom above the plane.
    It only has to be roughly right; the optimiser does the rest."""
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
    h = height
    ethene = [('C', [-0.67, 0, h]), ('C', [0.67, 0, h]),
              ('H', [-1.24, 0.92, h + 0.25]), ('H', [-1.24, -0.92, h + 0.25]),
              ('H', [1.24, 0.92, h + 0.25]), ('H', [1.24, -0.92, h + 0.25])]
    return atom_list(butadiene, pos) + ethene


def constrained_optimisation(start, r):
    """Optimise the geometry while holding BOTH forming C-C bonds at the same distance r.
    The constraints are written to a small text file in the format geomeTRIC reads
    (atom numbers there start at 1, hence the + 1)."""
    constraints = path('constraints.txt')
    with open(constraints, 'w') as f:
        f.write(f'$set\ndistance {BOND_A[0] + 1} {BOND_A[1] + 1} {r}\n'
                f'distance {BOND_B[0] + 1} {BOND_B[1] + 1} {r}\n')
    return optimise(make_molecule(to_xyz(start)), constraints=constraints)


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
