"""Lecture 8 - Analysing results, BSSE, and choosing a model chemistry."""
import numpy as np
from common import F, HK, bname

NUM = 8
TITLE = 'Analysis, Basis-Set Superposition Error and Choosing a Model Chemistry'
SECTION = 'Analysis and Model Chemistries'

CB = ('sto-3g', '6-31g*', 'def2-svp', 'def2-tzvp', 'aug-cc-pvtz')


def charge_rows(D):
    ch = D['analysis.json']['acetone_charges']
    rows = [['basis', 'K', 'q(O) Mulliken', 'q(C=O) Mulliken', 'q(O) Löwdin']]
    for b in CB:
        c = ch[b]
        rows.append([bname(b).replace('6-31G*', '6-31G(d)'), str(c['nbasis']), f"{c['mulliken'][3]:+.2f}",
                     f"{c['mulliken'][1]:+.2f}", f"{c['lowdin'][3]:+.2f}"])
    return rows


def bsse_rows(D):
    wd = D['dispersion.json']['water_dimer']
    rows = [['basis', 'K', 'ΔE (no CP)', 'ΔE (CP)']]
    for r in wd['mp2']:
        rows.append([bname(r['basis']), str(r['nbasis']), f"{r['raw']:.1f}", f"{r['cp']:.1f}"])
    return rows, wd


def worksheet(D):
    crow = charge_rows(D)
    brow, wd = bsse_rows(D)
    md = lambda rows: '\n'.join(['| ' + ' | '.join(rows[0]) + ' |', '|' + '---|' * len(rows[0])] +
                                ['| ' + ' | '.join(r) + ' |' for r in rows[1:]])
    Q = []
    Q.append(dict(
        title='Counterpoise for the water dimer', minutes=9,
        md=f'''MP2 interaction energies (kJ/mol) of (H₂O)₂ at a fixed geometry, without and with the
counterpoise (CP) correction. Reference: CCSD(T)/aug-cc-pVTZ (CP) = {wd['ccsdt_avtz_cp']:.1f} kJ/mol.

{md(brow)}

(a) Calculate the BSSE (= ΔE_noCP − ΔE_CP) for each basis. How does it change with basis size and
with diffuse functions?  (b) Explain in one sentence where BSSE comes from.
(c) cc-pVDZ without CP looks "closer" to the reference than with CP. Is it a better result?''',
        slide=[('table', brow, dict(size=12.5, col_w=[2.2, 0.9, 1.9, 1.7])),
               f"MP2, kJ/mol. Reference CCSD(T)/aug-cc-pVTZ (CP): {wd['ccsdt_avtz_cp']:.1f}",
               '(a) BSSE for each basis; trends?  (b) Where does BSSE come from?',
               '(c) Uncorrected cc-pVDZ looks closer to the reference. Is it better?'],
        answer=_bsse_ans(wd)))
    Q.append(dict(
        title='How charged is the carbonyl oxygen?', minutes=7,
        md=f'''Atomic charges of acetone (PBE0, same geometry) in different basis sets:

{md(crow)}

(a) Describe how the Mulliken charge of O depends on the basis set.
(b) Mulliken analysis splits every overlap population equally between the two atoms. Why does this
make the charges unstable when diffuse functions are added?
(c) Are atomic charges observables? What would you use instead for comparing molecules?''',
        slide=[('table', crow, dict(size=12.5, col_w=[1.9, 0.8, 1.8, 1.9, 1.7])),
               '(a) How does the Mulliken q(O) depend on the basis?',
               '(b) Why are Mulliken charges unstable with diffuse functions?',
               '(c) Are atomic charges observables? Better alternatives?'],
        answer='(a) It changes erratically, even in sign or magnitude, with no convergence as the basis '
               'grows. (b) Diffuse functions on one atom extend over its neighbours; electrons in them '
               'are assigned to the atom that owns the function, not where the density actually is. '
               '(c) No: there is no unique operator for the charge on an atom. Use a single, '
               'consistent scheme and basis when comparing, or a density-based or ESP-fitted scheme '
               '(Hirshfeld/CM5, NPA, CHELPG); the dipole moment and ESP are observable.'))
    Q.append(dict(
        title='Frontier orbitals and reactivity', minutes=7,
        md='''The slide shows the LUMO of acrolein (CH₂=CH–CHO) and the HOMO of anisole (C₆H₅OCH₃).

(a) A soft nucleophile (e.g. a cuprate or thiolate) attacks acrolein at the atom with the largest
LUMO coefficient. Which carbon is it, and what is the reaction called?
(b) Where does an electrophile (NO₂⁺ in nitration) attack anisole? Relate this to the HOMO.
(c) Name one limitation of frontier-orbital arguments.''',
        slide=['(a) Acrolein LUMO: which carbon does a soft nucleophile attack? Name of the reaction?',
               '(b) Anisole HOMO: where does an electrophile (NO₂⁺) attack?',
               '(c) One limitation of frontier-orbital arguments?'],
        answer='(a) The terminal (β) carbon of the C=C, which has the largest LUMO lobe: conjugate '
               '(1,4- or Michael) addition. Hard nucleophiles attack the carbonyl C (charge control). '
               '(b) The HOMO amplitude is largest at the para carbon (and O), and larger at ortho than at '
               'meta, so the nitronium ion NO₂⁺ attacks ortho/para; the OMe group is an activating o/p director. (c) FMO theory '
               'uses one orbital of the reactants: it ignores sterics, electrostatics (charge control), '
               'solvent and the actual TS energy; for quantitative answers compute the barriers.'))
    Q.append(dict(
        title='Spot the errors', minutes=8,
        md='''Each statement contains an error. Correct it.

(a) "Koopman's theorem: the ionization energy equals ε_HOMO."
(b) "The total electron density is the sum of the atomic orbitals."
(c) "The D3 dispersion parameters are fitted for each basis set; in ORCA use the keyword GD3."
(d) "To save time, optimize the reactants with def2-SVP and the products with def2-TZVP, then
compare their energies."
(e) "The experimental ΔH_f of water, −285.8 kJ/mol, is the right comparison for a gas-phase
calculation."''',
        slide=['Each statement contains an error. Correct it:',
               ('-', '(a) “Koopman’s theorem: the ionization energy equals ε_{HOMO}.”'),
               ('-', '(b) “The total electron density is the sum of the atomic orbitals.”'),
               ('-', '(c) “D3 parameters are fitted for each basis set; in ORCA use GD3.”'),
               ('-', '(d) “Optimize reactants with def2-SVP and products with def2-TZVP, then compare energies.”'),
               ('-', '(e) “ΔH_{f}(H₂O) = −285.8 kJ/mol is the right comparison for a gas-phase calculation.”')],
        answer='(a) Koopmans’ theorem: IE ≈ −ε_HOMO (approximate; minus sign). (b) ρ = Σ nᵢ|φᵢ|²: '
               'the sum of the squares of the occupied MOs (times occupation). (c) Fitted for each '
               'functional; ORCA keyword D3BJ (or D3ZERO, D4); GD3/GD3BJ are Gaussian keywords. '
               '(d) Every species in an energy difference must use the same method and basis; '
               'otherwise the difference is dominated by the basis-set error. (e) −285.8 kJ/mol is '
               'for liquid water; gas-phase ΔH_f = −241.8 kJ/mol.'))
    return dict(title='Analysis and Model Chemistries', questions=Q,
                intro='BSSE = ΔE(no CP) − ΔE(CP). All energies in kJ/mol unless stated.')


def _bsse_ans(wd):
    parts = [f"{bname(r['basis'])} {r['raw'] - r['cp']:.1f}" for r in wd['mp2']]
    return ('(a) BSSE (kJ/mol): ' + ', '.join(parts) + '. It decreases as the basis grows; diffuse '
            'functions reduce it for a given zeta level (the monomers are already well described). '
            '(b) In the dimer each monomer can use the other monomer’s basis functions to lower its '
            'own energy; the monomers alone cannot, so the interaction is artificially too attractive. '
            '(c) No: the agreement comes from cancellation between BSSE (too attractive) and basis-set '
            'incompleteness (too little correlation/dispersion). Right for the wrong reason, and it '
            'will not be transferable. Use CP and a larger basis.')


def slides(d, D, ws):
    Q = ws['questions']
    an = D['analysis.json']
    brow, wd = bsse_rows(D)
    may = an['mayer']
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): frontier orbitals 7 min; Ex 8.3 7 min; charges 7 min; Ex 8.2 7 min; ESP and '
        'bond orders 6 min; BSSE and CP 8 min; Ex 8.1 9 min; choosing a model chemistry 12 min; '
        'Ex 8.4 8 min; section review 9 min.'))
    d.content('What Else Does a Calculation Tell Us?', [
        'Beyond energies and structures, the wavefunction gives:',
        ('-', 'orbitals: frontier-orbital reactivity, spectroscopy'),
        ('-', 'atomic charges and bond orders: bonding pictures'),
        ('-', 'electrostatic potential: where molecules interact'),
        ('-', 'dipole moments, NMR shifts, IR intensities (observables)'),
        ('key', 'Charges and bond orders are **interpretive** tools, not observables: they depend on '
                'the definition and the basis'),
    ])
    d.content('Frontier Orbitals', [
        'Nucleophiles donate into the **LUMO** of the electrophile',
        'Electrophiles accept from the **HOMO** of the nucleophile',
        'Acrolein LUMO (π*): largest at the terminal carbon → conjugate (Michael) addition',
        ('-', 'navy/orange = opposite phases; plane 0.7 Å above the molecule'),
    ], fig=F('acrolein_lumo'), fig_w=4.2, notes='PBE0/def2-SVP orbitals, contours of the orbital in a plane '
                                                '0.7 Å above the molecular plane.')
    d.figure('Anisole HOMO: Ortho/Para Activation', F('anisole_homo'), blocks=[
        'HOMO amplitude: para C ≈ O > ipso ≈ ortho > meta',
        'Electrophilic aromatic substitution, e.g. nitration by the **nitronium ion NO₂⁺**, goes ortho/para',
        ('key', 'The OMe group donates π density: an activating o/p director', 15),
    ], blocks_w=3.8, notes='Correction to old slides: in nitration the electrophile is the nitronium ion '
                           'NO2+, not nitrate.')
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'])
    d.content('Atomic Charges: Population Analysis', [
        '**Mulliken**: q_{A} = Z_{A} − Σ_{μ∈A} (**PS**)_{μμ}',
        ('-', 'overlap density split 50:50 between atoms'),
        '**Löwdin**: the same, after orthogonalizing the basis (S^{½}**P**S^{½})',
        'Others: Hirshfeld/CM5, NPA (natural population analysis), ESP-fitted (CHELPG)',
        ('table', charge_rows(D), dict(size=12, col_w=[1.9, 0.7, 1.8, 2.0, 1.7])),
    ], size=16, notes='Acetone at the PBE0/def2-SVP geometry; PBE0 in each basis (PySCF).')
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'], size=15)
    d.content('The Electrostatic Potential (ESP)', [
        'Potential felt by a +1 test charge from nuclei and electrons:',
        ('eq', r'V(\mathbf{r}) = \sum_A \frac{Z_A}{|\mathbf{r}-\mathbf{R}_A|} - \int \frac{\rho(\mathbf{r}\,\prime)}{|\mathbf{r}-\mathbf{r}\,\prime|}\,d\mathbf{r}\,\prime', 0.85),
        'An observable; usually mapped on the 0.001–0.002 a.u. density surface',
        '**Red** (negative): lone pairs → interact with H-bond **donors** and cations',
        '**Blue** (positive): acidic H → interact with H-bond **acceptors** and anions',
    ], fig=F('acetone_esp'), fig_w=4.1, size=16,
        notes='Correction to old slides: blue (positive) regions interact with H-bond acceptors, not donors.')
    d.content('Bond Orders', [
        '**Mayer bond order**: shared-electron count between two atoms',
        ('table', [['molecule', 'bond', 'Mayer BO'],
                   ['ethane / ethene / ethyne', 'C–C / C=C / C≡C',
                    f"{may['ethane'][0]:.2f} / {may['ethene'][0]:.2f} / {may['ethyne'][0]:.2f}"],
                   ['benzene', 'C–C', f"{may['benzene'][0]:.2f}"],
                   ['butadiene', 'C1=C2 / C2–C3', f"{may['butadiene'][0]:.2f} / {may['butadiene'][1]:.2f}"],
                   ['N₂ / O₂ (triplet) / F₂', '', f"{may['N2'][0]:.2f} / {may['O2'][0]:.2f} / {may['F2'][0]:.2f}"]],
         dict(size=13, col_w=[3.0, 2.4, 2.8])),
        'Tracks the Lewis-structure bond order; benzene ≈ 1.4 (aromatic)',
        ('key', 'Useful for following a bond forming or breaking along a reaction path', 15),
    ], size=16, notes='PBE0/def2-TZVP at PBE0/def2-SVP geometries (PySCF).')
    d.content('Basis-Set Superposition Error (BSSE)', [
        'In A···B, A “borrows” B’s basis functions → complex artificially stabilized',
        '**Counterpoise (CP)** (Boys–Bernardi): monomers in the full dimer basis, using ghost atoms',
        ('eq', r'\Delta E_{\mathrm{int}}^{\mathrm{CP}} = E_{AB}^{AB} - E_{A}^{AB} - E_{B}^{AB}', 0.9),
    ], fig=F('bsse_schematic'), size=16,
        notes='ORCA marks ghost atoms with a colon after the element symbol; check the ORCA manual for your version.')
    d.figure('BSSE for the Water Dimer', F('water_dimer_bsse'), blocks=[
        'MP2, fixed geometry',
        'Small basis: BSSE ~ the size of the effect',
        'Diffuse functions and larger basis sets reduce it',
        ('key', 'Weak complexes: use CP or aug-/TZVPD basis sets (preferably both)', 15),
    ], blocks_w=3.6, notes=f"O···O = {wd['R_OO']:.3f} Å (PBE0-D3(BJ)/def2-TZVP geometry).")
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'], size=14)
    d.content('Choosing a Model Chemistry', [
        ('table', [['question', 'typical choice'],
                   ['geometry, frequencies', 'PBE0-D3(BJ) or r²SCAN-3c / def2-SVP'],
                   ['reaction energy, barrier', 'hybrid DFT-D3(BJ) / def2-TZVP(D), at that geometry'],
                   ['benchmark', 'DLPNO-CCSD(T) or CCSD(T) / CBS (TZ/QZ)'],
                   ['weak interactions', 'add dispersion; diffuse basis; CP'],
                   ['anions', 'diffuse functions (def2-TZVPD, aug-cc-pVTZ)'],
                   ['heavy elements', 'def2 basis + ECP'],
                   ['solution', 'CPCM or SMD for every species'],
                   ['bond breaking, diradicals', 'multireference (CASSCF/NEVPT2)']],
         dict(size=13, col_w=[3.2, 5.4])),
    ])
    d.content('Typical Errors to Expect', [
        ('table', [['property', 'HF', 'hybrid DFT-D', 'CCSD(T)/CBS'],
                   ['bond lengths / Å', '0.02', '0.01', '0.002'],
                   ['harmonic frequencies', '+5–10%', '±3%', '±1%'],
                   ['reaction energies / kJ mol⁻¹', '20–60', '5–15', '1–4'],
                   ['barrier heights / kJ mol⁻¹', '20–40 (too high)', '5–15 (often too low)', '1–4'],
                   ['non-covalent / kJ mol⁻¹', 'no dispersion', '1–2', '< 0.5']],
         dict(size=13, col_w=[3.2, 1.8, 2.2, 1.8])),
        'Rough guides for well-behaved organic molecules',
        ('key', 'Report method, basis, dispersion, solvent and program: “PBE0-D3(BJ)/def2-TZVP//PBE0-D3(BJ)/def2-SVP, CPCM(water), ORCA 6”'),
    ], size=16)
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'], size=15)
    d.content('Electronic Structure: Review', [
        '**L1–2**: Born–Oppenheimer, variational principle, Slater determinants, HF/SCF',
        '**L3**: basis sets: contraction, zeta, polarization, diffuse, ECPs, convergence',
        '**L4**: correlation: MP2, CCSD(T), CBS extrapolation, static correlation',
        '**L5**: DFT: Kohn–Sham, Jacob’s ladder, self-interaction, D3 dispersion',
        '**L6–7**: optimization, frequencies, thermochemistry, TSs and rates',
        '**L8**: analysis, BSSE, choosing and reporting a model chemistry',
        ('key', 'Every result is “method/basis”: know what each choice costs and what it misses'),
    ])
