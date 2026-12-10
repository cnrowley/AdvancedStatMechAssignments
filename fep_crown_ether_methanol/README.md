# fep_crown_ether_methanol

**Free energy perturbation (FEP)** with NAMD: the free energy of removing (decoupling) a molecule from solution, for 18-crown-6 and for methanol.

## Layout
| folder | system |
|---|---|
| `crown/` | 18-crown-6 |
| `meoh/` | methanol |

Each folder has the NAMD input `fep.conf`, the FEP driver script `fep.tcl` (by J. Henin; it steps lambda through the windows), `pert.fep` (marks the atoms that are perturbed in its B column), and a job script (`crown-fep.sh` or `meoh-fep.sh`).

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
cd crown && sbatch crown-fep.sh && cd ..
cd meoh  && sbatch meoh-fep.sh  && cd ..
```
The simulations write `.fepout` files (for example `charging.fepout`) that contain the energy differences for every lambda window.

## Analysis
Add up the free energy changes over all windows, forward (and backward if run) in each `.fepout` file. In VMD the **ParseFEP** plugin (Extensions - Analysis) does this with the Bennett acceptance ratio estimator and gives error bars.

## What to look at
- Free energy of each step (turning off electrostatics, then van der Waals), and the total.
- Compare the two molecules. Which is more strongly solvated, and which interactions dominate?
- Check the hysteresis between forward and backward runs: it tells you how converged the result is.
