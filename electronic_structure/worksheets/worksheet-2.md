# CHEM 3102 — Worksheet 2: Hartree–Fock Theory

Name: ______________________________     Date: ______________

*1 E_h = 2625.5 kJ/mol = 27.211 eV.*

## Q1. Slater determinants and Pauli (~8 min)

(a) Write the 2 × 2 Slater determinant for the ground state of He, using the spin orbitals
1sα and 1sβ, and expand it.

(b) Show that the expanded function changes sign when the two electrons are swapped.

(c) What happens to a determinant if two of its columns (spin orbitals) are the same? Use this
to explain why the ground state of Li is 1s²2s and not 1s³.

## Q2. Counting Coulomb and exchange terms (~8 min)

The HF energy of a closed-shell determinant is
E = 2Σᵢ hᵢ + Σᵢ Σⱼ (2Jᵢⱼ − Kᵢⱼ), with the sums over doubly-occupied spatial orbitals.

(a) Write out E for Be (1s²2s²) in terms of h₁, h₂, J₁₁, J₂₂, J₁₂ and K₁₂ (note Jᵢᵢ = Kᵢᵢ).

(b) How many electron pairs are there in Be? Account for every pair with a J term.

(c) Exchange appears only between electrons of the same spin. How many same-spin pairs are
there, and does that match the K terms in your answer?

## Q3. Sizing a Roothaan–Hall calculation (~8 min)

H₂O in the cc-pVDZ basis has K = 24 basis functions.

(a) What are the dimensions of the matrices F, S and C in FC = SCε?

(b) How many occupied and how many virtual (unoccupied) molecular orbitals are there?

(c) Estimate the number of unique two-electron integrals (μν|λσ) as K⁴/8.

(d) In cc-pVQZ, K = 115. By what factor does the integral count grow?

## Q4. Koopmans' theorem (~6 min)

Koopmans' theorem: the first ionization energy IE ≈ −ε_HOMO. HF HOMO energies of H₂O:

| basis | ε_HOMO / E_h |
|---|---|
| STO-3G | -0.3912 |
| cc-pVDZ | -0.4931 |
| cc-pVTZ | -0.5045 |
| aug-cc-pVTZ | -0.5104 |

(a) Convert each to an IE in eV (1 E_h = 27.211 eV). The experimental vertical IE is 12.62 eV.

(b) Which basis gives the "best" agreement? Is that a good reason to choose it?

(c) Name the two neglected effects in Koopmans' theorem, and say which way each shifts the IE.

## Q5. How big is the correlation energy? (~6 min)

For H₂O the HF limit is -76.067 E_h and the exact non-relativistic energy is −76.438 E_h.

(a) Calculate E_corr in E_h and kJ/mol.  (b) What percentage of the total energy is this?

(c) The O–H bond dissociation energy is about 490 kJ/mol. Why is a "small" percentage error still
a big problem for chemistry?
