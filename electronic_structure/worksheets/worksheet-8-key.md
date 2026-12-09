# CHEM 3102 — Worksheet 8 ANSWER KEY: Analysis and Model Chemistries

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

**Answer.** (a) BSSE (kJ/mol): cc-pVDZ -15.0, aug-cc-pVDZ -3.7, cc-pVTZ -7.2, aug-cc-pVTZ -2.1, cc-pVQZ -3.5, aug-cc-pVQZ -1.0. It decreases as the basis grows; diffuse functions reduce it for a given zeta level (the monomers are already well described). (b) In the dimer each monomer can use the other monomer’s basis functions to lower its own energy; the monomers alone cannot, so the interaction is artificially too attractive. (c) No: the agreement comes from cancellation between BSSE (too attractive) and basis-set incompleteness (too little correlation/dispersion). Right for the wrong reason, and it will not be transferable. Use CP and a larger basis.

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

**Answer.** (a) It changes erratically, even in sign or magnitude, with no convergence as the basis grows. (b) Diffuse functions on one atom extend over its neighbours; electrons in them are assigned to the atom that owns the function, not where the density actually is. (c) No: there is no unique operator for the charge on an atom. Use a single, consistent scheme and basis when comparing, or a density-based or ESP-fitted scheme (Hirshfeld/CM5, NPA, CHELPG); the dipole moment and ESP are observable.

## Q3. Frontier orbitals and reactivity (~7 min)

The slide shows the LUMO of acrolein (CH₂=CH–CHO) and the HOMO of anisole (C₆H₅OCH₃).

(a) A soft nucleophile (e.g. a cuprate or thiolate) attacks acrolein at the atom with the largest
LUMO coefficient. Which carbon is it, and what is the reaction called?

(b) Where does an electrophile (NO₂⁺ in nitration) attack anisole? Relate this to the HOMO.

(c) Name one limitation of frontier-orbital arguments.

**Answer.** (a) The terminal (β) carbon of the C=C, which has the largest LUMO lobe: conjugate (1,4- or Michael) addition. Hard nucleophiles attack the carbonyl C (charge control). (b) The HOMO amplitude is largest at the para carbon (and O), and larger at ortho than at meta, so the nitronium ion NO₂⁺ attacks ortho/para; the OMe group is an activating o/p director. (c) FMO theory uses one orbital of the reactants: it ignores sterics, electrostatics (charge control), solvent and the actual TS energy; for quantitative answers compute the barriers.

## Q4. Spot the errors (~8 min)

Each statement contains an error. Correct it.

(a) "Koopman's theorem: the ionization energy equals ε_HOMO."

(b) "The total electron density is the sum of the atomic orbitals."

(c) "The D3 dispersion parameters are fitted for each basis set; in ORCA use the keyword GD3."

(d) "To save time, optimize the reactants with def2-SVP and the products with def2-TZVP, then
compare their energies."

(e) "The experimental ΔH_f of water, −285.8 kJ/mol, is the right comparison for a gas-phase
calculation."

**Answer.** (a) Koopmans’ theorem: IE ≈ −ε_HOMO (approximate; minus sign). (b) ρ = Σ nᵢ|φᵢ|²: the sum of the squares of the occupied MOs (times occupation). (c) Fitted for each functional; ORCA keyword D3BJ (or D3ZERO, D4); GD3/GD3BJ are Gaussian keywords. (d) Every species in an energy difference must use the same method and basis; otherwise the difference is dominated by the basis-set error. (e) −285.8 kJ/mol is for liquid water; gas-phase ΔH_f = −241.8 kJ/mol.
