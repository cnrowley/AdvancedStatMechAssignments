# monte_carlo

A short C++ program that runs a **Metropolis Monte Carlo** simulation of liquid **argon** (a Lennard-Jones fluid) and analysis scripts for the energy and the radial distribution function.

## Files
| file | purpose |
|---|---|
| `mc.cpp` | the Monte Carlo program (read the comments at the top: they explain the algorithm) |
| `mc.sh` | Slurm job script (runs `./mc.x`) |
| `energy_plot.py` | plots energy against step from `energy.dat` |
| `rdf.py` | computes and plots g(r) from `trajectory.xyz` |

Defaults: 512 atoms, density 0.0210351 atoms/A^3, T = 87.3 K, epsilon = 0.997 kJ/mol, sigma = 3.4 A, 1,000,000 steps, maximum move 0.3 A. Put your student number in `randseed` in `mc.cpp`.

## How to run
```bash
g++ mc.cpp -o mc.x -O2           # compile once
sbatch mc.sh                      # edit the --account line first
```
Options can override the defaults: `-N` atoms, `-r` density, `-T` temperature, `-e` epsilon, `-s` sigma, `-M` steps, `-k` save interval (for example `./mc.x -T 100 -M 500000`). The run writes `energy.dat` and `trajectory.xyz`.

Analysis (`rdf.py` needs MDAnalysis: run `bash ../chignolin_folding_amber/install.sh` once, then `source ~/md_env/bin/activate` after loading `StdEnv/2023 python/3.11 scipy-stack/2023b`):
```bash
python energy_plot.py                         # writes energy_plot.png
python rdf.py trajectory.xyz 20.0 100 rdf.png   # xyz file, box length (A), frames to skip, output
```
The box length is printed at the start of the run as `cell_length`. Use it for the second argument of `rdf.py`.

## What to look at
- How many steps does the energy take to level off? Discard those as equilibration.
- The acceptance ratio printed at the end. If it is very low, reduce the step size.
- The position of the first peak of g(r) (about sigma x 1.1) and the coordination number. Does it look like a liquid?
