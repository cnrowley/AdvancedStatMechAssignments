# termproject

NAMD files for the **molecular liquid term project**: build and equilibrate a box of a small molecular liquid, run a production simulation, and compute properties such as the **internal energy** (and from it the heat of vaporization).

## Files
| file | stage |
|---|---|
| `mini.namd` | energy minimisation (1000 steps) |
| `eq-nvt.namd` | equilibration at constant volume |
| `eq-npt.namd`, `eq-npt1.namd`, `eq-npt2.namd` | equilibration at constant pressure, in stages |
| `production.namd` | production run (1,000,000 steps of 1 fs) |
| `onemolecule.namd` | simulation of a single molecule, the gas-phase reference |
| `internalenergy.py` | average potential energy per molecule from a NAMD log |
| `plot.py` | plots potential energy and volume against time to check equilibration |
| `dcd2prop` | helper program for trajectory properties |

The `.namd` files read `molecule.pdb`/`molecule.psf` and `mol.prm`; you must supply the structure, topology and parameters of your own molecule. Each stage starts from the output of the previous one.

## How to run
Submit each stage in order with a job script based on the examples in the other folders (for example `namd2 +p8 mini.namd > mini.log`).
```bash
python plot.py eq-npt.log                     # writes equilibriation.png and .pdf
python internalenergy.py production.log 512   # 512 = number of molecules in the box
```

## What to look at
- Has the energy stopped drifting and has the volume (density) levelled off before you start averaging?
- Compare the average energy per molecule in the liquid and in the single-molecule run. How would you estimate the heat of vaporization from them?
- Compare your density and energy with experimental values.
