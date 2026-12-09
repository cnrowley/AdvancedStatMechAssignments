# plot_scan.py
# Plots the energy along the reaction coordinate of the Diels-Alder reaction,
# from the scan made by 02_scan.py (stored in scan.csv).
#
# The reaction coordinate r is the length of the two forming C-C bonds, which
# are kept equal. The energy is given relative to the separated reactants
# (butadiene + ethene, from step 1).
#
# YOUR TASK: find the highest point of the curve. Its r value tells you which file
# scan/scan_rX.XX.xyz is the starting guess for the transition state (step 3).
#
# Usage:  python plot_scan.py        (writes scan.png and scan.pdf, and prints the values)

import json
import numpy as np
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster)
import matplotlib.pyplot as plt

HARTREE_TO_KJ = 2625.4996              # 1 Hartree in kJ/mol

thermo = json.load(open('thermo.json'))
e_reactants = thermo['butadiene']['E'] + thermo['ethene']['E']   # E(butadiene) + E(ethene)

# columns of scan.csv: r (A), energy (Hartree), the two bond lengths (A)
scan = np.loadtxt('scan.csv', delimiter=',', skiprows=1)
r = scan[:, 0]
rel = (scan[:, 1] - e_reactants) * HARTREE_TO_KJ       # energy relative to the reactants in kJ/mol

print('   r (A)   energy relative to reactants (kJ/mol)')
for ri, ei in zip(r, rel):
    print(f'   {ri:.2f}    {ei:8.1f}')

plt.figure(figsize=(6, 4.2))
plt.plot(r, rel, 'o-', color='navy')
plt.axhline(0, color='0.6', linewidth=0.8)
plt.xticks(np.arange(1.5, 3.01, 0.1), rotation=60)     # a tick at every scan point, so you can read r
plt.xlabel(r'C$\cdots$C distance of the forming bonds r ($\AA$)')
plt.ylabel('Energy relative to reactants (kJ/mol)')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('scan.png', dpi=200)
plt.savefig('scan.pdf')
print('Wrote scan.png and scan.pdf')
