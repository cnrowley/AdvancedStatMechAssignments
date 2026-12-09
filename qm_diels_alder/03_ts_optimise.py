# 03_ts_optimise.py
#
# Step 3: optimise the transition state (TS), starting from the highest point of
# the scan, and check it is a real TS.
#
# A transition state is a saddle point: an energy MAXIMUM along one direction (the
# reaction coordinate) and a minimum along all the others. In the frequency
# calculation this appears as exactly ONE imaginary frequency (printed as a
# negative number). The optimiser needs the second derivatives (the Hessian) at the
# first step, so that it knows which way is "uphill". That is what hessian='first' does.
#
# Usage:  python 03_ts_optimise.py scan/scan_r2.30.xyz      (use the file of YOUR highest point)
#   or:   sbatch 03_ts_optimise.sh scan/scan_r2.30.xyz
#
# Results:
#     geometries/ts.xyz     the transition state
#     ts_mode.xyz           an animation of the imaginary vibration (open it in a molecule viewer)
#     thermo.json           energy, frequencies, ZPE, H and G of the TS (entry "TS")

import sys
from common import *

if len(sys.argv) != 2:
    sys.exit('Give the starting geometry, for example:  python 03_ts_optimise.py scan/scan_r2.30.xyz')

guess = read_xyz(sys.argv[1])
print('starting guess', sys.argv[1], ': forming bonds', distance(guess, *BOND_A), distance(guess, *BOND_B), flush=True)

# Optimise to the saddle point
ts = optimize(dft_calculation(guess), transition=True, hessian='first', maxsteps=100)

# Frequencies: there must be exactly ONE imaginary frequency
result = frequencies(ts)
n_imaginary = sum(f < 0 for f in result['freq'])
print('lowest frequencies (cm-1):', [round(f, 1) for f in result['freq'][:4]], flush=True)
if n_imaginary != 1:
    sys.exit(f'FAILED: {n_imaginary} imaginary frequencies (need exactly 1). '
             'Choose the point at the maximum of the scan and try again.')

mode = np.array(result.pop('mode')).reshape(-1, 3)       # the atom motions of the imaginary vibration
rA, rB = distance(ts, *BOND_A), distance(ts, *BOND_B)
write_xyz(path('geometries', 'ts.xyz'), ts, f'transition state PBE0-D3(BJ)/def2-SVP  E = {result["E"]:.8f} Eh')
save_result('thermo.json', 'TS', result)
print(f'TS found: forming bonds {rA:.3f} and {rB:.3f} A, imaginary frequency {result["freq"][0]:.1f} cm-1', flush=True)

# An animation of the imaginary mode: the atoms move back and forth along it
coords = ts.atom_coords(unit='Angstrom')
amplitude = 0.5 / np.abs(mode).max()                     # the largest atom moves 0.5 A
with open(path('ts_mode.xyz'), 'w') as f:
    for step in range(20):
        shift = np.sin(2 * np.pi * step / 20) * amplitude * mode
        f.write(f'{ts.natm}\nimaginary mode, frame {step}\n')
        for i, (x, y, z) in enumerate(coords + shift):
            f.write(f'{ts.atom_symbol(i)} {x:.6f} {y:.6f} {z:.6f}\n')
print('done')
