#!/usr/bin/env python
# make_report.py
#
# Collects the main figures and tables from every assignment into ONE printable
# PDF (US Letter, one figure or table per page) that you can print and use to
# write your answers.
#
# What it does, in order:
#   1. Runs each assignment's plotting script (if its data files exist) to make
#      the figures. A script that fails is skipped and noted in the report.
#   2. Reads numbers out of the output files (energies, diffusion slopes, model
#      scores, ...) and puts them in tables.
#   3. Writes everything to  report.pdf.
#
# Usage (from this directory, after your simulations and analyses have finished):
#       python make_report.py                      all assignments
#       python make_report.py o2_diffusion rdf_water_methane     only some of them
#       python make_report.py --list               show the assignment names
#
# On Compute Canada use make_report.sh (see README.md): it loads the modules.
# Only numpy and matplotlib are needed (both are in the scipy-stack module).

import os
import re
import sys
import glob
import subprocess
import datetime

import numpy as np
import matplotlib
matplotlib.use('Agg')                       # draw to files only: no screen needed on the cluster
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = os.path.dirname(os.path.abspath(__file__))     # the folder this script lives in
PAGE = (8.5, 11)                                      # page size in inches (US Letter)

# Problems found along the way; printed on the last page so nothing fails silently
notes = []


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def run_script(folder, args):
    """Run 'python <args>' inside <folder>. Returns True if it worked."""
    cwd = os.path.join(ROOT, folder)
    env = dict(os.environ, MPLBACKEND='Agg')          # make sure plots go to files, not a window
    try:
        done = subprocess.run([sys.executable] + args, cwd=cwd, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, timeout=600)
    except Exception as err:
        notes.append(folder + ': could not run ' + ' '.join(args) + ' (' + str(err) + ')')
        return False
    if done.returncode != 0:
        last = (done.stderr.strip().splitlines() or ['unknown error'])[-1]
        notes.append(folder + ': ' + ' '.join(args) + ' failed: ' + last)
        return False
    return True


def run_capture(folder, args):
    """Run a script and return what it printed (a list of lines), or [] on failure."""
    cwd = os.path.join(ROOT, folder)
    try:
        done = subprocess.run([sys.executable] + args, cwd=cwd, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True, timeout=600)
    except Exception:
        return []
    return done.stdout.splitlines() if done.returncode == 0 else []


def last_number(text, pattern):
    """Return the LAST number that follows 'pattern' in text (or None if absent)."""
    found = re.findall(pattern + r'\s*=?\s*(-?\d+\.\d+)', text)
    return float(found[-1]) if found else None


# ---------------------------------------------------------------------------
# Page makers: each adds one page to the PDF
# ---------------------------------------------------------------------------

def title_page(pdf, title, subtitle=''):
    fig = plt.figure(figsize=PAGE)
    fig.text(0.5, 0.6, title, ha='center', va='center', fontsize=22, weight='bold')
    fig.text(0.5, 0.54, subtitle, ha='center', va='center', fontsize=12, color='0.3')
    pdf.savefig(fig)
    plt.close(fig)


def image_page(pdf, heading, caption, path):
    """One page holding a picture (a .png file) with a heading and a caption."""
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.95, heading, fontsize=14, weight='bold', va='top')
    fig.text(0.07, 0.915, caption, fontsize=10, va='top', wrap=True)    # caption just under the heading
    ax = fig.add_axes([0.07, 0.05, 0.86, 0.82])
    ax.imshow(plt.imread(path))               # draws the picture; the aspect ratio is kept
    ax.axis('off')
    ax.set_anchor('N')                        # keep the picture at the top of its area
    pdf.savefig(fig)
    plt.close(fig)


def table_page(pdf, heading, caption, columns, rows):
    """A table. Long tables continue on the next page."""
    per_page = 32
    for start in range(0, max(len(rows), 1), per_page):
        chunk = rows[start:start + per_page]
        fig = plt.figure(figsize=PAGE)
        fig.text(0.07, 0.95, heading + ('' if start == 0 else ' (continued)'),
                 fontsize=14, weight='bold', va='top')
        fig.text(0.07, 0.915, caption, fontsize=10, va='top')
        ax = fig.add_axes([0.07, 0.05, 0.86, 0.82])
        ax.axis('off')
        table = ax.table(cellText=chunk, colLabels=columns, loc='upper center', cellLoc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(11)
        table.scale(1, 2.2)
        table.auto_set_column_width(list(range(len(columns))))
        pdf.savefig(fig)
        plt.close(fig)


def text_page(pdf, heading, caption, lines):
    """Plain text in a fixed-width font (keeps columns lined up), for tables a program printed."""
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.95, heading, fontsize=14, weight='bold', va='top')
    fig.text(0.07, 0.91, caption, fontsize=9, va='top')
    fig.text(0.07, 0.85, '\n'.join(lines[:60]), family='monospace', fontsize=7.5, va='top')
    pdf.savefig(fig)
    plt.close(fig)


def missing_page(pdf, heading, what):
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.95, heading, fontsize=14, weight='bold', va='top')
    fig.text(0.07, 0.88, 'Not available yet.\n' + what, fontsize=11, va='top', color='firebrick')
    pdf.savefig(fig)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Table builders: each reads output files and returns (columns, rows) or None
# ---------------------------------------------------------------------------

def energy_table(folder):
    """Final energies (Hartree) from every Gaussian/ORCA output file in a folder."""
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, folder, '**', '*.out'), recursive=True)):
        text = open(path, errors='ignore').read()
        scf = last_number(text, r'SCF Done:\s+E\(\S+\)')                    # Gaussian
        cp = last_number(text, r'Counterpoise corrected energy')           # Gaussian, BSSE-corrected
        orca = last_number(text, r'FINAL SINGLE POINT ENERGY')             # ORCA
        gibbs = last_number(text, r'Final Gibbs free energy\s+\.\.\.')     # ORCA frequency job
        if scf is None and cp is None and orca is None and gibbs is None:
            continue
        name = os.path.relpath(path, os.path.join(ROOT, folder))
        fmt = lambda v: '-' if v is None else '%.6f' % v
        rows.append([name, fmt(scf if scf is not None else orca), fmt(cp), fmt(gibbs)])
    if not rows:
        return None
    return ['output file', 'energy (Eh)', 'counterpoise-\ncorrected (Eh)', 'Gibbs free\nenergy (Eh)'], rows


def diffusion_table():
    """Diffusion coefficient of O2 from the slope of MSD vs time: MSD = 6 D t (3D)."""
    rows = []
    for solvent, path in [('water', 'o2_diffusion/o2-water/water.txt'),
                          ('pentane', 'o2_diffusion/o2-pentane/pentane.txt')]:
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            continue
        data = np.loadtxt(full)               # column 1: time (fs), column 2: MSD (Angstrom^2)
        t, msd = data[:, 0], data[:, 1]
        slope = np.sum(t * msd) / np.sum(t * t)          # line through the origin
        d = slope / 6.0                                  # D in Angstrom^2 / fs
        # 1 Angstrom^2/fs = 1e-20 m^2 / 1e-15 s = 1e-5 m^2/s = 1e4 (1e-9 m^2/s)
        rows.append([solvent, '%.3e' % slope, '%.3e' % d, '%.2f' % (d * 1e4)])
    if not rows:
        return None
    return ['solvent', 'MSD slope\n(A^2/fs)', 'D = slope/6\n(A^2/fs)', 'D\n(1e-9 m^2/s)'], rows


def rdf_table():
    """Position and height of the first peak of g(r) for water and methane."""
    rows = []
    for name, path in [('water (O-O)', 'rdf_water_methane/tip4p/gofr.dat'),
                       ('methane (C-C)', 'rdf_water_methane/methane/gofr.dat')]:
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            continue
        data = np.genfromtxt(full)            # columns: r, g(r), ...
        keep = data[:, 0] > 2.0               # ignore the empty region at very short distance
        i = np.argmax(data[keep, 1])          # position of the tallest point
        rows.append([name, '%.2f' % data[keep, 0][i], '%.2f' % data[keep, 1][i]])
    if not rows:
        return None
    return ['pair', 'r of first peak (A)', 'g(r) at peak'], rows


def melting_table():
    """MAE / MSE / R^2 of the melting point models, read from lr.out, rf.out, mlp.out."""
    rows = []
    for label, name in [('Ridge regression', 'lr.out'), ('Random forest', 'rf.out'), ('Neural network', 'mlp.out')]:
        path = os.path.join(ROOT, 'ml_melting_point', name)
        if not os.path.exists(path):
            continue
        text = open(path, errors='ignore').read()
        vals = [re.findall(p + r'[^:]*:\s*(-?\d+\.\d+)', text)
                for p in ('Mean Absolute Error', 'Mean Squared Error', 'Coefficient of Determination')]
        if all(vals):
            rows.append([label] + ['%.3f' % float(v[-1]) for v in vals])
    if not rows:
        return None
    return ['model', 'MAE (K)', 'MSE (K^2)', 'R^2'], rows


def classifier_text(logname):
    """The score tables the classifier scripts printed (accuracy, precision, recall, F1)."""
    path = os.path.join(ROOT, 'ml_classifier', logname)
    if not os.path.exists(path):
        return None
    lines = open(path, errors='ignore').read().splitlines()
    keep = []
    for i, line in enumerate(lines):
        if line.startswith('Classifier Performance') or line.startswith('Best parameters'):
            keep.extend(lines[i:i + 6])
            keep.append('')
    return keep or None


def classifier_tables():
    """One text table per classifier whose log file (<name>.out) exists."""
    names = ['LogisticRegression', 'RandomForest', 'SVC', 'MLP', 'HistGradientBoost']
    return [('text', n, classifier_text(n + '.out')) for n in names]


# ---------------------------------------------------------------------------
# The assignments.
#   scripts : plotting scripts to run first  (folder, [arguments])
#   figures : picture files to include        (file patterns inside the folder)
#   tables  : functions that build tables (see above)
#   caption : a one-line reminder of what the picture shows
# ---------------------------------------------------------------------------

ASSIGNMENTS = {
    'qm_counterpoise_gaussian': dict(
        title='Counterpoise correction (Gaussian)',
        tables=[lambda: energy_table('qm_counterpoise_gaussian')]),
    'qm_interaction': dict(
        title='Interaction energies (Gaussian)',
        tables=[lambda: energy_table('qm_interaction')]),
    'qm_interaction_orca': dict(
        title='Interaction energies (ORCA)',
        tables=[lambda: energy_table('qm_interaction_orca')]),
    'qm_sn2': dict(
        title='SN2 reaction path (ORCA)',
        tables=[lambda: energy_table('qm_sn2')]),
    'qm_thermochem': dict(
        title='Thermochemistry (ORCA)',
        tables=[lambda: energy_table('qm_thermochem')]),
    'metal_carbonyls': dict(
        title='Metal carbonyls (ORCA)',
        tables=[lambda: energy_table('metal_carbonyls')]),
    'rdf_water_methane': dict(
        title='Radial distribution functions: water and methane',
        scripts=[('rdf_water_methane', ['plot.py'])],
        figures=['rdf_water_methane/rdf_water_methane.png'],
        caption='g(r) of TIP4P water (red) and methane (blue).',
        tables=[rdf_table]),
    'dipeptide_phi_psi': dict(
        title='Dipeptide phi-psi maps',
        scripts=[('dipeptide_phi_psi', ['plot.py', 'diala/diala.colvars.traj', 'diala.png']),
                 ('dipeptide_phi_psi', ['plot.py', 'digly/digly.colvars.traj', 'digly.png']),
                 ('dipeptide_phi_psi', ['plot.py', 'dipro/dipro.colvars.traj', 'dipro.png'])],
        figures=['dipeptide_phi_psi/diala.png', 'dipeptide_phi_psi/digly.png', 'dipeptide_phi_psi/dipro.png'],
        caption='phi-psi angles of each saved frame (dots) with density contours. Alanine, glycine, proline.'),
    'hairpin_folding': dict(
        title='Beta-hairpin folding',
        scripts=[('hairpin_folding', ['plot.py'])],
        figures=['hairpin_folding/rgyr.png', 'hairpin_folding/hbonds.png',
                 'hairpin_folding/sasa.png', 'hairpin_folding/ss.png'],
        caption='Radius of gyration, hydrogen bonds, surface area and secondary structure against time. Needs folding.dat from analysis.tcl.'),
    'umbrella_methanol_interface': dict(
        title='Umbrella sampling: methanol at the interface',
        figures=['umbrella_methanol_interface/*.png'],
        caption='Free energy profile from WHAM.'),
    'fep_crown_ether_methanol': dict(
        title='Free energy perturbation',
        figures=['fep_crown_ether_methanol/*/*.png'],
        caption='Free-energy perturbation results.'),
    'martini_popc_membrane': dict(
        title='Martini POPC membrane: density profiles',
        scripts=[('martini_popc_membrane', ['plot.py'])],
        figures=['martini_popc_membrane/martini_popc_membrane.png'],
        caption='Density along z of glycerol, headgroups, tails, ions and water. Needs the .txt files made by dens.tcl in VMD.'),
    'o2_diffusion': dict(
        title='Diffusion of O2 in water and pentane',
        scripts=[('o2_diffusion/o2-water', ['plot-traj.py']), ('o2_diffusion/o2-pentane', ['plot-traj.py']),
                 ('o2_diffusion', ['msd_plot.py'])],
        figures=['o2_diffusion/o2-water/o2-water_traj.png', 'o2_diffusion/o2-pentane/o2-pentane_traj.png',
                 'o2_diffusion/msd.png'],
        caption='x-y path of O2 in the five production runs (box jumps removed), and MSD against time (water red, pentane blue).',
        tables=[diffusion_table]),
    'rotaxane_shuttle_pmf': dict(
        title='Rotaxane shuttle: potential of mean force',
        scripts=[('rotaxane_shuttle_pmf', ['plot.py'])],
        figures=['rotaxane_shuttle_pmf/rotaxane_shuttle_pmf.png'],
        caption='PMF along the axle for the protonated (red) and deprotonated (blue) rotaxane.'),
    'chignolin_folding_amber': dict(
        title='Chignolin folding (Amber)',
        scripts=[('chignolin_folding_amber', ['plot.py'])],
        figures=['chignolin_folding_amber/chignolin_folding_amber.png'],
        caption='RMSD, radius of gyration, hydrogen bonds, SASA, beta content and native contacts against time. Needs mdtraj.txt from analysis.py.'),
    'monte_carlo': dict(
        title='Monte Carlo simulation',
        scripts=[('monte_carlo', ['energy_plot.py'])],
        figures=['monte_carlo/energy_plot.png', 'monte_carlo/rdf*.png'],
        caption='Energy against step number, and g(r) (made with rdf.py).'),
    'ml_melting_point': dict(
        title='Machine learning: melting points',
        scripts=[('ml_melting_point', ['plot.py'])],
        figures=['ml_melting_point/mp_correlation.png'],
        caption='True against predicted melting point for the test molecules. Points on the diagonal are perfect predictions.',
        tables=[melting_table]),
    'ml_classifier': dict(
        title='Machine learning: natural-product classifier',
        tables=[classifier_tables]),
    'termproject': dict(
        title='Term project',
        figures=['termproject/equilibriation.png'],
        caption='Potential energy and volume during equilibration (python plot.py <namd log>).'),
}


def build(selected):
    out = os.path.join(ROOT, 'report.pdf')
    with PdfPages(out) as pdf:
        title_page(pdf, 'Simulation assignments: figures and tables',
                   'Generated ' + datetime.date.today().isoformat() + ' from ' + ROOT)
        for key in selected:
            info = ASSIGNMENTS[key]
            print('==', key)
            for folder, args in info.get('scripts', []):         # 1. make the figures
                run_script(folder, args)

            heading = info['title']
            found_something = False

            for pattern in info.get('figures', []):              # 2. add the figures
                for path in sorted(glob.glob(os.path.join(ROOT, pattern))):
                    image_page(pdf, heading, info.get('caption', ''), path)
                    found_something = True

            for make in info.get('tables', []):                  # 3. add the tables
                result = make()
                if result is None:
                    continue
                if isinstance(result, list):                     # a list of text tables
                    for item in result:
                        if item[2]:
                            text_page(pdf, heading + ': ' + item[1], 'Scores printed by ' + item[1] + '.py', item[2])
                            found_something = True
                    continue
                columns, rows = result
                table_page(pdf, heading, 'Values read from the output files.', columns, rows)
                found_something = True

            if not found_something:
                missing_page(pdf, heading, 'No results found. Run the simulations/analysis for this assignment first.')
                notes.append(key + ': nothing found')

        if notes:                                                # last page: what went wrong
            fig = plt.figure(figsize=PAGE)
            fig.text(0.07, 0.95, 'Notes', fontsize=14, weight='bold', va='top')
            fig.text(0.07, 0.90, '\n'.join(n[:110] for n in notes[:50]), fontsize=8, va='top', family='monospace')
            pdf.savefig(fig)
            plt.close(fig)
    print('Wrote', out)
    for n in notes:
        print('note:', n)


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--list' in args:
        print('\n'.join(ASSIGNMENTS))
        sys.exit(0)
    chosen = args or list(ASSIGNMENTS)
    for a in chosen:
        if a not in ASSIGNMENTS:
            sys.exit('Unknown assignment: ' + a + '  (try: python make_report.py --list)')
    build(chosen)
