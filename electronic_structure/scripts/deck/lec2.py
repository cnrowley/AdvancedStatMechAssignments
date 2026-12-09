"""Lecture 2 - Many-electron wavefunctions and Hartree-Fock theory."""
import numpy as np
from common import F, HK, EV, bname

NUM = 2
TITLE = 'Many-Electron Wavefunctions and Hartree–Fock Theory'
SECTION = 'Hartree–Fock Theory'


def worksheet(D):
    w = D['water.json']
    sv = {r['basis']: r for r in w['survey']}
    homo = [(b, sv[b]['homo']) for b in ('sto-3g', 'cc-pvdz', 'cc-pvtz', 'aug-cc-pvtz')]
    homo_md = '\n'.join(['| basis | ε_HOMO / E_h |', '|---|---|'] +
                        [f'| {bname(b)} | {e:.4f} |' for b, e in homo])
    ehf = sv['cc-pv5z']['E_hf']
    Q = []
    Q.append(dict(
        title='Slater determinants and Pauli', minutes=8,
        md='''(a) Write the 2 × 2 Slater determinant for the ground state of He, using the spin orbitals
1sα and 1sβ, and expand it.
(b) Show that the expanded function changes sign when the two electrons are swapped.
(c) What happens to a determinant if two of its columns (spin orbitals) are the same? Use this
to explain why the ground state of Li is 1s²2s and not 1s³.''',
        slide=['(a) Write the 2 × 2 Slater determinant for He (1sα, 1sβ) and expand it',
               '(b) Show that it changes sign when electrons 1 and 2 are swapped',
               '(c) What if two columns of a determinant are identical? Why is Li 1s²2s¹ and not 1s³?'],
        answer='(a) Ψ = (1/√2)[1s(1)α(1)·1s(2)β(2) − 1s(1)β(1)·1s(2)α(2)] = 1s(1)1s(2)·(1/√2)[α(1)β(2) − β(1)α(2)]. '
               '(b) Swapping labels 1↔2 exchanges the two terms, i.e. multiplies Ψ by −1 (antisymmetric). '
               '(c) A determinant with two identical columns is zero: the wavefunction vanishes. A third '
               'electron in 1s would need 1sα or 1sβ again, so it must go into 2s (Pauli exclusion).'))
    Q.append(dict(
        title='Counting Coulomb and exchange terms', minutes=8,
        md='''The HF energy of a closed-shell determinant is
E = 2Σᵢ hᵢ + Σᵢ Σⱼ (2Jᵢⱼ − Kᵢⱼ), with the sums over doubly-occupied spatial orbitals.

(a) Write out E for Be (1s²2s²) in terms of h₁, h₂, J₁₁, J₂₂, J₁₂ and K₁₂ (note Jᵢᵢ = Kᵢᵢ).
(b) How many electron pairs are there in Be? Account for every pair with a J term.
(c) Exchange appears only between electrons of the same spin. How many same-spin pairs are
there, and does that match the K terms in your answer?''',
        slide=[('eq', r'E_{\mathrm{HF}} = 2\sum_i h_i + \sum_{i}\sum_{j}\left(2J_{ij} - K_{ij}\right)', 0.9),
               'sum over doubly-occupied spatial orbitals; J_{ii} = K_{ii}',
               '(a) Write E for Be (1s²2s²) using h₁, h₂, J₁₁, J₂₂, J₁₂, K₁₂',
               '(b) How many electron pairs in Be? Check every pair has a J term',
               '(c) How many same-spin pairs? Do they match the K terms?'],
        answer='(a) E = 2h₁ + 2h₂ + J₁₁ + J₂₂ + 4J₁₂ − 2K₁₂. (b) 4 electrons → 6 pairs: J₁₁ (1sα1sβ), '
               'J₂₂ (2sα2sβ) and 4J₁₂ (each 1s electron with each 2s electron) = 6 Coulomb terms. '
               '(c) Same-spin pairs: 1sα–2sα and 1sβ–2sβ = 2, matching −2K₁₂ (exchange lowers the '
               'energy of same-spin pairs: the Fermi hole).'))
    Q.append(dict(
        title='Sizing a Roothaan–Hall calculation', minutes=8,
        md='''H₂O in the cc-pVDZ basis has K = 24 basis functions.

(a) What are the dimensions of the matrices F, S and C in FC = SCε?
(b) How many occupied and how many virtual (unoccupied) molecular orbitals are there?
(c) Estimate the number of unique two-electron integrals (μν|λσ) as K⁴/8.
(d) In cc-pVQZ, K = 115. By what factor does the integral count grow?''',
        slide=['H₂O, cc-pVDZ: K = 24 basis functions',
               '(a) Dimensions of F, S, C in FC = SCε?',
               '(b) Number of occupied and virtual MOs?',
               '(c) Estimate the unique two-electron integrals as K⁴/8',
               '(d) cc-pVQZ has K = 115. Growth factor of the integral count?'],
        answer='(a) All 24 × 24 (ε is a 24 × 24 diagonal matrix of orbital energies). (b) 10 electrons → 5 '
               'doubly-occupied MOs, 24 − 5 = 19 virtual MOs. (c) 24⁴/8 ≈ 41 500. (d) (115/24)⁴ ≈ 527× '
               '(≈ 2.2 × 10⁷ integrals). The number of MOs always equals the number of basis functions.'))
    Q.append(dict(
        title="Koopmans' theorem", minutes=6,
        md=f'''Koopmans' theorem: the first ionization energy IE ≈ −ε_HOMO. HF HOMO energies of H₂O:

{homo_md}

(a) Convert each to an IE in eV (1 E_h = 27.211 eV). The experimental vertical IE is 12.62 eV.
(b) Which basis gives the "best" agreement? Is that a good reason to choose it?
(c) Name the two neglected effects in Koopmans' theorem, and say which way each shifts the IE.''',
        slide=["Koopmans: IE ≈ −ε_{HOMO}.  Expt. vertical IE(H₂O) = 12.62 eV",
               ('table', [['basis', 'ε_{HOMO} / E_{h}']] + [[bname(b), f'{e:.4f}'] for b, e in homo],
                dict(size=13, col_w=[2.5, 2.0])),
               '(a) IE in eV for each basis   (b) Which “agrees best”? Good reason to choose it?',
               "(c) Two effects neglected by Koopmans' theorem, and their signs"],
        answer='(a) ' + ', '.join(f'{-e * EV:.2f} eV' for b, e in homo) + '. '
               '(b) STO-3G is closest, but by accident: it is the worst basis. Agreement through '
               'cancellation of errors is not a reason to choose a model. (c) Orbital relaxation of the '
               'cation (lowers the cation energy, so the true IE is smaller than −ε) and the loss of '
               'correlation energy on removing an electron (raises the IE). Relaxation dominates here, '
               'so converged Koopmans IEs are ~1.3 eV too large.'))
    Q.append(dict(
        title='How big is the correlation energy?', minutes=6,
        md=f'''For H₂O the HF limit is {ehf:.3f} E_h and the exact non-relativistic energy is −76.438 E_h.

(a) Calculate E_corr in E_h and kJ/mol.  (b) What percentage of the total energy is this?
(c) The O–H bond dissociation energy is about 490 kJ/mol. Why is a "small" percentage error still
a big problem for chemistry?''',
        slide=[f'H₂O: HF limit = {ehf:.3f} E_{{h}};  exact (non-relativistic) = −76.438 E_{{h}}',
               '(a) E_{corr} in E_{h} and kJ/mol',
               '(b) What percentage of the total energy is this?',
               '(c) O–H bond energy ≈ 490 kJ/mol. Why is a “small” % error still a big problem?'],
        answer=f'(a) E_corr = −76.438 − ({ehf:.3f}) = {-76.438 - ehf:.3f} E_h = {(-76.438 - ehf) * HK:.0f} kJ/mol. '
               f'(b) {100 * (-76.438 - ehf) / -76.438:.2f}% of the total energy. (c) Chemistry depends on '
               'energy differences of tens of kJ/mol; the correlation energy is about twice a bond energy, '
               'and it changes when bonds are made or broken, so neglecting it gives large errors '
               'in reaction energies.'))
    return dict(title='Hartree–Fock Theory', questions=Q,
                intro='1 E_h = 2625.5 kJ/mol = 27.211 eV.')


def slides(d, D, ws):
    Q = ws['questions']
    w = D['water.json']
    sv = {r['basis']: r for r in w['survey']}
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): many-electron problem + spin 8 min; Slater determinants 8 min; Ex 2.1 8 min; '
        'HF energy, J and K 10 min; Ex 2.2 8 min; Fock and Roothaan-Hall, SCF 12 min; Ex 2.3 8 min; '
        'MOs, Koopmans, RHF/UHF, correlation energy 6 min; Ex 2.4 + 2.5 12 min (Ex 2.5 can be homework).'))
    d.content('Recap and Today’s Goal', [
        'H₂⁺: one electron, solvable; LCAO + variational principle gives MOs',
        'Real molecules: many electrons that repel each other',
        ('eq', r'\hat{H} = \sum_i\left(-\tfrac12\nabla_i^2 - \sum_A \frac{Z_A}{r_{iA}}\right) + \sum_{i<j}\frac{1}{r_{ij}} + V_{NN}'),
        'The 1/r_{ij} term couples every electron to every other one',
        ('key', 'Hartree–Fock: each electron moves in the **average** field of the others. '
                'It is the foundation of almost every other method'),
    ])
    d.content('Electron Spin', [
        'Each electron has spin ½ with two states: α (m_{s} = +½) and β (m_{s} = −½)',
        'A **spin orbital** is a spatial orbital times a spin function:',
        ('eq', r'\chi(\mathbf{x}) = \phi(\mathbf{r})\,\alpha(\omega) \quad \text{or} \quad \phi(\mathbf{r})\,\beta(\omega)'),
        'Each spatial orbital holds at most two electrons (α and β)',
        'Multiplicity = 2S + 1: singlet (all paired), doublet (one unpaired), triplet (two unpaired)',
        ('-', 'needed in every ORCA input: `* xyz charge multiplicity`'),
    ])
    d.content('The Pauli Principle', [
        'Electrons are indistinguishable fermions',
        'The total wavefunction must be **antisymmetric** under exchange of any two electrons:',
        ('eq', r'\Psi(\mathbf{x}_1, \mathbf{x}_2, \ldots) = -\Psi(\mathbf{x}_2, \mathbf{x}_1, \ldots)'),
        'A simple product χ₁(1)χ₂(2) is **not** antisymmetric',
        'The antisymmetrized combination for two electrons:',
        ('eq', r'\Psi = \tfrac{1}{\sqrt{2}}\left[\chi_1(1)\chi_2(2) - \chi_1(2)\chi_2(1)\right]'),
    ])
    d.content('Slater Determinants', [
        'For N electrons, write the wavefunction as a determinant:',
        ('eq', r'\Psi = \frac{1}{\sqrt{N!}}\begin{vmatrix} \chi_1(1) & \chi_2(1) & \cdots & \chi_N(1)\\ \chi_1(2) & \chi_2(2) & \cdots & \chi_N(2) \\ \vdots & & \ddots & \vdots\\ \chi_1(N) & \chi_2(N) & \cdots & \chi_N(N) \end{vmatrix}', 0.9),
        'Swapping two rows (electrons) changes the sign: antisymmetric',
        'Two identical columns (same spin orbital) → Ψ = 0: Pauli exclusion',
        ('key', 'Hartree–Fock assumes the wavefunction is a **single** Slater determinant'),
    ])
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    d.content('The Hartree–Fock Energy', [
        'Energy of a closed-shell determinant with doubly-occupied orbitals φ_{i}:',
        ('eq', r'E_{\mathrm{HF}} = 2\sum_i h_i + \sum_{i,j}\left(2J_{ij} - K_{ij}\right) + V_{NN}'),
        ('eq', r'h_i = \langle\phi_i|-\tfrac12\nabla^2 - \sum_A\tfrac{Z_A}{r_A}|\phi_i\rangle', 0.85),
        ('eq', r'J_{ij} = \iint \frac{|\phi_i(1)|^2\,|\phi_j(2)|^2}{r_{12}}\,d1\,d2 \qquad K_{ij} = \iint \frac{\phi_i(1)\phi_j(1)\,\phi_i(2)\phi_j(2)}{r_{12}}\,d1\,d2', 0.8),
        '**J**: classical Coulomb repulsion between two charge clouds',
        '**K**: exchange; no classical analogue; only between same-spin electrons; lowers E',
    ])
    d.content('What Exchange Does', [
        'Antisymmetry keeps same-spin electrons apart: the **Fermi hole**',
        ('-', 'probability of two same-spin electrons at the same point is zero'),
        'This lowers their repulsion: the −K terms',
        'Opposite-spin electrons are **uncorrelated** in HF',
        ('-', 'they see only each other’s average charge cloud'),
        ('-', 'no **Coulomb hole**: this is the missing correlation energy'),
        ('key', 'HF includes exchange exactly but has no correlation between opposite-spin electrons'),
    ])
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'])
    d.content('The Fock Operator', [
        'Minimize E_{HF} with respect to the orbitals (keeping them orthonormal):',
        ('eq', r'\hat{f}\,\phi_i = \varepsilon_i\,\phi_i \qquad \hat{f} = \hat{h} + \sum_j\left(2\hat{J}_j - \hat{K}_j\right)'),
        'One-electron equation: each electron feels the nuclei and the **average** field of the others',
        'ε_{i}: orbital energy',
        'Problem: f depends on the orbitals we are trying to find',
        ('-', 'solve iteratively → **self-consistent field (SCF)**'),
    ])
    d.content('Roothaan–Hall Equations: HF in a Basis Set', [
        'Expand each MO in K basis functions (LCAO, as for H₂⁺):',
        ('eq', r'\phi_i = \sum_{\mu=1}^{K} C_{\mu i}\,\chi_\mu'),
        'The Fock equation becomes a matrix equation:',
        ('eq', r'\mathbf{F}\mathbf{C} = \mathbf{S}\mathbf{C}\boldsymbol{\varepsilon}'),
        ('eq', r'F_{\mu\nu} = h_{\mu\nu} + \sum_{\lambda\sigma} P_{\lambda\sigma}\left[(\mu\nu|\lambda\sigma) - \tfrac12(\mu\lambda|\nu\sigma)\right] \qquad P_{\lambda\sigma} = 2\sum_i^{\mathrm{occ}} C_{\lambda i}C_{\sigma i}', 0.75),
        'K basis functions → K MOs: N/2 occupied, the rest virtual',
        ('key', 'The two-electron integrals (μν|λσ): about K⁴/8 of them. This sets the cost of HF'),
    ])
    d.content('The SCF Procedure', [
        'Guess orbitals (core Hamiltonian, superposition of atomic densities, …)',
        'Build F from the current density P',
        'Diagonalize to get new C and ε',
        'Repeat until energy and density stop changing',
        'Convergence accelerators: **DIIS** extrapolates from previous iterations',
        ('-', 'ORCA: `! TightSCF`, `SlowConv`, `%scf MaxIter 500 end` for difficult cases'),
    ], fig=F('scf_flowchart'), fig_w=3.9)
    d.figure('SCF Convergence in Practice', F('scf_convergence'), blocks=[
        'H₂O, HF/cc-pVTZ starting from the core-Hamiltonian guess',
        'Simple (damped) iteration: ~35 cycles to 10⁻¹⁰ E_{h}',
        'DIIS: ~11 cycles',
        'Problem cases: transition metals, small HOMO–LUMO gaps, open shells',
        ('key', 'An unconverged SCF gives meaningless energies. Always check the output', 15),
    ], blocks_w=3.6, notes='Computed with PySCF; the damped run uses damping 0.5 without DIIS.')
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'])
    d.figure('MO Diagram of Water', F('water_mo_diagram'), blocks=[
        'O 2s and 2p combine with the two H 1s orbitals by symmetry (a_{1}, b_{1}, b_{2})',
        '2a_{1}, 1b_{2}: O–H bonding',
        '3a_{1}: in-plane lone pair, partly bonding',
        '1b_{1} (HOMO): O 2p perpendicular to the plane; no H partner, so nonbonding',
        '4a_{1}, 2b_{2}: O–H antibonding (virtual)',
        ('key', 'Eight valence electrons fill four MOs; the HOMO is a pure O lone pair', 15),
    ], blocks_w=3.5, notes=(
        'Molecular energies: HF/def2-SVP canonical orbital energies (1a1, the O 1s core at −20.55 Eh, '
        'is off the scale). Atomic levels: numerical HF orbital energies of O (2s −1.244, 2p −0.632 Eh; '
        'Clementi & Roetti 1974) and H 1s (−0.5 Eh). The energy axis is broken twice to give the '
        'valence levels room. Labels follow the Mulliken convention (molecule in the yz plane), '
        'so the out-of-plane orbital is b1. The next slide shows each of these orbitals in 3D.'))
    d.figure('Molecular Orbitals of Water', F('water_mos'), notes=(
        'Same orbitals as the MO diagram, HF/def2-SVP, drawn as isosurfaces at ±0.08 a.u. '
        '(navy positive, orange negative), viewed obliquely so the molecular plane is tilted toward '
        'you. 1b1 (HOMO) has a node in the molecular plane: one lobe on each side, the O 2p lone pair. '
        '3a1 is the in-plane lone pair pointing away from the H atoms. 4a1 and 2b2 are antibonding, '
        'with nodes between O and H. Rendered with PyVista from the PySCF orbitals (comp_water_mos.py).'))
    homo = sv['aug-cc-pvtz']['homo']
    d.content("Orbital Energies and Koopmans' Theorem", [
        'Koopmans’ theorem: the first ionization energy is approximately −ε_{HOMO}',
        ('-', 'assumes the other orbitals do not relax when the electron leaves (“frozen orbitals”)'),
        ('-', 'ignores the change in correlation energy'),
        f'H₂O, HF/aug-cc-pVTZ: −ε_{{HOMO}} = {-homo:.4f} E_{{h}} = {-homo * EV:.2f} eV',
        ('-', 'experiment: 12.62 eV'),
        'Errors partly cancel; typically within 1–2 eV for valence ionizations',
        ('key', 'Orbital energies are useful but they are not measurable state energies'),
    ], notes='Spelling: Koopmans (Tjalling Koopmans), so "Koopmans\' theorem", not "Koopman\'s". '
             'IE is approximately MINUS the HOMO energy.')
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'], size=15)
    d.content('Restricted and Unrestricted HF', [
        '**RHF**: α and β electrons share the same spatial orbitals (closed shells)',
        '**UHF**: separate orbitals for α and β electrons (radicals, open shells)',
        ('-', 'lower energy for open shells; can show spin contamination ⟨S²⟩ ≠ S(S+1)'),
        '**ROHF**: doubly-occupied shells restricted, singly-occupied orbitals open',
        'ORCA: `! RHF` / `! UHF`; default UHF for multiplicity > 1',
        ('key', 'Check ⟨S²⟩ in UHF outputs: doublet should be ≈ 0.75, triplet ≈ 2.00'),
    ])
    d.content('Hartree–Fock: Strengths and Weaknesses', [
        '**Good**: geometries of closed-shell organic molecules (bonds ~0.01–0.02 Å too short)',
        '**Good**: qualitative MO pictures; starting point for correlated methods',
        '**Poor**: reaction and atomization energies, barrier heights',
        '**Poor**: vibrational frequencies ~10% too high',
        '**Fails**: dispersion (no van der Waals binding), bond breaking',
        ('key', 'The error has a name: the **correlation energy**  E_{corr} = E_{exact} − E_{HF limit}'),
    ])
    d.content('The Correlation Energy', [
        'HF limit: the HF energy with a complete basis set',
        f'For H₂O: E_{{corr}} ≈ {-76.438 - sv["cc-pv5z"]["E_hf"]:.2f} E_{{h}} ≈ {(-76.438 - sv["cc-pv5z"]["E_hf"]) * HK:.0f} kJ/mol',
        ('-', 'only 0.5% of the total energy'),
        ('-', 'but about twice the energy of an O–H bond'),
        'It changes when bonds form or break, so it matters for reaction energies',
        ('key', 'Lecture 4: post-HF methods to recover E_{corr}. Lecture 5: DFT'),
    ], fig=F('correlation_ladder'), fig_w=4.1,
        notes='Exact non-relativistic energy of H2O about -76.438 Eh (literature estimate).')
    d.exercise(NUM, 5, Q[4]['title'], Q[4]['slide'], Q[4]['minutes'], notes=Q[4]['answer'])
    d.content('Summary: Lecture 2', [
        'Pauli principle → antisymmetric wavefunctions → Slater determinants',
        'HF: one determinant; each electron in the mean field of the others',
        'Energy terms: one-electron h, Coulomb J, exchange K',
        'Roothaan–Hall FC = SCε, solved iteratively (SCF); cost set by ~K⁴ integrals',
        'Koopmans’ theorem estimates the first IE as −ε_{HOMO}',
        ('key', 'Next lecture: where the basis functions χ_{μ} come from, and how to choose them'),
    ])
