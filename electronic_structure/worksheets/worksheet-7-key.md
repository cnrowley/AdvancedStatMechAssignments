# CHEM 3102 — Worksheet 7 ANSWER KEY: Transition States and Rates

## Q1. The Eyring equation (~8 min)

k = (k_B T/h) exp(−ΔG‡/RT), with k_B T/h = 6.21 × 10¹² s⁻¹ at 298 K and RT = 2.479 kJ/mol.

(a) Calculate k and the half-life t½ = ln 2/k for ΔG‡ = 80 and 100 kJ/mol at 298 K.

(b) By how much must ΔG‡ change to change k by a factor of 10 at 298 K?

(c) DFT barrier heights are often uncertain by ±10 kJ/mol. What does that mean for a predicted rate?

**Answer.** (a) 80 kJ/mol: k = 0.06 s⁻¹, t½ = 12 s (~0 min). 100 kJ/mol: k = 1.9e-05 s⁻¹, t½ = 0 days. (b) RT ln 10 = 5.7 kJ/mol. (c) ±10 kJ/mol → a factor of exp(10/2.479) ≈ 57 either way: computed absolute rates are order-of-magnitude estimates; relative rates of similar reactions are more reliable (error cancellation).

## Q2. Is it really a transition state? (~7 min)

An OptTS calculation converged. List the checks you would make before trusting the structure,
and say what each one tells you. Then: the frequency calculation shows two imaginary frequencies,
1250i and 85i cm⁻¹. What is this, and what do you do?

**Answer.** Checks: (1) exactly one imaginary frequency; (2) animate it: the motion must be the bond forming/breaking you expect; (3) IRC from the TS in both directions reaches the intended reactant and product minima (optimize the IRC end points); (4) SCF and geometry fully converged with the same method/basis as the frequencies. Two imaginary frequencies = a second-order saddle point. The small one (85i) is often a methyl rotation or a symmetry constraint: displace along that mode and re-run OptTS (or use a better Hessian, e.g. Recalc_Hess), keeping the large reactive mode.

## Q3. How good is the barrier from DFT? (~9 min)

Butadiene + ethene → cyclohexene. Electronic energies (kJ/mol) in def2-TZVP at one geometry:

| method | ΔE‡ | ΔE (reaction) |
|---|---|---|
| HF | 194 | −148 |
| MP2 | 59 | −206 |
| PBE0 | 82 | −207 |
| PBE0-D3(BJ) | 67 | −220 |
| B3LYP | 107 | −146 |
| B3LYP-D3(BJ) | 79 | −169 |
| ωB97M-V | 90 | −198 |
| CCSD(T) | 93 | −185 |

(a) Take CCSD(T) as the reference. Which methods are within 15 kJ/mol for the barrier? Which are
too high and which too low?

(b) Adding D3(BJ) lowers the barrier and makes the reaction more exothermic. Why does dispersion
matter more at the TS than for the separated reactants?

(c) PBE0-D3(BJ) barriers in def2-SVP / TZVP / QZVP: 60 / 67 / 68 kJ/mol;
reaction energies −245 / −220 / −218 kJ/mol. Which quantity is more basis-sensitive?
What do you conclude about def2-SVP?

(d) You must screen 50 catalysts of 80 atoms. Which method would you use, and how would you check it?

**Answer.** (a) Errors in the barrier vs CCSD(T) (93 kJ/mol): HF +101, MP2 −34, PBE0 −11, PBE0-D3(BJ) −26, B3LYP +14, B3LYP-D3(BJ) −14, ωB97M-V −3. Within 15: PBE0, B3LYP, B3LYP-D3(BJ), ωB97M-V. HF is far too high (no correlation); MP2 and PBE0-D3(BJ) are too low, B3LYP slightly too high; the range-separated meta-hybrid ωB97M-V (with nonlocal correlation, ORCA `! wB97M-V`) is closest. (b) The TS has the two fragments close (about 2.3 Å) so many atom pairs attract through dispersion, while the separated reactants have none between them. D3 therefore stabilizes the TS and the compact product more than the reactants: it lowers the barrier by 15 kJ/mol for PBE0 and 28 kJ/mol for B3LYP. Whether the result then agrees better with CCSD(T) depends on the functional: B3LYP without D3 is too high, with D3 too low; D3 corrected PBE0 undershoots. (c) The reaction energy (def2-SVP is about 28 kJ/mol too exothermic) is far more basis-sensitive than the barrier (8 kJ/mol): forming two new bonds in a small basis gives a large basis-set superposition error. TZVP is within a few kJ/mol of QZVP; use SVP only for geometries. (d) A hybrid functional with dispersion (B3LYP-D3(BJ), PBE0-D3(BJ), or ωB97M-V, which costs more because of the nonlocal term) on TZVP geometries, after benchmarking one or two model systems against DLPNO-CCSD(T) or CCSD(T)/CBS; compare relative barriers, not absolute ones.

## Q4. From electronic barrier to a rate (~8 min)

Butadiene + ethene at 298.15 K (kJ/mol): electronic barrier ΔE‡ = 93 (CCSD(T)), ΔZPE‡ = +10,
thermal energy and pV terms −6, and −TΔS‡ = +54 for a 1 atm standard state.

(a) Calculate ΔH‡ and ΔG‡ (1 atm). The experimental activation energy is about 115 kJ/mol; for a bimolecular
gas-phase reaction E_a = ΔH‡ + 2RT. Compare.

(b) Why is −TΔS‡ so large? Would it be as large for an intramolecular reaction?

(c) The standard state for a rate constant in M⁻¹ s⁻¹ is 1 M, not 1 atm: add RT ln(24.465) = 7.9 kJ/mol.
Calculate k and, for [butadiene] = [ethene] = 1 M, the half-life t½ = 1/(k[A]₀).

**Answer.** (a) ΔH‡ = 93 +10 −6 = 97 kJ/mol, so E_a = ΔH‡ + 2RT = 102 kJ/mol, −13 kJ/mol from the experimental ≈ 115 (CCSD(T)/def2-TZVP is not at the basis-set limit, and the thermal terms come from PBE0/def2-SVP). ΔG‡ (1 atm) = 151 kJ/mol. (b) Two molecules become one rigid, loosely bound complex, so three translational and three rotational degrees of freedom are lost; this costs about 50 kJ/mol of −TΔS at 298 K. An intramolecular reaction only loses a few internal rotations, so its −TΔS‡ is small. (c) ΔG‡ (1 M) = 159 kJ/mol; k = 8 × 10⁻¹⁶ M⁻¹ s⁻¹; t½ = 1/k = 4 × 10⁷ years: at room temperature this Diels–Alder reaction does not happen on a human time scale, which is why it is run hot (a few hundred °C). Note that −TΔS‡ + the standard-state term (about 60 kJ/mol) is typical of Diels–Alder reactions, whose activation entropies are around −150 to −180 J/(mol K).
