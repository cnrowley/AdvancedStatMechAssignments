# qm_thermochem

Thermochemistry of small molecules with four levels of theory in **ORCA 6.0.1**, so that you can compare how method choice affects computed reaction energies.

## Layout
| folder | method | molecules |
|---|---|---|
| `hf/` | HF/cc-pVTZ, geometry optimisation and frequencies | H2, N2, O2, CO, CO2, H2O, NH3, CH4, C2H4, C2H6 |
| `mp2/` | MP2/cc-pVTZ, optimisation and numerical frequencies; plus `*-ccsdt.inp` CCSD(T)/cc-pVTZ single points | same molecules |
| `pbe/` | PBE/cc-pVTZ, optimisation and frequencies | same molecules |
| `pbe0/` | PBE0/cc-pVTZ, optimisation and frequencies | same molecules |

## How to run
The `--account` line in each `.sh` file is already set to the course allocation (`rrg-crowley-ac`). The `.sh` files are Slurm job scripts; submit one with `sbatch name.sh` and check progress with `squeue -u $USER`.
```bash
cd hf   && sbatch hf.sh   && cd ..
cd mp2  && sbatch mp2-ccsd.sh && cd ..
cd pbe  && sbatch pbe.sh  && cd ..
cd pbe0 && sbatch pbe0.sh && cd ..
```
The CCSD(T) single points use the MP2 geometries, so they only make sense after the MP2 optimisations finish (`mp2-ccsd.sh` handles the order).

## The five reactions
1. N2 + 3 H2 -> 2 NH3
2. CH4 + 2 O2 -> CO2 + 2 H2O
3. O2 + 2 H2 -> 2 H2O
4. CO + H2O -> CO2 + H2 (water-gas shift)
5. C2H4 + H2 -> C2H6 (hydrogenation of ethene)

## What to look at
- From each `.out` file read the total electronic energy (`FINAL SINGLE POINT ENERGY`) and the thermal corrections / `Final Gibbs free energy` printed at the end of the frequency job.
- Combine them into the enthalpy of each of the five reactions and compare methods. CCSD(T) is the reference.
