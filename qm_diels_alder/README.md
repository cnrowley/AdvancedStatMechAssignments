# qm_diels_alder

A transition-state study of the **Diels-Alder reaction of 1,3-butadiene with ethene** to give cyclohexene, with **ORCA 6.0.1** at PBE0-D3(BJ)/def2-SVP:

    CH2=CH-CH=CH2  +  CH2=CH2   ->   cyclohexene

It is a neutral reaction between two molecules (bimolecular) with a real barrier, so its reaction coordinate can be followed with a relaxed scan. The strategy is the same as in `qm_sn2`: scan, find the maximum yourself, optimise the transition state from it, and check it with frequencies.

## Steps (run in this order)
| step | input | job |
|---|---|---|
| 1 | `butadiene.inp`, `ethene.inp` | optimise the reactants and compute frequencies (`sbatch reactants.sh`) |
| 2 | `cyclohexene.inp` | optimise the product and compute frequencies (`sbatch products.sh`) |
| 3 | `scan.inp` | relaxed scan: both forming C-C bonds are moved together from 3.0 to 1.5 Angstrom in 16 points, everything else is optimised (`sbatch scan.sh`) |
| 4 | `plot_scan.py` | **you** plot the scan, find its highest point and copy that structure: `cp scan.NNN.xyz tsinitial.xyz` |
| 5 | `tsopt.inp` | optimise the transition state (`Optts`) and compute frequencies (`sbatch tsopt.sh`) |
| 6 | `summary.py` | barrier and reaction energy (electronic, with zero-point energy, enthalpy and Gibbs energy) |

Steps 1 to 3 are independent: submit them together.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch reactants.sh
sbatch products.sh
sbatch scan.sh
```
When the scan has finished, plot it and find the highest point:
```bash
module load StdEnv/2023 python/3.11 scipy-stack/2023b
python plot_scan.py                  # prints a table of points, writes scan.png and scan.pdf
```
Download `scan.png`, look at the curve and write on it where the reactants, the approximate transition state and the products are. Read the point number NNN of the highest point from the printed table, then:
```bash
cp scan.NNN.xyz tsinitial.xyz        # for example scan.009.xyz
sbatch tsopt.sh
```
Open `tsopt.out`. Check that it says `THE OPTIMIZATION HAS CONVERGED` and that the final list of vibrational frequencies has **exactly one imaginary (negative) frequency**. Then:
```bash
python summary.py
```

## The image of the transition state
Make the animation of the imaginary mode, download the xyz file, open it in VMD, change the representation to CPK and save an image `ts.png`:
```bash
module purge
module load StdEnv/2023 gcc/12.3 openmpi/4.1.5
module load orca/6.0.1
$EBROOTORCA/orca_pltvib tsopt.hess 6
```
In VMD, measure the two forming C-C bonds (Mouse > Label > Bonds) and write them on the printout.

## What to look at
- **The scan.** Where is the maximum? Why do we move both bonds together (`Simul_Scan true`), and what would happen if we scanned only one? How does the optimised transition state differ from the point you chose?
- **The transition state.** The lengths of the two forming bonds (are they equal? how do they compare with a normal C-C bond, 1.54 Angstrom?) and the one imaginary frequency. What motion does it describe?
- **The barrier and reaction energy** in kJ/mol from `python summary.py`, with and without zero-point energy, enthalpy and Gibbs energy. Why is the Gibbs-energy barrier of a bimolecular reaction much larger than the electronic barrier? Estimate the rate constant with the Eyring equation.

## Notes
- All jobs use 4 cores. The times in the `.sh` files are estimates: raise `--time` if a job is stopped.
- The scan keeps the reactant complex planar-stacked, so the scan starts from a hand-built geometry of s-cis butadiene with ethene 2.9 Angstrom above it.
- Atom numbers in `scan.inp` start at 0: atoms 0 and 3 are the end carbons of butadiene, atoms 10 and 11 the carbons of ethene.
