# rotaxane_shuttle_pmf

NAMD simulations that compute the **potential of mean force (PMF)** for a macrocycle shuttling along the axle of a **rotaxane**, with the axle protonated and deprotonated. They use **adaptive biasing force (ABF)**.

## Layout
| path | purpose |
|---|---|
| `protonated/`, `deprotonated/` | one folder per protonation state: `pmf.conf` (NAMD input, 100,000,000 steps of 2 fs), `colvar.tcl` (ABF setup), job script |
| `deprotonated/eq_rest.*` | equilibrated restart files for the deprotonated run |
| `plot.py` | plots both PMFs together |

The reaction coordinate zPos is the position of the ring relative to a reference point on the axle, from -10 to 10 Angstrom.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
cd protonated   && sbatch protonated.sh   && cd ..
cd deprotonated && sbatch deprotonated.sh && cd ..
python plot.py       # writes rotaxane_shuttle_pmf.png and .pdf
```
NAMD writes the PMF files `protonated/pmf_protonated.pmf` and `deprotonated/pmf_deprotonated.pmf` (columns: z, PMF in kcal/mol), which `plot.py` reads.

## What to look at
- Where is the minimum of each PMF, and how does it move when the axle is protonated? Explain this physically (charge, hydrogen bonding).
- Barrier heights between the stations, in kcal/mol, and what they imply for how fast the ring shuttles.
- Is the PMF converged? Compare the first and second half of the run.
