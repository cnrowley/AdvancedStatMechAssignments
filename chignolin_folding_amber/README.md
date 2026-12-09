# chignolin_folding_amber

A 500 ns **Amber** simulation of the 10-residue mini-protein **chignolin (CLN025)** in water, using **hydrogen-mass repartitioning** (4 fs time step) on a GPU, with analysis of folding.

## Files
| file | purpose |
|---|---|
| `protein_hmr.prmtop`, `inpcrd`, `restrt.eq` | topology and coordinates (hydrogen masses repartitioned), equilibrated restart |
| `md-nvt.in` | Amber input: 300 K, Langevin thermostat, 125,000,000 steps of 4 fs, frame every 25,000 steps (100 ps) |
| `folding.sh` | Slurm job script (`pmemd.cuda`, needs a GPU) |
| `exptl.pdb`, `2rvd.pdb` | the experimental NMR structure (PDB 2RVD), the folded reference |
| `analysis.py`, `analysis.sh` | MDTraj analysis, writes `mdtraj.txt` |
| `install.sh` | run once on the login node: sets up the Python environment `~/simenv` (MDTraj, MDAnalysis, scikit-learn) by running `../install_python_env.sh` |
| `traj.in`, `pout`, `analysis.tcl` | alternative analysis with cpptraj and VMD |
| `plot.py` | plots the analysis |

## How to run
Edit the `--account` line in each `.sh` file to your own allocation before submitting. The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
bash install.sh                 # once, on the login node: sets up ~/simenv (needs internet, so not in a job)
sbatch folding.sh
sbatch analysis.sh              # after folding finishes; runs analysis.py in that environment
python plot.py                  # writes chignolin_folding_amber.png and .pdf
```

## What to look at (columns of `mdtraj.txt`: frame, H-bonds, SASA, native contacts, RMSD, beta fraction, Rg)
- RMSD to the NMR structure: does the peptide reach and keep a low value (folded)?
- Fraction of native contacts, beta content and radius of gyration. Do they agree with the RMSD about when it is folded?
- How many folding and unfolding events happen in 500 ns? Estimate the folded population and compare with experiment.
