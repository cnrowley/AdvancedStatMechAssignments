# CHEM 3102 — Worksheet 7: Transition States and Rates

Name: ______________________________     Date: ______________

*k_B T/h = 6.21 × 10¹² s⁻¹ at 298.15 K; R = 8.314 J/(K mol); 1 E_h = 2625.5 kJ/mol.*

## Q1. The Eyring equation (~8 min)

k = (k_B T/h) exp(−ΔG‡/RT), with k_B T/h = 6.21 × 10¹² s⁻¹ at 298 K and RT = 2.479 kJ/mol.

(a) Calculate k and the half-life t½ = ln 2/k for ΔG‡ = 80 and 100 kJ/mol at 298 K.

(b) By how much must ΔG‡ change to change k by a factor of 10 at 298 K?

(c) DFT barrier heights are often uncertain by ±10 kJ/mol. What does that mean for a predicted rate?

## Q2. Is it really a transition state? (~7 min)

An OptTS calculation converged. List the checks you would make before trusting the structure,
and say what each one tells you. Then: the frequency calculation shows two imaginary frequencies,
1250i and 85i cm⁻¹. What is this, and what do you do?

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

## Q4. From electronic barrier to a rate (~8 min)

Butadiene + ethene at 298.15 K (kJ/mol): electronic barrier ΔE‡ = 93 (CCSD(T)), ΔZPE‡ = +10,
thermal energy and pV terms −6, and −TΔS‡ = +54 for a 1 atm standard state.

(a) Calculate ΔH‡ and ΔG‡ (1 atm). The experimental activation energy is about 115 kJ/mol; for a bimolecular
gas-phase reaction E_a = ΔH‡ + 2RT. Compare.

(b) Why is −TΔS‡ so large? Would it be as large for an intramolecular reaction?

(c) The standard state for a rate constant in M⁻¹ s⁻¹ is 1 M, not 1 atm: add RT ln(24.465) = 7.9 kJ/mol.
Calculate k and, for [butadiene] = [ethene] = 1 M, the half-life t½ = 1/(k[A]₀).
