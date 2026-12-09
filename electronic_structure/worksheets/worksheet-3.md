# CHEM 3102 — Worksheet 3: Basis Sets

Name: ______________________________     Date: ______________

*Shell notation: [3s2p1d] means three s, two p and one d contracted shells.*

## Q1. Decoding basis-set names (~6 min)

For each basis set below, state:

(i) how many functions describe each valence orbital ("zeta");

(ii) which polarization functions are added, and to which atoms;

(iii) whether diffuse functions are present.

Basis sets: **6-31G(d)**, **6-311+G(d,p)**, **cc-pVTZ**, **aug-cc-pVDZ**, **def2-TZVP**

## Q2. Counting basis functions (~8 min)

Use spherical (pure) d and f functions: 5 d and 7 f functions per shell.
Shell compositions: cc-pVDZ: H [2s1p], C–Ne [3s2p1d]; cc-pVTZ: H [3s2p1d], C–Ne [4s3p2d1f];
aug- adds one more s, p, d, … shell (one of each angular momentum already present) to every atom.

(a) How many basis functions for H₂O in cc-pVDZ? (b) In aug-cc-pVDZ? (c) For CH₄ in cc-pVTZ?

(d) 6-31G(d) for H₂O with *Cartesian* d functions (6 per shell) gives 19 functions. How many with
spherical d? Why can two programs report different numbers of basis functions for the "same" basis?

## Q3. Inside a contracted function (~7 min)

The STO-3G hydrogen 1s function is a fixed sum of three Gaussian primitives
φ(r) = Σ dᵢ Nᵢ exp(−αᵢ r²) with α = 3.425, 0.624, 0.169 bohr⁻² and d = 0.154, 0.535, 0.445.

(a) Which primitive describes the region close to the nucleus, and which the tail? Explain.

(b) In an SCF calculation, which numbers are optimized: the αᵢ, the dᵢ, or neither?

(c) STO-3G for H₂O uses one contracted function for every occupied atomic orbital. How many
contracted functions and how many primitives are there in total?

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

## Q5. Choosing a basis set (~6 min)

Choose the most suitable basis set from {def2-SVP, def2-TZVP, def2-TZVPD or aug-cc-pVTZ,
cc-pVQZ} for each task and justify it in one line:

(a) Geometry optimization of a 120-atom organic molecule.

(b) Electron affinity of F (F → F⁻).

(c) A Ru(II) catalyst: final reaction energy (what is special about Ru?).

(d) Benchmark CCSD(T) energy of a small molecule, to be extrapolated to the basis-set limit.
