# qm_diels_alder

A complete transition-state study of the **Diels-Alder reaction of 1,3-butadiene with ethene** to give cyclohexene:

    CH2=CH-CH=CH2  +  CH2=CH2   ->   cyclohexene

It is a neutral reaction between two molecules (bimolecular) with a real barrier, so its reaction coordinate can be followed with a scan. It is done with the Python package **PySCF** (not Gaussian or ORCA), with density functional theory and wavefunction methods in the same script.

## Files
| file | purpose |
|---|---|
| `diels_alder.py` | the whole calculation, with comments for every step (read it from the top) |
| `diels_alder.sh` | Slurm job script |
| `install_env.sh` | run once on the login node: creates the Python environment `~/pyscfenv` |
| `plot_scan.py` | plots the energy along the reaction coordinate from the scan |

## What the calculation does
1. Optimises butadiene, ethene and cyclohexene at PBE0-D3(BJ)/def2-SVP.
2. Finds the **transition state**: it builds a guess, relaxes it with the two forming C-C bonds held fixed, then runs a transition-state optimisation with an exact Hessian. It checks that there is **exactly one imaginary frequency**.
3. Runs a **relaxed scan** of the reaction coordinate (both forming C-C bonds held at the same distance r), outward and inward from the transition state.
4. Displaces the transition state along its imaginary mode and optimises, to check that it leads to cyclohexene.
5. Computes thermochemistry at 298.15 K and 1 atm from the frequencies.
6. Computes single-point energies with other methods and basis sets: PBE0-D3(BJ) in def2-SVP, TZVP and QZVP, and in def2-TZVP HF, PBE, B3LYP, PBE0 (each with and without D3 where relevant), omega-B97M-V, MP2 and CCSD(T).

## How to run
Edit the `--account` line in `diels_alder.sh` to your own allocation. The time (12 h) and memory (32 GB) are estimates: raise them if the job is stopped.

```bash
bash install_env.sh          # once, on the login node (needs internet; it is not run in a job)
sbatch diels_alder.sh        # the whole calculation; progress is written to diels_alder.log
squeue -u $USER              # check whether it is still running
python plot_scan.py          # after it finishes: writes scan.png and scan.pdf
```
On the cluster load first: `module load StdEnv/2023 python/3.11 scipy-stack/2023b` and `source ~/pyscfenv/bin/activate` (the job script does this itself).

Results are stored in `da_results.json`: geometries, the scan, frequencies and thermochemistry, and every single-point energy. The log prints the barrier and reaction energy of each method as it is computed.

### Adding or repeating single points
The long calculation does not need to be repeated to try another method. `python diels_alder.py --sp` re-uses the stored geometries and computes only the single points that are not yet in `da_results.json`. Name entries after `--sp` to recompute them (for example `python diels_alder.py --sp mp2/def2-tzvp`), or add `scan_tzvp` to redo the scan with def2-TZVP energies.

## What to look at
- **The transition state.** Its geometry (the lengths of the two forming bonds, and are they equal?), and the one imaginary frequency. What motion does it describe?
- **The scan.** Plot it with `plot_scan.py`. Where is the maximum compared with the optimised transition state? Why do we hold both bonds at the same distance, and what would happen if we scanned only one?
- **The barrier and reaction energy** from each method in the log, in kJ/mol. CCSD(T) is the reference: how far is each DFT functional from it? What does the D3 dispersion correction do to the barrier? Compare Hartree-Fock and MP2.
- **Basis set convergence.** Compare def2-SVP, TZVP and QZVP with the same method. Which quantity is more sensitive to the basis set, the barrier or the reaction energy?
- **From energy to a rate.** Use the thermochemistry to get the free energy barrier. Why is the free-energy barrier of a bimolecular reaction much larger than its electronic barrier? Estimate the rate constant with the Eyring equation.

## Notes
- Geometries and frequencies use density fitting and the D3(BJ) dispersion correction, which makes the calculation fast. The CCSD(T) energies leave the carbon 1s orbitals out of the correlation treatment (frozen core).
- `install_env.sh` takes the packages from the Alliance's prebuilt packages. If pip reports that one cannot be found, tell your instructor rather than installing with `pip install --user`.
