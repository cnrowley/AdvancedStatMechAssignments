# CHEM 3102 — Worksheet 1 ANSWER KEY: The Hydrogen Molecular Cation

## Q1. Atomic units (~5 min)

The exact H₂⁺ potential energy curve has a minimum at R_e = 2.00 bohr with a dissociation
energy D_e = 0.1026 E_h. Use 1 E_h = 2625.5 kJ/mol = 27.211 eV and 1 bohr = 0.52918 Å.

(a) Convert R_e to Å.  (b) Convert D_e to kJ/mol and to eV.  (c) The energy of an isolated H atom
is −0.5 E_h. What is the total energy of H₂⁺ (in E_h) at R_e?

**Answer.** (a) 1.058 Å. (b) 269.4 kJ/mol; 2.79 eV. (c) E = −0.5 − 0.1026 = −0.6026 E_h (the energy of H + H⁺ is −0.5 E_h; the proton has no electron).

## Q2. The H₂⁺ Hamiltonian (~5 min)

In atomic units the electronic Hamiltonian of H₂⁺ (fixed nuclei) is
Ĥ = −½∇² − 1/r_A − 1/r_B + 1/R.

(a) Name each of the four terms and state whether each is attractive or repulsive.

(b) Write the Hamiltonian for He₂³⁺ (two He nuclei, Z = 2, and one electron).

(c) Which term depends only on the nuclear positions? Why can it be added after the electronic
problem is solved?

**Answer.** (a) electron kinetic energy; attraction to nucleus A; attraction to B (both attractive, negative); internuclear repulsion (positive). (b) Ĥ = −½∇² − 2/r_A − 2/r_B + 4/R. (c) 1/R (or Z²/R): within the Born–Oppenheimer approximation the nuclei are fixed, so this term is a constant for a given geometry; it shifts E but not ψ.

## Q3. LCAO energy at R = 2.0 bohr (~10 min)

For ψ₊ = (1s_A + 1s_B)/√(2(1+S)) the energy is E₊ = (H_AA + H_AB)/(1 + S), with
H_AA = −½ + J + 1/R and H_AB = −½S + K + S/R, where

S = e^(−R)(1 + R + R²/3),  J = e^(−2R)(1 + 1/R) − 1/R,  K = −e^(−R)(1 + R).

(a) Evaluate S, J and K at R = 2.0 bohr.  (b) Evaluate H_AA, H_AB and E₊.

(c) Is H₂⁺ bound in this model at R = 2.0 bohr? By how much (kJ/mol) relative to H + H⁺?

(d) Compare with the exact energy at the same R (−0.6026 E_h). Which energy is lower, and why must
it be?

**Answer.** (a) S = 0.5865, J = −0.4725, K = −0.4060. (b) H_AA = −0.4725, H_AB = −0.4060, E₊ = −0.8785/1.5865 = −0.5538 E_h. (c) Yes: −0.0538 E_h = −141 kJ/mol below H + H⁺. (d) The exact energy (−0.6026) is lower. Variational principle: any trial wavefunction gives E ≥ E_exact, so the LCAO energy is an upper bound.

## Q4. Improving the basis (~8 min)

The table shows H₂⁺ results as more basis functions are added (HF is exact for one
electron, so only the basis set limits the accuracy). D_e is measured from the exact energy of
H + H⁺ (−0.5 E_h).

| model | functions | Re / bohr | De / Eh | % of exact De |
|---|---|---|---|---|
| LCAO, 1s (ζ = 1) | 2 | 2.49 | 0.0648 | 63% |
| STO-3G | 2 | 2.01 | 0.0827 | 81% |
| cc-pVDZ | 10 | 1.98 | 0.1003 | 98% |
| cc-pVTZ | 28 | 2.00 | 0.1022 | 100% |
| aug-cc-pV5Z (≈ exact) | 160 | 2.00 | 0.1026 | 100% |

(a) Why does D_e increase monotonically down the table?

(b) Give two physical reasons why two fixed 1s functions (ζ = 1) cannot describe the electron in the
molecule. (Hint: what happens to the orbital size near the nuclei? to its shape?)

(c) Predict what happens to D_e if even larger basis sets are used.

**Answer.** (a) Each larger basis contains more variational flexibility (and essentially contains the smaller one), so the variational energy can only go down; the atom limit is exact in all bases. (b) Contraction: near two nuclei the electron feels more charge, so the optimal exponent increases (ζ ≈ 1.24 at R_e); polarization: density shifts toward the bond, which needs p (and d) functions. (c) D_e converges to 0.1026 E_h from below; it can never exceed the exact value.

## Q5. Model chemistries (~4 min)

A calculation is defined by a *method* and a *basis set*, written method/basis.

(a) For PBE0/def2-TZVP and CCSD(T)/cc-pVTZ//MP2/cc-pVTZ, identify the method(s), the basis set(s),
and what the "//" means.

(b) On the method-versus-basis-set diagram, which direction improves accuracy? Which corner is the
exact answer?

**Answer.** (a) PBE0 = hybrid DFT functional, def2-TZVP = triple-zeta Ahlrichs basis. CCSD(T)/cc-pVTZ energy computed at a geometry optimized with MP2/cc-pVTZ: "energy method//geometry method". (b) Up and to the right: a better treatment of correlation and a more complete basis; the exact answer is full CI with a complete basis.
