# CHEM 3102 — Electronic Structure Section (8 lectures)

## Deliverables

| file | what |
|---|---|
| `CHEM3102-ElectronicStructure.pptx` | The full deck, built on the course template (`CHEM3102-Lecture7.pptx`). It has one PowerPoint section per lecture. Speaker notes hold the timing plans, the answers to the exercises, the data sources, and notes on corrections. |
| `worksheets/worksheet-N.md` / `.pdf` | In-class worksheets 1–8 for students. The PDFs are letter size, at most 2 pages, with answer space. |
| `worksheets/worksheet-N-key.md` / `.pdf` | The answer keys. |
| `figures/*.png` | The figures used in the deck, made by `scripts/make_figures.py`. |
| `data/*.json, *.npz` | The computed data behind the figures and the worksheet numbers. |

The exercise slides in the deck ("In-Class Exercise L.Q") are the worksheet questions. Each worksheet is defined once, in `scripts/deck/lecN.py`. That one definition generates the student worksheet, the answer key and the slides, so the three always match.

## Lectures

| # | Title | Worksheet |
|---|---|---|
| 1 | Electronic Structure Theory and the H₂⁺ Molecule | atomic units; Hamiltonian; LCAO energy at R = 2; basis ladder; model chemistries |
| 2 | Many-Electron Wavefunctions and Hartree–Fock Theory | Slater determinants; J/K counting (Be); Roothaan–Hall sizes; Koopmans; E_corr |
| 3 | Basis Sets | decoding names; counting functions; contraction (STO-3G); convergence; choosing |
| 4 | Electron Correlation: Post-HF Methods | counting determinants; scaling; CBS extrapolation; N₂ static correlation |
| 5 | Density Functional Theory | Jacob's ladder; self-interaction (H₂⁺); D3 estimate for Ar₂; which functional |
| 6 | PES, Frequencies and Thermochemistry | stationary points; ω from k (H₂⁺); NH₃ thermochemistry; ORCA/Nibi bug hunt |
| 7 | Transition States, Reaction Paths and Rates | Eyring; verifying a TS; Diels–Alder case study (scan, TS, how good is DFT); ΔE‡ → ΔG‡ for a bimolecular reaction |
| 8 | Analysis, BSSE and Choosing a Model Chemistry | counterpoise; Mulliken basis dependence; FMO reactivity; spot the errors |

Basis sets run as a thread through the whole section, following `QM-reform-proposal.md`:
- **L1:** the H₂⁺ basis ladder.
- **L2:** K⁴ integrals.
- **L3:** basis sets in depth.
- **L4:** the slow convergence of correlation energy and CBS extrapolation.
- **L5:** grids and RI.
- **L7:** basis-set and method sensitivity of a Diels–Alder barrier (def2-SVP vs TZVP vs QZVP; reaction energy vs barrier).
- **L8:** BSSE and counterpoise.

## Rebuilding

```bash
PY=python   # needs: pyscf, pyscf-dispersion, geometric, rdkit, python-pptx, matplotlib, pyvista (3D orbitals)
cd scripts
# 1. computations (hours; run once, with TMPDIR on a large disk for the CCSD(T) jobs)
for s in comp_*.py; do OMP_NUM_THREADS=8 $PY $s; done
# 2. figures
$PY make_figures.py
# 3. deck + worksheets (needs pdflatex for the equation images)
cd deck && $PY build.py && cd ..
# 4. worksheet PDFs (pandoc + lualatex)
$PY render_worksheets.py
```

All numbers were computed with PySCF 2.10, not ORCA. Absolute energies differ slightly from ORCA's defaults (grids, RI, frozen core), but the trends are the same. The slides load `StdEnv/2023 gcc/12.3 openmpi/4.1.5 orca/6.0.1`, the same as the assignment job scripts (Nibi also has 6.0.0, 6.1.0 and 6.1.1). Before class, check:
- the ORCA ghost-atom syntax, which the slides refer to in the ORCA manual.

### Notes on the computed data

- **Diels–Alder (Lecture 7).** Butadiene + ethene → cyclohexene replaces the SN2 case study (its ion–molecule barrier was tiny and confusing; the script is kept in `scripts/unused/`). `comp_da.py`: PBE0-D3(BJ)/def2-SVP geometries and frequencies, TS from a hand-built guess and OptTS (one imaginary frequency, 486i cm⁻¹, both C···C 2.30 Å), a relaxed scan of the two forming bonds tied together (run outward and inward from the TS), and single points at def2-TZVP. A scan started from the loose reactant complex converged very slowly, and scanning one bond only leads toward a diradical-like surface, so the scan was built from the TS. The displaced optimization from the TS gives the boat cyclohexene, 24 kJ/mol above the half-chair.
- **Diels–Alder benchmark.** CCSD(T)/def2-TZVP gives ΔE‡ = 93 and ΔE = −185 kJ/mol. HF is far too high (194), MP2 too low (59), D3(BJ) lowers every DFT barrier by 15–28 kJ/mol, and PBE0 (82), B3LYP (107) and B3LYP-D3(BJ) (79) are within about 15 kJ/mol, and ωB97M-V (90, with VV10 nonlocal correlation) within 3. The reaction energy is the basis-sensitive quantity (def2-SVP −245 vs QZVP −218), the barrier is not (60 vs 68). The free-energy barrier combines the CCSD(T) electronic energy with PBE0-D3(BJ)/def2-SVP thermal terms; ΔG‡ (1 M) = 159 kJ/mol. Frozen-core MP2 and CCSD(T) freeze one orbital per carbon.
- **Ar₂.** With aug-cc-pVTZ and counterpoise correction, MP2 (−1.01) and CCSD(T) (−0.85 kJ/mol) both *underbind* relative to experiment (−1.19). The slide says the basis is still incomplete for dispersion, not that MP2 overbinds.

## Errors in the old notes (corrected, or the material was rewritten without them)

- "Koopman's theorem: IP = ε_HOMO" is now **Koopmans'** theorem, IE ≈ **−**ε_HOMO.
- In nitration the electrophile is the **nitronium ion NO₂⁺**, not nitrate.
- "multipolicy" is now multiplicity.
- ΔH_f(H₂O) = −285.8 kJ/mol is the *liquid* value; gas-phase calculations must be compared with −241.8 kJ/mol.
- ESP maps: blue (positive) regions interact with H-bond **acceptors**; red regions interact with donors.
- D3 parameters are fitted **per functional**, not per basis set. "GD3/GD3BJ" are Gaussian keywords; ORCA uses `D3BJ` (or `D4`).
- `! PBE0/def2TZVP OptTS freq` is not valid ORCA syntax; the correct form is `! PBE0 def2-TZVP OptTS Freq`.
- "Ni(CO4)" is now Ni(CO)₄.
- "The total electron density is the sum of the atomic orbitals" is wrong: ρ = Σ nᵢ|φᵢ|² over the occupied MOs.
- The H₂⁺ binding energy is 0.1026 E_h = **269** kJ/mol, not 270.
- The garbled sentence "little improvement for quadrupole-zeta is modest" is fixed, along with the misspelling quadrupole → quadruple.
- "B3LYP/6-31(g)" is now B3LYP/6-31G(d).
- "You cannot calculate reaction energies where you use one basis" was rewritten. The point is that *every* species must use the *same* basis.
- The difficulty of MP2/CCSD for transition metals is mainly static correlation from near-degenerate d orbitals, not missing triples.
- The old HF-vs-experiment reaction table compared 0 K electronic energies with 298 K enthalpies without saying so. The new slides compare ΔH₂₉₈ with ΔH₂₉₈.
- SGE/`qstat` and graham/narval instructions were replaced with Nibi + SLURM (`sbatch`, `squeue`, `$EBROOTORCA/orca`).

Not fixed, because they are in the assignment PDF rather than the repository:
- Assignment 1's `scan.inp` text uses `xyzfile reactants.xyz`, but the repository input has inline coordinates.
- Exercise 1 still says "graham".
- There is a typo "Ti2≠".

## Fixes made in `AdvancedStatMechAssignments` (uncommitted)

- `qm_thermochem/mp2/h2o-ccsdt.inp` used aug-cc-pVTZ while every other species used cc-pVTZ. It is now cc-pVTZ, so the reaction energies are consistent.
- The job scripts request `--ntasks=8`, but the inputs had no `PAL` keyword, so ORCA ran serially. `PAL8` was added to every input in `qm_thermochem/` and `qm_interaction_orca/`. The `metal_carbonyls` inputs had `pal4`, which is now `PAL8` to match the 8 tasks.
- `qm_interaction_orca/ar.inp` and `nacl.inp` used `! MP2/aug-cc-pvtz`, which is invalid syntax. They now use `! MP2 aug-cc-pVTZ`.
- `qm_interaction_orca/co2.inp` had a bare "CO2 dimer" line between the keywords and the coordinates. It is now a `#` comment.
- Job and log names:
  - `pbe.sh` had job-name `pbe_ccsd`; it is now `pbe`.
  - `pbe0.sh` wrote `pbe0_ccsd.log`; it now writes `pbe0.log`.
  - Every `qm_sn2/*.sh` wrote `hf.log`; each now writes its own log.
  - `reactants.sh` had job-name `scan`.
  - `metal_carbonyls.sh` wrote `qm_interaction.log`.
- There is no `irc.sh` for `qm_sn2/irc.inp`. Students need to copy `tsopt.sh`.

Review the changes with `git -C ../AdvancedStatMechAssignments diff`.
