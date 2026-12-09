# CHEM 3102 — Worksheet 6: Structures, Frequencies and Thermochemistry

Name: ______________________________     Date: ______________

*1 E_h = 2625.5 kJ/mol = 219 474.6 cm⁻¹. Imaginary frequencies are printed as negative numbers by ORCA.*

## Q1. Stationary points (~7 min)

(a) How many internal (vibrational) degrees of freedom do H₂O, CO₂ and benzene have?

(b) A geometry optimization converges and the frequency calculation gives these lowest
frequencies (cm⁻¹). Classify each stationary point and say what you would do next:

  (i) 45, 112, 260, …   (ii) −1530 (i.e. 1530i), 210, 380, …   (iii) −38, 95, 140, …

## Q2. A frequency from a potential energy curve (~8 min)

Near its minimum the H₂⁺ curve is E(R) ≈ E_e + ½k(R − R_e)² with k = 0.105 E_h/bohr².
The reduced mass of two protons is μ = m_p/2 = 918.1 m_e.

(a) In atomic units ω = √(k/μ). Evaluate ω and convert to a wavenumber (1 E_h = 219 474.6 cm⁻¹).

(b) The exact value is ω_e = 2322 cm⁻¹. Why does a harmonic analysis of the *exact* PES still not
give the observed fundamental frequency (2191 cm⁻¹)?

(c) Predict ω_e for D₂⁺ (no new calculation needed).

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
