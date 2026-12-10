# hairpin_folding

NAMD simulation of the folding of a **beta-hairpin peptide** from an unfolded structure, with a restraint on the centre of mass, followed by analysis of how compact it becomes and how much secondary structure forms.

## Files
| file | purpose |
|---|---|
| `fold.conf` | NAMD input: 300 K, 12 Angstrom cutoff, 5 fs time step, 50,000,000 steps (250 ns), frames saved every 5000 steps |
| `fold.sh` | Slurm job script (runs the supplied `namd2pace` program) |
| `namd2pace` | the NAMD executable used for this assignment (a Linux binary) |
| `colvar_com.tcl` | Colvars restraint holding the peptide's centre of mass near the origin |
| `hairpin_sim.psf`, `*.prm`, `prod_unfold.*`, `unfold-rest.pdb` | structure, parameters and starting coordinates |
| `analysis.tcl` | VMD script: for each frame writes time (ps), radius of gyration, hydrogen bonds, SASA, % helix, % sheet to `folding.dat` |
| `analysis-test.tcl` | shorter version of the analysis for testing |
| `plot.py` | plots `folding.dat` into `rgyr.png`, `hbonds.png`, `sasa.png`, `ss.png` |

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch fold.sh
vmd -dispdev text -e analysis.tcl      # after the run finishes
python plot.py
```

## What to look at
- Does the radius of gyration decrease, and do the hydrogen-bond and sheet content increase? When?
- Does the peptide reach the folded state and stay there? One trajectory cannot prove folding is reproducible; discuss what you would do next.
