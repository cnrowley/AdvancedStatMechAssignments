# CHEM 3102 — Worksheet 2 ANSWER KEY: Hartree–Fock Theory

## Q1. Slater determinants and Pauli (~8 min)

(a) Write the 2 × 2 Slater determinant for the ground state of He, using the spin orbitals
1sα and 1sβ, and expand it.

(b) Show that the expanded function changes sign when the two electrons are swapped.

(c) What happens to a determinant if two of its columns (spin orbitals) are the same? Use this
to explain why the ground state of Li is 1s²2s and not 1s³.

**Answer.** (a) Ψ = (1/√2)[1s(1)α(1)·1s(2)β(2) − 1s(1)β(1)·1s(2)α(2)] = 1s(1)1s(2)·(1/√2)[α(1)β(2) − β(1)α(2)]. (b) Swapping labels 1↔2 exchanges the two terms, i.e. multiplies Ψ by −1 (antisymmetric). (c) A determinant with two identical columns is zero: the wavefunction vanishes. A third electron in 1s would need 1sα or 1sβ again, so it must go into 2s (Pauli exclusion).

## Q2. Counting Coulomb and exchange terms (~8 min)

The HF energy of a closed-shell determinant is
E = 2Σᵢ hᵢ + Σᵢ Σⱼ (2Jᵢⱼ − Kᵢⱼ), with the sums over doubly-occupied spatial orbitals.

(a) Write out E for Be (1s²2s²) in terms of h₁, h₂, J₁₁, J₂₂, J₁₂ and K₁₂ (note Jᵢᵢ = Kᵢᵢ).

(b) How many electron pairs are there in Be? Account for every pair with a J term.

(c) Exchange appears only between electrons of the same spin. How many same-spin pairs are
there, and does that match the K terms in your answer?

**Answer.** (a) E = 2h₁ + 2h₂ + J₁₁ + J₂₂ + 4J₁₂ − 2K₁₂. (b) 4 electrons → 6 pairs: J₁₁ (1sα1sβ), J₂₂ (2sα2sβ) and 4J₁₂ (each 1s electron with each 2s electron) = 6 Coulomb terms. (c) Same-spin pairs: 1sα–2sα and 1sβ–2sβ = 2, matching −2K₁₂ (exchange lowers the energy of same-spin pairs: the Fermi hole).

## Q3. Sizing a Roothaan–Hall calculation (~8 min)

H₂O in the cc-pVDZ basis has K = 24 basis functions.

(a) What are the dimensions of the matrices F, S and C in FC = SCε?

(b) How many occupied and how many virtual (unoccupied) molecular orbitals are there?

(c) Estimate the number of unique two-electron integrals (μν|λσ) as K⁴/8.

(d) In cc-pVQZ, K = 115. By what factor does the integral count grow?

**Answer.** (a) All 24 × 24 (ε is a 24 × 24 diagonal matrix of orbital energies). (b) 10 electrons → 5 doubly-occupied MOs, 24 − 5 = 19 virtual MOs. (c) 24⁴/8 ≈ 41 500. (d) (115/24)⁴ ≈ 527× (≈ 2.2 × 10⁷ integrals). The number of MOs always equals the number of basis functions.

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

**Answer.** (a) 10.65 eV, 13.42 eV, 13.73 eV, 13.89 eV. (b) STO-3G is closest, but by accident: it is the worst basis. Agreement through cancellation of errors is not a reason to choose a model. (c) Orbital relaxation of the cation (lowers the cation energy, so the true IE is smaller than −ε) and the loss of correlation energy on removing an electron (raises the IE). Relaxation dominates here, so converged Koopmans IEs are ~1.3 eV too large.

## Q5. How big is the correlation energy? (~6 min)

For H₂O the HF limit is -76.067 E_h and the exact non-relativistic energy is −76.438 E_h.

(a) Calculate E_corr in E_h and kJ/mol.  (b) What percentage of the total energy is this?

(c) The O–H bond dissociation energy is about 490 kJ/mol. Why is a "small" percentage error still
a big problem for chemistry?

**Answer.** (a) E_corr = −76.438 − (-76.067) = -0.371 E_h = -974 kJ/mol. (b) 0.49% of the total energy. (c) Chemistry depends on energy differences of tens of kJ/mol; the correlation energy is about twice a bond energy, and it changes when bonds are made or broken, so neglecting it gives large errors in reaction energies.
