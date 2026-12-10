# rdf_water_methane

NAMD molecular dynamics of **liquid TIP4P water** and of **liquid methane**, then the **radial distribution function g(r)** of each.

## Files
| path | purpose |
|---|---|
| `tip4p/tip4p-fb.conf`, `tip4p/tip4p.conf` | NAMD inputs for water (TIP4P-FB and TIP4P models) |
| `tip4p/tip4p.sh` | Slurm job script for water |
| `methane/methane.conf`, `methane/methane.sh` | input and job script for methane |
| `*/gofr.tcl` | VMD script that computes g(r) from the trajectory and writes `gofr.dat` |
| `namd2csv.py` | converts the `ENERGY:` lines of a NAMD log into a csv table (to check temperature, density/volume and energy) |
| `plot.py` | plots both g(r) curves together |

The simulations use a 20 Angstrom cubic periodic box, PME electrostatics, 12 Angstrom cutoff, 2 fs time step with rigid bonds, and 1,000,000 steps.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
cd tip4p   && sbatch tip4p.sh     && cd ..
cd methane && sbatch methane.sh   && cd ..
```
Then compute g(r) in each folder (VMD, no window needed):
```bash
cd tip4p && vmd -dispdev text -e gofr.tcl && cd ..
cd methane && vmd -dispdev text -e gofr.tcl && cd ..
python plot.py            # writes rdf_water_methane.png and .pdf
```
On the cluster you may need `module load vmd` first. In `methane/gofr.tcl`, set `firstframe` to skip the equilibration part.

## What to look at
- Position and height of the first peak and first minimum of each g(r). Integrate to get a coordination number (the third column of `gofr.dat`).
- Why does water show a sharp first peak at about 2.8 Angstrom while methane does not? Think about hydrogen bonding and hydrophobic interactions.
- Use `namd2csv.py` on the log files to check that the run was equilibrated (stable temperature and volume).
