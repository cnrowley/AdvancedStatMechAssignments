# CHEM 3102 — Worksheet 5 ANSWER KEY: Density Functional Theory

## Q1. Climbing Jacob's ladder (~6 min)

Place each functional on its rung of Jacob's ladder (LDA, GGA, meta-GGA, hybrid, double hybrid)
and state which ingredient puts it there:

SVWN, PBE, BLYP, TPSS, r²SCAN, B3LYP, PBE0, ωB97X-D, B2PLYP

Which of them would you expect to be the most expensive? Why?

**Answer.** LDA: SVWN (ρ only). GGA: PBE, BLYP (+∇ρ). meta-GGA: TPSS, r²SCAN (+ kinetic energy density τ). Hybrid: B3LYP (20% HF exchange), PBE0 (25%), ωB97X-D (range-separated hybrid, plus dispersion). Double hybrid: B2PLYP (HF exchange + MP2-like correlation). B2PLYP is the most expensive: it needs an MP2 step (N⁵), whereas hybrids are ~N⁴ and GGAs ~N³ with RI.

## Q2. Self-interaction in a one-electron molecule (~8 min)

For H₂⁺ there is only one electron, so the exact energy has no electron–electron interaction at
all: the Coulomb energy J[ρ] must be cancelled exactly by the exchange–correlation energy.
Look at the H₂⁺ → H + H⁺ figure on the slide.

(a) Hartree–Fock is exact for this system. Why?  (b) Which functional has the largest error at large R,
and in which direction?  (c) Why does adding HF exchange (PBE0, B3LYP) reduce the error?

(d) Name one chemical problem where this "delocalization error" matters.

**Answer.** (a) For one electron J and K cancel exactly (J₁₁ = K₁₁), so there is no self-interaction, and there is no correlation with only one electron. (b) PBE: far too low (too stable) at large R; the electron is spread over both protons, which approximate functionals favour. (c) HF exchange cancels the Coulomb self-interaction exactly; a fraction of it removes part of the error. (d) Any of: charge-transfer complexes/excitations, barrier heights (too low), radical cations of dimers, dissociation of odd-electron bonds, band gaps/HOMO energies too small, spurious delocalized charges in ion–solvent clusters.

## Q3. Estimating dispersion (~8 min)

For two Ar atoms the C₆ coefficient is 64.3 E_h·bohr⁶. The experimental equilibrium distance is
3.76 Å and the well depth 1.19 kJ/mol.

(a) Convert 3.76 Å to bohr and evaluate E_disp = −C₆/R⁶ in E_h and kJ/mol.

(b) Becke–Johnson damping replaces R⁶ by R⁶ + R₀⁶. With R₀ = 3.0 Å (5.67 bohr), recompute.

(c) Why must the dispersion correction be damped at short R?

(d) The D3 parameters (s₈, a₁, a₂) are fitted separately for each functional. Why?

**Answer.** (a) R = 3.76/0.52918 = 7.105 bohr; R⁶ = 1.287 × 10⁵; E = −5.0 × 10⁻⁴ E_h = −1.31 kJ/mol. (b) R₀⁶ = 3.3 × 10⁴; E = −64.3/1.62 × 10⁵ = −4.0 × 10⁻⁴ E_h = −1.04 kJ/mol (the C₈ term adds more). (c) −C₆/R⁶ diverges as R → 0, and at short range the functional already describes part of the correlation (double counting). (d) Each functional already contains a different amount of short-range correlation (some bind weakly, some are repulsive), so the damping that joins the correction to the functional must be tuned to each functional. They are not fitted per basis set.

## Q4. Which functional? (~8 min)

Suggest a functional (and dispersion correction) for each, with a one-line reason:

(a) Geometry optimization of a 150-atom organic molecule on a laptop.

(b) Barrier height of an organic SN2 reaction.

(c) Binding energy of a π-stacked benzene dimer.

(d) A student reports a reaction energy with "B3LYP/6-31G(d)", no dispersion. Name two things
you would change and why.

**Answer.** (a) A GGA or meta-GGA with RI and dispersion, e.g. PBE-D3(BJ)/def2-SVP or r²SCAN-3c (cheap, good geometries). (b) A hybrid or range-separated hybrid, e.g. PBE0-D3(BJ), ωB97X-D or ωB97M-V with def2-TZVP(D): HF exchange reduces the barrier underestimation of GGAs. (c) Any functional with dispersion correction, e.g. PBE0-D3(BJ) or ωB97X-D: without it, stacking is unbound. (d) Add a dispersion correction (D3(BJ)) and use a larger basis (def2-TZVP); 6-31G(d) has large basis-set incompleteness and BSSE. Possibly a more modern functional.
