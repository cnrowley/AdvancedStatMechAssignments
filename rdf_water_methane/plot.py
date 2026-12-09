# plot.py
# Plots the radial distribution functions g(r) of water and methane together.
#
# Usage:  python plot.py        (writes rdf_water_methane.pdf and .png)

import numpy as np                     # numbers and file reading
import matplotlib.pyplot as plt        # plotting

# Each file has two columns: r (Angstrom) and g(r)
rdf_water = np.genfromtxt('tip4p/gofr.dat')
rdf_methane = np.genfromtxt('methane/gofr.dat')

# Print the water curve to the screen as a quick check
print(rdf_water[:, 0])                 # first column: r
print(rdf_water[:, 1])                 # second column: g(r)

ax = plt.axes()
plt.plot(rdf_water[:, 0], rdf_water[:, 1], '-r', label='water')      # red line
plt.plot(rdf_methane[:, 0], rdf_methane[:, 1], '-b', label='methane')  # blue line

ax.set(xlim=(0, 10), xlabel=r'r $(\AA)$', ylabel='g(r)')

# Save first: plt.show() can clear the figure before it is written to file
plt.savefig('rdf_water_methane.pdf')
plt.savefig('rdf_water_methane.png')
plt.show()
