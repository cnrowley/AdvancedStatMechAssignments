# AdvancedStatMechAssignments
These input files and submission scripts are the basis for assignments in an advanced course in molecular simulation that uses molecular simulation to model condensed phase matter.

[Blog post on simulation assignments](https://teachphyschem.blogspot.com/2015/08/simulation-of-molecular-liquid-term.html)
[Blog post on diffusion assignment](https://teachphyschem.blogspot.com/2016/11/a-molecular-simulation-exercise-on.html)

## Checking your work and printing your report

Each assignment has its own script. It checks that your work is complete and makes a PDF to print and bring to the midterm.

| assignment | script | PDF it makes |
|---|---|---|
| 1. Electronic structure | `assignment1_report.py` | `assignment1_report.pdf` |
| 2. Intermolecular forces | `assignment2_report.py` | `assignment2_report.pdf` |
| 3. Monte Carlo and molecular dynamics | `assignment3_report.py` | `assignment3_report.pdf` |
| 4. Machine learning | `assignment4_report.py` | `assignment4_report.pdf` |

On the cluster (it takes a few seconds):

```bash
cd ~/AdvancedStatMechAssignments
module load StdEnv/2023 python/3.11 scipy-stack/2023b
python assignment1_report.py
```

It lists every item as `DONE`, `NOT DONE`, `OUT OF DATE` or `FILL IN BY HAND`, and says what to do about anything unfinished. When it says `COMPLETE`, download the PDF with your SFTP client, print it one-sided, and fill in the tables by hand with the values you read from your output files.

Pictures you make on your own computer (Colab plots, VMD screenshots) must be uploaded to the cluster first; the script tells you the file name and folder it expects.

(`report_pages.py` holds the page-drawing code shared by the four scripts; you do not run it.)

## Python packages on the cluster

Nothing to install. Each job script that needs extra Python packages (scikit-learn, MDTraj, MDAnalysis) starts with `source ../job_env.sh <packages>`, which loads the cluster modules and builds a small temporary environment from the Alliance's prebuilt packages inside the job (no internet needed, nothing left in your home directory). Do not use `pip install --user`: packages in `~/.local` can clash with the cluster's numpy and give errors such as `numpy.dtype size changed`.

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
| `qm_diels_alder` | ORCA: Diels-Alder reaction of butadiene with ethene: relaxed scan of the two forming bonds, transition state (Optts), frequencies, barrier |
| `qm_thermochem` | thermochemistry with HF, MP2, PBE, PBE0 |
| `metal_carbonyls` | ORCA: HOMO energies of M(CO)ₙ |
| `monte_carlo`, `ml_classifier`, `ml_melting_point`, `termproject` | Monte Carlo, machine-learning and term-project material |
