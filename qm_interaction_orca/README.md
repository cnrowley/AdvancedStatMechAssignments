# qm_interaction_orca

The same kind of interaction-energy calculations as `qm_interaction`, but with **ORCA 6.0.1** instead of Gaussian.

## Files
`ar.inp`, `co2.inp`, `co2_monomer.inp`, `h2o_dimer.inp`, `h2o_monomer.inp`, `nacl.inp` are ORCA inputs (MP2 with aug-cc-pVTZ, geometry optimisation). `qm_interaction.sh` runs all six one after another.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch qm_interaction.sh
```
Each calculation writes `<name>.out`. The final energy is on the line `FINAL SINGLE POINT ENERGY`.

## What to look at
- Binding energy of a dimer = E(dimer) - 2 E(monomer), for water and CO2. Convert Hartree to kJ/mol.
- ORCA does not apply a counterpoise correction here. Compare with your Gaussian results and discuss the difference.
