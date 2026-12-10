# o2_diffusion

NAMD simulations of **O2 dissolved in water and in pentane**, used to compute the **diffusion coefficient** from the **mean-squared displacement (MSD)**: MSD = 6 D t in three dimensions.

## Layout
| path | purpose |
|---|---|
| `o2-water/`, `o2-pentane/` | one folder per solvent |
| `*/eq.conf`, `*/prod.conf` | equilibration and production runs (2 fs time step; the production run saves the O2 position with Colvars every 50 steps) |
| `*/eq_long.conf`, `*/prod_long.conf` | one longer run instead of five short ones |
| `*/*_short.sh`, `*/*_long.sh` | Slurm job scripts. The short script runs 5 cycles of equilibration plus production and unwraps each trajectory |
| `*/colvar.tcl`, `*/rest.tcl` | Colvars: record the x, y, z position of O2; weak restraint during equilibration |
| `removePBC.py` | removes the periodic-boundary jumps from a trajectory (so a molecule that leaves the box keeps going) |
| `traj2diffusion.cpp` | computes the MSD from an unwrapped trajectory |
| `*/plot-traj.py` | plots the x-y paths of the five runs |
| `msd_plot.py` | plots MSD of both solvents, fits a line through the origin and prints D |

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
cd o2-water   && sbatch o2-water_short.sh   && cd ..
cd o2-pentane && sbatch o2-pentane_short.sh  && cd ..
```
This gives `prod_1.unwrap.colvars.traj` ... `prod_5.unwrap.colvars.traj` (columns: step, x, y, z) in each folder.

Compile the MSD program once, and compute the MSD of each run:
```bash
g++ traj2diffusion.cpp -o traj2diffusion -O2
./traj2diffusion -t o2-water/prod_1.unwrap.colvars.traj > o2-water/msd_1.txt
```
It prints one line per time lag: `lag MSD`. `msd_plot.py` expects `o2-water/water.txt` and `o2-pentane/pentane.txt` with **time in fs in column 1** and **MSD in Angstrom^2 in column 2**. The lag printed by `traj2diffusion` is a number of saved frames, so multiply it by the time between frames (50 steps x 2 fs = 100 fs) and average your five runs into one file per solvent.
```bash
python msd_plot.py            # prints D, writes msd.png and msd.pdf
(cd o2-water && python plot-traj.py)
(cd o2-pentane && python plot-traj.py)
```

## What to look at
- D of O2 in water and in pentane (in 1e-9 m^2/s). Which solvent is faster, and why?
- The MSD should be a straight line at long times. At short times it is ballistic; do not fit that part.
- Spread between the five runs: how large is the statistical error on D?
