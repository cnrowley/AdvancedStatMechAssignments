"""Lecture 5 - Density functional theory."""
import numpy as np
from common import F, HK, BOHR, curve_min

NUM = 5
TITLE = 'Density Functional Theory'
SECTION = 'Density Functional Theory'


def hydrog_table(D, basis='cc-pvqz'):
    h = D['reaction.json']['hydrogenation']
    dth = sum(s * (h[n]['thermo_pbe0_tz']['H_tot'] - h[n]['thermo_pbe0_tz']['E_el'])
              for n, s in (('C2H6', 1), ('C2H4', -1), ('H2', -1)))
    rows = [['method', 'ΔE_{el} / kJ mol⁻¹', 'ΔH_{298} / kJ mol⁻¹', 'error']]
    def rxn(m, b):
        return (h['C2H6'][b][m] - h['C2H4'][b][m] - h['H2'][b][m]) * HK
    for m in ('HF', 'PBE', 'B3LYP', 'PBE0', 'MP2', 'CCSD(T)'):
        if m == 'CCSD(T)':      # CCSD(T)/TZ + MP2 basis-set increment (QZ - TZ)
            de = rxn(m, 'cc-pvtz') + rxn('MP2', basis) - rxn('MP2', 'cc-pvtz')
            m = 'CCSD(T)*'
        else:
            de = rxn(m, basis)
        dh = de + dth * HK
        rows.append([m, f'{de:.1f}', f'{dh:.1f}', f'{dh + 136.3:+.1f}'])
    rows.append(['experiment', '', '−136.3', ''])
    return rows, dth * HK


def worksheet(D):
    Q = []
    Q.append(dict(
        title="Climbing Jacob's ladder", minutes=6,
        md='''Place each functional on its rung of Jacob's ladder (LDA, GGA, meta-GGA, hybrid, double hybrid)
and state which ingredient puts it there:

SVWN, PBE, BLYP, TPSS, r²SCAN, B3LYP, PBE0, ωB97X-D, B2PLYP

Which of them would you expect to be the most expensive? Why?''',
        slide=['Place each on its rung (LDA, GGA, meta-GGA, hybrid, double hybrid):',
               ('p', 'SVWN   PBE   BLYP   TPSS   r²SCAN   B3LYP   PBE0   ωB97X-D   B2PLYP'),
               'Which ingredient puts each one there?',
               'Which is the most expensive? Why?'],
        answer='LDA: SVWN (ρ only). GGA: PBE, BLYP (+∇ρ). meta-GGA: TPSS, r²SCAN (+ kinetic energy density τ). '
               'Hybrid: B3LYP (20% HF exchange), PBE0 (25%), ωB97X-D (range-separated hybrid, plus '
               'dispersion). Double hybrid: B2PLYP (HF exchange + MP2-like correlation). B2PLYP is the '
               'most expensive: it needs an MP2 step (N⁵), whereas hybrids are ~N⁴ and GGAs ~N³ with RI.'))
    Q.append(dict(
        title='Self-interaction in a one-electron molecule', minutes=8,
        md='''For H₂⁺ there is only one electron, so the exact energy has no electron–electron interaction at
all: the Coulomb energy J[ρ] must be cancelled exactly by the exchange–correlation energy.
Look at the H₂⁺ → H + H⁺ figure on the slide.

(a) Hartree–Fock is exact for this system. Why?  (b) Which functional has the largest error at large R,
and in which direction?  (c) Why does adding HF exchange (PBE0, B3LYP) reduce the error?
(d) Name one chemical problem where this "delocalization error" matters.''',
        slide=['One electron: the exact E_{xc} must cancel J[ρ] exactly',
               '(a) Why is HF exact for H₂⁺?',
               '(b) Which functional has the largest error at large R? Which sign?',
               '(c) Why does HF exchange help?',
               '(d) One chemical problem where delocalization error matters?'],
        fig='h2p_delocalization',
        answer='(a) For one electron J and K cancel exactly (J₁₁ = K₁₁), so there is no self-interaction, '
               'and there is no correlation with only one electron. (b) PBE: far too low (too stable) '
               'at large R; the electron is spread over both protons, which approximate functionals '
               'favour. (c) HF exchange cancels the Coulomb self-interaction exactly; a fraction of it '
               'removes part of the error. (d) Any of: charge-transfer complexes/excitations, '
               'barrier heights (too low), radical cations of dimers, dissociation of odd-electron '
               'bonds, band gaps/HOMO energies too small, spurious delocalized charges in ion–solvent '
               'clusters.'))
    Q.append(dict(
        title='Estimating dispersion', minutes=8,
        md='''For two Ar atoms the C₆ coefficient is 64.3 E_h·bohr⁶. The experimental equilibrium distance is
3.76 Å and the well depth 1.19 kJ/mol.

(a) Convert 3.76 Å to bohr and evaluate E_disp = −C₆/R⁶ in E_h and kJ/mol.
(b) Becke–Johnson damping replaces R⁶ by R⁶ + R₀⁶. With R₀ = 3.0 Å (5.67 bohr), recompute.
(c) Why must the dispersion correction be damped at short R?
(d) The D3 parameters (s₈, a₁, a₂) are fitted separately for each functional. Why?''',
        slide=['Ar₂: C₆ = 64.3 E_{h} bohr⁶; experiment R_{e} = 3.76 Å, D_{e} = 1.19 kJ/mol',
               '(a) E_{disp} = −C₆/R⁶ at R_{e} (in E_{h} and kJ/mol)',
               '(b) With BJ damping: −C₆/(R⁶ + R₀⁶), R₀ = 3.0 Å = 5.67 bohr',
               '(c) Why damp at short R?',
               '(d) Why are D3 parameters fitted for each functional?'],
        answer='(a) R = 3.76/0.52918 = 7.105 bohr; R⁶ = 1.287 × 10⁵; E = −5.0 × 10⁻⁴ E_h = −1.31 kJ/mol. '
               '(b) R₀⁶ = 3.3 × 10⁴; E = −64.3/1.62 × 10⁵ = −4.0 × 10⁻⁴ E_h = −1.04 kJ/mol (the C₈ term '
               'adds more). (c) −C₆/R⁶ diverges as R → 0, and at short range the functional already '
               'describes part of the correlation (double counting). (d) Each functional already '
               'contains a different amount of short-range correlation (some bind weakly, some are '
               'repulsive), so the damping that joins the correction to the functional must be tuned '
               'to each functional. They are not fitted per basis set.'))
    Q.append(dict(
        title='Which functional?', minutes=8,
        md='''Suggest a functional (and dispersion correction) for each, with a one-line reason:

(a) Geometry optimization of a 150-atom organic molecule on a laptop.
(b) Barrier height of an organic SN2 reaction.
(c) Binding energy of a π-stacked benzene dimer.
(d) A student reports a reaction energy with "B3LYP/6-31G(d)", no dispersion. Name two things
you would change and why.''',
        slide=['Suggest a functional (+ dispersion), with a one-line reason:',
               '(a) Geometry of a 150-atom organic molecule on a laptop',
               '(b) Barrier height of an organic SN2 reaction',
               '(c) Binding energy of the π-stacked benzene dimer',
               '(d) “B3LYP/6-31G(d)”, no dispersion: two things to change, and why?'],
        answer='(a) A GGA or meta-GGA with RI and dispersion, e.g. PBE-D3(BJ)/def2-SVP or r²SCAN-3c '
               '(cheap, good geometries). (b) A hybrid or range-separated hybrid, e.g. PBE0-D3(BJ), '
               'ωB97X-D or ωB97M-V with def2-TZVP(D): HF exchange reduces the barrier underestimation '
               'of GGAs. (c) Any functional with dispersion correction, e.g. PBE0-D3(BJ) or ωB97X-D: '
               'without it, stacking is unbound. (d) Add a dispersion correction (D3(BJ)) and use a '
               'larger basis (def2-TZVP); 6-31G(d) has large basis-set incompleteness and BSSE. '
               'Possibly a more modern functional.'))
    return dict(title='Density Functional Theory', questions=Q,
                intro='1 E_h = 2625.5 kJ/mol; 1 bohr = 0.52918 Å.')


def slides(d, D, ws):
    Q = ws['questions']
    w = D['water.json']['freqs']
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): density as variable, HK 6 min; Kohn-Sham 8 min; functionals and the ladder '
        '9 min; Ex 5.1 6 min; hybrids, performance 8 min; SIE 5 min; Ex 5.2 8 min; dispersion + D3 '
        '10 min; Ex 5.3 8 min; practical DFT 4 min; Ex 5.4 8 min.'))
    d.content('Why Density Functional Theory?', [
        'The wavefunction Ψ(**x**₁, …, **x**_{N}) depends on 3N spatial coordinates',
        'The electron density ρ(**r**) depends on only 3, whatever the size of the molecule',
        'Can we compute the energy from ρ alone?',
        ('-', 'yes, in principle (Hohenberg–Kohn, 1964)'),
        'DFT includes correlation at roughly the cost of HF',
        ('key', 'DFT is the most widely used electronic structure method: the default for '
                'molecules of 10–1000 atoms'),
    ])
    d.content('The Hohenberg–Kohn Theorems', [
        '**Theorem 1**: the ground-state density determines the external potential (the nuclei), '
        'hence the Hamiltonian, hence everything',
        ('eq', r'E[\rho] = T[\rho] + V_{ne}[\rho] + V_{ee}[\rho]'),
        '**Theorem 2**: the exact functional is variational: E[ρ_{trial}] ≥ E₀',
        'The catch: the exact form of T[ρ] and V_{ee}[ρ] is unknown',
        ('-', 'every practical functional is an approximation'),
    ])
    d.content('Kohn–Sham DFT', [
        'Use orbitals to compute the kinetic energy of non-interacting electrons with the same density:',
        ('eq', r'\rho(\mathbf{r}) = 2\sum_i^{\mathrm{occ}} |\phi_i(\mathbf{r})|^2'),
        ('eq', r'E[\rho] = T_s[\rho] + V_{ne}[\rho] + J[\rho] + E_{xc}[\rho]'),
        'Everything is known exactly **except** E_{xc}: exchange, correlation and the kinetic-energy correction',
        'Kohn–Sham equations look like HF: an SCF with a basis set, FC = SCε',
        ('key', 'All the approximation is in E_{xc}. Basis sets work just as in HF'),
    ], notes='The density is the sum of the squares of the occupied orbitals (times occupation), not '
             'the sum of the atomic orbitals, as an old slide stated.')
    d.content('Approximating E_{xc}: Jacob’s Ladder', [
        '**LDA**: uniform electron gas; E_{xc} depends on ρ at each point',
        '**GGA**: adds the gradient ∇ρ (PBE, BLYP)',
        '**meta-GGA**: adds kinetic-energy density τ (TPSS, SCAN, r²SCAN)',
        '**hybrid**: mixes in a fraction of HF exchange (B3LYP, PBE0)',
        '**double hybrid**: adds MP2-like correlation (B2PLYP)',
        ('key', 'Higher rungs are usually (not always) more accurate, and more expensive', 15),
    ], fig=F('jacobs_ladder'), fig_w=4.3)
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    d.content('Hybrid Functionals', [
        'Replace part of the DFT exchange with exact (HF) exchange:',
        ('eq', r'E_{xc}^{\mathrm{PBE0}} = \tfrac14 E_x^{\mathrm{HF}} + \tfrac34 E_x^{\mathrm{PBE}} + E_c^{\mathrm{PBE}}'),
        ('eq', r'E_{xc}^{\mathrm{B3LYP}} = 0.80\,E_x^{\mathrm{LDA}} + 0.20\,E_x^{\mathrm{HF}} + 0.72\,\Delta E_x^{\mathrm{B88}} + 0.19\,E_c^{\mathrm{VWN}} + 0.81\,E_c^{\mathrm{LYP}}', 0.8),
        'HF exchange costs ~N⁴ (like HF); GGAs with RI are ~N³',
        '**Range-separated** hybrids (ωB97X-D, CAM-B3LYP): more HF exchange at long range',
        ('-', 'better for charge transfer and Rydberg states'),
    ], notes='Different programs implement B3LYP with different VWN variants; results can differ slightly. '
             'PySCF changed to VWN-RPA in version 2.3 to match Gaussian.')
    rows, dth = hydrog_table(D)
    d.content('How Well Does DFT Work?', [
        ('table', rows, dict(size=13, col_w=[2.0, 2.3, 2.3, 1.3], highlight_rows=(4,))),
        'C₂H₄ + H₂ → C₂H₆, cc-pVQZ; thermal correction from PBE0/cc-pVTZ frequencies',
        ('-', '*CCSD(T)/cc-pVTZ + [MP2/cc-pVQZ − MP2/cc-pVTZ] (a “focal-point” estimate)'),
        f"H₂O frequencies (cm⁻¹): PBE0 {w['PBE0/cc-pVTZ']['freq'][0]:.0f}, {w['PBE0/cc-pVTZ']['freq'][1]:.0f}, "
        f"{w['PBE0/cc-pVTZ']['freq'][2]:.0f} vs expt. harmonic 1649, 3832, 3943",
    ], size=16, notes=f'Thermal correction to H298 (PBE0): {dth:.1f} kJ/mol. Computed with PySCF.')
    d.content('Self-Interaction and Delocalization Error', [
        'In J[ρ] each electron repels its own density',
        ('-', 'HF: cancelled exactly by K. Approximate E_{xc}: only partly cancelled'),
        'Result: spreading charge out is artificially favoured',
        ('-', 'H₂⁺ at large R: far too stable'),
        ('-', 'barriers too low, charge-transfer states too low, HOMO energies too high'),
        ('key', 'More HF exchange reduces the error'),
    ], fig=F('h2p_delocalization'), fig_w=4.1)
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'],
               fig=F('h2p_delocalization'), fig_w=3.6, size=15)
    d.figure('Standard Functionals Miss Dispersion', F('ar2_dft'), notes=(
        'aug-cc-pVTZ, counterpoise corrected (PySCF + dftd3). Uncorrected functionals are repulsive or '
        'bind for the wrong reason; with D3(BJ) the curves approach CCSD(T).'),
        caption='Ar₂, aug-cc-pVTZ, counterpoise corrected; star = experiment')
    d.content('Dispersion Corrections: DFT-D3', [
        'Add an atom-pairwise correction to the DFT energy:',
        ('eq', r'E_{\mathrm{disp}} = -\sum_{A<B}\sum_{n=6,8} s_n\,\frac{C_n^{AB}}{R_{AB}^n + f(R_0^{AB})^n}'),
        'C₆ coefficients depend on the atoms’ coordination numbers',
        'Becke–Johnson (BJ) damping keeps the correction finite at short R',
        's₈ and the damping parameters are fitted **for each functional**',
        ('-', 'ORCA: `! PBE0 D3BJ def2-TZVP`  (“GD3BJ” is the Gaussian keyword)'),
        ('key', 'Always add dispersion (D3(BJ) or D4) unless the functional includes it'),
    ], fig=F('damping'), fig_w=3.7, size=16,
        notes='Corrections to old slides: D3 parameters depend on the functional, not on the basis set; '
              'the ORCA keyword is D3BJ (or D4), GD3 is Gaussian syntax.')
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'])
    d.content('Practical DFT', [
        'E_{xc} is integrated numerically on a grid: too coarse → noisy energies and frequencies',
        ('-', 'ORCA 6 defaults are good; `DefGrid3` for accurate frequencies'),
        '**RI** (resolution of the identity) speeds up J: `! RIJCOSX` with an auxiliary basis (automatic for def2)',
        'Recommended starting points:',
        ('-', 'geometries: PBE-D3(BJ)/def2-SVP or r²SCAN-3c'),
        ('-', 'energies: PBE0-D3(BJ), ωB97X-D or ωB97M-V with def2-TZVP'),
        ('key', 'DFT is not systematically improvable: benchmark against CCSD(T) or experiment for your problem'),
    ])
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'])
    d.content('Summary: Lecture 5', [
        'HK: the density determines everything; KS: orbitals give T_{s}; all approximations are in E_{xc}',
        'Jacob’s ladder: LDA → GGA → meta-GGA → hybrid → double hybrid',
        'Self-interaction/delocalization error; reduced by HF exchange',
        'Dispersion is missing from standard functionals: add D3(BJ)',
        ('key', 'Next: using these methods to explore potential energy surfaces'),
    ])
