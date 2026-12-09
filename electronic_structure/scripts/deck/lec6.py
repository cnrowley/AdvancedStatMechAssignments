"""Lecture 6 - Potential energy surfaces, optimization, frequencies, thermochemistry, ORCA."""
import numpy as np
from common import F, HK

NUM = 6
TITLE = 'Potential Energy Surfaces, Frequencies and Thermochemistry'
SECTION = 'Structures and Thermochemistry'

BUGGY = '''#!/bin/bash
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
H  -0.814  -0.470   0.380'''


def nh3(D):
    a = D['reaction.json']['ammonia']
    out = {}
    for key in ('E_el', 'ZPE', 'H_tot', 'G_tot'):
        out[key] = (2 * a['NH3'][key] - a['N2'][key] - 3 * a['H2'][key]) * HK
    return a, out


def worksheet(D):
    a, r = nh3(D)
    tbl = ['| species | E_el / E_h | ZPE / E_h | H(298 K) / E_h | G(298 K) / E_h |', '|---|---|---|---|---|']
    srows = [['species', 'E_{el}', 'ZPE', 'H_{298}', 'G_{298}']]
    for n, lab in (('N2', 'N₂'), ('H2', 'H₂'), ('NH3', 'NH₃')):
        t = a[n]
        tbl.append(f"| {lab} | {t['E_el']:.5f} | {t['ZPE']:.5f} | {t['H_tot']:.5f} | {t['G_tot']:.5f} |")
        srows.append([lab, f"{t['E_el']:.5f}", f"{t['ZPE']:.5f}", f"{t['H_tot']:.5f}", f"{t['G_tot']:.5f}"])
    tbl = '\n'.join(tbl)
    Q = []
    Q.append(dict(
        title='Stationary points', minutes=7,
        md='''(a) How many internal (vibrational) degrees of freedom do H₂O, CO₂ and benzene have?
(b) A geometry optimization converges and the frequency calculation gives these lowest
frequencies (cm⁻¹). Classify each stationary point and say what you would do next:
  (i) 45, 112, 260, …   (ii) −1530 (i.e. 1530i), 210, 380, …   (iii) −38, 95, 140, …''',
        slide=['(a) Number of vibrational degrees of freedom of H₂O, CO₂, benzene?',
               '(b) Lowest frequencies after an optimization. Classify each and say what to do next:',
               ('-', '(i)  45, 112, 260, … cm⁻¹'),
               ('-', '(ii)  1530i, 210, 380, … cm⁻¹'),
               ('-', '(iii)  38i, 95, 140, … cm⁻¹')],
        answer='(a) 3N − 6 for non-linear, 3N − 5 for linear: H₂O 3, CO₂ 4, benzene 30. (b)(i) All real: a '
               'minimum (check it is the lowest conformer). (ii) One large imaginary frequency: a first-'
               'order saddle point (transition state); if you wanted a minimum, displace along the mode '
               'and re-optimize; if you wanted a TS, animate the mode to check it is the right reaction. '
               '(iii) A small imaginary frequency: usually a not-quite-converged optimization or a '
               'coarse grid (e.g. methyl rotation); tighten convergence (TightOpt, finer grid) or '
               'displace along the mode and re-optimize.'))
    Q.append(dict(
        title='A frequency from a potential energy curve', minutes=8,
        md='''Near its minimum the H₂⁺ curve is E(R) ≈ E_e + ½k(R − R_e)² with k = 0.105 E_h/bohr².
The reduced mass of two protons is μ = m_p/2 = 918.1 m_e.

(a) In atomic units ω = √(k/μ). Evaluate ω and convert to a wavenumber (1 E_h = 219 474.6 cm⁻¹).
(b) The exact value is ω_e = 2322 cm⁻¹. Why does a harmonic analysis of the *exact* PES still not
give the observed fundamental frequency (2191 cm⁻¹)?
(c) Predict ω_e for D₂⁺ (no new calculation needed).''',
        slide=['E(R) ≈ E_{e} + ½k(R − R_{e})²,  k = 0.105 E_{h}/bohr²;  μ = m_{p}/2 = 918.1 m_{e}',
               '(a) ω = √(k/μ) in atomic units. Convert: 1 E_{h} = 219 474.6 cm⁻¹',
               '(b) Exact ω_{e} = 2322 cm⁻¹ but the fundamental is 2191 cm⁻¹. Why?',
               '(c) Predict ω_{e} for D₂⁺ without a new calculation'],
        fig='harmonic',
        answer='(a) ω = √(0.105/918.1) = 0.01069 E_h → 2347 cm⁻¹. (b) The real potential is anharmonic: '
               'it is softer than the parabola at large R, so the 0 → 1 spacing is lower than ω_e. '
               '(c) The PES is the same (Born–Oppenheimer), only μ changes: μ doubles, so '
               'ω_e(D₂⁺) = ω_e(H₂⁺)/√2 ≈ 1640 cm⁻¹ (exact 1642).'))
    Q.append(dict(
        title='Thermochemistry of ammonia synthesis', minutes=10,
        md=f'''PBE0/def2-TZVP results (ORCA-style output, E_h):

{tbl}

(a) Calculate ΔE_el, Δ(E_el + ZPE), ΔH₂₉₈ and ΔG₂₉₈ for N₂ + 3 H₂ → 2 NH₃ in kJ/mol.
(b) Experiment: ΔH₂₉₈ = −91.8 kJ/mol (gas phase). How good is the calculation?
(c) Why is ΔG much less negative than ΔH? Use the sign of ΔS.''',
        slide=[('table', srows, dict(size=13, col_w=[1.2, 2, 1.5, 2, 2])),
               'N₂ + 3 H₂ → 2 NH₃, PBE0/def2-TZVP (E_{h})',
               '(a) ΔE_{el}, Δ(E_{el} + ZPE), ΔH₂₉₈, ΔG₂₉₈ in kJ/mol',
               '(b) Expt. ΔH₂₉₈ = −91.8 kJ/mol. How good?',
               '(c) Why is ΔG much less negative than ΔH?'],
        answer=f"(a) ΔE_el = {r['E_el']:.1f}; Δ(E_el + ZPE) = {r['E_el'] + r['ZPE']:.1f}; "
               f"ΔH₂₉₈ = {r['H_tot']:.1f}; ΔG₂₉₈ = {r['G_tot']:.1f} kJ/mol. (b) Error "
               f"{r['H_tot'] + 91.8:+.1f} kJ/mol (pairs of N≡N/H–H vs N–H bonds are a tough test). "
               '(c) Four gas molecules become two: ΔS < 0 (≈ −200 J/(K mol)), so −TΔS is large and '
               'positive at 298 K. Note: ΔH_f(NH₃, g) = −45.9 kJ/mol.'))
    Q.append(dict(
        title='Bug hunt: ORCA on Nibi', minutes=8,
        md='''Find at least five problems in this job script and input (closed-shell NH₃):

```
''' + BUGGY + '''
```''',
        slide=[('code', BUGGY, 10.5)],
        answer='(1) "PBE0/def2TZVP" is not ORCA syntax: use "! PBE0 D3BJ def2-TZVP Opt Freq" (separate '
               'keywords, hyphen in def2-TZVP; add dispersion). (2) Multiplicity 2 for a closed-shell '
               'molecule: should be "* xyz 0 1". (3) Missing the closing "*" after the coordinates. '
               '(4) %pal nprocs 8 but only 4 SLURM tasks: they must match. (5) %maxcore 4000 MB per '
               'core but only 2000 MB/cpu requested: maxcore should be ~75% of the memory per core '
               '(e.g. 1500). (6) Parallel ORCA must be called with its full path: $EBROOTORCA/orca '
               'nh3.inp > nh3.out. (7) Load the toolchain and a specific version: module load StdEnv/2023 gcc/12.3 '
               'openmpi/4.1.5 orca/6.0.1 (versions: "module spider orca").'))
    return dict(title='Structures, Frequencies and Thermochemistry', questions=Q,
                intro='1 E_h = 2625.5 kJ/mol = 219 474.6 cm⁻¹. Imaginary frequencies are printed as negative numbers by ORCA.')


def slides(d, D, ws):
    Q = ws['questions']
    w = D['water.json']['freqs']
    a, r = nh3(D)
    d.lecture_title(NUM, TITLE, notes=(
        'Timing (80 min): PES and stationary points 8 min; optimization algorithms 8 min; Ex 6.1 7 min; '
        'conformers 4 min; frequencies 10 min; Ex 6.2 8 min; thermochemistry 10 min; Ex 6.3 10 min; '
        'ORCA + Nibi 7 min; Ex 6.4 8 min.'))
    d.content('The Potential Energy Surface', [
        'E(**R**) for every arrangement of the nuclei (Born–Oppenheimer)',
        'N atoms → 3N − 6 internal coordinates (3N − 5 if linear)',
        '**Stationary points**: all gradients ∂E/∂R_{i} = 0',
        ('-', '**minimum**: all Hessian eigenvalues positive → stable structure'),
        ('-', '**first-order saddle point**: one negative eigenvalue → transition state'),
        ('key', 'Chemistry happens on the PES: structures are minima, reactions are paths between them'),
    ], fig=F('water_pes2d'), fig_w=4.2)
    d.content('Geometry Optimization', [
        'Move downhill using the gradient **g** and curvature (Hessian **H**)',
        ('eq', r'\Delta\mathbf{R} = -\mathbf{H}^{-1}\mathbf{g} \qquad \text{(Newton step)}'),
        'Steepest descent: follow −**g**; zig-zags in narrow valleys',
        'Quasi-Newton (BFGS): builds **H** from successive gradients',
        ('-', 'ORCA default; redundant internal coordinates'),
        'Converged when energy change, gradient and step are all below thresholds',
    ], fig=F('opt_paths'), fig_w=4.2,
        notes='Model surface E = 0.5(x−1)² + 5(y − 0.3x²)²; both start at (−1.6, 1.6).')
    d.exercise(NUM, 1, Q[0]['title'], Q[0]['slide'], Q[0]['minutes'], notes=Q[0]['answer'])
    if 'butane' in D['pes.json']:
        bu = D['pes.json']['butane']
        bphi = np.array([p['phi'] for p in bu]); bE = np.array([p['E'] for p in bu])
        bE = (bE - bE.min()) * HK
        g_ = bE[(bphi > 30) & (bphi < 100)].min(); b120 = bE[(bphi > 100) & (bphi < 150)].max(); b0 = bE[bphi < 10].max()
        d.content('Local and Global Minima: Conformers', [
            'An optimization finds the **nearest** minimum, not the lowest',
            'Flexible molecules have many conformers',
            ('-', f'n-butane: anti (0) and two gauche (+{g_:.1f} kJ/mol); barriers {b120:.0f} and {b0:.0f} kJ/mol'),
            'Strategies: scan dihedrals, start from several structures, conformer search (CREST)',
            ('key', 'Report the lowest conformer, or Boltzmann-average', 15),
        ], fig=F('butane_torsion'), fig_w=4.2,
            notes='Relaxed scan, PBE0-D3(BJ)/def2-SVP (PySCF + geomeTRIC, data/pes.json). Experiment: '
                  'gauche ≈ +2.8 to 3.8 kJ/mol (gas phase); syn barrier ≈ 19–25 kJ/mol.')
    d.content('Vibrational Frequencies: the Harmonic Approximation', [
        'Expand E around the minimum to second order:',
        ('eq', r'E \approx E_e + \tfrac12\sum_{ij} H_{ij}\,\Delta R_i\,\Delta R_j'),
        'Diagonalize the mass-weighted Hessian → normal modes and frequencies',
        ('eq', r'\omega_k = \sqrt{\lambda_k}, \qquad \lambda_k = \text{eigenvalues of } \frac{H_{ij}}{\sqrt{m_i m_j}}', 0.85),
        'Negative λ → imaginary frequency (printed as negative in ORCA)',
        'ORCA: `! Freq` (analytic) or `! NumFreq`; **only at a stationary point of the same method/basis**',
    ], fig=F('harmonic'), fig_w=3.8, size=16)
    d.exercise(NUM, 2, Q[1]['title'], Q[1]['slide'], Q[1]['minutes'], notes=Q[1]['answer'],
               fig=F('harmonic'), fig_w=3.4, size=15)
    rows = [['', 'bend', 'sym. stretch', 'asym. stretch', 'r(OH) / Å', '∠HOH']]
    for k in ('HF/cc-pVTZ', 'PBE0/cc-pVTZ', 'MP2/cc-pVTZ'):
        f = w[k]['freq']
        rows.append([k, f'{f[0]:.0f}', f'{f[1]:.0f}', f'{f[2]:.0f}', f"{w[k]['rOH']:.3f}", f"{w[k]['angle']:.1f}°"])
    rows.append(['expt. harmonic ω', '1649', '3832', '3943', '0.958', '104.5°'])
    rows.append(['expt. fundamental ν', '1595', '3657', '3756', '', ''])
    d.content('Water: Computed vs Observed Frequencies (cm⁻¹)', [
        ('table', rows, dict(size=13, col_w=[2.4, 1.0, 1.5, 1.6, 1.3, 1.0])),
        'HF: ~7% too high (no correlation → bonds too stiff)',
        'Calculated harmonic ω vs observed fundamental ν: anharmonicity lowers ν by 3–5%',
        ('-', 'empirical scale factors (~0.95–0.97 for hybrids) compensate both'),
        ('key', 'Compare harmonic with harmonic, or scale before comparing with spectra', 15),
    ], size=16)
    d.content('From Frequencies to Thermochemistry', [
        'Ideal gas, rigid rotor, harmonic oscillator partition functions (statistical mechanics):',
        ('eq', r'H(T) = E_{\mathrm{el}} + \mathrm{ZPE} + E_{\mathrm{vib}}(T) + E_{\mathrm{rot}}(T) + E_{\mathrm{trans}}(T) + k_BT', 0.85),
        ('eq', r'G(T) = H(T) - T\,S(T) \qquad \mathrm{ZPE} = \tfrac12\sum_k h\nu_k', 0.85),
        'ORCA prints “Total Enthalpy” and “Final Gibbs free energy” at 298.15 K and 1 atm',
        'Low frequencies (< 100 cm⁻¹) make S unreliable: quasi-RRHO corrections',
        ('key', 'Reaction ΔH or ΔG = Σ products − Σ reactants, all with the same method and basis'),
    ], size=16)
    d.content('Example: N₂ + 3 H₂ → 2 NH₃', [
        ('table', [['quantity', 'PBE0/def2-TZVP / kJ mol⁻¹'],
                   ['ΔE_{el}', f"{r['E_el']:.1f}"],
                   ['Δ(E_{el} + ZPE)', f"{r['E_el'] + r['ZPE']:.1f}"],
                   ['ΔH₂₉₈', f"{r['H_tot']:.1f}"],
                   ['ΔG₂₉₈', f"{r['G_tot']:.1f}"],
                   ['experiment ΔH₂₉₈', '−91.8']], dict(size=14, col_w=[3, 3])),
        'ZPE is large here: three H–H bonds become six N–H bonds',
        ('key', 'Compare like with like: ΔH₂₉₈ with ΔH₂₉₈ (gas phase), not ΔE_{el}'),
    ], notes='Computed with PySCF (pyscf.hessian.thermo). Correction to old slides: the experimental '
             'ΔfH of water is −241.8 kJ/mol for the gas; −285.8 kJ/mol is the liquid. Compare gas with gas.')
    d.exercise(NUM, 3, Q[2]['title'], Q[2]['slide'], Q[2]['minutes'], notes=Q[2]['answer'], size=15)
    d.content('Anatomy of an ORCA Input', [
        ('code', '! PBE0 D3BJ def2-TZVP Opt Freq TightSCF     # method, basis, tasks\n'
                 '%pal nprocs 8 end                           # = SLURM --ntasks\n'
                 '%maxcore 3000                               # MB per core, ~75% of mem-per-cpu\n'
                 '\n'
                 '* xyz 0 1                                   # charge, multiplicity\n'
                 'N    0.0000   0.0000   0.1160\n'
                 'H    0.0000   0.9377  -0.2707\n'
                 'H    0.8121  -0.4689  -0.2707\n'
                 'H   -0.8121  -0.4689  -0.2707\n'
                 '*', 12),
        'Or read coordinates from a file: `* xyzfile 0 1 nh3.xyz`',
    ], size=16)
    d.content('Running ORCA on Nibi (SLURM)', [
        ('code', '#!/bin/bash\n'
                 '#SBATCH --account=def-yourprof\n'
                 '#SBATCH --job-name=nh3_opt\n'
                 '#SBATCH --output=nh3_opt.log\n'
                 '#SBATCH --ntasks=8\n'
                 '#SBATCH --mem-per-cpu=4000M\n'
                 '#SBATCH --time=0-03:00\n'
                 'module purge\n'
                 'module load StdEnv/2023 gcc/12.3 openmpi/4.1.5 orca/6.0.1\n'
                 '$EBROOTORCA/orca nh3.inp > nh3.out', 12),
        'Submit `sbatch run.sh`; monitor `squeue -u $USER`; cancel `scancel JOBID`',
        ('-', 'full path to orca is required for parallel runs'),
    ], size=16, notes='Replaces the old SGE/qstat and graham/narval instructions. Same module line as the '
                      'assignment job scripts. Nibi also has orca/6.0.0, 6.1.0 and 6.1.1 ("module spider orca"); '
                      '"module spider orca/6.1.1" lists the modules a newer version needs.')
    d.exercise(NUM, 4, Q[3]['title'], Q[3]['slide'], Q[3]['minutes'], notes=Q[3]['answer'])
    d.content('Summary: Lecture 6', [
        'Minima and saddle points are identified by the Hessian eigenvalues',
        'Quasi-Newton optimizers find the nearest minimum; search conformers separately',
        'Harmonic frequencies from the mass-weighted Hessian; anharmonicity, scale factors',
        'Thermochemistry: E_{el} + ZPE + thermal → H, G; compare with matching experiments',
        ('key', 'Next: transition states and reaction rates'),
    ])
