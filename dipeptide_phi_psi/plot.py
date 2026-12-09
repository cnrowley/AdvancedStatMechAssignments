# plot.py
# Ramachandran-style plot: phi vs psi dihedral angles of a dipeptide, shown as
# red dots with contour lines marking the most populated regions.
#
# Usage:  python plot.py <phi_psi data file> <output figure file, e.g. diala.png>

import numpy as np
import matplotlib.pyplot as plt

from scipy.stats import gaussian_kde
import sys

# Smooth the scattered (phi, psi) points into a density map (kernel density estimate)
def density_estimation(m1, m2):
    X, Y = np.mgrid[-180:180:5, -180:180:5]      # a grid of angles every 5 degrees
    positions = np.vstack([X.ravel(), Y.ravel()])
    values = np.vstack([m1, m2])
    kernel = gaussian_kde(values)                # fit the smooth density to the data
    Z = np.reshape(kernel(positions).T, X.shape)
    return X, Y, Z

series = np.genfromtxt(sys.argv[1])   # columns: time, phi, psi (degrees)
X, Y, Z = density_estimation(series[:,1], series[:,2])
print(np.amax(Z))                     # highest density: helps choose the contour levels
fig, ax = plt.subplots()
# every saved frame is one red dot
ax.scatter(series[:,1], series[:,2], marker='.', s=1, color='red')
# contour lines of constant density
plt.contour(X, Y, Z, levels=[0.0001, 0.0002, 0.0003, 0.0004, 0.0005])
ax.set(xlim=(-180,180), ylim=(-180,180), xlabel=r'$\phi (^\circ)$', ylabel=r'$\psi (^\circ)$')

# Save first: plt.show() can clear the figure before it is written to file
plt.savefig(sys.argv[2])
plt.show()

