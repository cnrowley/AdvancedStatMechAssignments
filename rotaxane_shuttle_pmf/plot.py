# plot.py
# Plots the two potentials of mean force (PMFs) for the rotaxane shuttle:
# the protonated and deprotonated forms on the same axes.
#
# Usage:  python plot.py        (writes rotaxane_shuttle_pmf.pdf and .png)

import numpy as np                     # numbers and file reading
import matplotlib.pyplot as plt        # plotting

# Each file has two columns: z (Angstrom) and the PMF (kcal/mol)
deprotonated_pmf = np.genfromtxt('deprotonated/pmf_deprotonated.pmf')
protonated_pmf = np.genfromtxt('protonated/pmf_protonated.pmf')

# Size and margins of the figure (3.25 inches = one journal column)
ax = plt.axes()
fig = plt.gcf()
fig.set_size_inches(3.25, 3.25)
fig.subplots_adjust(bottom=0.15, left=0.15)

# column 0 is the x axis, column 1 is the y axis
# (the labels were swapped in an earlier version of this script)
plt.plot(protonated_pmf[:, 0], protonated_pmf[:, 1], '-r', label='protonated')
plt.plot(deprotonated_pmf[:, 0], deprotonated_pmf[:, 1], '-b', label='deprotonated')
plt.legend()

ax.set(ylim=(0, 15), xlabel=r'z $(\AA)$', ylabel='PMF (kcal/mol)')

# Save first: plt.show() can clear the figure before it is written to file
plt.savefig('rotaxane_shuttle_pmf.pdf')
plt.savefig('rotaxane_shuttle_pmf.png')
plt.show()
