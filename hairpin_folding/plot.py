# plot.py
# Plots the quantities measured along the hairpin folding trajectory by
# analysis.tcl (it wrote folding.dat). Four figures are made:
#   rgyr.png   radius of gyration (how compact the peptide is)
#   hbonds.png number of hydrogen bonds
#   sasa.png   solvent-accessible surface area
#   ss.png     percent helix and percent beta sheet
#
# Usage:  python plot.py        (run in this directory)

import numpy as np                     # reading numbers from the file
import matplotlib
matplotlib.use('Agg')                  # draw to files only (works on the cluster, no window needed)
import matplotlib.pyplot as plt

# folding.dat has one row per frame and these columns:
#   time, radius of gyration, hydrogen bonds, SASA, % helix, % sheet
data = np.genfromtxt('folding.dat')
time = data[:, 0]                      # column 0 is the time


# Draw one figure: y values against time, with labelled axes, saved as a PNG
def make_plot(filename, ylabel, series):
    # series is a list of (column number, legend label) pairs
    plt.figure(figsize=(5, 3.5))
    for column, label in series:
        plt.plot(time, data[:, column], '.', markersize=3, label=label)
    plt.xlabel('Time')
    plt.ylabel(ylabel)
    plt.grid(True)
    if len(series) > 1:
        plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=200)
    plt.close()


make_plot('rgyr.png', r'Radius of gyration ($\AA$)', [(1, 'Rg')])
make_plot('hbonds.png', 'Number of hydrogen bonds', [(2, 'H-bonds')])
make_plot('sasa.png', r'Solvent accessible surface area ($\AA^2$)', [(3, 'SASA')])
make_plot('ss.png', 'Percent secondary structure (%)', [(4, 'Helix'), (5, 'Sheet')])
print('Wrote rgyr.png, hbonds.png, sasa.png, ss.png')
