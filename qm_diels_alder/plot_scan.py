# plot_scan.py
# Plots the energy along the reaction coordinate of the Diels-Alder reaction,
# from the scan made by diels_alder.py (stored in da_results.json).
#
# The reaction coordinate r is the length of the two forming C-C bonds, which
# are kept equal. The energy is given relative to the separated reactants
# (butadiene + ethene), so the highest point is the barrier and the right-hand
# end approaches the (negative) reaction energy.
#
# Usage:  python plot_scan.py        (writes scan.png and scan.pdf)

import json
import numpy as np
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster)
import matplotlib.pyplot as plt

HARTREE_TO_KJ = 2625.4996              # 1 Hartree in kJ/mol

data = json.load(open('da_results.json'))
e_reactants = data['thermo']['butadiene']['E'] + data['thermo']['ethene']['E']   # E(butadiene) + E(ethene)

# One point per scan geometry: r in Angstrom, energy relative to the reactants in kJ/mol
r = np.array([p['r'] for p in data['scan']])
rel = np.array([(p['E'] - e_reactants) * HARTREE_TO_KJ for p in data['scan']])

plt.figure(figsize=(5, 3.8))
plt.plot(r, rel, 'o-', color='navy')
top = np.argmax(rel)                   # the highest point of the scan is the transition state region
plt.plot(r[top], rel[top], '*', color='firebrick', markersize=14, label='highest point (TS region)')
plt.axhline(0, color='0.6', linewidth=0.8)
plt.xlabel(r'C$\cdots$C distance of the forming bonds r ($\AA$)')
plt.ylabel('Energy relative to reactants (kJ/mol)')
plt.legend(frameon=False)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('scan.png', dpi=200)
plt.savefig('scan.pdf')
print('Wrote scan.png and scan.pdf')
