# plot_scan.py
# Plots the energy along the relaxed scan of the Diels-Alder reaction  butadiene + ethene -> cyclohexene.
#
# The scan (scan.inp) moves BOTH forming C-C bonds together from 3.0 down to 1.5 Angstrom in 16 points,
# optimising everything else at each point. ORCA writes the result to scan.relaxscanact.dat:
# column 1 and 2 are the two C-C distances (Angstrom; they are equal), column 3 the energy (Hartree).
#
# The plot shows the energy relative to the first point (the reactant complex) in kJ/mol.
# YOUR TASK: find the highest point of the curve and write on the printed plot which points are the
# reactants, the approximate transition state and the products. The structure at the highest point is
# your transition state guess: copy the xyz file of that point (scan.NNN.xyz, where NNN is the point
# number printed below) to tsinitial.xyz.
#
# Usage:  python plot_scan.py        (writes scan.png and scan.pdf, and prints the values)

import numpy as np
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster)
import matplotlib.pyplot as plt

HARTREE_TO_KJ = 2625.4996              # 1 Hartree in kJ/mol

data = np.loadtxt('scan.relaxscanact.dat')
r = data[:, 0]                         # C-C distance of the forming bonds (Angstrom)
rel = (data[:, 2] - data[0, 2]) * HARTREE_TO_KJ      # energy relative to the first point (kJ/mol)

# Number of the scan point (1 = first). It is the number in the name of the xyz file ORCA wrote.
print(' point   C-C distance (A)   relative energy (kJ/mol)')
for i, (ri, ei) in enumerate(zip(r, rel), start=1):
    print(f'  {i:3d}       {ri:5.2f}              {ei:8.1f}')

plt.figure(figsize=(6.5, 4.5))
plt.plot(r, rel, 'o-', color='navy')
plt.axhline(0, color='0.6', linewidth=0.8)
plt.gca().invert_xaxis()               # the scan goes from long to short distance, left to right
plt.xlabel(r'C$\cdots$C distance of the two forming bonds ($\AA$)')
plt.ylabel('Energy relative to the first point (kJ/mol)')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('scan.png', dpi=200)
plt.savefig('scan.pdf')
print('Wrote scan.png and scan.pdf')
