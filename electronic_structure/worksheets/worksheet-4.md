# CHEM 3102 — Worksheet 4: Electron Correlation

Name: ______________________________     Date: ______________

*C(n,k) = n!/(k!(n−k)!). 1 mE_h = 2.6255 kJ/mol.*

## Q1. How many determinants? (~8 min)

H₂O in cc-pVDZ has 24 spatial MOs: 5 doubly occupied and 19 virtual (so 10 occupied and 38
virtual *spin* orbitals).

(a) How many singly-excited determinants are there (count spin orbitals: i → a)?

(b) How many doubly-excited determinants (choose 2 occupied and 2 virtual spin orbitals)?

(c) The full-CI space with 5 α and 5 β electrons in 24 orbitals has C(24,5)² determinants. Evaluate
it. Why is full CI impossible for all but tiny molecules?

## Q2. Scaling and wall time (~7 min)

A calculation on a 10-atom molecule takes 1 hour with each of: PBE (scales as N³), PBE0 and
HF (N⁴), MP2 (N⁵), CCSD(T) (N⁷).

(a) Estimate the time for each method on a similar 20-atom molecule.

(b) On a 40-atom molecule?

(c) Your group has a 1-week (168 h) limit per job. Which methods are feasible for 40 atoms?

## Q3. Extrapolating to the complete basis set (~8 min)

The correlation energy converges as E_X = E_CBS + A·X⁻³ (X = 2, 3, 4, … for D, T, Q, …).
For two basis sets X and Y: E_CBS = (X³E_X − Y³E_Y)/(X³ − Y³).

MP2 correlation energies of H₂O: cc-pVTZ -261.5 mE_h; cc-pVQZ -282.8 mE_h; cc-pV5Z -291.5 mE_h.

(a) Extrapolate from TZ and QZ.  (b) Extrapolate from QZ and 5Z.

(c) How far (kJ/mol) is the cc-pVQZ value from your best estimate? Is the extrapolation worth it?

## Q4. Breaking the N₂ triple bond (~8 min)

Use the N₂ dissociation figure (cc-pVDZ, energies relative to two N atoms) on the slide.

(a) RHF puts both electrons of each bonding pair in the same spatial orbital. Why does the RHF curve
rise far above the energy of two N atoms at long distance?

(b) UHF reaches the right asymptote. What is the price (hint: ⟨S²⟩)?

(c) MP2 and CCSD(T) are built on the RHF determinant. What goes wrong at long distance?

(d) What kind of method is CASSCF, and why does it work here?
