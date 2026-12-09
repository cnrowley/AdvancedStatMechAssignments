"""Lecture 4 - Electron correlation and post-Hartree-Fock methods."""
from math import comb
import numpy as np
from common import F, HK, bname

NUM = 4
TITLE = 'Electron Correlation: Post-Hartree–Fock Methods'
SECTION = 'Electron Correlation'


def cbs(D):
    sv = {r['basis']: r for r in D['water.json']['survey']}
    T, Qz, P = (1000 * sv[b]['E_mp2corr'] for b in ('cc-pvtz', 'cc-pvqz', 'cc-pv5z'))
    tq = (64 * Qz - 27 * T) / 37
    q5 = (125 * P - 64 * Qz) / 61
    return T, Qz, P, tq, q5


def worksheet(D):
    T, Qz, P, tq, q5 = cbs(D)
    nd = comb(24, 5) ** 2
    Q = []
    Q.append(dict(
        title='How many determinants?', minutes=8,
        md='''H₂O in cc-pVDZ has 24 spatial MOs: 5 doubly occupied and 19 virtual (so 10 occupied and 38
virtual *spin* orbitals).

(a) How many singly-excited determinants are there (count spin orbitals: i → a)?
(b) How many doubly-excited determinants (choose 2 occupied and 2 virtual spin orbitals)?
(c) The full-CI space with 5 α and 5 β electrons in 24 orbitals has C(24,5)² determinants. Evaluate
it. Why is full CI impossible for all but tiny molecules?''',
        slide=['H₂O, cc-pVDZ: 10 occupied and 38 virtual spin orbitals',
               '(a) Number of single excitations i → a?',
               '(b) Number of double excitations ij → ab?  (Hint: C(n,2) = n(n−1)/2)',
               '(c) Full CI: C(24,5)² determinants (5α, 5β in 24 orbitals). Evaluate. Why is full CI '
               'impossible for most molecules?'],
        answer=f'(a) 10 × 38 = 380. (b) C(10,2) × C(38,2) = 45 × 703 = 31 635. (c) 42 504² ≈ {nd:.2e} '
               'determinants; the CI matrix would have ~3 × 10¹⁸ elements. The number grows factorially '
               'with the number of electrons and orbitals, so truncation (CISD, CC) or perturbation '
               'theory (MP2) is needed.'))
    Q.append(dict(
        title='Scaling and wall time', minutes=7,
        md='''A calculation on a 10-atom molecule takes 1 hour with each of: PBE (scales as N³), PBE0 and
HF (N⁴), MP2 (N⁵), CCSD(T) (N⁷).

(a) Estimate the time for each method on a similar 20-atom molecule.
(b) On a 40-atom molecule?
(c) Your group has a 1-week (168 h) limit per job. Which methods are feasible for 40 atoms?''',
        slide=['Each method takes 1 h for a 10-atom molecule',
               ('table', [['method', 'scaling', '20 atoms', '40 atoms'],
                          ['PBE (RI)', 'N³', '?', '?'], ['HF, PBE0', 'N⁴', '?', '?'],
                          ['MP2', 'N⁵', '?', '?'], ['CCSD(T)', 'N⁷', '?', '?']],
                dict(size=14, col_w=[2, 1.4, 1.6, 1.6])),
               '(c) Which are feasible for 40 atoms within a 168 h limit?'],
        answer='(a) 8 h, 16 h, 32 h, 128 h. (b) 64 h, 256 h, 1024 h, 16 384 h (≈ 1.9 years). '
               '(c) Only PBE (64 h) by these estimates; in practice integral screening, RI and local '
               'approximations (e.g. DLPNO-CCSD(T) in ORCA) make far larger systems feasible.'))
    Q.append(dict(
        title='Extrapolating to the complete basis set', minutes=8,
        md=f'''The correlation energy converges as E_X = E_CBS + A·X⁻³ (X = 2, 3, 4, … for D, T, Q, …).
For two basis sets X and Y: E_CBS = (X³E_X − Y³E_Y)/(X³ − Y³).

MP2 correlation energies of H₂O: cc-pVTZ {T:.1f} mE_h; cc-pVQZ {Qz:.1f} mE_h; cc-pV5Z {P:.1f} mE_h.

(a) Extrapolate from TZ and QZ.  (b) Extrapolate from QZ and 5Z.
(c) How far (kJ/mol) is the cc-pVQZ value from your best estimate? Is the extrapolation worth it?''',
        slide=[('eq', r'E_X = E_{\mathrm{CBS}} + A\,X^{-3} \quad\Rightarrow\quad E_{\mathrm{CBS}} = \frac{X^3E_X - Y^3E_Y}{X^3 - Y^3}', 0.9),
               f'MP2 E_{{corr}}(H₂O): TZ {T:.1f}, QZ {Qz:.1f}, 5Z {P:.1f} mE_{{h}}',
               '(a) Extrapolate from TZ/QZ   (b) from QZ/5Z',
               '(c) How far (kJ/mol) is cc-pVQZ from your best estimate? Worth it?'],
        answer=f'(a) (64·{Qz:.1f} − 27·{T:.1f})/37 = {tq:.1f} mE_h. (b) (125·{P:.1f} − 64·{Qz:.1f})/61 = {q5:.1f} mE_h. '
               f'(c) QZ is {(Qz - q5) * HK / 1000:.0f} kJ/mol above the QZ/5Z estimate; the TZ/QZ extrapolation '
               f'is within {abs(tq - q5) * HK / 1000:.1f} kJ/mol of it at the cost of a QZ calculation. Yes: '
               'a cheap extrapolation beats a much more expensive single basis.'))
    Q.append(dict(
        title='Breaking the N₂ triple bond', minutes=8,
        md='''Use the N₂ dissociation figure (cc-pVDZ, energies relative to two N atoms) on the slide.

(a) RHF puts both electrons of each bonding pair in the same spatial orbital. Why does the RHF curve
rise far above the energy of two N atoms at long distance?
(b) UHF reaches the right asymptote. What is the price (hint: ⟨S²⟩)?
(c) MP2 and CCSD(T) are built on the RHF determinant. What goes wrong at long distance?
(d) What kind of method is CASSCF, and why does it work here?''',
        slide=['Use the N₂ dissociation plot (cc-pVDZ)',
               '(a) Why does RHF rise far above 2 N atoms at long R?',
               '(b) UHF has the right asymptote. What is the price?',
               '(c) What goes wrong for MP2, CCSD(T) at long R?',
               '(d) What is CASSCF and why does it work?'],
        fig='n2_dissociation',
        answer='(a) The RHF determinant forces each pair into one bonding MO; at long R this is a 50:50 '
               'mixture of covalent N + N and ionic N⁺ + N⁻ terms, and the ionic terms are very high in '
               'energy. (b) UHF lets α and β electrons localize on different atoms; the wavefunction is '
               'spin-contaminated (⟨S²⟩ ≫ 0 for a singlet) and the curve has a kink where it breaks '
               'symmetry. (c) The HOMO–LUMO gap closes, denominators in MP2 become small and the '
               'reference is qualitatively wrong (static correlation): MP2 diverges/turns over, '
               'CCSD(T) dips unphysically below the true curve. (d) Multiconfigurational: it optimizes '
               'a full CI in an active space (here 6 electrons in the 6 bonding/antibonding orbitals) '
               'together with the orbitals, so all the important determinants are included.'))
    return dict(title='Electron Correlation', questions=Q,
                intro='C(n,k) = n!/(k!(n−k)!). 1 mE_h = 2.6255 kJ/mol.')


def slides(d, D, ws):
    Q = ws['questions']
    T, Qz, P, tq, q5 = cbs(D)
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): HF failures 6 min; excitations and CI 10 min; Ex 4.1 8 min; MP2 7 min; '
        'CC 8 min; scaling 4 min; Ex 4.2 7 min; basis convergence + CBS 8 min; Ex 4.3 8 min; static '
        'correlation and N2 6 min; Ex 4.4 8 min.'))
    d.content('Where Hartree–Fock Fails', [
        'No correlation between opposite-spin electrons → electrons get too close',
        ('table', [['property', 'typical HF error'],
                   ['bond lengths', '−0.01 to −0.02 Å (too short)'],
                   ['harmonic frequencies', '+5 to 10% (too high)'],
                   ['atomization energies', 'hundreds of kJ/mol (too small)'],
                   ['dispersion (Ar₂, stacking)', 'no binding at all'],
                   ['bond dissociation (RHF)', 'qualitatively wrong']],
         dict(size=14, col_w=[3.5, 4.0])),
        ('key', 'Water: HF/cc-pVTZ frequencies 1753, 4127, 4227 cm⁻¹ vs experiment (harmonic) 1649, 3832, 3943 cm⁻¹'),
    ], notes='Water frequencies computed with PySCF (data/water.json); experimental harmonic values '
             'from the literature (fundamentals are 1595, 3657, 3756 cm-1).')
    d.figure('Dispersion: Ar₂ Is Not Bound in HF', F('ar2_hf_post'), blocks=[
        'Dispersion = correlated motion of electrons on different atoms',
        'HF: purely repulsive',
        'MP2 and CCSD(T) bind; both still too weak in aug-cc-pVTZ (basis-set limit needed)',
        ('key', 'Any method without correlation misses dispersion', 15),
    ], blocks_w=3.6, notes='Counterpoise-corrected aug-cc-pVTZ curves from PySCF (data/dispersion.json). '
                           'Minima: MP2 −1.01, CCSD(T) −0.85 kJ/mol; experimental De = 1.19 kJ/mol at Re = 3.76 Å. '
                           'Dispersion converges slowly with basis: CCSD(T) at the CBS limit (with bond functions) '
                           'reproduces experiment. MP2 overbinds for polarizable systems such as π-stacks, not here.')
    d.content('Excited Determinants', [
        'The HF determinant Φ₀ uses the N lowest spin orbitals; the virtual orbitals are unused',
        'Promote electrons occupied → virtual to make new determinants',
        ('-', 'singles Φ_{i}^{a}, doubles Φ_{ij}^{ab}, triples, …'),
        'Mixing them into the wavefunction lets electrons avoid each other',
        ('eq', r'\Psi = c_0\Phi_0 + \sum_{ia} c_i^a\Phi_i^a + \sum_{i<j,\,a<b} c_{ij}^{ab}\Phi_{ij}^{ab} + \cdots'),
    ], fig=F('excitations'))
    d.content('Configuration Interaction', [
        'Find the coefficients variationally: diagonalize H in the space of determinants',
        '**Full CI**: all excitations → exact answer within the basis set',
        ('-', 'number of determinants grows factorially'),
        '**CISD**: singles and doubles only',
        ('-', 'variational, but **not size-consistent**: E(A···B far apart) ≠ E(A) + E(B)'),
        ('-', 'error grows with system size; rarely used today'),
        ('key', 'We need methods that are size-consistent and affordable: MP2 and coupled cluster'),
    ])
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    d.content('Møller–Plesset Perturbation Theory: MP2', [
        'Treat correlation as a perturbation of the HF solution',
        ('eq', r'E^{(2)} = \sum_{i<j}\sum_{a<b}\frac{|\langle ij||ab\rangle|^2}{\varepsilon_i + \varepsilon_j - \varepsilon_a - \varepsilon_b}'),
        'Every term is negative: MP2 always lowers the energy',
        'Cost ~N⁵; size-consistent; not variational',
        'Recovers ~80–90% of E_{corr} near equilibrium',
        ('-', 'good: geometries, H-bonds; overbinds π-stacking'),
        ('-', 'fails when ε_{a} − ε_{i} is small (near-degeneracy)'),
        ('key', 'RI-MP2 (ORCA `! RI-MP2 cc-pVTZ cc-pVTZ/C`) makes MP2 cheap'),
    ])
    d.content('Coupled Cluster Theory', [
        'Exponential wavefunction ansatz:',
        ('eq', r'\Psi_{\mathrm{CC}} = e^{\hat{T}}\Phi_0, \qquad \hat{T} = \hat{T}_1 + \hat{T}_2 + \hat{T}_3 + \cdots'),
        'e^{T} includes products of excitations (e.g. T₂²: simultaneous pairs) → size-consistent',
        '**CCSD**: T₁ + T₂, iterative, ~N⁶',
        '**CCSD(T)**: + triples by perturbation theory, ~N⁷',
        ('-', '“gold standard”: ~1–4 kJ/mol for well-behaved (single-reference) molecules'),
        ('key', 'DLPNO-CCSD(T) in ORCA: near-CCSD(T) accuracy for 100+ atoms'),
    ])
    d.content('The Method Hierarchy and Its Cost', [
        'Each step up the ladder recovers more correlation energy',
        'and costs a higher power of system size N',
        'Doubling the molecule:',
        ('-', 'HF ×16, MP2 ×32, CCSD(T) ×128'),
        ('key', 'Systematic improvability: unlike DFT, wavefunction methods converge to the exact answer'),
    ], fig=F('method_ladder'), fig_w=4.6)
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'])
    d.content('Correlation Needs Big Basis Sets', [
        'Electrons avoid each other: the exact ψ has a **cusp** at r_{12} = 0',
        'Smooth products of orbitals represent it poorly → slow convergence ~X⁻³',
        'Correlated methods need **at least** triple-zeta with polarization',
        ('-', 'MP2 or CCSD(T) with a DZ basis can be worse than DFT'),
        'Two-point **CBS extrapolation** using X⁻³',
        ('-', f'H₂O MP2: TZ {T:.0f}, QZ {Qz:.0f}, TZ/QZ-extrapolated {tq:.0f} mE_{{h}}'),
        ('key', 'Correlated methods: always pair them with cc-pVTZ or better (or F12 methods)'),
    ], fig=F('mp2_cbs'), fig_w=3.9)
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'])
    d.content('Dynamic and Static Correlation', [
        '**Dynamic**: electrons dodging each other at short range; many small contributions',
        ('-', 'MP2, CCSD(T), DFT handle it'),
        '**Static** (non-dynamic): two or more determinants are nearly degenerate',
        ('-', 'stretched bonds, diradicals, many transition-metal complexes'),
        ('-', 'one determinant is qualitatively wrong'),
        '**Multireference** methods: CASSCF (choose an active space), then CASPT2 or NEVPT2 for dynamic correlation',
        ('key', 'Transition metals: partly filled, near-degenerate d orbitals give static correlation. '
                'Check whether single-reference methods are reliable'),
    ], notes='Correction to the old notes: the difficulty of MP2/CCSD for transition metals is mostly '
             'static correlation from near-degenerate d orbitals, not missing triples.')
    d.figure('Breaking the N₂ Triple Bond', F('n2_dissociation'), blocks=[
        'RHF: far too high at long R',
        'UHF: right asymptote, wrong shape',
        'MP2, CCSD(T) on RHF: fail at long R',
        'CASSCF(6,6): qualitatively correct everywhere',
    ], blocks_w=3.4, notes='cc-pVDZ, PySCF. Energies relative to two quartet N atoms computed with each method. '
                           'The CCSD(T) curve stops where CCSD no longer converges (beyond 2.35 Å). CASSCF lies '
                           'above MP2/CCSD(T) near equilibrium because it lacks dynamic correlation (NEVPT2 adds it).')
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'],
               fig=F('n2_dissociation'), fig_w=3.7, size=15)
    d.content('Summary: Lecture 4', [
        'Correlation: electrons avoiding each other; missing in HF',
        'CI (variational, not size-consistent); MP2 (N⁵); CCSD(T) (N⁷, gold standard)',
        'Correlated methods converge slowly with basis: use TZ+ and CBS extrapolation',
        'Static correlation needs multireference methods',
        ('key', 'Next: density functional theory, the workhorse of computational chemistry'),
    ])
