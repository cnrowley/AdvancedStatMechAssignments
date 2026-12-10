# umbrella_methanol_interface

**Umbrella sampling and WHAM** for the free energy profile of a methanol molecule crossing the interface of a slab of TIP4P water. The reaction coordinate is the height z of methanol above the slab centre.

## Workflow (run in this order)
| step | command | what it does |
|---|---|---|
| 1 | `sbatch targeted.sh` | targeted MD: pulls methanol from z = 35 A to z = 0 A (`target-35-to-0.tcl`) and writes `methanol-interface-35-0.dcd` |
| 2 | `vmd -dispdev text -e splitframes.tcl` | cuts the trajectory into `window_0.pdb` ... `window_34.pdb`, the starting structures |
| 3 | `python makewindows.py` | makes folders `window_0` ... `window_34`, writes each restraint (centre at z = 34 - window number), and submits equilibration plus production (600,000 steps) for each window |
| 4 | `python writewham.py` | converts each window's output into a file `z/z_<i>` |
| 5 | `python printwham.py` | writes `wham.inp` (data file, window centre, force constant for each window) |
| 6 | `sbatch wham.sh` | runs the included `wham` program to combine the windows into the free energy profile |
| 7 | `python plot_pmf.py` | plots `wham.out` as the free energy profile (`pmf.png`) |

The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.

## What to look at
- Plot the histogram of z for every window. Neighbouring windows must overlap, otherwise WHAM is unreliable.
- Is the free energy of methanol lower at the interface or in bulk water? What does the profile say about methanol's surface activity?
- Which window spacing and force constant would you change if the overlap is poor?

Note: `makewindows.py` calls `sbatch` itself, so run it on the login node, once.
