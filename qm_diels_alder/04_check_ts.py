# 04_check_ts.py
#
# Step 4: does this transition state really connect the reactants and the product?
#
# Push every atom a little along the imaginary vibration, in each of the two
# directions, then optimise (run downhill). One direction should lead to
# cyclohexene (the two forming bonds shrink to about 1.5 A). The other should
# lead back toward the separated reactants (the bonds grow).
#
# Note: the product reached this way is the BOAT shape of cyclohexene (the shape the reaction
# forms), which is a little higher in energy than the relaxed half-chair of step 1.
#
# The downhill walk toward the reactants is slow and is stopped after 60 steps:
# look at the bond lengths, not at whether it "converged".
#
# Usage:  python 04_check_ts.py       (or: sbatch 04_check_ts.sh)
# Results: check/toward_product.xyz, check/toward_reactants.xyz and the printout (see the log)

from common import *

ts = read_xyz(path('geometries', 'ts.xyz'))
r_ts = 0.5 * (distance(ts, *BOND_A) + distance(ts, *BOND_B))
mode = np.array(frequencies(ts)['mode']).reshape(-1, 3)  # the imaginary vibration again
coords0 = ts.atom_coords(unit='Angstrom')
e_cyclohexene = load_results('thermo.json')['cyclohexene']['E']

for sign in (+1, -1):
    displaced = coords0 + sign * 0.2 * mode / np.abs(mode).max()   # largest atom moved by 0.2 A
    m = make_molecule('\n'.join(f'{ts.atom_symbol(i)} {x:.6f} {y:.6f} {z:.6f}'
                                for i, (x, y, z) in enumerate(displaced)))
    # which direction did we push? bonds shorter than the TS = toward the product
    toward_product = 0.5 * (distance(m, *BOND_A) + distance(m, *BOND_B)) < r_ts
    name = 'toward_product' if toward_product else 'toward_reactants'
    relaxed = optimise(m) if toward_product else optimize(dft_calculation(m), maxsteps=60)
    energy = float(dft_calculation(relaxed).kernel())
    write_xyz(path('check', name + '.xyz'), relaxed, f'{name}  E = {energy:.8f} Eh')
    print(f'{name}: forming bonds {distance(relaxed, *BOND_A):.3f} and {distance(relaxed, *BOND_B):.3f} A, '
          f'energy {energy:.8f} Hartree', flush=True)
    if toward_product:
        print(f'   cyclohexene energy {e_cyclohexene:.8f} Hartree (difference {(energy - e_cyclohexene) * HARTREE_TO_KJ:.2f} kJ/mol)', flush=True)

print('done')
