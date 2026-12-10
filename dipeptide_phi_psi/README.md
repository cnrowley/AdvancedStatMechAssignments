# dipeptide_phi_psi

NAMD simulations of three dipeptides in solution (**alanine**, **glycine**, **proline**) to map their backbone dihedral angles **phi** and **psi** (a Ramachandran plot).

## Files
| path | purpose |
|---|---|
| `diala/`, `digly/`, `dipro/` | one folder per dipeptide: NAMD input (`*.namd`), Colvars file (`colvar.tcl`) and job script (`*.sh`) |
| `par_all27_prot_lipid_na.inp` | CHARMM27 force field parameters |
| `plot.py` | phi-psi scatter plot with density contours |

Each run is 5,000,000 steps with a 2 fs time step (10 ns). `colvar.tcl` defines phi and psi from four atom numbers each and saves them every 100 steps into `<name>.colvars.traj`.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
cd diala && sbatch diala.sh && cd ..
cd digly && sbatch digly.sh && cd ..
cd dipro && sbatch dipro.sh && cd ..
```
Then plot (the file has columns: step, phi, psi):
```bash
python plot.py diala/diala.colvars.traj diala.png
python plot.py digly/digly.colvars.traj digly.png
python plot.py dipro/dipro.colvars.traj dipro.png
```

## What to look at
- Which regions of the phi-psi plane are populated for each dipeptide (alpha helix, beta sheet, polyproline II)?
- Why is glycine's map larger and more symmetric than alanine's? Why is proline's so restricted?
- Is 10 ns long enough to sample transitions between regions? How could you tell?
