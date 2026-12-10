# martini_popc_membrane

A coarse-grained **Martini 2.2 POPC lipid bilayer** simulated with NAMD, and its **density profile** along the membrane normal (z).

## Files
| file | purpose |
|---|---|
| `md.conf` | NAMD input: 20 fs time step (coarse-grained), NPT at 1 atm, cutoff 12 Angstrom |
| `colvars.conf` | Colvars settings used by the run |
| `sub.sh`, `q6.sh` | Slurm job scripts for `md.conf` (the same job; `q6.sh` is the older name) |
| `martini*.par`, `martini*.prm` | Martini force field parameters |
| `dens.tcl` | VMD script that calls `density_profile` for headgroups, glycerol, ions, water and tails and writes `headgroup.txt`, `glycerol.txt`, `ion.txt`, `water.txt`, `tail.txt` |
| `density_profile.tcl` | the VMD density profile plugin (third-party code; no need to read it) |
| `plot.py` | plots the five density profiles |

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch sub.sh
vmd -dispdev text -e dens.tcl         # after the run finishes
python plot.py                        # writes martini_popc_membrane.png and .pdf
```
`dens.tcl` reads `step5_assembly.xplor_ext.psf` and the trajectory `system-npt-03.dcd`; make sure those files are in the folder.

## What to look at
- Thickness of the bilayer (distance between the two headgroup peaks) and the density in the hydrophobic core.
- Where do the ions sit relative to the headgroups?
- Why can a coarse-grained model use a 20 fs time step? What does it give up compared with an all-atom model?
