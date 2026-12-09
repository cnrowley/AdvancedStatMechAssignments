# qm_diels_alder

A transition-state study of the **Diels-Alder reaction of 1,3-butadiene with ethene** to give cyclohexene:

    CH2=CH-CH=CH2  +  CH2=CH2   ->   cyclohexene

It is a neutral reaction between two molecules (bimolecular) with a real barrier, so its reaction coordinate can be followed with a scan. It is done with the Python package **PySCF** (not Gaussian or ORCA).

The calculation is split into **five steps**. Each step is a Python script with a Slurm job script of the same name. Read the Python script before you submit it: the comments explain what it does. Steps 1 and 2 are independent, so submit them together.

## Files
| file | purpose |
|---|---|
| `install_env.sh` | run once on the login node: creates the Python environment `~/pyscfenv` |
| `load_env.sh` | loaded by every job script (modules and environment) |
| `common.py` | helper functions used by all the steps (read it once; you do not run it) |
| `01_optimise.py` `.sh` | optimise butadiene, ethene and cyclohexene; frequencies and thermochemistry |
| `02_scan.py` `.sh` | relaxed scan of the reaction coordinate: both forming C-C bonds held at the same r |
| `plot_scan.py` | **you** plot the scan and find its highest point |
| `03_ts_optimise.py` `.sh` | transition-state optimisation starting from **your** highest point; must give exactly one imaginary frequency |
| `04_check_ts.py` `.sh` | pushes the transition state both ways along its imaginary mode and optimises: does it reach cyclohexene? |
| `05_single_points.py` `.sh` | energies with other methods and basis sets (DFT, HF, MP2, CCSD(T)) |
| `summary.py` | barrier and reaction energy of every method, and the thermochemistry |
| `draw_molecule.py` | makes a picture of a structure from an `.xyz` file |

## How to run
Edit the `--account` line in each `.sh` file to your own allocation. The times and memory in them are estimates: raise `--time` or `--mem` if a job is stopped.

```bash
bash install_env.sh                          # once, on the login node (needs internet)

sbatch 01_optimise.sh                        # step 1: about 10 minutes
sbatch 02_scan.sh                            # step 2: about an hour. Output: scan/ and scan.csv
squeue -u $USER                              # is it still running? Progress is in the .log files
```

**Find the transition state guess (on the cluster, after steps 1 and 2 have finished):**
```bash
module load StdEnv/2023 python/3.11 scipy-stack/2023b
python plot_scan.py                          # writes scan.png and scan.pdf, and prints the values
```
Download `scan.png` (see below), look at the curve, and read off the value of r at its **highest point**. The geometry at that point is the file `scan/scan_rX.XX.xyz` with that r. (The files are named by r: for r = 2.30 it is `scan/scan_r2.30.xyz`.)

**Continue with your highest point:**
```bash
sbatch 03_ts_optimise.sh scan/scan_rX.XX.xyz     # step 3: use YOUR file. Check 03_ts_optimise.log:
                                                 #   it must report exactly one imaginary frequency
sbatch 04_check_ts.sh                            # step 4: needs step 3
sbatch 05_single_points.sh                       # step 5: needs steps 1 and 3 (it takes hours: CCSD(T))
python summary.py                                # when everything is done
```
If step 3 reports a number of imaginary frequencies other than one, it stops without writing the transition state. Check that you chose the highest point of the scan and submit it again.

## Download your results and make the image of the transition state
Run these on **your own computer**, not on the cluster (replace `USER` with your Alliance username, and the path with where the directory is on Nibi):
```bash
mkdir -p qm_diels_alder && cd qm_diels_alder
rsync -avz USER@nibi.alliancecan.ca:AdvancedStatMechAssignments/qm_diels_alder/ ./ --exclude='*.log' --exclude='__pycache__'
```
Then make the picture (needs Python with numpy and matplotlib), or open `geometries/ts.xyz` in a molecule viewer such as Avogadro, VMD, PyMOL or Jmol:
```bash
python draw_molecule.py geometries/ts.xyz ts.png --forming
python draw_molecule.py geometries/ts.xyz ts_side.png --forming --view 0 0     # another angle
```
`ts.png` shows the transition state with the two forming C-C bonds as dashed lines and their lengths. In a viewer, open `ts_mode.xyz` to see the animation of the imaginary vibration. You can also do the same for `geometries/butadiene.xyz` and `cyclohexene.xyz` to compare (without `--forming`).

Alternatively you can make the images on the cluster, where `python draw_molecule.py ...` works too, and download only the `.png` files.

## What to look at
- **The scan.** Where is the maximum? Why do we hold both bonds at the same distance, and what would happen if we scanned only one? How does the optimised transition state (step 3) differ from the point you chose?
- **The transition state.** Its geometry (the lengths of the two forming bonds, and are they equal?) in your picture, and the one imaginary frequency. What motion does it describe? Does it lead to cyclohexene (step 4)?
- **The barrier and reaction energy** from each method (`python summary.py`), in kJ/mol. CCSD(T) is the reference: how far is each DFT functional from it? What does the D3 dispersion correction do to the barrier? Compare Hartree-Fock and MP2.
- **Basis set convergence.** Compare def2-SVP, TZVP and QZVP with the same method. Which quantity is more sensitive to the basis set, the barrier or the reaction energy?
- **From energy to a rate.** Use the thermochemistry (`summary.py`) to get the free energy barrier. Why is the free-energy barrier of a bimolecular reaction much larger than its electronic barrier? Estimate the rate constant with the Eyring equation.

## Notes
- Geometries and frequencies use PBE0-D3(BJ)/def2-SVP with density fitting, which makes the calculation fast. The CCSD(T) energies leave the carbon 1s orbitals out of the correlation treatment (frozen core).
- To repeat or add single points, edit the `JOBS` list in `05_single_points.py`. Entries already saved in `single_points.json` are skipped; name an entry on the command line to recompute it, for example `python 05_single_points.py mp2/def2-tzvp`.
- `install_env.sh` takes the packages from the Alliance's prebuilt packages. If pip reports that one cannot be found, tell your instructor rather than installing with `pip install --user`.
