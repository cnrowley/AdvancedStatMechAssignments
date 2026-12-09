"""Lecture 3 - Basis sets."""
import numpy as np
from common import F, HK, bname

NUM = 3
TITLE = 'Basis Sets: Representing Orbitals on a Computer'
SECTION = 'Basis Sets'


def conv_rows(D):
    sv = {r['basis']: r for r in D['water.json']['survey']}
    rows = [['basis', 'K', 'E_{HF} / E_{h}', 'E_{corr}(MP2) / mE_{h}']]
    for b in ('cc-pvdz', 'cc-pvtz', 'cc-pvqz', 'cc-pv5z'):
        r = sv[b]
        rows.append([bname(b), str(r['nbasis']), f"{r['E_hf']:.5f}", f"{1000 * r['E_mp2corr']:.1f}"])
    return rows


def worksheet(D):
    rows = conv_rows(D)
    tmd = '\n'.join(['| basis | K | E_HF / E_h | E_corr(MP2) / mE_h |', '|---|---|---|---|'] +
                    ['| ' + ' | '.join(r) + ' |' for r in rows[1:]])
    Q = []
    Q.append(dict(
        title='Decoding basis-set names', minutes=6,
        md='''For each basis set below, state:
(i) how many functions describe each valence orbital ("zeta");
(ii) which polarization functions are added, and to which atoms;
(iii) whether diffuse functions are present.

Basis sets: **6-31G(d)**, **6-311+G(d,p)**, **cc-pVTZ**, **aug-cc-pVDZ**, **def2-TZVP**''',
        slide=['For each: (i) zeta level of the valence shell, (ii) polarization functions (on which atoms?), '
               '(iii) diffuse functions?',
               ('-', '(a) 6-31G(d)'), ('-', '(b) 6-311+G(d,p)'), ('-', '(c) cc-pVTZ'),
               ('-', '(d) aug-cc-pVDZ'), ('-', '(e) def2-TZVP')],
        answer='(a) core 1 contracted fn (6 primitives); valence split into 2 (3 + 1 primitives) → '
               'double-zeta; d on heavy atoms only; no diffuse. (b) triple-zeta valence (3 + 1 + 1); '
               '+ = diffuse sp on heavy atoms; d on heavy atoms, p on H. (c) correlation-consistent '
               'polarized valence triple-zeta: 2d1f on C–Ne, 2p1d on H; no diffuse. (d) double-zeta '
               'with d (p on H), plus one diffuse function of each angular momentum on all atoms. '
               '(e) Karlsruhe triple-zeta valence with polarization (2d1f on C–Ne, 1p on H); no diffuse.'))
    Q.append(dict(
        title='Counting basis functions', minutes=8,
        md='''Use spherical (pure) d and f functions: 5 d and 7 f functions per shell.
Shell compositions: cc-pVDZ: H [2s1p], C–Ne [3s2p1d]; cc-pVTZ: H [3s2p1d], C–Ne [4s3p2d1f];
aug- adds one more s, p, d, … shell (one of each angular momentum already present) to every atom.

(a) How many basis functions for H₂O in cc-pVDZ? (b) In aug-cc-pVDZ? (c) For CH₄ in cc-pVTZ?
(d) 6-31G(d) for H₂O with *Cartesian* d functions (6 per shell) gives 19 functions. How many with
spherical d? Why can two programs report different numbers of basis functions for the "same" basis?''',
        slide=['Spherical functions: 5 d, 7 f per shell',
               ('-', 'cc-pVDZ: H [2s1p], C–Ne [3s2p1d];   cc-pVTZ: H [3s2p1d], C–Ne [4s3p2d1f]'),
               ('-', 'aug-: one extra shell of each angular momentum on every atom'),
               '(a) H₂O in cc-pVDZ   (b) H₂O in aug-cc-pVDZ   (c) CH₄ in cc-pVTZ',
               '(d) H₂O/6-31G(d) has 19 functions with Cartesian d (6 per shell). With spherical d? '
               'Why might two programs disagree?'],
        answer='(a) O: 3 + 2·3 + 5 = 14; H: 2 + 3 = 5 each → 24. (b) O adds s + p + d = 1 + 3 + 5 = 9 → 23; '
               'H adds s + p = 4 → 9 each → 41. (c) C: 4 + 9 + 10 + 7 = 30; H: 3 + 6 + 5 = 14 each → 30 + 56 = 86. '
               '(d) 18. Gaussian uses Cartesian d (6D) for Pople bases by default; ORCA and most others use '
               'spherical (5D). Energies differ slightly, so always report the program and settings.'))
    Q.append(dict(
        title='Inside a contracted function', minutes=7,
        md='''The STO-3G hydrogen 1s function is a fixed sum of three Gaussian primitives
φ(r) = Σ dᵢ Nᵢ exp(−αᵢ r²) with α = 3.425, 0.624, 0.169 bohr⁻² and d = 0.154, 0.535, 0.445.

(a) Which primitive describes the region close to the nucleus, and which the tail? Explain.
(b) In an SCF calculation, which numbers are optimized: the αᵢ, the dᵢ, or neither?
(c) STO-3G for H₂O uses one contracted function for every occupied atomic orbital. How many
contracted functions and how many primitives are there in total?''',
        slide=['STO-3G H 1s:  φ(r) = Σ d_{i} N_{i} exp(−α_{i} r²)',
               ('table', [['primitive', 'α_{i} / bohr⁻²', 'd_{i}'], ['1', '3.425', '0.154'],
                          ['2', '0.624', '0.535'], ['3', '0.169', '0.445']], dict(size=13, col_w=[1.4, 1.6, 1.2])),
               '(a) Which primitive is near the nucleus? Which is the tail?',
               '(b) Which numbers does the SCF optimize: α_{i}, d_{i}, or neither?',
               '(c) H₂O in STO-3G: number of contracted functions and of primitives?'],
        fig='contraction',
        answer='(a) Large α = steep, compact Gaussian → near the nucleus (α = 3.425); small α = 0.169 → '
               'slowly decaying tail. (b) Neither: exponents and contraction coefficients are fixed when '
               'the basis set is made; the SCF only optimizes the MO coefficients C that combine the '
               'contracted functions. (c) O: 1s, 2s, 2p_x, 2p_y, 2p_z = 5; each H: 1 → 7 contracted functions, '
               '7 × 3 = 21 primitives.'))
    Q.append(dict(
        title='Basis-set convergence', minutes=7,
        md=f'''Water at a fixed geometry (PySCF):

{tmd}

(a) Calculate the change in E_HF and in E_corr for each step DZ→TZ, TZ→QZ and QZ→5Z.
Which converges faster?
(b) The cost of HF grows roughly as K⁴. How much more expensive is cc-pV5Z than cc-pVTZ?
(c) Is cc-pVTZ HF energy within 1 kJ/mol of the HF limit? Is the MP2 correlation energy?''',
        slide=[('table', rows, dict(size=13, col_w=[1.6, 0.8, 2.0, 2.4])),
               '(a) Change in E_{HF} and E_{corr} per step DZ→TZ→QZ→5Z. Which converges faster?',
               '(b) Cost ∝ K⁴: how much more expensive is 5Z than TZ?',
               '(c) Is cc-pVTZ within 1 kJ/mol of the limit for E_{HF}? For E_{corr}?'],
        answer=_conv_answer(D)))
    Q.append(dict(
        title='Choosing a basis set', minutes=6,
        md='''Choose the most suitable basis set from {def2-SVP, def2-TZVP, def2-TZVPD or aug-cc-pVTZ,
cc-pVQZ} for each task and justify it in one line:

(a) Geometry optimization of a 120-atom organic molecule.
(b) Electron affinity of F (F → F⁻).
(c) A Ru(II) catalyst: final reaction energy (what is special about Ru?).
(d) Benchmark CCSD(T) energy of a small molecule, to be extrapolated to the basis-set limit.''',
        slide=['Pick from: def2-SVP, def2-TZVP, def2-TZVPD / aug-cc-pVTZ, cc-pVQZ',
               '(a) Geometry optimization of a 120-atom organic molecule',
               '(b) Electron affinity of F (F → F⁻)',
               '(c) Ru(II) catalyst, final reaction energy. What is special about Ru?',
               '(d) Benchmark CCSD(T) energy of a small molecule for CBS extrapolation'],
        answer='(a) def2-SVP (or a DFT-optimized geometry with def2-SVP; geometries converge fast with '
               'basis). (b) def2-TZVPD or aug-cc-pVTZ: anions need diffuse functions. (c) def2-TZVP: for Ru '
               'the def2 sets automatically use a 28-electron effective core potential that replaces the '
               'core electrons and includes scalar relativistic effects. (d) cc-pVQZ (with cc-pVTZ) for '
               'two-point extrapolation; the cc-pVXZ family is designed for systematic convergence.'))
    return dict(title='Basis Sets', questions=Q,
                intro='Shell notation: [3s2p1d] means three s, two p and one d contracted shells.')


def _conv_answer(D):
    sv = {r['basis']: r for r in D['water.json']['survey']}
    bs = ['cc-pvdz', 'cc-pvtz', 'cc-pvqz', 'cc-pv5z']
    s = []
    for a, b in zip(bs[:-1], bs[1:]):
        s.append(f"{bname(a)}→{bname(b)}: ΔE_HF = {1000 * (sv[b]['E_hf'] - sv[a]['E_hf']):.1f} mE_h, "
                 f"ΔE_corr = {1000 * (sv[b]['E_mp2corr'] - sv[a]['E_mp2corr']):.1f} mE_h")
    k = (sv['cc-pv5z']['nbasis'] / sv['cc-pvtz']['nbasis']) ** 4
    dhf = (sv['cc-pvtz']['E_hf'] - sv['cc-pv5z']['E_hf']) * HK
    dc = (sv['cc-pvtz']['E_mp2corr'] - sv['cc-pv5z']['E_mp2corr']) * HK
    return ('(a) ' + '; '.join(s) + '. The HF energy changes shrink by a factor of ~4–5 per step; the '
            'correlation energy changes shrink slowly, so E_corr converges much more slowly. '
            f'(b) ({sv["cc-pv5z"]["nbasis"]}/{sv["cc-pvtz"]["nbasis"]})⁴ ≈ {k:.0f}×. '
            f'(c) No for both, but very different: cc-pVTZ is {dhf:.0f} kJ/mol above the 5Z HF energy and '
            f'{dc:.0f} kJ/mol above the 5Z correlation energy (and 5Z is itself not converged for E_corr). '
            'Total energies converge slowly; energy differences converge faster because errors cancel.')


def slides(d, D, ws):
    Q = ws['questions']
    sv = {r['basis']: r for r in D['water.json']['survey']}
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): why basis sets 3 min; STO/GTO and contraction 10 min; Ex 3.3 7 min; split valence, '
        'polarization, diffuse 10 min; families 5 min; Ex 3.1 6 min; counting 3 min; Ex 3.2 8 min; cost and '
        'convergence 5 min; Ex 3.4 7 min; ECPs, choosing, ORCA 10 min; Ex 3.5 6 min (can be homework).'))
    d.content('Why Basis Sets Matter', [
        'Every MO is built from K basis functions: φ_{i} = Σ_{μ} C_{μi} χ_{μ}',
        'The basis set limits what shapes the orbitals can take',
        ('-', 'Lecture 1: two 1s functions recover only 63% of the H₂⁺ bond energy'),
        'K sets the cost: HF ~K⁴, CCSD(T) ~K⁷',
        'A complete basis (K → ∞) gives the **basis-set limit** for the chosen method',
        ('key', 'Choosing a basis set is a trade-off between accuracy and cost, and the wrong choice '
                'can be worse than a cheaper method'),
    ], fig=F('h2p_basis_ladder'), fig_w=3.9)
    d.content('Slater-Type Orbitals vs Gaussian-Type Orbitals', [
        '**STO** e^{−ζr}: correct cusp and tail.  **GTO** e^{−αr²}: no cusp, tail too short',
        'But Gaussian × Gaussian = Gaussian → integrals (μν|λσ) are fast and analytic',
        ('key', 'Use several Gaussians to imitate one Slater function: a **contracted** basis function', 15),
    ], fig=F('sto_vs_gto'), size=16)
    d.content('Contraction: STO-3G', [
        'Each basis function is a fixed linear combination of Gaussian **primitives**:',
        ('eq', r'\chi_\mu(r) = \sum_{i=1}^{3} d_{i\mu}\, g(\alpha_{i\mu}, r)'),
        'Exponents α and coefficients d are fixed when the basis set is made',
        'The SCF only optimizes the MO coefficients C_{μi}',
        'STO-3G: 3 Gaussians fitted to each Slater orbital',
        ('-', 'H uses ζ = 1.24, the optimal molecular value'),
    ], fig=F('contraction'), fig_w=4.1)
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'],
               fig=F('contraction'), fig_w=3.4, size=15)
    d.content('Minimal Basis Sets Are Too Rigid', [
        '**Minimal** (single-zeta): one function per occupied atomic orbital',
        ('-', 'H₂O in STO-3G: O 1s, 2s, 2p_{x}, 2p_{y}, 2p_{z} + H 1s × 2 = 7 functions'),
        'Atomic orbitals change size and shape in molecules',
        ('-', 'expand or contract with charge; distort toward bonding partners'),
        f"H₂O HF energy: STO-3G {sv['sto-3g']['E_hf']:.3f} vs HF limit ≈ {sv['cc-pv5z']['E_hf']:.3f} E_{{h}}",
        ('-', f"an error of {(sv['sto-3g']['E_hf'] - sv['cc-pv5z']['E_hf']) * HK:.0f} kJ/mol"),
        ('key', 'Three ways to add flexibility: **split valence**, **polarization**, **diffuse** functions'),
    ])
    d.content('Split Valence: Double- and Triple-Zeta', [
        'Use two (or three) functions of different size for each **valence** orbital',
        ('-', 'core orbitals hardly change in molecules: one function is enough'),
        'The SCF mixes inner and outer functions → orbital size adjusts to the environment',
        '**6-31G**: core = 6 primitives; valence = 3 + 1 primitives (double-zeta)',
        '**6-311G**: valence split three ways (triple-zeta)',
    ], fig=F('split_valence'), fig_w=4.0)
    d.content('Polarization Functions', [
        'Higher angular momentum than occupied: p on H, d on C/N/O, f on metals',
        'Mixing s + p shifts density off-centre, into bonds; essential for angles and correlation',
        ('key', '6-31G(d) = 6-31G∗: d on heavy atoms.  6-31G(d,p) = 6-31G∗∗: also p on H', 15),
    ], fig=F('polarization'))
    d.content('Diffuse Functions', [
        'Extra functions with very small exponents: long-range tails',
        'Needed when electrons are far from the nuclei:',
        ('-', '**anions** (F⁻, OH⁻, carboxylates), electron affinities'),
        ('-', 'Rydberg excited states, polarizabilities'),
        ('-', 'weak intermolecular interactions (H-bonds, dispersion)'),
        'Notation: 6-31**+**G (heavy atoms), 6-31**++**G (also H); **aug**-cc-pVXZ; def2-SVP**D**, def2-TZVP**D**',
        ('key', 'Diffuse functions can cause SCF convergence problems (near-linear dependence)', 15),
    ], fig=F('diffuse'), fig_w=3.8)
    d.content('Three Families of Basis Sets', [
        ('table', [['family', 'examples', 'designed for', 'notes'],
                   ['Pople', '6-31G(d), 6-311+G(d,p)', 'HF, DFT on organics', 'older; H–Kr; Cartesian d by default in Gaussian'],
                   ['Dunning', 'cc-pVDZ, cc-pVTZ, aug-cc-pVQZ', 'correlated methods', 'systematic X = D, T, Q, 5 → CBS extrapolation'],
                   ['Karlsruhe', 'def2-SVP, def2-TZVP, def2-QZVPP', 'DFT and general use', 'whole periodic table; ECPs beyond Kr']],
         dict(size=13, col_w=[1.2, 2.4, 2.0, 3.3])),
        '“cc-pVXZ”: **c**orrelation-**c**onsistent **p**olarized **V**alence X-**Z**eta',
        ('-', 'each step adds one more shell of every angular momentum'),
        '“def2-TZVP”: **T**riple-**Z**eta **V**alence + **P**olarization (second generation)',
        ('key', 'Good defaults: def2-SVP for geometries, def2-TZVP for energies; cc-pVXZ for wavefunction '
                'benchmarks'),
    ])
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    d.content('Counting Basis Functions', [
        ('table', [['basis', 'H', 'C, N, O', 'H₂O (K)'],
                   ['STO-3G', '1s = 1', '2s1p = 5', str(sv['sto-3g']['nbasis'])],
                   ['6-31G(d)', '2s = 2', '3s2p1d = 14', str(sv['6-31g*']['nbasis'])],
                   ['cc-pVDZ', '2s1p = 5', '3s2p1d = 14', str(sv['cc-pvdz']['nbasis'])],
                   ['def2-TZVP', '3s1p = 6', '5s3p2d1f = 31', str(sv['def2-tzvp']['nbasis'])],
                   ['cc-pVTZ', '3s2p1d = 14', '4s3p2d1f = 30', str(sv['cc-pvtz']['nbasis'])],
                   ['aug-cc-pVTZ', '4s3p2d = 23', '5s4p3d2f = 46', str(sv['aug-cc-pvtz']['nbasis'])],
                   ['cc-pVQZ', '4s3p2d1f = 30', '5s4p3d2f1g = 55', str(sv['cc-pvqz']['nbasis'])]],
         dict(size=13, col_w=[1.8, 1.9, 2.3, 1.2])),
        'p = 3, d = 5, f = 7, g = 9 functions per shell (spherical)',
        ('key', 'Count functions before you run: K tells you the cost', 15),
    ], notes='Counts from PySCF with spherical functions. 6-31G(d) with Cartesian d (Gaussian default) is 19.')
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'], size=15)
    d.figure('The Cost of a Bigger Basis', F('eri_scaling'), blocks=[
        'Number of two-electron integrals grows as ~K⁴',
        f"H₂O: cc-pVDZ ({sv['cc-pvdz']['nbasis']}) → cc-pV5Z ({sv['cc-pv5z']['nbasis']}): "
        f"~{(sv['cc-pv5z']['nbasis'] / sv['cc-pvdz']['nbasis']) ** 4:.0f}× more integrals",
        'Correlated methods are worse: MP2 ~K⁵, CCSD(T) ~K⁷',
        ('key', 'Going up one zeta level roughly doubles K', 15),
    ], blocks_w=3.8)
    d.figure('Convergence with Basis Set Size: Water', F('water_basis_energy'), notes=(
        'PySCF at the experimental geometry. Note the y-axis ranges: HF changes by ~mEh after TZ, '
        'MP2 correlation by tens of mEh.'), caption='HF converges quickly; the correlation energy converges slowly')
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'], size=15)
    d.figure('Energy Differences Converge Faster', F('hydrogenation_basis'), blocks=[
        'C₂H₄ + H₂ → C₂H₆, electronic energy',
        'Errors partly cancel between reactants and products',
        'HF and DFT: converged at triple-zeta',
        'MP2, CCSD(T): still changing at QZ',
        ('key', 'Use the **same** basis set for every species in a reaction', 15),
    ], blocks_w=3.7, notes='PBE0/cc-pVTZ geometries; single points in each basis (PySCF).')
    d.content('Heavy Elements: Effective Core Potentials', [
        'Beyond Kr: many core electrons, and relativistic effects matter',
        ('-', 'inner electrons move at a large fraction of c: s and p orbitals contract'),
        '**ECP** (pseudopotential): replace the core electrons with a potential',
        ('-', 'fewer electrons and basis functions; scalar relativity included in the fit'),
        'def2 basis sets use ECPs automatically for Rb–Rn (e.g. Ru: 28 core electrons)',
        ('-', 'ORCA: `! def2-TZVP` assigns def2-ECP to Ru, Os, I …; check the output'),
        ('key', 'Ru, Os, Pt, I, … in your assignments: use def2 basis sets with their ECPs'),
    ])
    d.content('Choosing a Basis Set', [
        ('table', [['task', 'recommended', 'why'],
                   ['geometry optimization (DFT)', 'def2-SVP', 'geometries converge fast'],
                   ['reaction / barrier energies (DFT)', 'def2-TZVP', 'near DFT basis limit'],
                   ['anions, H-bonds, weak complexes', 'def2-TZVPD, aug-cc-pVTZ', 'diffuse tails'],
                   ['MP2, CCSD(T) benchmarks', 'cc-pVTZ, cc-pVQZ → CBS', 'systematic convergence'],
                   ['elements beyond Kr', 'def2-SVP / def2-TZVP + ECP', 'relativity, cost'],
                   ['avoid for production work', 'STO-3G, 3-21G', 'too inflexible']],
         dict(size=13, col_w=[3.1, 2.8, 2.6])),
        'Notation for mixed models: **energy//geometry**, e.g. PBE0/def2-TZVP//PBE0/def2-SVP',
    ])
    d.exercise(NUM, 5, Q[4]['title'], Q[4]['slide'], Q[4]['minutes'], notes=Q[4]['answer'])
    d.content('Basis Sets in ORCA', [
        ('code', '! PBE0 def2-TZVP Opt Freq\n\n* xyz 0 1\nO   0.000   0.000   0.000\nH   0.757   0.586   0.000\nH  -0.757   0.586   0.000\n*'),
        'Keyword names: `def2-SVP`, `def2-TZVP`, `ma-def2-TZVP` (minimally augmented), `cc-pVTZ`, '
        '`aug-cc-pVTZ`, `6-31G(d)`',
        'Method and basis are separate keywords; “PBE0/def2-TZVP” is how we **write** it, not how ORCA reads it',
        'Look for “Number of basis functions” in the output',
    ], size=16)
    d.content('Summary: Lecture 3', [
        'Basis functions are contracted Gaussians imitating Slater orbitals',
        'More flexibility: split valence (DZ, TZ, QZ), polarization (d, f), diffuse (+, aug-, D)',
        'Cost grows steeply with K; one zeta level ≈ 2× K ≈ 16× HF cost',
        'HF converges fast with basis; correlation energies converge slowly',
        'Same basis for all species; ECPs for heavy elements',
        ('key', 'Next: what Hartree–Fock misses: electron correlation'),
    ])
