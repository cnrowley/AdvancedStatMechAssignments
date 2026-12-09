"""Water MOs in 3D for the isosurface figure and the MO energy diagram.

* H2O, HF/def2-SVP, same geometry as comp_orbitals.py (molecule in the xy plane,
  C2 axis along y). Orbitals 1a1 ... 2b2 on a 3D grid (bohr).
* Free-atom levels for the correlation diagram: numerical HF orbital energies of
  O (2s -1.244, 2p -0.632 Eh; Clementi & Roetti 1974) and H 1s (-0.5 Eh). Canonical
  ROHF energies of 3P oxygen split the 2p shell, so they are not used.
* Mulliken labels use the standard convention (molecule in the yz plane), so the
  out-of-plane lone pair is 1b1 and the in-plane O-H bonding orbital is 1b2.

Writes data/water_mos3d.npz
"""
import os
import numpy as np
from pyscf import gto, scf
from pyscf.dft import numint

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, '..', 'data', 'water_mos3d.npz')
LABELS = ['1a1', '2a1', '1b2', '3a1', '1b1', '4a1', '2b2']

th = np.deg2rad(104.52) / 2
w = gto.M(atom=f'O 0 0 0; H {0.9572*np.sin(th)} {0.9572*np.cos(th)} 0; '
               f'H {-0.9572*np.sin(th)} {0.9572*np.cos(th)} 0', basis='def2-svp', verbose=0)
wf = scf.RHF(w).run()

n = 84
ax = np.linspace(-4.6, 4.6, n)                     # bohr, centred near the molecule
x, y, z = np.meshgrid(ax, ax + 0.9, ax, indexing='ij')
pts = np.c_[x.ravel(), y.ravel(), z.ravel()]
mo = (numint.eval_ao(w, pts) @ wf.mo_coeff[:, :7]).T.reshape(7, n, n, n)

# check the labels: b1 is odd under z -> -z (out of plane), b2 odd under x -> -x
for k, lab in enumerate(LABELS):
    odd_z = np.allclose(mo[k], -mo[k][:, :, ::-1], atol=1e-6)
    odd_x = np.allclose(mo[k], -mo[k][::-1], atol=1e-6)
    assert (lab[-2:] == 'b1') == odd_z and (lab[-2:] == 'b2') == odd_x, lab


np.savez_compressed(OUT, grid=ax, yshift=0.9, mo=mo.astype(np.float32),
                    eps=wf.mo_energy[:7], labels=LABELS,
                    atoms=w.atom_coords(), O_2s=-1.244, O_2p=-0.632, H_1s=-0.5)
print('eps', np.round(wf.mo_energy[:7], 3))
