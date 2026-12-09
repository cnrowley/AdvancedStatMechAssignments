# CHEM 3102 — Worksheet 6 ANSWER KEY: Structures, Frequencies and Thermochemistry

## Q1. Stationary points (~7 min)

(a) How many internal (vibrational) degrees of freedom do H₂O, CO₂ and benzene have?

(b) A geometry optimization converges and the frequency calculation gives these lowest
frequencies (cm⁻¹). Classify each stationary point and say what you would do next:

  (i) 45, 112, 260, …   (ii) −1530 (i.e. 1530i), 210, 380, …   (iii) −38, 95, 140, …

**Answer.** (a) 3N − 6 for non-linear, 3N − 5 for linear: H₂O 3, CO₂ 4, benzene 30. (b)(i) All real: a minimum (check it is the lowest conformer). (ii) One large imaginary frequency: a first-order saddle point (transition state); if you wanted a minimum, displace along the mode and re-optimize; if you wanted a TS, animate the mode to check it is the right reaction. (iii) A small imaginary frequency: usually a not-quite-converged optimization or a coarse grid (e.g. methyl rotation); tighten convergence (TightOpt, finer grid) or displace along the mode and re-optimize.

## Q2. A frequency from a potential energy curve (~8 min)

Near its minimum the H₂⁺ curve is E(R) ≈ E_e + ½k(R − R_e)² with k = 0.105 E_h/bohr².
The reduced mass of two protons is μ = m_p/2 = 918.1 m_e.

(a) In atomic units ω = √(k/μ). Evaluate ω and convert to a wavenumber (1 E_h = 219 474.6 cm⁻¹).

(b) The exact value is ω_e = 2322 cm⁻¹. Why does a harmonic analysis of the *exact* PES still not
give the observed fundamental frequency (2191 cm⁻¹)?

(c) Predict ω_e for D₂⁺ (no new calculation needed).

**Answer.** (a) ω = √(0.105/918.1) = 0.01069 E_h → 2347 cm⁻¹. (b) The real potential is anharmonic: it is softer than the parabola at large R, so the 0 → 1 spacing is lower than ω_e. (c) The PES is the same (Born–Oppenheimer), only μ changes: μ doubles, so ω_e(D₂⁺) = ω_e(H₂⁺)/√2 ≈ 1640 cm⁻¹ (exact 1642).

## Q3. Thermochemistry of ammonia synthesis (~10 min)

PBE0/def2-TZVP results (ORCA-style output, E_h):

| species | E_el / E_h | ZPE / E_h | H(298 K) / E_h | G(298 K) / E_h |
|---|---|---|---|---|
| N₂ | -109.44630 | 0.00566 | -109.43734 | -109.45906 |
| H₂ | -1.16821 | 0.01006 | -1.15485 | -1.16965 |
| NH₃ | -56.51308 | 0.03448 | -56.47478 | -56.49662 |

(a) Calculate ΔE_el, Δ(E_el + ZPE), ΔH₂₉₈ and ΔG₂₉₈ for N₂ + 3 H₂ → 2 NH₃ in kJ/mol.

(b) Experiment: ΔH₂₉₈ = −91.8 kJ/mol (gas phase). How good is the calculation?

(c) Why is ΔG much less negative than ΔH? Use the sign of ΔS.

**Answer.** (a) ΔE_el = -197.5; Δ(E_el + ZPE) = -110.5; ΔH₂₉₈ = -125.2; ΔG₂₉₈ = -66.3 kJ/mol. (b) Error -33.4 kJ/mol (pairs of N≡N/H–H vs N–H bonds are a tough test). (c) Four gas molecules become two: ΔS < 0 (≈ −200 J/(K mol)), so −TΔS is large and positive at 298 K. Note: ΔH_f(NH₃, g) = −45.9 kJ/mol.

## Q4. Bug hunt: ORCA on Nibi (~8 min)

Find at least five problems in this job script and input (closed-shell NH₃):

```
#!/bin/bash
#SBATCH --account=def-someprof
#SBATCH --ntasks=4
#SBATCH --mem-per-cpu=2000M
#SBATCH --time=0-02:00
module load orca
orca nh3.inp > nh3.out

----- nh3.inp -----
! PBE0/def2TZVP Opt freq
%pal nprocs 8 end
%maxcore 4000
* xyz 0 2
N   0.000   0.000   0.000
H   0.000   0.940   0.380
H   0.814  -0.470   0.380
H  -0.814  -0.470   0.380
```

**Answer.** (1) "PBE0/def2TZVP" is not ORCA syntax: use "! PBE0 D3BJ def2-TZVP Opt Freq" (separate keywords, hyphen in def2-TZVP; add dispersion). (2) Multiplicity 2 for a closed-shell molecule: should be "* xyz 0 1". (3) Missing the closing "*" after the coordinates. (4) %pal nprocs 8 but only 4 SLURM tasks: they must match. (5) %maxcore 4000 MB per core but only 2000 MB/cpu requested: maxcore should be ~75% of the memory per core (e.g. 1500). (6) Parallel ORCA must be called with its full path: $EBROOTORCA/orca nh3.inp > nh3.out. (7) Load the toolchain and a specific version: module load StdEnv/2023 gcc/12.3 openmpi/4.1.5 orca/6.0.1 (versions: "module spider orca").
