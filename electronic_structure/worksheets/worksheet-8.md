# CHEM 3102 — Worksheet 8: Analysis and Model Chemistries

Name: ______________________________     Date: ______________

*BSSE = ΔE(no CP) − ΔE(CP). All energies in kJ/mol unless stated.*

## Q1. Counterpoise for the water dimer (~9 min)

MP2 interaction energies (kJ/mol) of (H₂O)₂ at a fixed geometry, without and with the
counterpoise (CP) correction. Reference: CCSD(T)/aug-cc-pVTZ (CP) = -19.9 kJ/mol.

| basis | K | ΔE (no CP) | ΔE (CP) |
|---|---|---|---|
| cc-pVDZ | 48 | -31.2 | -16.2 |
| aug-cc-pVDZ | 82 | -22.0 | -18.3 |
| cc-pVTZ | 116 | -25.8 | -18.6 |
| aug-cc-pVTZ | 184 | -21.8 | -19.8 |
| cc-pVQZ | 230 | -23.4 | -19.9 |
| aug-cc-pVQZ | 344 | -21.6 | -20.5 |

(a) Calculate the BSSE (= ΔE_noCP − ΔE_CP) for each basis. How does it change with basis size and
with diffuse functions?  (b) Explain in one sentence where BSSE comes from.

(c) cc-pVDZ without CP looks "closer" to the reference than with CP. Is it a better result?

## Q2. How charged is the carbonyl oxygen? (~7 min)

Atomic charges of acetone (PBE0, same geometry) in different basis sets:

| basis | K | q(O) Mulliken | q(C=O) Mulliken | q(O) Löwdin |
|---|---|---|---|---|
| STO-3G | 26 | -0.19 | +0.17 | -0.13 |
| 6-31G(d) | 68 | -0.41 | +0.44 | -0.20 |
| def2-SVP | 86 | -0.22 | -0.02 | -0.15 |
| def2-TZVP | 160 | -0.29 | +0.18 | +0.13 |
| aug-cc-pVTZ | 322 | -0.63 | +0.51 | +0.49 |

(a) Describe how the Mulliken charge of O depends on the basis set.

(b) Mulliken analysis splits every overlap population equally between the two atoms. Why does this
make the charges unstable when diffuse functions are added?

(c) Are atomic charges observables? What would you use instead for comparing molecules?

## Q3. Frontier orbitals and reactivity (~7 min)

The slide shows the LUMO of acrolein (CH₂=CH–CHO) and the HOMO of anisole (C₆H₅OCH₃).

(a) A soft nucleophile (e.g. a cuprate or thiolate) attacks acrolein at the atom with the largest
LUMO coefficient. Which carbon is it, and what is the reaction called?

(b) Where does an electrophile (NO₂⁺ in nitration) attack anisole? Relate this to the HOMO.

(c) Name one limitation of frontier-orbital arguments.

## Q4. Spot the errors (~8 min)

Each statement contains an error. Correct it.

(a) "Koopman's theorem: the ionization energy equals ε_HOMO."

(b) "The total electron density is the sum of the atomic orbitals."

(c) "The D3 dispersion parameters are fitted for each basis set; in ORCA use the keyword GD3."

(d) "To save time, optimize the reactants with def2-SVP and the products with def2-TZVP, then
compare their energies."

(e) "The experimental ΔH_f of water, −285.8 kJ/mol, is the right comparison for a gas-phase
calculation."
