# qm_interaction

Gaussian 16 calculations of **intermolecular interaction energies**: potential energy curves for four dimers, computed with counterpoise correction.

## Files
| file | purpose |
|---|---|
| `ar-dimer.gjf`, `co2-dimer.gjf`, `h2o-dimer.gjf`, `nacl.gjf` | dimers at MP2/aug-cc-pVTZ with `counterpoise=2`. The `ar-dimer` and `nacl` inputs scan the distance (`opt=modredundant`). |
| `co2.gjf`, `h2o.gjf` | the isolated monomers. `h2o.gjf` also asks for ChelpG charges (`pop=chelpg`). |
| `*.sh` | Slurm job scripts, one per input |
| `*.out` | Gaussian outputs that are already in this folder, so you can try the analysis straight away |
| `getpes.py` | pulls the distance and counterpoise-corrected energy out of a scan output into a csv file |

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch ar-dimer.sh
```

## Extracting a potential energy curve
```bash
python getpes.py ar-dimer.out ar-dimer.csv
```
The csv file has two columns: distance (Angstrom) and counterpoise-corrected energy (Hartree). Plot it with any tool you like (for example matplotlib) and find the minimum.

## What to look at
- Position and depth of the minimum for each dimer. Convert Hartree to kJ/mol (1 Eh = 2625.5 kJ/mol).
- Which interaction is strongest, and why (ionic, hydrogen-bonded, dispersion)?
- Compare the dipole and charges of the water monomer with what a force field would use.
