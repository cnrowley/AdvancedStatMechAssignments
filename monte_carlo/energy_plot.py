# energy_plot.py
# Plots the energy of the Monte Carlo simulation against the step number.
#
# Usage:  python energy_plot.py      (reads energy.dat, writes energy_plot.png)

import numpy as np
import matplotlib.pyplot as plt
# Figure style settings (font sizes, line widths, resolution) suitable for a publication.
# You can leave these alone.
plt.rcParams.update({
    "font.family": "DejaVu Sans",  # Use Helvetica or Arial
    "font.size": 10,         # Minimum 8, recommended 10 pt
    "axes.labelsize": 10,    # Axis labels size
    "axes.titlesize": 0,    # Title size
    "xtick.labelsize": 8,    # Tick labels size
    "ytick.labelsize": 8,
    "legend.fontsize": 8,    # Legend font size
    "lines.linewidth": 1,    # Line thickness
    "grid.linewidth": 0.5,   # Grid lines
    "axes.linewidth": 1,     # Axis line thickness
    "savefig.dpi": 600,      # High-resolution output
    "xtick.major.size": 5,   # Major tick size
    "xtick.minor.size": 2.5, # Minor tick size
    "ytick.major.size": 5,
    "ytick.minor.size": 2.5,
    "xtick.major.width": 0.8, # Major tick width
    "ytick.major.width": 0.8,
    "xtick.minor.width": 0.5, # Minor tick width
    "ytick.minor.width": 0.5,
    "legend.frameon": False, # No legend box
})

# Read the data: energy.dat has two columns, the step number and the energy
filename = 'energy.dat'
data = np.loadtxt(filename)

# Extract columns
x = data[:, 0]
y = data[:, 1]

# Create the plot
plt.step(x, y)
plt.xlabel('Step')
plt.ylabel(r'$\mathcal{V}$ (kJ/mol)')
# Save the plot to disk (before plt.show(), which can clear the figure)
plt.savefig('energy_plot.png')
plt.show()
# Everything below only prints a friendly message on the screen; it does not affect the plot.
# Message and decorations

message = '\t  . ༓   ༓   ༓  The PNG file has been saved.  ༓   ༓   ༓  .   \n\t\t\t Check working directory.'
decorations = [
    '\t\t\t︶꒦︶꒷︶︶꒷꒦︶︶︶꒷꒦‧ ︶˚・\n',
    '\t\t\tতততততততততততততততততততততততত\n',
    '\t\t\t✠ ——— ✠ ——— ✠ ——— ✠ ——— ✠\n'
]

# Color codes
GREEN = '\033[32m'
RESET = '\033[0m'

# Print the message with different decorations
print(f"{GREEN}{message}{RESET}")

for decoration in decorations:
    print(f"{GREEN}{decoration}{message}{RESET}")
