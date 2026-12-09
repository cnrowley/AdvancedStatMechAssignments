# CHEM 3102 — Worksheet 5: Density Functional Theory

Name: ______________________________     Date: ______________

*1 E_h = 2625.5 kJ/mol; 1 bohr = 0.52918 Å.*

## Q1. Climbing Jacob's ladder (~6 min)

Place each functional on its rung of Jacob's ladder (LDA, GGA, meta-GGA, hybrid, double hybrid)
and state which ingredient puts it there:

SVWN, PBE, BLYP, TPSS, r²SCAN, B3LYP, PBE0, ωB97X-D, B2PLYP

Which of them would you expect to be the most expensive? Why?

## Q2. Self-interaction in a one-electron molecule (~8 min)

For H₂⁺ there is only one electron, so the exact energy has no electron–electron interaction at
all: the Coulomb energy J[ρ] must be cancelled exactly by the exchange–correlation energy.
Look at the H₂⁺ → H + H⁺ figure on the slide.

(a) Hartree–Fock is exact for this system. Why?  (b) Which functional has the largest error at large R,
and in which direction?  (c) Why does adding HF exchange (PBE0, B3LYP) reduce the error?

(d) Name one chemical problem where this "delocalization error" matters.

## Q3. Estimating dispersion (~8 min)

For two Ar atoms the C₆ coefficient is 64.3 E_h·bohr⁶. The experimental equilibrium distance is
3.76 Å and the well depth 1.19 kJ/mol.

(a) Convert 3.76 Å to bohr and evaluate E_disp = −C₆/R⁶ in E_h and kJ/mol.

(b) Becke–Johnson damping replaces R⁶ by R⁶ + R₀⁶. With R₀ = 3.0 Å (5.67 bohr), recompute.

(c) Why must the dispersion correction be damped at short R?

(d) The D3 parameters (s₈, a₁, a₂) are fitted separately for each functional. Why?

## Q4. Which functional? (~8 min)

Suggest a functional (and dispersion correction) for each, with a one-line reason:

(a) Geometry optimization of a 150-atom organic molecule on a laptop.

(b) Barrier height of an organic SN2 reaction.

(c) Binding energy of a π-stacked benzene dimer.

(d) A student reports a reaction energy with "B3LYP/6-31G(d)", no dispersion. Name two things
you would change and why.
