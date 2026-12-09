# draw_molecule.py
# Makes a picture of a molecule from an .xyz file, with matplotlib (no other program needed).
#
# Usage:  python draw_molecule.py geometries/ts.xyz ts.png --forming
#         python draw_molecule.py geometries/cyclohexene.xyz cyclohexene.png
#   --forming   draw the two forming C-C bonds as dashed lines with their lengths
#               (only for the scan and transition state files, which have the atom numbering of common.py)
#   --view E A  viewing angle: elevation E and azimuth A in degrees (default 20 and 35); try several
#
# Bonds are drawn between atoms closer than 1.2 times the sum of their covalent radii.
# For a nicer, rotatable picture use a molecule viewer (Avogadro, VMD, PyMOL, Jmol) on the same file.

import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster)
import matplotlib.pyplot as plt

RADIUS = {'H': 0.31, 'C': 0.76}                     # covalent radii in Angstrom (decides which atoms are bonded)
COLOR = {'H': 'white', 'C': '0.35'}
SIZE = {'H': 120, 'C': 380}                         # size of the ball in the picture
FORMING = [(0, 10), (3, 11)]                        # the two forming bonds (as in common.py)

args = sys.argv[1:]
if len(args) < 2:
    sys.exit(__doc__)
xyz_file, image_file = args[0], args[1]
forming = '--forming' in args
elev, azim = (float(args[args.index('--view') + 1]), float(args[args.index('--view') + 2])) if '--view' in args else (20, 35)

lines = open(xyz_file).read().splitlines()
natoms = int(lines[0])
symbols = [l.split()[0] for l in lines[2:2 + natoms]]
xyz = np.array([[float(v) for v in l.split()[1:4]] for l in lines[2:2 + natoms]])
xyz -= xyz.mean(axis=0)                             # centre the molecule

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection='3d')
ax.view_init(elev=elev, azim=azim)

# ordinary bonds: solid lines
for i in range(natoms):
    for j in range(i + 1, natoms):
        if np.linalg.norm(xyz[i] - xyz[j]) < 1.2 * (RADIUS[symbols[i]] + RADIUS[symbols[j]]):
            ax.plot(*zip(xyz[i], xyz[j]), color='0.2', linewidth=3, zorder=1)

# forming bonds: dashed red lines labelled with their length
if forming:
    for i, j in FORMING:
        ax.plot(*zip(xyz[i], xyz[j]), color='firebrick', linewidth=2.5, linestyle='--', zorder=1)
        mid = (xyz[i] + xyz[j]) / 2
        ax.text(*mid, f' {np.linalg.norm(xyz[i] - xyz[j]):.2f} Å', color='firebrick', fontsize=11)

# atoms
for s in RADIUS:
    idx = [k for k in range(natoms) if symbols[k] == s]
    ax.scatter(*xyz[idx].T, s=SIZE[s], c=COLOR[s], edgecolors='black', depthshade=False, zorder=2)

# equal scale on all three axes, and no axes at all
half = np.abs(xyz).max() * 1.05
ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_zlim(-half, half)
ax.set_box_aspect((1, 1, 1))
ax.set_axis_off()
plt.savefig(image_file, dpi=250, bbox_inches='tight')
print('Wrote', image_file)
