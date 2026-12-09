# CHEM 3102 — Worksheet 3 ANSWER KEY: Basis Sets

## Q1. Decoding basis-set names (~6 min)

For each basis set below, state:

(i) how many functions describe each valence orbital ("zeta");

(ii) which polarization functions are added, and to which atoms;

(iii) whether diffuse functions are present.

Basis sets: **6-31G(d)**, **6-311+G(d,p)**, **cc-pVTZ**, **aug-cc-pVDZ**, **def2-TZVP**

**Answer.** (a) core 1 contracted fn (6 primitives); valence split into 2 (3 + 1 primitives) → double-zeta; d on heavy atoms only; no diffuse. (b) triple-zeta valence (3 + 1 + 1); + = diffuse sp on heavy atoms; d on heavy atoms, p on H. (c) correlation-consistent polarized valence triple-zeta: 2d1f on C–Ne, 2p1d on H; no diffuse. (d) double-zeta with d (p on H), plus one diffuse function of each angular momentum on all atoms. (e) Karlsruhe triple-zeta valence with polarization (2d1f on C–Ne, 1p on H); no diffuse.

## Q2. Counting basis functions (~8 min)

Use spherical (pure) d and f functions: 5 d and 7 f functions per shell.
Shell compositions: cc-pVDZ: H [2s1p], C–Ne [3s2p1d]; cc-pVTZ: H [3s2p1d], C–Ne [4s3p2d1f];
aug- adds one more s, p, d, … shell (one of each angular momentum already present) to every atom.

(a) How many basis functions for H₂O in cc-pVDZ? (b) In aug-cc-pVDZ? (c) For CH₄ in cc-pVTZ?

(d) 6-31G(d) for H₂O with *Cartesian* d functions (6 per shell) gives 19 functions. How many with
spherical d? Why can two programs report different numbers of basis functions for the "same" basis?

**Answer.** (a) O: 3 + 2·3 + 5 = 14; H: 2 + 3 = 5 each → 24. (b) O adds s + p + d = 1 + 3 + 5 = 9 → 23; H adds s + p = 4 → 9 each → 41. (c) C: 4 + 9 + 10 + 7 = 30; H: 3 + 6 + 5 = 14 each → 30 + 56 = 86. (d) 18. Gaussian uses Cartesian d (6D) for Pople bases by default; ORCA and most others use spherical (5D). Energies differ slightly, so always report the program and settings.

## Q3. Inside a contracted function (~7 min)

The STO-3G hydrogen 1s function is a fixed sum of three Gaussian primitives
φ(r) = Σ dᵢ Nᵢ exp(−αᵢ r²) with α = 3.425, 0.624, 0.169 bohr⁻² and d = 0.154, 0.535, 0.445.

(a) Which primitive describes the region close to the nucleus, and which the tail? Explain.

(b) In an SCF calculation, which numbers are optimized: the αᵢ, the dᵢ, or neither?

(c) STO-3G for H₂O uses one contracted function for every occupied atomic orbital. How many
contracted functions and how many primitives are there in total?

**Answer.** (a) Large α = steep, compact Gaussian → near the nucleus (α = 3.425); small α = 0.169 → slowly decaying tail. (b) Neither: exponents and contraction coefficients are fixed when the basis set is made; the SCF only optimizes the MO coefficients C that combine the contracted functions. (c) O: 1s, 2s, 2p_x, 2p_y, 2p_z = 5; each H: 1 → 7 contracted functions, 7 × 3 = 21 primitives.

## Q4. Basis-set convergence (~7 min)

Water at a fixed geometry (PySCF):

| basis | K | E_HF / E_h | E_corr(MP2) / mE_h |
|---|---|---|---|
| cc-pVDZ | 24 | -76.02680 | -201.6 |
| cc-pVTZ | 58 | -76.05717 | -261.5 |
| cc-pVQZ | 115 | -76.06484 | -282.8 |
| cc-pV5Z | 201 | -76.06709 | -291.5 |

(a) Calculate the change in E_HF and in E_corr for each step DZ→TZ, TZ→QZ and QZ→5Z.
Which converges faster?

(b) The cost of HF grows roughly as K⁴. How much more expensive is cc-pV5Z than cc-pVTZ?

(c) Is cc-pVTZ HF energy within 1 kJ/mol of the HF limit? Is the MP2 correlation energy?

**Answer.** (a) cc-pVDZ→cc-pVTZ: ΔE_HF = -30.4 mE_h, ΔE_corr = -59.8 mE_h; cc-pVTZ→cc-pVQZ: ΔE_HF = -7.7 mE_h, ΔE_corr = -21.3 mE_h; cc-pVQZ→cc-pV5Z: ΔE_HF = -2.3 mE_h, ΔE_corr = -8.7 mE_h. The HF energy changes shrink by a factor of ~4–5 per step; the correlation energy changes shrink slowly, so E_corr converges much more slowly. (b) (201/58)⁴ ≈ 144×. (c) No for both, but very different: cc-pVTZ is 26 kJ/mol above the 5Z HF energy and 79 kJ/mol above the 5Z correlation energy (and 5Z is itself not converged for E_corr). Total energies converge slowly; energy differences converge faster because errors cancel.

## Q5. Choosing a basis set (~6 min)

Choose the most suitable basis set from {def2-SVP, def2-TZVP, def2-TZVPD or aug-cc-pVTZ,
cc-pVQZ} for each task and justify it in one line:

(a) Geometry optimization of a 120-atom organic molecule.

(b) Electron affinity of F (F → F⁻).

(c) A Ru(II) catalyst: final reaction energy (what is special about Ru?).

(d) Benchmark CCSD(T) energy of a small molecule, to be extrapolated to the basis-set limit.

**Answer.** (a) def2-SVP (or a DFT-optimized geometry with def2-SVP; geometries converge fast with basis). (b) def2-TZVPD or aug-cc-pVTZ: anions need diffuse functions. (c) def2-TZVP: for Ru the def2 sets automatically use a 28-electron effective core potential that replaces the core electrons and includes scalar relativistic effects. (d) cc-pVQZ (with cc-pVTZ) for two-point extrapolation; the cc-pVXZ family is designed for systematic convergence.
