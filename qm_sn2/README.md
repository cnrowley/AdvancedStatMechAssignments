# qm_sn2

The SN2 reaction of fluoride with chloromethane, studied with **ORCA 6.0.1** at PBE0/def2-TZVP: reactants, products, a relaxed scan along the reaction coordinate, the transition state, and the intrinsic reaction coordinate (IRC).

## Steps (run in this order)
| step | input | job |
|---|---|---|
| 1 | `reactants.inp` | optimise the reactant complex |
| 2 | `products.inp` | optimise the product complex |
| 3 | `scan.inp` | relaxed scan: distance between atoms 0 and 5 from 2.5 to 1.2 Angstrom in 27 steps. Then run `python plot_scan.py` (after `module load StdEnv/2023 python/3.11 scipy-stack/2023b`), find the highest point, and copy its structure: `cp scan.NNN.xyz tsinitial.xyz` |
| 4 | `tsopt.inp` | optimise the transition state (`Optts`) and compute frequencies |
| 5 | `irc.inp` | follow the reaction path from the transition state |

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch reactants.sh
sbatch products.sh
sbatch scan.sh
sbatch tsopt.sh
```
There is no `irc.sh`: copy `tsopt.sh`, change the input and output names to `irc`, and submit it **after** `tsopt` has finished (the IRC starts from the transition state geometry).

## What to look at
- Energy profile from the scan: where is the maximum, and how does it compare with the optimised transition state?
- The transition state must have **exactly one imaginary frequency**. Check the frequency section of `tsopt.out`.
- Reaction energy and barrier height in kJ/mol. Is this a gas-phase barrier realistic for an ion-molecule reaction?
