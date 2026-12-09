# AdvancedStatMechAssignments
These input files and submission scripts are the basis for assignments in an advanced course in molecular simulation that uses molecular simulation to model condensed phase matter.

[Blog post on simulation assignments](https://teachphyschem.blogspot.com/2015/08/simulation-of-molecular-liquid-term.html)
[Blog post on diffusion assignment](https://teachphyschem.blogspot.com/2016/11/a-molecular-simulation-exercise-on.html)

## Printable report of figures and tables

`make_report.py` collects the main figures and tables from every assignment into one PDF (`report.pdf`, US Letter, one figure or table per page). Print it and use it to write your answers.

Every assignment lists exactly which figures and tables it should have. For each one the script runs the plotting script, checks that the result exists and is readable, and checks that it is not older than the data it was made from. **Nothing is skipped silently:**

- **Page 2 is a checklist** of every item: green = OK, yellow = out-of-date figure, orange = table with some results missing, red = missing.
- A missing item gets its own page in the PDF with a large red **MISSING**, what went wrong (for example the error from the plotting script) and how to fix it, so the page numbers do not shift and a gap cannot go unnoticed.
- The same warnings are printed on screen and appear in `make_report.log`. The front page says how many items are missing.
- A few items cannot be made by a script (the free energies for `fep_crown_ether_methanol`, which you read with VMD ParseFEP). They always appear as red pages as a reminder to do them by hand.

Fix the red and orange items, then run it again. `python make_report.py --strict` exits with an error if anything is missing, which is handy in a script.

### 1. Generate it on the cluster

Only numpy and matplotlib are needed; they come with the `scipy-stack` module. Log in and go to the folder with the assignments:

```bash
cd ~/AdvancedStatMechAssignments          # or wherever you copied it
sbatch make_report.sh                     # edit the --account line first: use your own allocation
```

It takes under a minute. Check that it finished and look at what was skipped:

```bash
squeue -u $USER                           # empty = finished
cat make_report.log
ls -l report.pdf
```

To report on only some assignments, or to see the names, run it directly (small enough for a login node):

```bash
module load StdEnv/2023 python/3.11 scipy-stack/2023b
python make_report.py --list
python make_report.py o2_diffusion rdf_water_methane
```

### 2. Download it

Run this **on your own computer** (not on the cluster), replacing `username`, the cluster name and the path:

```bash
scp username@nibi.alliancecan.ca:AdvancedStatMechAssignments/report.pdf .
```

Windows users can use the same command in PowerShell, or a program such as WinSCP or MobaXterm (drag `report.pdf` from the right-hand panel to your computer). On the Alliance web portal you can also use the file browser (Open OnDemand / JupyterHub) and click the download button next to `report.pdf`. Globus also works if you already have it set up.

### What is in the report

| assignment | figures | tables |
|---|---|---|
| `rdf_water_methane` | g(r) of water and methane | position and height of the first peak |
| `dipeptide_phi_psi` | φ-ψ maps (Ala, Gly, Pro) | |
| `umbrella_methanol_interface` | free energy profile of methanol (WHAM) | |
| `hairpin_folding` | R<sub>g</sub>, H-bonds, SASA, secondary structure | |
| `martini_popc_membrane` | density profiles | |
| `o2_diffusion` | O₂ paths in water and pentane | MSD slope and D |
| `rotaxane_shuttle_pmf` | PMFs, protonated and deprotonated | |
| `chignolin_folding_amber` | six time series | |
| `monte_carlo` | energy against step | |
| `ml_melting_point` | true vs predicted melting point | MAE, MSE, R² for each model |
| `ml_classifier` | | accuracy, precision, recall, F1 for each model |
| `qm_*`, `metal_carbonyls` | | final energies from every output file |

## Python packages on the cluster

Nothing to install. Each job script that needs extra Python packages (scikit-learn, MDTraj, PySCF) starts with `source ../job_env.sh <packages>`, which loads the cluster modules and builds a small temporary environment from the Alliance's prebuilt packages inside the job (no internet needed, nothing left in your home directory). Do not use `pip install --user`: packages in `~/.local` can clash with the cluster's numpy and give errors such as `numpy.dtype size changed`.

## Running jobs on the cluster

Every `.sh` file is a **Slurm job script**. Submit it with `sbatch`, never with `bash`:

```bash
sbatch diala.sh          # correct: runs on a compute node
bash diala.sh            # wrong: runs on the login node, which is shared and not allowed for real calculations
squeue -u $USER          # list your jobs
scancel <jobid>          # cancel one
```

The messages about modules being "reloaded" or "not unloaded" when a script starts are normal; they are not errors. Check the job's output file (`std.out`, or the file named in `--output`) for real problems.

NAMD jobs load `StdEnv/2023 intel/2023.2.1 namd-multicore/2.14`. If a module is not found on your cluster, find the right combination with `module spider namd-multicore/2.14`. Amber (`chignolin_folding_amber/folding.sh`) uses older modules; check it with `module spider amber` before submitting.

## Directories

| directory | contents |
|---|---|
| `qm_counterpoise_gaussian` | Gaussian counterpoise calculations: ethyne dimer (MP2/aug-cc-pVTZ) and Zn dimer (MP2/def2-TZVP) |
| `rdf_water_methane` | NAMD: radial distribution functions of TIP4P water and methane |
| `dipeptide_phi_psi` | NAMD + colvars: φ/ψ free energy surfaces of Ala, Gly and Pro dipeptides |
| `hairpin_folding` | NAMD: folding of a β-hairpin peptide with a colvars restraint |
| `fep_crown_ether_methanol` | NAMD: free-energy perturbation of 18-crown-6 and of methanol in methanol |
| `umbrella_methanol_interface` | NAMD: umbrella sampling and WHAM of methanol at the water interface |
| `martini_popc_membrane` | NAMD: Martini POPC bilayer, density profiles |
| `o2_diffusion` | NAMD: O₂ in water and in pentane, mean-squared displacement and diffusion |
| `rotaxane_shuttle_pmf` | NAMD + colvars: PMF of a macrocycle along an axle, protonated vs deprotonated |
| `chignolin_folding_amber` | Amber (hydrogen-mass repartitioning): folding of chignolin (CLN025), fraction of native contacts |
| `qm_interaction`, `qm_interaction_orca` | Gaussian and ORCA interaction energies (Ar, CO₂, water, NaCl) |
| `qm_sn2` | ORCA: F⁻ + CH₃Cl scan, TS, IRC |
| `qm_diels_alder` | PySCF: Diels-Alder reaction of butadiene with ethene: transition state, reaction-coordinate scan, method and basis-set benchmark, free energy barrier |
| `qm_thermochem` | thermochemistry with HF, MP2, PBE, PBE0 |
| `metal_carbonyls` | ORCA: HOMO energies of M(CO)ₙ |
| `monte_carlo`, `ml_classifier`, `ml_melting_point`, `termproject` | Monte Carlo, machine-learning and term-project material |
