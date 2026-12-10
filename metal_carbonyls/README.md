# metal_carbonyls

**ORCA 6.0.1** calculations (PBE/def2-TZVP, optimisation plus frequencies) of carbon monoxide and the hexacarbonyls M(CO)6 of Ti, V, Cr, Mn, Fe, Ru and Os. The aim is to relate the **HOMO energy** and the geometry to the metal.

## Files
`co.inp` and `ti-co6.inp`, `v-co6.inp`, `cr-co6.inp`, `mn-co6.inp`, `fe-co6.inp`, `ru-co6.inp`, `os-co6.inp` are the inputs. `metal_carbonyls.sh` runs them all in turn. `extra_homo_energy.py` prints the HOMO energy from each output.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch metal_carbonyls.sh
python extra_homo_energy.py       # after all jobs finish
```
The outputs are `co.out`, `ti-co6.out`, and so on (`extra_homo_energy.py` expects exactly these names).

## What to look at
- HOMO energy against position in the periodic table. Which complex is easiest to oxidise?
- C-O and M-C bond lengths in the optimised geometries, and the C-O stretching frequencies in the frequency section. How do they change from the free CO molecule?
- Charge and spin settings in the inputs: some of these hexacarbonyls are not closed-shell, so check the `*xyz` line of each input.
