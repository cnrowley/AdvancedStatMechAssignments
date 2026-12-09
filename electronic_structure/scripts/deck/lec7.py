"""Lecture 7 - Transition states, reaction paths and rates."""
import numpy as np
from common import F, HK, bname

NUM = 7
TITLE = 'Transition States, Reaction Paths and Rates'
SECTION = 'Transition States and Rates'

KB, H, R = 1.380649e-23, 6.62607015e-34, 8.314462618e-3


def eyring(dG, T=298.15):
    return KB * T / H * np.exp(-dG / (R * T))



def da(D):
    return D['da.json']


def barrier(sp, key):
    e = sp[key]
    return (e['TS'] - e['butadiene'] - e['ethene']) * HK


def reaction(sp, key):
    e = sp[key]
    return (e['cyclohexene'] - e['butadiene'] - e['ethene']) * HK


def terms(D):
    """Pieces of the free-energy barrier: CCSD(T)/def2-TZVP electronic energy plus PBE0-D3(BJ)/def2-SVP thermal terms."""
    d = da(D); t = d['thermo']
    f = lambda k: (t['TS'][k] - t['butadiene'][k] - t['ethene'][k]) * HK
    dE = barrier(d['sp'], 'ccsd(t)/def2-tzvp')
    dz = f('ZPE'); dH_s = f('H'); dG_s = f('G'); dE_s = f('E')
    thermal = dH_s - dE_s - dz
    tds = dG_s - dH_s                              # this is -T*dS (positive)
    c1m = R * 298.15 * np.log(24.465)
    out = dict(dE=dE, dz=dz, thermal=thermal, tds=tds, dH=dE + dz + thermal, dG=dE + dz + thermal + tds)
    out['dG1M'] = out['dG'] + c1m; out['c1m'] = c1m
    out['k'] = eyring(out['dG1M'])
    return out


def sci(x):
    m, e = f'{x:.0e}'.split('e')
    sup = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
    return f'{m} × 10' + str(int(e)).translate(sup)


def imag(D):
    return float(da(D)['thermo']['TS']['freq'][0])


METHODS = [('HF', 'hf/def2-tzvp'), ('MP2', 'mp2/def2-tzvp'), ('PBE0', 'pbe0/def2-tzvp'),
           ('PBE0-D3(BJ)', 'pbe0-d3/def2-tzvp'), ('B3LYP', 'b3lyp/def2-tzvp'),
           ('B3LYP-D3(BJ)', 'b3lyp-d3/def2-tzvp'),
           ('ωB97M-V', 'wb97m-v/def2-tzvp'), ('CCSD(T)', 'ccsd(t)/def2-tzvp')]


def method_rows(D):
    sp = da(D)['sp']
    rows = [['method', 'ΔE‡', 'ΔE (reaction)']]
    for n, k in METHODS:
        rows.append([n, f'{barrier(sp, k):.0f}'.replace('-', '−'), f'{reaction(sp, k):.0f}'.replace('-', '−')])
    return rows


def worksheet(D):
    d = da(D); sp = d['sp']
    rows = method_rows(D)
    tmd = '\n'.join(['| method | ΔE‡ | ΔE (reaction) |', '|---|---|---|'] +
                    ['| ' + ' | '.join(r) + ' |' for r in rows[1:]])
    bas = {b: (barrier(sp, f'pbe0-d3/{b}'), reaction(sp, f'pbe0-d3/{b}')) for b in ('def2-svp', 'def2-tzvp', 'def2-qzvp')}
    T = terms(D)
    ref_b = barrier(sp, 'ccsd(t)/def2-tzvp'); ref_r = reaction(sp, 'ccsd(t)/def2-tzvp')
    err = {n: barrier(sp, k) - ref_b for n, k in METHODS}
    sg = lambda v: f'{v:+.0f}'.replace('-', '−')
    sg0 = lambda v: f'{v:.0f}'.replace('-', '−')

    Q = []
    Q.append(dict(
        title='The Eyring equation', minutes=8,
        md='''k = (k_B T/h) exp(−ΔG‡/RT), with k_B T/h = 6.21 × 10¹² s⁻¹ at 298 K and RT = 2.479 kJ/mol.

(a) Calculate k and the half-life t½ = ln 2/k for ΔG‡ = 80 and 100 kJ/mol at 298 K.
(b) By how much must ΔG‡ change to change k by a factor of 10 at 298 K?
(c) DFT barrier heights are often uncertain by ±10 kJ/mol. What does that mean for a predicted rate?''',
        slide=[('eq', r'k = \frac{k_BT}{h}\,e^{-\Delta G^\ddagger/RT} \qquad t_{1/2} = \frac{\ln 2}{k}', 0.9),
               'At 298 K: k_{B}T/h = 6.21 × 10¹² s⁻¹; RT = 2.479 kJ/mol',
               '(a) k and t_{1/2} for ΔG^{‡} = 80 and 100 kJ/mol',
               '(b) What change in ΔG^{‡} changes k by 10×?',
               '(c) Barrier uncertainty ±10 kJ/mol: what does it do to k?'],
        answer=f'(a) 80 kJ/mol: k = {eyring(80):.2g} s⁻¹, t½ = {np.log(2) / eyring(80):.0f} s (~{np.log(2) / eyring(80) / 60:.0f} min). '
               f'100 kJ/mol: k = {eyring(100):.2g} s⁻¹, t½ = {np.log(2) / eyring(100) / 86400:.0f} days. '
               '(b) RT ln 10 = 5.7 kJ/mol. (c) ±10 kJ/mol → a factor of exp(10/2.479) ≈ 57 either way: '
               'computed absolute rates are order-of-magnitude estimates; relative rates of similar '
               'reactions are more reliable (error cancellation).'))
    Q.append(dict(
        title='Is it really a transition state?', minutes=7,
        md='''An OptTS calculation converged. List the checks you would make before trusting the structure,
and say what each one tells you. Then: the frequency calculation shows two imaginary frequencies,
1250i and 85i cm⁻¹. What is this, and what do you do?''',
        slide=['OptTS converged. What checks before you trust the structure?',
               'The frequencies show 1250i and 85i cm⁻¹. What is this? What next?'],
        answer='Checks: (1) exactly one imaginary frequency; (2) animate it: the motion must be the bond '
               'forming/breaking you expect; (3) IRC from the TS in both directions reaches the intended '
               'reactant and product minima (optimize the IRC end points); (4) SCF and geometry fully '
               'converged with the same method/basis as the frequencies. Two imaginary frequencies = a '
               'second-order saddle point. The small one (85i) is often a methyl rotation or a symmetry '
               'constraint: displace along that mode and re-run OptTS (or use a better Hessian, e.g. '
               'Recalc_Hess), keeping the large reactive mode.'))

    Q.append(dict(
        title='How good is the barrier from DFT?', minutes=9,
        md=f'''Butadiene + ethene → cyclohexene. Electronic energies (kJ/mol) in def2-TZVP at one geometry:

{tmd}

(a) Take CCSD(T) as the reference. Which methods are within 15 kJ/mol for the barrier? Which are
too high and which too low?
(b) Adding D3(BJ) lowers the barrier and makes the reaction more exothermic. Why does dispersion
matter more at the TS than for the separated reactants?
(c) PBE0-D3(BJ) barriers in def2-SVP / TZVP / QZVP: {bas['def2-svp'][0]:.0f} / {bas['def2-tzvp'][0]:.0f} / {bas['def2-qzvp'][0]:.0f} kJ/mol;
reaction energies {sg0(bas['def2-svp'][1])} / {sg0(bas['def2-tzvp'][1])} / {sg0(bas['def2-qzvp'][1])} kJ/mol. Which quantity is more basis-sensitive?
What do you conclude about def2-SVP?
(d) You must screen 50 catalysts of 80 atoms. Which method would you use, and how would you check it?''',
        slide=[('table', rows, dict(size=12, col_w=[2.4, 1.3, 1.9])),
               'kJ/mol, def2-TZVP, PBE0-D3(BJ)/def2-SVP geometries',
               '(a) Errors vs CCSD(T)?  (b) Why does D3 lower the barrier?  (d) 50 catalysts of 80 atoms: which method?',
               '(c) PBE0-D3 in SVP/TZVP/QZVP: barrier ' + f'{bas["def2-svp"][0]:.0f}/{bas["def2-tzvp"][0]:.0f}/{bas["def2-qzvp"][0]:.0f}, ΔE ' +
               f'{bas["def2-svp"][1]:.0f}/{bas["def2-tzvp"][1]:.0f}/{bas["def2-qzvp"][1]:.0f}'.replace('-', '−') + '. Conclusion?',
               ],
        answer=(f"(a) Errors in the barrier vs CCSD(T) ({ref_b:.0f} kJ/mol): " +
                ', '.join(f'{n} {sg(e)}' for n, e in err.items() if n != 'CCSD(T)') +
                '. Within 15: ' + ', '.join(n for n, e in err.items() if abs(e) <= 15 and n != 'CCSD(T)') +
                '. HF is far too high (no correlation); MP2 and PBE0-D3(BJ) are too low, B3LYP slightly too high; the range-separated meta-hybrid ωB97M-V (with nonlocal correlation, ORCA `! wB97M-V`) is closest. (b) The TS has the two fragments close (about 2.3 Å) so many atom pairs attract through dispersion, '
                'while the separated reactants have none between them. D3 therefore stabilizes the TS and the compact product '
                'more than the reactants: it lowers the barrier by ' +
                f"{barrier(sp, 'pbe0/def2-tzvp') - barrier(sp, 'pbe0-d3/def2-tzvp'):.0f} kJ/mol for PBE0 and " +
                f"{barrier(sp, 'b3lyp/def2-tzvp') - barrier(sp, 'b3lyp-d3/def2-tzvp'):.0f} kJ/mol for B3LYP. Whether the result then agrees "
                'better with CCSD(T) depends on the functional: B3LYP without D3 is too high, with D3 too low; D3 corrected PBE0 undershoots. '
                '(c) The reaction energy (def2-SVP is about '
                f"{abs(bas['def2-svp'][1] - bas['def2-qzvp'][1]):.0f} kJ/mol too exothermic) is far more basis-sensitive than the barrier "
                f"({abs(bas['def2-svp'][0] - bas['def2-qzvp'][0]):.0f} kJ/mol): forming two new bonds in a small basis gives a large "
                'basis-set superposition error. TZVP is within a few kJ/mol of QZVP; use SVP only for geometries. '
                '(d) A hybrid functional with dispersion (B3LYP-D3(BJ), PBE0-D3(BJ), or ωB97M-V, which costs more because of the nonlocal term) on TZVP geometries, after benchmarking '
                'one or two model systems against DLPNO-CCSD(T) or CCSD(T)/CBS; compare relative barriers, not absolute ones.')))
    Q.append(dict(
        title='From electronic barrier to a rate', minutes=8,
        md=f'''Butadiene + ethene at 298.15 K (kJ/mol): electronic barrier ΔE‡ = {T['dE']:.0f} (CCSD(T)), ΔZPE‡ = {sg(T['dz'])},
thermal energy and pV terms {sg(T['thermal'])}, and −TΔS‡ = {sg(T['tds'])} for a 1 atm standard state.

(a) Calculate ΔH‡ and ΔG‡ (1 atm). The experimental activation energy is about 115 kJ/mol; for a bimolecular
gas-phase reaction E_a = ΔH‡ + 2RT. Compare.
(b) Why is −TΔS‡ so large? Would it be as large for an intramolecular reaction?
(c) The standard state for a rate constant in M⁻¹ s⁻¹ is 1 M, not 1 atm: add RT ln(24.465) = {T['c1m']:.1f} kJ/mol.
Calculate k and, for [butadiene] = [ethene] = 1 M, the half-life t½ = 1/(k[A]₀).''',
        slide=['Butadiene + ethene, 298.15 K, kJ/mol: ΔE‡ = ' + f"{T['dE']:.0f}" + ' (CCSD(T)), ΔZPE‡ = ' + sg(T['dz']) +
               ', thermal ' + sg(T['thermal']) + ', −TΔS‡ = ' + sg(T['tds']),
               '(a) ΔH‡ and ΔG‡ (1 atm). Compare E_{a} = ΔH‡ + 2RT with experiment, ≈ 115 kJ/mol',
               '(b) Why is −TΔS‡ so large? Intramolecular case?',
               f"(c) Add RT ln 24.465 = {T['c1m']:.1f} kJ/mol for the 1 M standard state. k? t_{{1/2}} at 1 M?"],
        fig='da_barrier_terms',
        answer=(f"(a) ΔH‡ = {T['dE']:.0f} {sg(T['dz'])} {sg(T['thermal'])} = {T['dH']:.0f} kJ/mol, so E_a = ΔH‡ + 2RT = {T['dH'] + 2 * R * 298.15:.0f} kJ/mol, "
                f"{sg(T['dH'] + 2 * R * 298.15 - 115)} kJ/mol from the experimental ≈ 115 (CCSD(T)/def2-TZVP is not at the basis-set limit, and the thermal terms come from PBE0/def2-SVP). "
                f"ΔG‡ (1 atm) = {T['dG']:.0f} kJ/mol. (b) Two molecules become one rigid, loosely bound complex, so three translational and "
                'three rotational degrees of freedom are lost; this costs about 50 kJ/mol of −TΔS at 298 K. An intramolecular reaction '
                'only loses a few internal rotations, so its −TΔS‡ is small. (c) '
                f"ΔG‡ (1 M) = {T['dG1M']:.0f} kJ/mol; k = {sci(T['k'])} M⁻¹ s⁻¹; t½ = 1/k = {sci(1 / T['k'] / 3.15576e7)} years: "
                'at room temperature this Diels–Alder reaction does not happen on a human time scale, '
                'which is why it is run hot (a few hundred °C). Note that −TΔS‡ + the standard-state term (about 60 kJ/mol) is '
                'typical of Diels–Alder reactions, whose activation entropies are around −150 to −180 J/(mol K).')))
    return dict(title='Transition States and Rates', questions=Q,
                intro='k_B T/h = 6.21 × 10¹² s⁻¹ at 298.15 K; R = 8.314 J/(K mol); 1 E_h = 2625.5 kJ/mol.')


def slides(d, D, ws):
    Q = ws['questions']
    dd = da(D); sp = dd['sp']
    nu = imag(D); T = terms(D)
    ref_b = barrier(sp, 'ccsd(t)/def2-tzvp'); ref_r = reaction(sp, 'ccsd(t)/def2-tzvp')
    boat = (dd['irc_check']['E'] - dd['irc_check']['E_cyclohexene']) * HK
    rts = dd['ts_dist']['rA']
    best = {n: barrier(sp, k) for n, k in METHODS}
    ref0 = sp['pbe0-d3/def2-tzvp']['butadiene'] + sp['pbe0-d3/def2-tzvp']['ethene']
    s30 = (dd['scan_tzvp']['3.0'] - ref0) * HK if 'scan_tzvp' in dd else float('nan')
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): TS on the PES 6 min; Diels–Alder example 5 min; locating TSs (scan, OptTS) 9 min; '
        'verifying (freq, IRC), NEB 6 min; Ex 7.2 7 min; Eyring 5 min; Ex 7.1 8 min; how good is DFT 7 min; '
        'ΔE‡ to ΔG‡ 5 min; Ex 7.3 9 min; Ex 7.4 8 min; solvent and summary 5 min.'))
    d.content('Transition States on the PES', [
        'Reaction path: the lowest-energy route between two minima',
        'Transition state (TS): the highest point on that path',
        ('-', 'a maximum along the reaction coordinate'),
        ('-', 'a minimum in every other direction'),
        ('-', '**first-order saddle point**: one negative Hessian eigenvalue'),
        'Its energy relative to reactants is the barrier → the rate',
    ], fig=F('leps_pes'), fig_w=3.9,
        notes='LEPS model surface for collinear H + H2 (Sato parameter 0.18). Illustrative only.')
    d.figure('Our Example: the Diels–Alder Reaction', F('da_path'), caption=(
        f'Butadiene + ethene → cyclohexene: neutral, bimolecular, ΔE‡ ≈ 90 kJ/mol. Orange dashes: the two C–C bonds forming '
        f'(PBE0-D3(BJ)/def2-SVP; one imaginary frequency, {abs(nu):.0f}i cm⁻¹)'), notes=(
        'Butadiene + ethene → cyclohexene, PBE0-D3(BJ)/def2-SVP geometries. Left: the reactants at 3.0 Å with both C···C '
        'distances held equal; middle: the optimized TS (dashed orange = bonds forming; both distances '
        f'{rts:.2f} Å, i.e. synchronous); right: the product-like geometry at 1.5 Å. Neutral, bimolecular, no diffuse functions '
        'needed, one imaginary frequency at the TS, and a real barrier of about 90 kJ/mol. '
        'Why this reaction: the reaction coordinate is the two C–C distances, which is exactly what a relaxed scan gives you. '
        'The reaction is a pericyclic [4+2] cycloaddition: six electrons move in a cyclic TS, the HOMO of butadiene overlaps the LUMO of ethene '
        '(Lecture 8, frontier orbitals). The TS leads to a boat-like cyclohexene which then relaxes to the half-chair.'))
    d.content('Finding a Transition State', [
        'Harder than a minimum: there is no “downhill”',
        '**1. Good guess**: chemical intuition, or a relaxed **scan**, here both forming C···C bonds tied together',
        ('code', '%geom Constraints\n  {B 0 10 2.4 C}\n  {B 3 11 2.4 C}\nend end', 11),
        '**2. OptTS** from the scan maximum, with an exact Hessian at the start',
        ('code', '! PBE0 D3BJ def2-TZVP OptTS Freq\n%geom Calc_Hess true end', 11),
        '**3. Freq**: exactly one imaginary frequency along the reaction',
    ], fig=F('da_scan'), fig_w=3.9, size=15, notes=(
        'The constraint block fixes both distances at 2.4 Å: run one optimization per distance from 3.0 to 1.5 Å (a shell loop). '
        'The scan here was run with PySCF/geomeTRIC, outward and inward from the optimized TS, because a scan started from the loosely '
        'bound reactant complex converged very slowly (the ethene drifts over a nearly flat surface); in practice you would start '
        'from a guess near the TS or from the product and walk outward. Tying both forming bonds together follows the synchronous '
        'path; scanning only one bond lets the other lag and leads towards a diradical-like surface instead. '
        'ORCA: for a scan of one bond use %geom Scan B 0 10 = 3.0, 1.5, 16 end end; the Constraints form shown here fixes both '
        'distances, so repeat the calculation for each value (or check the ORCA manual for simultaneous scans). '
        f'The curve is at +{s30:.0f} kJ/mol at 3.0 Å, not 0: the scanned butadiene is s-cis, which is '
        'above s-trans (the reference used for the separated reactants), and the fragments still interact slightly.'))
    d.content('Verifying a TS: IRC; Alternatives: NEB', [
        '**IRC** (intrinsic reaction coordinate): steepest-descent path from the TS in both directions',
        ('-', 'must reach the intended reactant and product: `! IRC`'),
        ('-', f'cheap check: displace along the imaginary mode ({abs(nu):.0f}i cm⁻¹) and optimize'),
        '**NEB** (nudged elastic band): a chain of images between optimized reactant and product',
        ('-', '`! NEB-TS` refines the highest image to the TS automatically'),
        ('-', 'needs no guess, but the end points must have the same atom ordering'),
        ('key', 'A TS without a verified connection to reactant and product is only a guess'),
    ], notes=(f'For Diels–Alder, the displaced optimization from the TS gives cyclohexene with both new C–C bonds 1.54 Å, a boat conformer {boat:.0f} kJ/mol above the half-chair minimum: '
              'the concerted TS is boat-like and ring flipping comes afterwards. A good example of why you look at the end point instead of assuming it.'))
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'])
    d.content('From Barrier to Rate: Transition-State Theory', [
        ('eq', r'k = \frac{k_BT}{h}\,e^{-\Delta G^\ddagger/RT}'),
        'ΔG^{‡} = G(TS) − G(reactants), from the frequency calculations',
        '5.7 kJ/mol in ΔG^{‡} = factor of 10 in k at 298 K',
        ('-', 't_{1/2} = 1 h needs ΔG^{‡} ≈ 94 kJ/mol'),
        ('key', 'Small errors in the barrier → large errors in k. Compare relative rates when you can'),
    ], fig=F('eyring'), fig_w=4.0)
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    d.figure('How Well Does DFT Do for the Barrier?', F('da_methods'), notes=(
        f'def2-TZVP electronic energies at PBE0-D3(BJ)/def2-SVP geometries, relative to separated s-trans butadiene + ethene. '
        f'CCSD(T) gives ΔE‡ = {ref_b:.0f} and ΔE = {ref_r:.0f} kJ/mol. '
        f'Barriers: ' + ', '.join(f'{n} {v:.0f}' for n, v in best.items()) + '. '
        'HF has no correlation and overestimates the barrier by 100 kJ/mol; MP2 underestimates it. '
        'Pure and hybrid DFT without dispersion scatter by tens of kJ/mol around the reference, and D3(BJ) lowers every '
        'barrier because the compact TS gains more dispersion than the separated reactants. '
        'PBE0, B3LYP and B3LYP-D3(BJ) land within about 15 kJ/mol, and ωB97M-V (range-separated meta-hybrid with VV10 nonlocal correlation, ORCA `! wB97M-V`) within 3, but the spread is the message: DFT gives the right qualitative picture '
        'but an error of 10–25 kJ/mol in the barrier changes k by a factor of 50–20000; always benchmark on a model system. '
        'PBE0-D3(BJ) barriers in def2-SVP/TZVP/QZVP: 60/67/68 kJ/mol; reaction energies −245/−220/−218 (the reaction energy is the basis-sensitive one).'))
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'], size=13)
    d.figure('From ΔE‡ to ΔG‡ for a Bimolecular Reaction', F('da_barrier_terms'), blocks=[
        f"ΔE‡ (CCSD(T)/def2-TZVP) = {T['dE']:.0f} kJ/mol",
        f"+ ZPE {T['dz']:+.0f}, thermal {T['thermal']:+.0f} → ΔH‡ = {T['dH']:.0f}",
        f"−TΔS‡ = {T['tds']:+.0f}: two molecules become one",
        f"ΔG‡ = {T['dG']:.0f} (1 atm), {T['dG1M']:.0f} (1 M)",
        ('key', f"k ≈ {sci(T['k'])} M⁻¹ s⁻¹ at 298 K: slow. Experiment: E_{{a}} ≈ 115 kJ/mol", 14),
    ], blocks_w=3.7, notes=(
        'Electronic energy from CCSD(T)/def2-TZVP; ZPE, thermal and entropy terms from PBE0-D3(BJ)/def2-SVP frequencies '
        '(298.15 K, 1 atm, rigid rotor / harmonic oscillator). The standard-state change from 1 atm to 1 M adds RT ln(24.465) '
        f'= {T["c1m"]:.1f} kJ/mol for a bimolecular reaction. E_a = ΔH‡ + 2RT = {T["dH"] + 2 * R * 298.15:.0f} kJ/mol vs experimental about 115. '
        'Low-frequency modes (the intermolecular modes of the TS) make the entropy uncertain by several kJ/mol; '
        'a quasi-RRHO treatment is often used.'))
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'],
               fig=F('da_barrier_terms'), fig_w=3.8, size=14)
    d.content('Solvent Effects', [
        'Gas-phase results can differ from solution',
        'Implicit solvent: a polarizable continuum around the molecule',
        ('-', 'ORCA: `! CPCM(Water)`, or SMD for solvation free energies'),
        'Nonpolar reactions (like Diels–Alder) feel it least; ions and charge-separated TSs feel it most',
        ('-', 'Diels–Alder is famously faster in water than in hydrocarbons: hydrophobic effect, hydrogen bonds to the TS'),
        ('-', 'ion–molecule SN2 (Assignment 1, Exercise 4): no barrier in the gas phase, ≳ 100 kJ/mol in water'),
        ('key', 'Use the same solvent model for every species in the reaction'),
    ], size=15)
    d.content('Summary: Lecture 7', [
        'TS = first-order saddle point; one imaginary frequency',
        'Workflow: scan → OptTS → Freq → IRC (or NEB-TS)',
        'Eyring: 5.7 kJ/mol = 10× in rate at room temperature',
        'Bimolecular: ΔG‡ ≈ ΔH‡ + 50 kJ/mol; benchmark the barrier (HF too high, MP2 and plain DFT too low, D3 matters)',
        ('key', 'Next: what the wavefunction tells us (charges, orbitals, ESP), BSSE, and choosing a model chemistry'),
    ])
