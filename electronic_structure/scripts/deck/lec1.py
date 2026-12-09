"""Lecture 1 - Electronic structure theory and the hydrogen molecular cation."""
import numpy as np
from common import F, HK, EV, BOHR, curve_min, bname

NUM = 1
TITLE = 'Electronic Structure Theory and the H₂⁺ Molecule'
SECTION = 'H₂⁺ and the Chemical Bond'


def basis_table(D):
    d = D['h2plus.json']
    R = np.array(d['R_bohr'])
    rows = [['model', 'functions', 'R_{e} / bohr', 'D_{e} / E_{h}', '% of exact D_{e}']]
    ex_R, ex_E = curve_min(R, np.array(d['hf_aug-cc-pv5z']) + 0.5)
    out = []
    lc_R, lc_E = d['lcao_Re'], -d['lcao_De']
    out.append(('LCAO, 1s (ζ = 1)', 2, lc_R, -lc_E))
    for b, n in [('sto-3g', 2), ('cc-pvdz', 10), ('cc-pvtz', 28)]:
        r, e = curve_min(R, np.array(d['hf_' + b]) + 0.5)
        out.append((bname(b), n, r, -e))
    out.append(('aug-cc-pV5Z (≈ exact)', 160, ex_R, -ex_E))
    for m, n, r, de in out:
        rows.append([m, str(n), f'{r:.2f}', f'{de:.4f}', f'{100 * de / -ex_E:.0f}%'])
    return rows, -ex_E


def worksheet(D):
    rows, De_ex = basis_table(D)
    tbl_md = '\n'.join(['| ' + ' | '.join(r).replace('_{', '').replace('}', '') + ' |' for r in rows[:1]] +
                       ['|' + '---|' * len(rows[0])] +
                       ['| ' + ' | '.join(r) + ' |' for r in rows[1:]])
    Q = []
    Q.append(dict(
        title='Atomic units', minutes=5,
        md='''The exact H₂⁺ potential energy curve has a minimum at R_e = 2.00 bohr with a dissociation
energy D_e = 0.1026 E_h. Use 1 E_h = 2625.5 kJ/mol = 27.211 eV and 1 bohr = 0.52918 Å.

(a) Convert R_e to Å.  (b) Convert D_e to kJ/mol and to eV.  (c) The energy of an isolated H atom
is −0.5 E_h. What is the total energy of H₂⁺ (in E_h) at R_e?''',
        slide=['The exact H₂⁺ PES has R_{e} = 2.00 bohr and D_{e} = 0.1026 E_{h}',
               ('-', '1 E_{h} = 2625.5 kJ/mol = 27.211 eV;  1 bohr = 0.52918 Å'),
               '(a) Convert R_{e} to Å',
               '(b) Convert D_{e} to kJ/mol and to eV',
               '(c) E(H atom) = −0.5 E_{h}. What is the total energy of H₂⁺ at R_{e}?'],
        answer='(a) 1.058 Å. (b) 269.4 kJ/mol; 2.79 eV. (c) E = −0.5 − 0.1026 = −0.6026 E_h '
               '(the energy of H + H⁺ is −0.5 E_h; the proton has no electron).'))
    Q.append(dict(
        title='The H₂⁺ Hamiltonian', minutes=5,
        md='''In atomic units the electronic Hamiltonian of H₂⁺ (fixed nuclei) is
Ĥ = −½∇² − 1/r_A − 1/r_B + 1/R.

(a) Name each of the four terms and state whether each is attractive or repulsive.
(b) Write the Hamiltonian for He₂³⁺ (two He nuclei, Z = 2, and one electron).
(c) Which term depends only on the nuclear positions? Why can it be added after the electronic
problem is solved?''',
        slide=[('eq', r'\hat{H} = -\tfrac{1}{2}\nabla^2 - \frac{1}{r_A} - \frac{1}{r_B} + \frac{1}{R}'),
               '(a) Name each term; attractive or repulsive?',
               '(b) Write Ĥ for He₂³⁺ (Z = 2, one electron)',
               '(c) Which term depends only on the nuclear positions? Why can it be added at the end?'],
        answer='(a) electron kinetic energy; attraction to nucleus A; attraction to B (both attractive, '
               'negative); internuclear repulsion (positive). (b) Ĥ = −½∇² − 2/r_A − 2/r_B + 4/R. '
               '(c) 1/R (or Z²/R): within the Born–Oppenheimer approximation the nuclei are fixed, '
               'so this term is a constant for a given geometry; it shifts E but not ψ.'))
    Q.append(dict(
        title='LCAO energy at R = 2.0 bohr', minutes=10,
        md='''For ψ₊ = (1s_A + 1s_B)/√(2(1+S)) the energy is E₊ = (H_AA + H_AB)/(1 + S), with
H_AA = −½ + J + 1/R and H_AB = −½S + K + S/R, where

S = e^(−R)(1 + R + R²/3),  J = e^(−2R)(1 + 1/R) − 1/R,  K = −e^(−R)(1 + R).

(a) Evaluate S, J and K at R = 2.0 bohr.  (b) Evaluate H_AA, H_AB and E₊.
(c) Is H₂⁺ bound in this model at R = 2.0 bohr? By how much (kJ/mol) relative to H + H⁺?
(d) Compare with the exact energy at the same R (−0.6026 E_h). Which energy is lower, and why must
it be?''',
        slide=['ψ₊ = (1s_{A} + 1s_{B})/√(2(1+S));   E₊ = (H_{AA} + H_{AB})/(1 + S)',
               ('eq', r'S = e^{-R}\!\left(1+R+\tfrac{R^2}{3}\right)\quad J = e^{-2R}\!\left(1+\tfrac{1}{R}\right)-\tfrac{1}{R}\quad K=-e^{-R}(1+R)', 0.85),
               ('eq', r'H_{AA} = -\tfrac12 + J + \tfrac1R \qquad H_{AB} = -\tfrac12 S + K + \tfrac{S}{R}', 0.85),
               '(a) S, J, K at R = 2.0 bohr   (b) H_{AA}, H_{AB}, E₊',
               '(c) Bound relative to H + H⁺? By how many kJ/mol?',
               '(d) Exact E(2.0) = −0.6026 E_{h}. Which is lower, and why must it be?'],
        answer='(a) S = 0.5865, J = −0.4725, K = −0.4060. (b) H_AA = −0.4725, H_AB = −0.4060, '
               'E₊ = −0.8785/1.5865 = −0.5538 E_h. (c) Yes: −0.0538 E_h = −141 kJ/mol below H + H⁺. '
               '(d) The exact energy (−0.6026) is lower. Variational principle: any trial '
               'wavefunction gives E ≥ E_exact, so the LCAO energy is an upper bound.'))
    Q.append(dict(
        title='Improving the basis', minutes=8,
        md=f'''The table shows H₂⁺ results as more basis functions are added (HF is exact for one
electron, so only the basis set limits the accuracy). D_e is measured from the exact energy of
H + H⁺ (−0.5 E_h).

{tbl_md}

(a) Why does D_e increase monotonically down the table?
(b) Give two physical reasons why two fixed 1s functions (ζ = 1) cannot describe the electron in the
molecule. (Hint: what happens to the orbital size near the nuclei? to its shape?)
(c) Predict what happens to D_e if even larger basis sets are used.''',
        slide=[('p', 'HF/basis results for H₂⁺ (D_{e} measured from the exact H + H⁺ energy):'),
               ('table', rows, dict(size=13, col_w=[3.2, 1.3, 1.5, 1.5, 1.8])),
               '(a) Why does D_{e} increase monotonically down the table?',
               '(b) Two physical reasons a fixed 1s (ζ = 1) basis is inadequate?',
               '(c) What happens with an even larger basis?'],
        answer='(a) Each larger basis contains more variational flexibility (and essentially '
               'contains the smaller one), so the variational energy can only go down; the '
               'atom limit is exact in all bases. (b) Contraction: near two nuclei the electron '
               'feels more charge, so the optimal exponent increases (ζ ≈ 1.24 at R_e); '
               'polarization: density shifts toward the bond, which needs p (and d) functions. '
               '(c) D_e converges to 0.1026 E_h from below; it can never exceed the exact value.'))
    Q.append(dict(
        title='Model chemistries', minutes=4,
        md='''A calculation is defined by a *method* and a *basis set*, written method/basis.

(a) For PBE0/def2-TZVP and CCSD(T)/cc-pVTZ//MP2/cc-pVTZ, identify the method(s), the basis set(s),
and what the "//" means.
(b) On the method-versus-basis-set diagram, which direction improves accuracy? Which corner is the
exact answer?''',
        slide=['A calculation = **method** / **basis set**',
               '(a) Identify method(s), basis set(s), and the meaning of “//” in:',
               ('-', 'PBE0/def2-TZVP'),
               ('-', 'CCSD(T)/cc-pVTZ//MP2/cc-pVTZ'),
               '(b) On the method × basis diagram, which direction is more accurate? Where is “exact”?'],
        answer='(a) PBE0 = hybrid DFT functional, def2-TZVP = triple-zeta Ahlrichs basis. '
               'CCSD(T)/cc-pVTZ energy computed at a geometry optimized with MP2/cc-pVTZ: '
               '"energy method//geometry method". (b) Up and to the right: a better treatment of '
               'correlation and a more complete basis; the exact answer is full CI with a '
               'complete basis.'))
    return dict(title='The Hydrogen Molecular Cation', questions=Q,
                intro='Constants: 1 E_h = 2625.5 kJ/mol = 27.211 eV; 1 bohr = 0.52918 Å. '
                      'All quantities in atomic units unless stated.')


def slides(d, D, ws):
    Q = ws['questions']
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): roadmap + BO approximation 12 min; exact H2+ 8 min; Ex 1.1 5 min; '
        'LCAO and variational method 20 min; Ex 1.2 + 1.3 15 min; basis-set preview 8 min; '
        'Ex 1.4 + 1.5 12 min.'))
    d.content('The Electronic Structure Section: Roadmap', [
        ('table', [['#', 'Lecture', 'Key question'],
                   ['1', 'H₂⁺ and the chemical bond', 'Why do atoms bond? What is the variational method?'],
                   ['2', 'Hartree–Fock theory', 'How do we treat many electrons?'],
                   ['3', 'Basis sets', 'How do we represent orbitals on a computer?'],
                   ['4', 'Electron correlation', 'What does HF miss and how do we fix it?'],
                   ['5', 'Density functional theory', 'Can the density replace the wavefunction?'],
                   ['6', 'PES, optimization, frequencies', 'Structures and thermochemistry'],
                   ['7', 'Transition states and rates', 'How do we model a reaction mechanism?'],
                   ['8', 'Analysis and model chemistries', 'What do the numbers mean, and which method?']],
         dict(size=13, col_w=[0.4, 3.0, 4.6])),
    ], notes='Each lecture has a worksheet; the exercise slides correspond to worksheet questions.')
    d.content('What Electronic Structure Methods Give Us', [
        'Solve (approximately) the Schrödinger equation for the **electrons** of a molecule',
        'Output: energy E and wavefunction ψ for a fixed arrangement of nuclei',
        'Many geometries → the **potential energy surface**',
        ('-', 'minima → structures; curvature → vibrations'),
        ('-', 'energy differences → reaction energies, barriers'),
        ('-', 'ψ → orbitals, charges, bond orders'),
        ('key', 'Everything in this section is a strategy for approximating E(R) accurately enough, cheaply enough'),
    ], fig=F('pes_overview'), fig_w=4.1)
    d.content('The Born–Oppenheimer Approximation', [
        'A proton is 1836 times heavier than an electron',
        ('-', 'electrons adjust essentially instantly to the nuclear positions'),
        'Separate the problem: solve for the electrons with the nuclei **fixed** at positions **R**',
        ('eq', r'\hat{H}_{\mathrm{el}}\,\psi(\mathbf{r};\mathbf{R}) = E_{\mathrm{el}}(\mathbf{R})\,\psi(\mathbf{r};\mathbf{R})'),
        'E(**R**) = E_{el}(**R**) + V_{NN}(**R**) is the potential energy surface on which the nuclei move',
        ('-', 'geometry optimization, vibrations and reaction paths all live on this surface'),
    ])
    d.content('Atomic Units', [
        'Quantum chemistry programs work in atomic units: m_{e} = e = ħ = 4πε₀ = 1',
        ('table', [['quantity', 'atomic unit', 'SI / common value'],
                   ['length', 'bohr (a₀)', '0.52918 Å'],
                   ['energy', 'hartree (E_{h})', '2625.50 kJ/mol = 27.211 eV'],
                   ['charge', 'e', '1.602 × 10⁻¹⁹ C'],
                   ['mass', 'm_{e}', '9.109 × 10⁻³¹ kg']], dict(size=14, col_w=[2, 2.4, 3.6])),
        'Coulomb’s law becomes simply E = q₁q₂/r',
        ('key', 'ORCA prints energies in E_{h} and coordinates in Å. Convert energy differences to kJ/mol: × 2625.5'),
    ])
    d.content('H₂⁺: The Simplest Molecule', [
        'Two protons and one electron',
        'Electronic Hamiltonian (atomic units):',
        ('eq', r'\hat{H} = \underbrace{-\tfrac12\nabla^2}_{\text{kinetic}}\ \underbrace{-\ \frac{1}{r_A} - \frac{1}{r_B}}_{\text{nuclear--electron}}\ \underbrace{+\ \frac{1}{R}}_{\text{nuclear repulsion}}', 0.95),
        'No electron–electron repulsion: this one-electron problem can be solved exactly',
        ('-', 'separable in elliptical coordinates (Burrau 1927)'),
    ], fig=F('h2p_geometry'), fig_w=3.4)
    rows, De_ex = basis_table(D)
    d.content('The Exact Potential Energy Curve of H₂⁺', [
        'Ground state (1σ_{g}): minimum at R_{e} = 2.00 bohr (1.06 Å)',
        'D_{e} = 0.1026 E_{h} = 269 kJ/mol relative to H + H⁺',
        ('-', 'compare: the H 1s orbital energy is −0.5 E_{h}'),
        'First excited state (1σ_{u}) is repulsive at all R',
        'A chemical bond is a **lowering of the total energy** when electron density is shared',
    ], fig=F('h2p_exact_lcao'), fig_w=4.3,
        notes='Exact curve computed as HF/aug-cc-pV5Z (HF is exact for a one-electron system; '
              'basis-set error < 0.1 mEh). The old slides quoted 270 kJ/mol; 0.1026 Eh = 269.4 kJ/mol.')
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    d.content('Why Does the Bond Form?', [
        'Bonding (ψ₊): density builds up between the nuclei, where it is attracted by **both**',
        'Antibonding (ψ₋): a node between the nuclei; repulsive at all R',
        ('key', 'Bonding = net balance of attraction and repulsion; the attraction wins by only ~0.1 E_{h}'),
    ], fig=F('h2p_mo_contours'), fig_w=4.5)
    d.content('Linear Combination of Atomic Orbitals (LCAO)', [
        ('eq', r'\psi = c_A\,1s_A + c_B\,1s_B, \qquad 1s = \pi^{-1/2}e^{-r}'),
        'c_{A}, c_{B}: **variational parameters**; the two 1s functions are our first **basis set**',
        'By symmetry |c_{A}| = |c_{B}|: ψ₊ ∝ 1s_{A} + 1s_{B} and ψ₋ ∝ 1s_{A} − 1s_{B}',
    ], fig=F('lcao_1s'), fig_w=4.7)
    d.content('The Variational Principle', [
        'For any normalizable trial function ψ_{trial}:',
        ('eq', r'E_{\mathrm{trial}} = \frac{\langle\psi_{\mathrm{trial}}|\hat{H}|\psi_{\mathrm{trial}}\rangle}{\langle\psi_{\mathrm{trial}}|\psi_{\mathrm{trial}}\rangle}\ \ge\ E_0'),
        'The trial energy is an **upper bound** to the exact ground-state energy',
        'Lower energy = better wavefunction: optimize the parameters to minimize E',
        'More (and better) parameters can only lower the minimum energy',
        ('key', 'This is why bigger basis sets never raise the energy (for HF and other variational methods)'),
    ])
    d.content('Minimizing the LCAO Energy: Secular Equations', [
        'Set ∂E/∂c_{A} = ∂E/∂c_{B} = 0. Non-trivial solutions require',
        ('eq', r'\begin{vmatrix} H_{AA}-E & H_{AB}-ES \\ H_{AB}-ES & H_{BB}-E \end{vmatrix} = 0'),
        'with the integrals over the basis functions:',
        ('eq', r'H_{AB} = \langle 1s_A|\hat{H}|1s_B\rangle \qquad S = \langle 1s_A|1s_B\rangle \qquad H_{AA}=H_{BB}', 0.9),
        'Two roots (H_{AA} = H_{BB} by symmetry):',
        ('eq', r'E_\pm = \frac{H_{AA} \pm H_{AB}}{1 \pm S} \qquad \psi_\pm = \frac{1s_A \pm 1s_B}{\sqrt{2(1\pm S)}}'),
    ])
    d.content('The Integrals Depend on R', [
        ('eq', r'S(R) = e^{-R}\left(1 + R + \tfrac{R^2}{3}\right)', 0.85, 'left'),
        ('eq', r'J(R) = \langle 1s_A|{-\tfrac{1}{r_B}}|1s_A\rangle = e^{-2R}\left(1+\tfrac1R\right) - \tfrac1R', 0.85, 'left'),
        ('eq', r'K(R) = \langle 1s_A|{-\tfrac{1}{r_A}}|1s_B\rangle = -e^{-R}(1+R)', 0.85, 'left'),
        ('eq', r'H_{AA} = E_{1s} + J + \tfrac{1}{R}, \qquad H_{AB} = E_{1s}S + K + \tfrac{S}{R}', 0.85, 'left'),
        'J: attraction of a density on A to nucleus B',
        'K (resonance/exchange integral): negative; it drives the bonding',
    ], fig=F('h2p_SJK'), fig_w=3.9)
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'])
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'], size=15)
    d.content('LCAO Results vs the Exact Answer', [
        ('table', [['', 'LCAO (1s, ζ = 1)', 'exact'],
                   ['R_{e} / bohr', f"{D['h2plus.json']['lcao_Re']:.2f}", '2.00'],
                   ['D_{e} / E_{h}', f"{D['h2plus.json']['lcao_De']:.4f}", '0.1026'],
                   ['D_{e} / kJ mol⁻¹', f"{D['h2plus.json']['lcao_De'] * HK:.0f}", '269']],
         dict(size=14, col_w=[2.2, 2.2, 1.6])),
        'Correct qualitative picture: a bonding and an antibonding state',
        'Quantitatively poor: bond too long, only 63% of the binding energy',
        ('-', 'the wavefunction is too inflexible, not the Hamiltonian'),
    ], fig=F('h2p_exact_lcao'), fig_w=3.9)
    d.content('Better Basis Sets Approach the Exact Answer', [
        'Two fixed 1s functions cannot describe:',
        ('-', '**contraction**: the orbital shrinks near two protons (optimal ζ ≈ 1.24)'),
        ('-', '**polarization**: density shifts into the bond (needs p, d functions)'),
        'Adding functions lowers the energy toward the exact curve',
        ('key', 'H₂⁺ has no electron correlation, so every error here is **basis-set error**. '
                'Basis sets are the subject of Lecture 3'),
    ], fig=F('h2p_basis_ladder'), fig_w=4.3,
        notes='Curves: analytic LCAO and HF in STO-3G, cc-pVDZ, cc-pVTZ, aug-cc-pV5Z (PySCF). '
              'STO-3G (zeta = 1.24 for H) already improves on the zeta = 1 LCAO result.')
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'], size=15)
    d.content('From One Electron to Many', [
        'With two or more electrons the Hamiltonian contains 1/r_{ij} terms',
        ('-', 'no exact solution; every practical method is an approximation'),
        'Two independent choices define a **model chemistry**:',
        ('-', '**method**: how electron–electron interaction (correlation) is treated: HF, MP2, CCSD(T), DFT'),
        ('-', '**basis set**: how flexible the orbitals are: STO-3G, cc-pVTZ, def2-TZVP, …'),
        'Notation: method/basis, e.g. PBE0/def2-TZVP',
    ], fig=F('pople_diagram'), fig_w=4.4)
    d.exercise(NUM, 5, Q[4]['title'], Q[4]['slide'], Q[4]['minutes'], notes=Q[4]['answer'])
    d.content('Summary: Lecture 1', [
        'Born–Oppenheimer: solve for electrons at fixed nuclei → potential energy surface',
        'H₂⁺ is exactly solvable: R_{e} = 2.00 bohr, D_{e} = 0.1026 E_{h}',
        'LCAO + variational principle → secular determinant → bonding/antibonding MOs',
        'The variational energy is an upper bound; more flexible basis sets lower it',
        'A model chemistry = method + basis set',
        ('key', 'Next: many electrons, the Pauli principle, and Hartree–Fock theory'),
    ])
