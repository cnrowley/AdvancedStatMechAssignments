# qm_counterpoise_gaussian

Gaussian 16 calculations that show the **basis set superposition error (BSSE)** and how the **counterpoise correction** removes it.

## What is calculated
| file | system | method |
|---|---|---|
| `ethyne-monomer.gjf` | one ethyne molecule | MP2/aug-cc-pVTZ |
| `ethyne-dimer.gjf` | ethyne dimer, `counterpoise=2` | MP2/aug-cc-pVTZ |
| `zn.gjf` | Zn dimer, `counterpoise=2` | MP2/def2-TZVP |

`counterpoise=2` tells Gaussian that the system has two fragments and asks it to compute each fragment in the basis set of the whole dimer.

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
sbatch ethyne-monomer.sh
sbatch ethyne-dimer.sh
sbatch zn.sh
```
Outputs: `ethyne-monomer.out`, `ethyne-dimer.out`, `zn.out`.

## What to look at
- In the dimer outputs, find the lines containing `Counterpoise corrected energy` and `BSSE energy`.
- Compare the interaction energy with and without the correction. How large is the BSSE compared with the binding energy?
- Compare the two systems (ethyne dimer, Zn dimer): which is bound more weakly, and which depends more on the basis set?

Gaussian output files are plain text: open them with `less` or search with `grep`.
