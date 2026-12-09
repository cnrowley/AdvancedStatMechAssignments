# 02_scan.py
#
# Step 2: a relaxed scan along the reaction coordinate.
#
# The reaction coordinate is r, the length of the two C-C bonds that are forming
# (C0-C10 and C3-C11). We keep both at the SAME distance r and step r from 3.0 A
# (the reactants far apart) down to 1.5 A (almost cyclohexene). At every value of r,
# everything else in the molecule is optimised ("relaxed"). Each point starts from
# the geometry of the previous one, so the molecule changes smoothly.
#
# The highest point of this scan is close to the transition state.
# You will find it yourself (with plot_scan.py) and use it as the starting guess for step 3.
#
# Results:
#     scan/scan_r3.00.xyz, scan_r2.90.xyz, ...   the geometry at each point
#     scan.csv                                   r, energy (Hartree) and the two bond lengths
#
# Usage:  python 02_scan.py      (or: sbatch 02_scan.sh)

from common import *

r_values = np.round(np.arange(3.0, 1.49, -0.1), 2)       # 3.0, 2.9, ... 1.5 Angstrom

# Start from the hand-built reactant complex and put it at the first value of r
current = make_molecule(reactant_complex())

with open(path('scan.csv'), 'w') as csv:
    csv.write('r_A,energy_hartree,rA,rB\n')
    for r in r_values:
        current = constrained_optimisation(current, float(r))     # both bonds held at r
        energy = float(dft_calculation(current).kernel())
        rA, rB = distance(current, *BOND_A), distance(current, *BOND_B)
        write_xyz(path('scan', f'scan_r{r:.2f}.xyz'), current, f'scan point r = {r:.2f} A  E = {energy:.8f} Eh')
        csv.write(f'{r},{energy:.10f},{rA:.4f},{rB:.4f}\n')
        csv.flush()                                       # save at once, in case the job stops
        print(f'r = {r:.2f} A: energy {energy:.8f} Hartree (bonds {rA:.3f}, {rB:.3f})', flush=True)

print('done')
