# msd_plot.py
# Plots the mean-squared displacement (MSD) of O2 in water and pentane and
# estimates the diffusion coefficient D from the slope.
#
# In three dimensions the MSD grows linearly with time:   MSD = 6 D t
# so a straight-line fit through the origin gives  D = slope / 6.
#
# Input : o2-water/water.txt and o2-pentane/pentane.txt, two columns each:
#         time (fs) and MSD (Angstrom^2)   (made by traj2diffusion)
# Output: msd.pdf and msd.png, and the fitted D printed on the screen
#
# Usage:  python msd_plot.py        (run in this directory)

import numpy as np
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster)
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(3.25, 3.25))

# (solvent name, data file, line colour)
for name, path, colour in [('water', 'o2-water/water.txt', 'red'),
                           ('pentane', 'o2-pentane/pentane.txt', 'blue')]:
    data = np.loadtxt(path)
    t = data[:, 0]                     # time in fs
    msd = data[:, 1]                   # MSD in Angstrom^2

    # Least-squares line through the origin: slope = sum(t*msd) / sum(t*t)
    slope = np.sum(t * msd) / np.sum(t * t)
    D = slope / 6.0                    # Angstrom^2 / fs
    # 1 Angstrom^2/fs = 1e-5 m^2/s = 1e4 x 1e-9 m^2/s
    print('%s: slope = %.3e A^2/fs, D = %.3e A^2/fs = %.2f x 1e-9 m^2/s' % (name, slope, D, D * 1e4))

    plt.plot(t / 1000, msd, '-', color=colour, label=name)   # time in ps (fs / 1000)

plt.xlabel('t (ps)')
plt.ylabel(r'MSD ($\AA^2$)')
plt.legend(frameon=False, loc='lower right')
plt.tight_layout()

# Save first: a script run without a window has nothing to show
plt.savefig('msd.pdf')
plt.savefig('msd.png', dpi=200)
