# CHEM 3102 — Worksheet 4 ANSWER KEY: Electron Correlation

## Q1. How many determinants? (~8 min)

H₂O in cc-pVDZ has 24 spatial MOs: 5 doubly occupied and 19 virtual (so 10 occupied and 38
virtual *spin* orbitals).

(a) How many singly-excited determinants are there (count spin orbitals: i → a)?

(b) How many doubly-excited determinants (choose 2 occupied and 2 virtual spin orbitals)?

(c) The full-CI space with 5 α and 5 β electrons in 24 orbitals has C(24,5)² determinants. Evaluate
it. Why is full CI impossible for all but tiny molecules?

**Answer.** (a) 10 × 38 = 380. (b) C(10,2) × C(38,2) = 45 × 703 = 31 635. (c) 42 504² ≈ 1.81e+09 determinants; the CI matrix would have ~3 × 10¹⁸ elements. The number grows factorially with the number of electrons and orbitals, so truncation (CISD, CC) or perturbation theory (MP2) is needed.

## Q2. Scaling and wall time (~7 min)

A calculation on a 10-atom molecule takes 1 hour with each of: PBE (scales as N³), PBE0 and
HF (N⁴), MP2 (N⁵), CCSD(T) (N⁷).

(a) Estimate the time for each method on a similar 20-atom molecule.

(b) On a 40-atom molecule?

(c) Your group has a 1-week (168 h) limit per job. Which methods are feasible for 40 atoms?

**Answer.** (a) 8 h, 16 h, 32 h, 128 h. (b) 64 h, 256 h, 1024 h, 16 384 h (≈ 1.9 years). (c) Only PBE (64 h) by these estimates; in practice integral screening, RI and local approximations (e.g. DLPNO-CCSD(T) in ORCA) make far larger systems feasible.

## Q3. Extrapolating to the complete basis set (~8 min)

The correlation energy converges as E_X = E_CBS + A·X⁻³ (X = 2, 3, 4, … for D, T, Q, …).
For two basis sets X and Y: E_CBS = (X³E_X − Y³E_Y)/(X³ − Y³).

MP2 correlation energies of H₂O: cc-pVTZ -261.5 mE_h; cc-pVQZ -282.8 mE_h; cc-pV5Z -291.5 mE_h.

(a) Extrapolate from TZ and QZ.  (b) Extrapolate from QZ and 5Z.

(c) How far (kJ/mol) is the cc-pVQZ value from your best estimate? Is the extrapolation worth it?

**Answer.** (a) (64·-282.8 − 27·-261.5)/37 = -298.4 mE_h. (b) (125·-291.5 − 64·-282.8)/61 = -300.6 mE_h. (c) QZ is 47 kJ/mol above the QZ/5Z estimate; the TZ/QZ extrapolation is within 6.0 kJ/mol of it at the cost of a QZ calculation. Yes: a cheap extrapolation beats a much more expensive single basis.

## Q4. Breaking the N₂ triple bond (~8 min)

Use the N₂ dissociation figure (cc-pVDZ, energies relative to two N atoms) on the slide.

(a) RHF puts both electrons of each bonding pair in the same spatial orbital. Why does the RHF curve
rise far above the energy of two N atoms at long distance?

(b) UHF reaches the right asymptote. What is the price (hint: ⟨S²⟩)?

(c) MP2 and CCSD(T) are built on the RHF determinant. What goes wrong at long distance?

(d) What kind of method is CASSCF, and why does it work here?

**Answer.** (a) The RHF determinant forces each pair into one bonding MO; at long R this is a 50:50 mixture of covalent N + N and ionic N⁺ + N⁻ terms, and the ionic terms are very high in energy. (b) UHF lets α and β electrons localize on different atoms; the wavefunction is spin-contaminated (⟨S²⟩ ≫ 0 for a singlet) and the curve has a kink where it breaks symmetry. (c) The HOMO–LUMO gap closes, denominators in MP2 become small and the reference is qualitatively wrong (static correlation): MP2 diverges/turns over, CCSD(T) dips unphysically below the true curve. (d) Multiconfigurational: it optimizes a full CI in an active space (here 6 electrons in the 6 bonding/antibonding orbitals) together with the orbitals, so all the important determinants are included.
