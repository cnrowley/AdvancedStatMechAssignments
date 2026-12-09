# plot_pmf.py
# Plots the free energy profile (potential of mean force) of methanol against its
# height z above the water slab, from the output of the WHAM program (wham.out).
#
# wham.out has comment lines starting with '#', then one row per bin whose first
# two columns are z (Angstrom) and the free energy (kcal/mol). Bins that no
# window sampled have an infinite free energy; they are left out of the plot.
# The curve is shifted so that its highest-z point (bulk vapour side) is zero.
#
# Usage:  python plot_pmf.py        (writes pmf.png and pmf.pdf)

import numpy as np
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster)
import matplotlib.pyplot as plt

data = np.genfromtxt('wham.out', comments='#')
z = data[:, 0]                         # column 1: z (Angstrom)
free = data[:, 1]                      # column 2: free energy (kcal/mol)

good = np.isfinite(free)               # drop bins with no data (inf or nan)
z, free = z[good], free[good]
free = free - free[np.argmax(z)]       # zero of energy at the largest z

plt.figure(figsize=(4.5, 3.5))
plt.plot(z, free, '-b')
plt.xlabel(r'z ($\AA$)')
plt.ylabel('Free energy (kcal/mol)')
plt.grid(True)
plt.tight_layout()
plt.savefig('pmf.png', dpi=200)
plt.savefig('pmf.pdf')
print('Wrote pmf.png and pmf.pdf')
