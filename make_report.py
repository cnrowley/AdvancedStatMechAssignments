#!/usr/bin/env python
# make_report.py
#
# Collects the main figures and tables from every assignment into ONE printable
# PDF (US Letter, one figure or table per page) that you can print and use to
# write your answers.
#
# HOW IT WORKS (the same steps for every assignment)
#   Each assignment below lists exactly the figures and tables it should have.
#   For every item the script
#     1. runs the plotting script that makes the figure (if there is one),
#     2. checks that the result exists and is readable,
#     3. checks that it is not older than the data it was made from ("stale"),
#     4. adds a page to the PDF: the figure/table itself, or a big red MISSING
#        page that says what is wrong and how to fix it.
#   Page 2 of the PDF is a checklist of every item with its status
#   (OK / STALE / INCOMPLETE / MISSING). The same warnings are printed on screen.
#   Nothing is skipped silently, so check the checklist before you print.
#
# Usage (from this directory, after your simulations and analyses have finished):
#       python make_report.py                      all assignments
#       python make_report.py o2_diffusion rdf_water_methane     only some of them
#       python make_report.py assignment1          shortcut: all the pages of Assignment 1
#       python make_report.py --list               show the assignment names
#       python make_report.py --strict             exit with an error if anything is missing
#
# On Compute Canada use make_report.sh (see README.md): it loads the modules.
# Only numpy and matplotlib are needed (both are in the scipy-stack module).

import os
import re
import sys
import glob
import textwrap
import subprocess
import datetime

import numpy as np
import matplotlib
matplotlib.use('Agg')                       # draw to files only: no screen needed on the cluster
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = os.path.dirname(os.path.abspath(__file__))     # the folder this script lives in
PAGE = (8.5, 11)                                      # page size in inches (US Letter)

OK, STALE, INCOMPLETE, MISSING = 'OK', 'STALE', 'INCOMPLETE', 'MISSING'
COLOUR = {OK: '#d8f0d8', STALE: '#fff1b8', INCOMPLETE: '#ffd9b3', MISSING: '#f5b5b5'}


# ---------------------------------------------------------------------------
# Running the plotting scripts
# ---------------------------------------------------------------------------

_run_cache = {}                             # a script is run only once, even if several items use it


def run_script(folder, args):
    """Run 'python <args>' inside <folder>. Returns (worked, message)."""
    key = (folder, tuple(args))
    if key in _run_cache:
        return _run_cache[key]
    env = dict(os.environ, MPLBACKEND='Agg')          # plots go to files, not a window
    try:
        done = subprocess.run([sys.executable] + list(args), cwd=os.path.join(ROOT, folder),
                              env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, timeout=600)
        if done.returncode == 0:
            result = (True, '')
        else:
            last = (done.stderr.strip().splitlines() or ['unknown error'])[-1]
            result = (False, last)                    # the last line of the error message
    except Exception as err:
        result = (False, str(err))
    _run_cache[key] = result
    return result


def last_number(text, pattern):
    """Return the LAST number that follows 'pattern' in text (or None if absent)."""
    found = re.findall(pattern + r'\s*=?\s*(-?\d+\.\d+)', text)
    return float(found[-1]) if found else None


def exists(path):
    """True if the file exists and is not empty."""
    return os.path.isfile(path) and os.path.getsize(path) > 0


# ---------------------------------------------------------------------------
# Page makers: each adds one page to the PDF
# ---------------------------------------------------------------------------

def new_page(heading, caption=''):
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.95, heading, fontsize=14, weight='bold', va='top')
    if caption:
        fig.text(0.07, 0.915, textwrap.fill(caption, 100), fontsize=10, va='top')
    return fig


def page_image(pdf, heading, caption, path):
    fig = new_page(heading, caption)
    ax = fig.add_axes([0.07, 0.05, 0.86, 0.82])
    ax.imshow(plt.imread(path))               # draws the picture; the aspect ratio is kept
    ax.axis('off')
    ax.set_anchor('N')                        # keep the picture at the top of its area
    pdf.savefig(fig)
    plt.close(fig)


def page_table(pdf, heading, caption, columns, rows, problems=(), colours=None, widths=None):
    """A table. Long tables continue on the next page. 'problems' are printed in red below."""
    per_page = 30 if not colours else 28
    for start in range(0, max(len(rows), 1), per_page):
        fig = new_page(heading + ('' if start == 0 else ' (continued)'), caption)
        ax = fig.add_axes([0.07, 0.12, 0.86, 0.76])
        ax.axis('off')
        chunk = rows[start:start + per_page]
        cell_colours = None if colours is None else colours[start:start + per_page]
        table = ax.table(cellText=chunk, colLabels=columns, loc='upper center', cellLoc='center',
                         cellColours=cell_colours)
        table.auto_set_font_size(False)
        table.set_fontsize(9 if colours else 11)
        table.scale(1, 1.6 if colours else 2.2)
        if widths:                                    # fixed column widths (fractions of the table width)
            for (row, col), cell in table.get_celld().items():
                cell.set_width(widths[col])
        else:
            table.auto_set_column_width(list(range(len(columns))))
        if problems and start + per_page >= len(rows):
            fig.text(0.07, 0.09, '\n'.join(textwrap.fill(p, 110) for p in problems[:8]), fontsize=9, color='firebrick', va='top')
        pdf.savefig(fig)
        plt.close(fig)


def page_text(pdf, heading, caption, lines):
    """Plain text in a fixed-width font (keeps columns lined up), for tables a program printed."""
    fig = new_page(heading, caption)
    fig.text(0.07, 0.86, '\n'.join(lines[:60]), family='monospace', fontsize=7.5, va='top')
    pdf.savefig(fig)
    plt.close(fig)


def page_missing(pdf, heading, status, detail, hint):
    """A page that makes a missing item impossible to overlook."""
    fig = new_page(heading)
    fig.text(0.5, 0.65, status, ha='center', fontsize=40, weight='bold', color='firebrick')
    fig.text(0.07, 0.52, 'What is wrong:\n' + textwrap.fill(detail, 90, initial_indent='  ', subsequent_indent='  ') +
             '\n\nHow to fix it:\n' + textwrap.fill(hint, 90, initial_indent='  ', subsequent_indent='  '),
             fontsize=11, va='top')
    pdf.savefig(fig)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Table builders. Each returns None, or (columns, rows, missing) where 'missing'
# is a list of sentences describing results that were expected but not found.
# ---------------------------------------------------------------------------

def energy_table(folder):
    """Final energies from the Gaussian/ORCA output of EVERY input file in a folder."""
    base = os.path.join(ROOT, folder)
    inputs = sorted(glob.glob(os.path.join(base, '**', '*.gjf'), recursive=True) +
                    glob.glob(os.path.join(base, '**', '*.inp'), recursive=True))
    rows, missing = [], []
    fmt = lambda v: '-' if v is None else '%.6f' % v
    for inp in inputs:
        out = os.path.splitext(inp)[0] + '.out'           # name.inp -> name.out
        label = os.path.relpath(out, base)
        if not exists(out):
            rows.append([label, 'MISSING', '-', '-'])
            missing.append(label + ' not found (job not run or not finished?)')
            continue
        text = open(out, errors='ignore').read()
        scf = last_number(text, r'SCF Done:\s+E\(\S+\)')                    # Gaussian
        cp = last_number(text, r'Counterpoise corrected energy')           # Gaussian, BSSE-corrected
        orca = last_number(text, r'FINAL SINGLE POINT ENERGY')             # ORCA
        gibbs = last_number(text, r'Final Gibbs free energy\s+\.\.\.')     # ORCA frequency job
        if scf is None and cp is None and orca is None:
            rows.append([label, 'NO ENERGY', '-', fmt(gibbs)])
            missing.append(label + ' has no final energy (job failed or still running?)')
            continue
        rows.append([label, fmt(scf if scf is not None else orca), fmt(cp), fmt(gibbs)])
    if not rows:
        return None
    return ['output file', 'energy (Eh)', 'counterpoise-\ncorrected (Eh)', 'Gibbs free\nenergy (Eh)'], rows, missing


def diffusion_table():
    """Diffusion coefficient of O2 from the slope of MSD vs time: MSD = 6 D t (3D)."""
    rows, missing = [], []
    for solvent, path in [('water', 'o2_diffusion/o2-water/water.txt'),
                          ('pentane', 'o2_diffusion/o2-pentane/pentane.txt')]:
        full = os.path.join(ROOT, path)
        if not exists(full):
            missing.append(path + ' not found')
            continue
        data = np.loadtxt(full)               # column 1: time (fs), column 2: MSD (Angstrom^2)
        t, msd = data[:, 0], data[:, 1]
        slope = np.sum(t * msd) / np.sum(t * t)          # line through the origin
        d = slope / 6.0                                  # D in Angstrom^2 / fs
        # 1 Angstrom^2/fs = 1e-20 m^2 / 1e-15 s = 1e-5 m^2/s = 1e4 (1e-9 m^2/s)
        rows.append([solvent, '%.3e' % slope, '%.3e' % d, '%.2f' % (d * 1e4)])
    if not rows:
        return None
    return ['solvent', 'MSD slope\n(A^2/fs)', 'D = slope/6\n(A^2/fs)', 'D\n(1e-9 m^2/s)'], rows, missing


def rdf_table():
    """Position and height of the first peak of g(r) for water and methane."""
    rows, missing = [], []
    for name, path in [('water (O-O)', 'rdf_water_methane/tip4p/gofr.dat'),
                       ('methane (C-C)', 'rdf_water_methane/methane/gofr.dat')]:
        full = os.path.join(ROOT, path)
        if not exists(full):
            missing.append(path + ' not found')
            continue
        data = np.genfromtxt(full)            # columns: r, g(r), ...
        keep = data[:, 0] > 2.0               # ignore the empty region at very short distance
        i = np.argmax(data[keep, 1])          # position of the tallest point
        rows.append([name, '%.2f' % data[keep, 0][i], '%.2f' % data[keep, 1][i]])
    if not rows:
        return None
    return ['pair', 'r of first peak (A)', 'g(r) at peak'], rows, missing


def melting_table():
    """MAE / MSE / R^2 of the melting point models, read from lr.out, rf.out, mlp.out."""
    rows, missing = [], []
    for label, name in [('Ridge regression', 'lr.out'), ('Random forest', 'rf.out'), ('Neural network', 'mlp.out')]:
        path = os.path.join(ROOT, 'ml_melting_point', name)
        if not exists(path):
            missing.append('ml_melting_point/' + name + ' not found')
            continue
        text = open(path, errors='ignore').read()
        vals = [re.findall(p + r'[^:]*:\s*(-?\d+\.\d+)', text)
                for p in ('Mean Absolute Error', 'Mean Squared Error', 'Coefficient of Determination')]
        if all(vals):
            rows.append([label] + ['%.3f' % float(v[-1]) for v in vals])
        else:
            missing.append('ml_melting_point/' + name + ' has no scores (job failed or still running?)')
    if not rows:
        return None
    return ['model', 'MAE (K)', 'MSE (K^2)', 'R^2'], rows, missing


HARTREE_TO_KJ = 2625.4996


def read_output(path):
    """Text of an output file, or None if it is missing or empty."""
    return open(path, errors='ignore').read() if exists(path) else None


def thermochem_table():
    """Enthalpy of reaction (kJ/mol) of five reactions with five methods (qm_thermochem)."""
    base = os.path.join(ROOT, 'qm_thermochem')
    reactions = [({'n2': 1, 'h2': 3}, {'nh3': 2}),                 # (1) N2 + 3 H2 -> 2 NH3
                 ({'ch4': 1, 'o2': 2}, {'co2': 1, 'h2o': 2}),      # (2) CH4 + 2 O2 -> CO2 + 2 H2O
                 ({'o2': 1, 'h2': 2}, {'h2o': 2}),                 # (3) O2 + 2 H2 -> 2 H2O
                 ({'co': 1, 'h2o': 1}, {'co2': 1, 'h2': 1}),       # (4) CO + H2O -> CO2 + H2
                 ({'c2h4': 1, 'h2': 1}, {'c2h6': 1})]              # (5) C2H4 + H2 -> C2H6
    molecules = sorted({m for r in reactions for side in r for m in side})
    missing, enthalpy = [], {}
    for method in ('hf', 'pbe', 'pbe0', 'mp2'):
        for mol in molecules:
            path = os.path.join(base, method, mol + '.out')
            text = read_output(path)
            h = last_number(text, r'Total Enthalpy\s+\.\.\.') if text else None
            if h is None:
                missing.append('%s/%s.out: no "Total Enthalpy" (job not run or not finished?)' % (method, mol))
            enthalpy[method, mol] = h
    # CCSD(T)//MP2: the CCSD(T) energy plus the MP2 thermal correction to the enthalpy
    for mol in molecules:
        text = read_output(os.path.join(base, 'mp2', mol + '-ccsdt.out'))
        e_cc = last_number(text, r'FINAL SINGLE POINT ENERGY') if text else None
        mp2_text = read_output(os.path.join(base, 'mp2', mol + '.out'))
        e_mp2 = last_number(mp2_text, r'Electronic energy\s+\.\.\.') if mp2_text else None
        h_mp2 = enthalpy['mp2', mol]
        if e_cc is None:
            missing.append('mp2/%s-ccsdt.out: no CCSD(T) energy (job not run or not finished?)' % mol)
        enthalpy['ccsdt', mol] = None if None in (e_cc, e_mp2, h_mp2) else e_cc + (h_mp2 - e_mp2)
    rows = []
    for method, label in (('hf', 'HF'), ('pbe', 'PBE'), ('pbe0', 'PBE0'), ('mp2', 'MP2'), ('ccsdt', 'CCSD(T)//MP2')):
        row = [label]
        for reactants, products in reactions:
            try:
                total = sum(n * enthalpy[method, m] for m, n in products.items()) - \
                        sum(n * enthalpy[method, m] for m, n in reactants.items())
                row.append('%.1f' % (total * HARTREE_TO_KJ))
            except TypeError:                       # a needed enthalpy is missing
                row.append('MISSING')
        rows.append(row)
    rows.append(['exptl (look up)'] + [''] * len(reactions))
    return ['model', '(1) N2 + 3 H2\n-> 2 NH3', '(2) CH4 + 2 O2\n-> CO2 + 2 H2O', '(3) O2 + 2 H2\n-> 2 H2O',
            '(4) CO + H2O\n-> CO2 + H2', '(5) C2H4 + H2\n-> C2H6'], rows, sorted(set(missing))


def carbonyl_table():
    """CO stretch, CO bond order and HOMO energy of CO and the M(CO)6 complexes (metal_carbonyls)."""
    base = os.path.join(ROOT, 'metal_carbonyls')
    species = [('CO', 'co', 2142), ('[Ti(CO)6]2-', 'ti-co6', 1750), ('[V(CO)6]-', 'v-co6', 1847),
               ('Cr(CO)6', 'cr-co6', 1986), ('[Mn(CO)6]+', 'mn-co6', 2100), ('[Fe(CO)6]2+', 'fe-co6', 2204),
               ('[Ru(CO)6]2+', 'ru-co6', 2199), ('[Os(CO)6]2+', 'os-co6', 2190)]
    rows, missing = [], []
    for label, name, expt in species:
        text = read_output(os.path.join(base, name + '.out'))
        if text is None:
            rows.append([label, str(expt), 'MISSING', '-', '-'])
            missing.append(name + '.out not found (job not run or not finished?)')
            continue
        # IR spectrum: the carbonyl stretch is the most intense mode between 1700 and 2300 cm-1
        ir = text.rsplit('IR SPECTRUM', 1)[-1] if 'IR SPECTRUM' in text else ''
        modes = [(float(f), float(i)) for f, i in re.findall(r'^\s*\d+:\s+(-?\d+\.\d+)\s+\S+\s+(\d+\.\d+)', ir, re.M)
                 if 1700 < float(f) < 2300]
        freq = '%.0f' % max(modes, key=lambda m: m[1])[0] if modes else 'NOT FOUND'
        # Mayer bond order of the C-O bond in the LAST (optimised-geometry) listing
        block = text.rsplit('Mayer bond orders larger', 1)[-1] if 'Mayer bond orders larger' in text else ''
        orders = re.findall(r'B\(\s*\d+-C\s*,\s*\d+-O\s*\)\s*:\s*(\d+\.\d+)', block)
        order = orders[0] if orders else 'NOT FOUND'
        # HOMO: the last orbital with occupation 2.0 in the LAST orbital energy table
        homo = 'NOT FOUND'
        if 'ORBITAL ENERGIES' in text:
            table = text.rsplit('ORBITAL ENERGIES', 1)[-1].splitlines()[4:]
            for line in table:
                cols = line.split()
                if len(cols) != 4:
                    break
                if float(cols[1]) >= 1.9:
                    homo = cols[3]
        for what, value in (('IR carbonyl stretch', freq), ('Mayer bond order', order), ('HOMO energy', homo)):
            if value == 'NOT FOUND':
                missing.append('%s.out: %s not found (job failed or still running?)' % (name, what))
        rows.append([label, str(expt), freq, order, homo])
    return ['species', 'exptl CO stretch\n(cm-1)', 'DFT CO stretch\n(cm-1)', 'CO bond\norder', 'HOMO energy\n(eV)'], rows, missing


def sn2_table():
    """Gibbs energies, barrier, imaginary frequency and Eyring rate constant of the SN2 reaction."""
    base = os.path.join(ROOT, 'qm_sn2')
    gibbs, missing = {}, []
    for name in ('reactants', 'tsopt', 'products'):
        text = read_output(os.path.join(base, name + '.out'))
        g = last_number(text, r'Final Gibbs free energy\s+\.\.\.') if text else None
        if g is None:
            missing.append(name + '.out: no "Final Gibbs free energy" (job not run or not finished?)')
        gibbs[name] = g
    imaginary = None
    ts_text = read_output(os.path.join(base, 'tsopt.out'))
    if ts_text and 'VIBRATIONAL FREQUENCIES' in ts_text:
        block = ts_text.rsplit('VIBRATIONAL FREQUENCIES', 1)[-1]
        negative = [float(f) for f in re.findall(r'^\s*\d+:\s+(-\d+\.\d+)\s+cm', block, re.M)]
        imaginary = negative
        if len(negative) != 1:
            missing.append('tsopt.out has %d imaginary frequencies (need exactly 1)' % len(negative))
    rows = [['G(reactants) (Eh)', '%.6f' % gibbs['reactants'] if gibbs['reactants'] else 'MISSING'],
            ['G(transition state) (Eh)', '%.6f' % gibbs['tsopt'] if gibbs['tsopt'] else 'MISSING'],
            ['G(products) (Eh)', '%.6f' % gibbs['products'] if gibbs['products'] else 'MISSING'],
            ['imaginary frequency (cm-1)', ', '.join('%.1f' % f for f in imaginary) if imaginary else 'MISSING']]
    if gibbs['reactants'] and gibbs['products']:
        rows.append(['G of reaction (kJ/mol)', '%.1f' % ((gibbs['products'] - gibbs['reactants']) * HARTREE_TO_KJ)])
    else:
        rows.append(['G of reaction (kJ/mol)', 'MISSING'])
    if gibbs['reactants'] and gibbs['tsopt']:
        barrier = (gibbs['tsopt'] - gibbs['reactants']) * HARTREE_TO_KJ
        k = 1.380649e-23 * 298.15 / 6.62607015e-34 * np.exp(-barrier * 1000 / (8.314462 * 298.15))
        rows.append(['G of activation (kJ/mol)', '%.1f' % barrier])
        rows.append(['Eyring rate constant at 298.15 K (1/s)', '%.3g' % k])
    else:
        rows.append(['G of activation (kJ/mol)', 'MISSING'])
        rows.append(['Eyring rate constant at 298.15 K (1/s)', 'MISSING'])
    return ['quantity', 'value'], rows, missing


def diels_alder_table():
    """Barrier and reaction energy of the Diels-Alder reaction from the four ORCA outputs, and the TS frequency."""
    base = os.path.join(ROOT, 'qm_diels_alder')
    species, missing = {}, []
    for name in ('butadiene', 'ethene', 'tsopt', 'cyclohexene'):
        text = read_output(os.path.join(base, name + '.out'))
        vals = None
        if text:
            vals = dict(E=last_number(text, r'FINAL SINGLE POINT ENERGY'),
                        ZPE=last_number(text, r'Non-thermal \(ZPE\) correction'),
                        H=last_number(text, r'Total Enthalpy\s+\.\.\.'),
                        G=last_number(text, r'Final Gibbs free energy\s+\.\.\.'))
            if None in vals.values():
                missing.append(name + '.out: energies or thermochemistry not found (job not finished?)')
                vals = None
            elif name == 'tsopt':
                block = text.rsplit('VIBRATIONAL FREQUENCIES', 1)[-1]
                vals['imag'] = [float(f) for f in re.findall(r'^\s*\d+:\s+(-\d+\.\d+)\s+cm', block, re.M)]
                if len(vals['imag']) != 1:
                    missing.append('tsopt.out has %d imaginary frequencies (need exactly 1)' % len(vals['imag']))
        else:
            missing.append(name + '.out missing (job not run?)')
        species[name] = vals
    if not any(species.values()):
        return None
    rows = []
    for label, get in (('electronic energy E', lambda s: s['E']), ('E + zero-point energy', lambda s: s['E'] + s['ZPE']),
                       ('enthalpy H (298 K)', lambda s: s['H']), ('Gibbs energy G (298 K, 1 atm)', lambda s: s['G'])):
        have = species['butadiene'] and species['ethene']
        react = get(species['butadiene']) + get(species['ethene']) if have else None
        barrier = '%.1f' % ((get(species['tsopt']) - react) * HARTREE_TO_KJ) if react and species['tsopt'] else 'MISSING'
        reaction = '%.1f' % ((get(species['cyclohexene']) - react) * HARTREE_TO_KJ) if react and species['cyclohexene'] else 'MISSING'
        rows.append([label, barrier, reaction])
    imag = species['tsopt'].get('imag') if species['tsopt'] else None
    rows.append(['imaginary frequency of the TS (cm-1)', ', '.join('%.1f' % f for f in imag) if imag else 'MISSING', ''])
    return ['PBE0-D3(BJ)/def2-SVP', 'barrier (kJ/mol)', 'reaction energy (kJ/mol)'], rows, missing


def classifier_lines(model):
    """The score tables printed by one classifier script, or None if there is no log."""
    path = os.path.join(ROOT, 'ml_classifier', model + '.out')
    if not exists(path):
        return None
    lines = open(path, errors='ignore').read().splitlines()
    keep = []
    for i, line in enumerate(lines):
        if line.startswith('Classifier Performance') or line.startswith('Best parameters'):
            keep.extend(lines[i:i + 6])
            keep.append('')
    return keep or None


# ---------------------------------------------------------------------------
# The list of items. Four kinds:
#   figure(path, caption, make=(folder, [args]), inputs=[files it is made from], hint=...)
#   table(name, build, hint=...)
#   text(name, build, hint=...)            a table printed by a program
#   manual(name, hint=...)                 something no script can make: always flagged
# ---------------------------------------------------------------------------

def figure(path, caption, make=None, inputs=(), hint=''):
    return dict(kind='figure', name=os.path.basename(path), path=path, caption=caption,
                make=make, inputs=list(inputs), hint=hint)


def table(name, build, hint=''):
    return dict(kind='table', name=name, build=build, hint=hint)


def text(name, build, hint=''):
    return dict(kind='text', name=name, build=build, hint=hint)


def manual(name, hint=''):
    return dict(kind='manual', name=name, hint=hint)


QM_HINT = 'Submit the .sh job scripts in this folder with sbatch and wait for them to finish.'

ASSIGNMENTS = {
    'h2plus': ('H2+ and He2 3+ (notebook)', [
        figure('h2plus/pes1.png', 'Potential energy surface of H2+ (bonding and antibonding orbitals).',
               hint='Run the notebook h2plus/CHEM3102-h2plus.ipynb in Google Colab, download pes1.png and put it in the h2plus folder.'),
        figure('h2plus/pes2.png', 'Potential energy surface of He2 3+.',
               hint='Run the notebook in Google Colab, download pes2.png and put it in the h2plus folder.')]),
    'qm_counterpoise_gaussian': ('Counterpoise correction (Gaussian)',
        [table('final energies', lambda: energy_table('qm_counterpoise_gaussian'), QM_HINT)]),
    'qm_interaction': ('Interaction energies (Gaussian)',
        [table('final energies', lambda: energy_table('qm_interaction'), QM_HINT)]),
    'qm_interaction_orca': ('Interaction energies (ORCA)',
        [table('final energies', lambda: energy_table('qm_interaction_orca'), QM_HINT)]),
    'qm_sn2': ('SN2 reaction path (ORCA)', [
        figure('qm_sn2/scan.png', 'Relaxed scan of the C-F distance. Label the reactants, the approximate transition state and the products.',
               make=('qm_sn2', ['plot_scan.py']), inputs=['qm_sn2/scan.relaxscanact.dat'],
               hint='Run sbatch scan.sh, then python plot_scan.py in qm_sn2.'),
        table('Gibbs energies and rate constant', sn2_table, QM_HINT + ' (tsopt needs tsinitial.xyz from the scan maximum)'),
        figure('qm_sn2/ts.png', 'The transition state, made with VMD (CPK representation).',
               hint='Make the image of the transition state in VMD and save it as qm_sn2/ts.png.')]),
    'qm_thermochem': ('Thermochemistry (ORCA)',
        [table('enthalpies of reaction (kJ/mol)', thermochem_table, QM_HINT + ' (the mp2 folder also needs the -ccsdt jobs)')]),
    'metal_carbonyls': ('Metal carbonyls (ORCA)',
        [table('CO stretch, bond order, HOMO energy', carbonyl_table, QM_HINT)]),
    'qm_diels_alder': ('Diels-Alder reaction (ORCA)', [
        figure('qm_diels_alder/scan.png', 'Relaxed scan of the two forming C-C bonds. Label the reactants, the approximate transition state and the products.',
               make=('qm_diels_alder', ['plot_scan.py']), inputs=['qm_diels_alder/scan.relaxscanact.dat'],
               hint='Run sbatch scan.sh, then python plot_scan.py in qm_diels_alder.'),
        figure('qm_diels_alder/ts.png', 'The transition state, made with VMD (CPK representation).',
               hint='Make the image of the transition state in VMD and save it as qm_diels_alder/ts.png.'),
        table('barrier and reaction energy', diels_alder_table,
              QM_HINT + ' (tsopt needs tsinitial.xyz from the scan maximum)')]),
    'rdf_water_methane': ('Radial distribution functions: water and methane', [
        figure('rdf_water_methane/rdf_water_methane.png', 'g(r) of TIP4P water (red) and methane (blue).',
               make=('rdf_water_methane', ['plot.py']),
               inputs=['rdf_water_methane/tip4p/gofr.dat', 'rdf_water_methane/methane/gofr.dat'],
               hint='Run the NAMD jobs, then "vmd -dispdev text -e gofr.tcl" in tip4p/ and methane/.'),
        table('first peak of g(r)', rdf_table, 'Needs tip4p/gofr.dat and methane/gofr.dat (see the figure above).')]),
    'dipeptide_phi_psi': ('Dipeptide phi-psi maps', [
        figure('dipeptide_phi_psi/%s.png' % n, 'phi-psi angles of each saved frame (dots) with density contours: %s.' % n,
               make=('dipeptide_phi_psi', ['plot.py', '%s/%s.colvars.traj' % (n, n), n + '.png']),
               inputs=['dipeptide_phi_psi/%s/%s.colvars.traj' % (n, n)],
               hint='Run sbatch %s.sh in %s/ first.' % (n, n)) for n in ('diala', 'digly', 'dipro')]),
    'hairpin_folding': ('Beta-hairpin folding', [
        figure('hairpin_folding/' + n + '.png', cap, make=('hairpin_folding', ['plot.py']),
               inputs=['hairpin_folding/folding.dat'],
               hint='Run sbatch fold.sh, then "vmd -dispdev text -e analysis.tcl" to make folding.dat.')
        for n, cap in [('rgyr', 'Radius of gyration against time.'), ('hbonds', 'Hydrogen bonds against time.'),
                       ('sasa', 'Solvent-accessible surface area against time.'),
                       ('ss', 'Percent helix and sheet against time.')]]),
    'umbrella_methanol_interface': ('Umbrella sampling: methanol at the interface', [
        figure('umbrella_methanol_interface/pmf.png', 'Free energy of methanol against height z above the slab (WHAM).',
               make=('umbrella_methanol_interface', ['plot_pmf.py']),
               inputs=['umbrella_methanol_interface/wham.out'],
               hint='Follow the workflow in the README up to "sbatch wham.sh", which writes wham.out.')]),
    'fep_crown_ether_methanol': ('Free energy perturbation', [
        manual('free energy changes (crown, methanol)',
               'No script reads the .fepout files. Use the ParseFEP plugin in VMD on crown/*.fepout and meoh/*.fepout and write the free energies in the margin.')]),
    'martini_popc_membrane': ('Martini POPC membrane: density profiles', [
        figure('martini_popc_membrane/martini_popc_membrane.png',
               'Density along z of glycerol, headgroups, tails, ions and water.',
               make=('martini_popc_membrane', ['plot.py']),
               inputs=['martini_popc_membrane/%s.txt' % n for n in ('glycerol', 'headgroup', 'ion', 'tail', 'water')],
               hint='Run sbatch sub.sh, then "vmd -dispdev text -e dens.tcl" to make the five .txt files.')]),
    'o2_diffusion': ('Diffusion of O2 in water and pentane', [
        figure('o2_diffusion/o2-water/o2-water_traj.png', 'x-y path of O2 in water, five production runs (box jumps removed).',
               make=('o2_diffusion/o2-water', ['plot-traj.py']),
               inputs=['o2_diffusion/o2-water/prod_%d.colvars.traj' % i for i in range(1, 6)],
               hint='Run sbatch o2-water_short.sh in o2-water/.'),
        figure('o2_diffusion/o2-pentane/o2-pentane_traj.png', 'x-y path of O2 in pentane, five production runs.',
               make=('o2_diffusion/o2-pentane', ['plot-traj.py']),
               inputs=['o2_diffusion/o2-pentane/prod_%d.colvars.traj' % i for i in range(1, 6)],
               hint='Run sbatch o2-pentane_short.sh in o2-pentane/.'),
        figure('o2_diffusion/msd.png', 'Mean-squared displacement against time (water red, pentane blue).',
               make=('o2_diffusion', ['msd_plot.py']),
               inputs=['o2_diffusion/o2-water/water.txt', 'o2_diffusion/o2-pentane/pentane.txt'],
               hint='Make o2-water/water.txt and o2-pentane/pentane.txt with traj2diffusion (see the README).'),
        table('diffusion coefficients', diffusion_table, 'Needs water.txt and pentane.txt (see the MSD figure).')]),
    'rotaxane_shuttle_pmf': ('Rotaxane shuttle: potential of mean force', [
        figure('rotaxane_shuttle_pmf/rotaxane_shuttle_pmf.png', 'PMF of the protonated (red) and deprotonated (blue) rotaxane.',
               make=('rotaxane_shuttle_pmf', ['plot.py']),
               inputs=['rotaxane_shuttle_pmf/protonated/pmf_protonated.pmf', 'rotaxane_shuttle_pmf/deprotonated/pmf_deprotonated.pmf'],
               hint='Run sbatch protonated.sh and deprotonated.sh (they write the .pmf files).')]),
    'chignolin_folding_amber': ('Chignolin folding (Amber)', [
        figure('chignolin_folding_amber/chignolin_folding_amber.png',
               'RMSD, radius of gyration, hydrogen bonds, SASA, beta content and native contacts against time.',
               make=('chignolin_folding_amber', ['plot.py']),
               inputs=['chignolin_folding_amber/mdtraj.txt'],
               hint='Run sbatch folding.sh, then sbatch analysis.sh.')]),
    'monte_carlo': ('Monte Carlo simulation', [
        figure('monte_carlo/energy_plot.png', 'Energy against step number.',
               make=('monte_carlo', ['energy_plot.py']), inputs=['monte_carlo/energy.dat'],
               hint='Compile mc.cpp and run it (sbatch mc.sh): it writes energy.dat.'),
        figure('monte_carlo/rdf.png', 'g(r) of the simulated argon.', inputs=['monte_carlo/trajectory.xyz'],
               hint='Run: python rdf.py trajectory.xyz <box length> <frames to skip> rdf.png  (see the README).')]),
    'ml_melting_point': ('Machine learning: melting points', [
        figure('ml_melting_point/mp_correlation.png', 'True against predicted melting point for the test molecules.',
               make=('ml_melting_point', ['plot.py']),
               inputs=['ml_melting_point/predicted_melting_points_%s.csv' % m for m in ('lr', 'rf', 'mlp', 'null')],
               hint='Run lr.sh, rf.sh, mlp.sh and "python melting_point_null.py" first.'),
        table('model scores', melting_table, 'Needs lr.out, rf.out and mlp.out from the job scripts.')]),
    'ml_classifier': ('Machine learning: natural-product classifier', [
        text(m, (lambda m=m: classifier_lines(m)), 'Run sbatch %s.sh in ml_classifier/ (it writes %s.out).' % (m, m))
        for m in ('LogisticRegression', 'RandomForest', 'SVC', 'MLP', 'HistGradientBoost')]),
    'termproject': ('Term project', [
        figure('termproject/equilibriation.png', 'Potential energy and volume during equilibration.',
               hint='Run: python plot.py <your NAMD equilibration log>  in termproject/.')]),
}


# ---------------------------------------------------------------------------
# Checking items and collecting pages
# ---------------------------------------------------------------------------

results = []          # one (assignment, item name, status, detail) per item
pages = []            # (function, arguments) for every page, filled in order


def record(assignment, name, status, detail=''):
    results.append((assignment, name, status, detail))
    if status != OK:
        print('WARNING [%s] %s: %s %s' % (assignment, name, status, detail))


def newest(paths):
    times = [os.path.getmtime(os.path.join(ROOT, p)) for p in paths if os.path.exists(os.path.join(ROOT, p))]
    return max(times) if times else None


def check_figure(key, heading, item):
    made_ok, made_msg = (True, '')
    if item['make']:
        made_ok, made_msg = run_script(*item['make'])
    path = os.path.join(ROOT, item['path'])
    name = item['name']

    unreadable = ''
    if exists(path):
        try:
            plt.imread(path)
        except Exception as err:
            unreadable = 'file cannot be read as an image (%s)' % err

    if not exists(path) or unreadable:
        why = unreadable or ('file %s was not made' % item['path'])
        if made_msg:
            why += '; the plotting script said: ' + made_msg
        record(key, name, MISSING, why)
        pages.append((page_missing, (heading + ': ' + name, MISSING, why, item['hint'])))
        return

    detail = ''
    status = OK
    if not made_ok:                                    # an old file is there but could not be redrawn
        status, detail = STALE, 'could not be redrawn (' + made_msg + ')'
    else:
        newest_input = newest(item['inputs'])
        if newest_input is not None and os.path.getmtime(path) + 1 < newest_input:
            status, detail = STALE, 'older than its input data: run the plotting script again'
    record(key, name, status, detail)
    caption = item['caption'] + ('' if status == OK else '   [WARNING: this figure may be out of date]')
    pages.append((page_image, (heading, caption, path)))


def check_table(key, heading, item):
    result = item['build']()
    if result is None:
        why = 'no results were found'
        record(key, item['name'], MISSING, why)
        pages.append((page_missing, (heading + ': ' + item['name'], MISSING, why, item['hint'])))
        return
    columns, rows, missing = result
    if missing:
        record(key, item['name'], INCOMPLETE, '%d missing: %s' % (len(missing), '; '.join(missing[:3])))
    else:
        record(key, item['name'], OK)
    problems = ['MISSING: ' + m for m in missing]
    pages.append((page_table, (heading + ': ' + item['name'], 'Values read from the output files.', columns, rows, problems)))


def check_text(key, heading, item):
    lines = item['build']()
    if not lines:
        why = 'no log file with scores was found'
        record(key, item['name'], MISSING, why)
        pages.append((page_missing, (heading + ': ' + item['name'], MISSING, why, item['hint'])))
        return
    record(key, item['name'], OK)
    pages.append((page_text, (heading + ': ' + item['name'], 'Scores printed by ' + item['name'] + '.py', lines)))


def check_manual(key, heading, item):
    why = 'cannot be made automatically'
    record(key, item['name'], MISSING, why)
    pages.append((page_missing, (heading + ': ' + item['name'], 'DO BY HAND', why, item['hint'])))


CHECKERS = dict(figure=check_figure, table=check_table, text=check_text, manual=check_manual)


def short(detail):
    """One short line for the checklist; the full text is on the item's own page and on screen."""
    detail = detail.split('the plotting script said: ')[-1]
    detail = detail.replace('FileNotFoundError: ', 'no file: ').replace('[Errno 2] No such file or directory: ', '')
    detail = detail.replace('older than its input data: run the plotting script again', 'older than its input data')
    return detail if len(detail) <= 34 else detail[:33] + '...'


def page_checklist(pdf, rows):
    colours = [[COLOUR[r[2]]] * 4 for r in rows]
    page_table(pdf, 'Checklist: what is in this report',
               'Green = found. Yellow = old figure. Orange = partly missing. Red = missing. Fix every red or orange row and run the report again before printing.',
               ['assignment', 'item', 'status', 'detail'],
               [[r[0], r[1], r[2], short(r[3])] for r in rows],
               colours=colours, widths=[0.30, 0.22, 0.13, 0.35])


def build(selected, strict):
    for key in selected:
        heading, items = ASSIGNMENTS[key]
        print('==', key)
        for item in items:
            CHECKERS[item['kind']](key, heading, item)

    bad = [r for r in results if r[2] != OK]
    out = os.path.join(ROOT, 'report.pdf')
    with PdfPages(out) as pdf:
        fig = plt.figure(figsize=PAGE)
        fig.text(0.5, 0.62, 'Simulation assignments:\nfigures and tables', ha='center', va='center',
                 fontsize=22, weight='bold')
        fig.text(0.5, 0.52, 'Generated ' + datetime.date.today().isoformat(), ha='center', fontsize=12, color='0.3')
        if bad:
            fig.text(0.5, 0.42, 'WARNING: %d of %d items are missing or incomplete.\nSee the checklist on the next page.'
                     % (len(bad), len(results)), ha='center', fontsize=14, color='firebrick', weight='bold')
        else:
            fig.text(0.5, 0.42, 'All %d items found.' % len(results), ha='center', fontsize=14, color='darkgreen')
        pdf.savefig(fig)
        plt.close(fig)

        page_checklist(pdf, results)
        for function, args in pages:
            function(pdf, *args)

    print()
    print('Wrote', out)
    print('%d items: %d OK, %d with problems.' % (len(results), len(results) - len(bad), len(bad)))
    if bad:
        print('WARNING: the report is incomplete. See the checklist (page 2) and the warnings above.')
    if strict and bad:
        sys.exit(1)


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--list' in args:
        print('\n'.join(list(ASSIGNMENTS) + ['assignment1  (h2plus qm_thermochem metal_carbonyls qm_sn2 qm_diels_alder)']))
        sys.exit(0)
    strict = '--strict' in args
    GROUPS = {'assignment1': ['h2plus', 'qm_thermochem', 'metal_carbonyls', 'qm_sn2', 'qm_diels_alder']}
    chosen = []
    for a in [a for a in args if not a.startswith('--')]:
        chosen.extend(GROUPS.get(a, [a]))
    chosen = chosen or list(ASSIGNMENTS)
    for a in chosen:
        if a not in ASSIGNMENTS:
            sys.exit('Unknown assignment: ' + a + '  (try: python make_report.py --list)')
    build(chosen, strict)
