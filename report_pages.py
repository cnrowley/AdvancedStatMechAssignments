# report_pages.py
# Helper functions used by assignment1_report.py ... assignment4_report.py.
# You do not run this file yourself.
#
# Each assignment script lists the items of that assignment:
#   figure(...)    a picture you made: it is checked and printed
#   results(...)   calculations that must have finished: they are checked
#   fill_in(...)   a table to complete by hand: it is printed blank
#   workspace(...) a hand calculation: a page with the problem and room to write
# build() checks every item, prints what is complete and what is not, and writes the PDF.

import os
import re
import sys
import textwrap

import matplotlib
matplotlib.use('Agg')                       # draw to files only: no screen needed on the cluster
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = (8.5, 11)                            # US Letter, inches
OK, STALE, MISSING, BYHAND = 'DONE', 'OUT OF DATE', 'NOT DONE', 'FILL IN BY HAND'
COLOUR = {OK: '#d8f0d8', STALE: '#fff1b8', MISSING: '#f5b5b5', BYHAND: '#e4e4f4'}


def _path(p):
    return os.path.join(ROOT, p)


def _exists(p):
    return os.path.isfile(_path(p)) and os.path.getsize(_path(p)) > 0


def _read(p):
    return open(_path(p), errors='ignore').read()


# ---------------------------------------------------------------- checks on one file
def finished(path, marker):
    """Check that an output file exists and contains the text that shows it finished.
    Returns None if all is well, or a sentence saying what is wrong."""
    if not _exists(path):
        return '%s is missing (job not run yet?)' % path
    if marker and marker not in _read(path):
        return '%s did not finish (job still running, or it failed)' % path
    return None


def orca(path):
    """An ORCA output that ran to the end."""
    return finished(path, 'ORCA TERMINATED NORMALLY')


def transition_state(path):
    """A transition-state optimisation: converged, with exactly one imaginary frequency."""
    problem = orca(path)
    if problem:
        return problem
    text = _read(path)
    if 'THE OPTIMIZATION HAS CONVERGED' not in text:
        return '%s: the optimisation did not converge' % path
    last = text.rsplit('VIBRATIONAL FREQUENCIES', 1)[-1]
    n = len(re.findall(r'imaginary mode', last))
    if n != 1:
        return '%s has %d imaginary frequencies; a transition state has exactly 1' % (path, n)
    return None


# ---------------------------------------------------------------- the kinds of item
def figure(exercise, title, path, how, write=(), data=()):
    """A picture. how: how to make it. write: what to add by hand. data: files it is made from."""
    return dict(kind='figure', exercise=exercise, title=title, path=path, how=how, write=list(write), data=list(data))


def results(exercise, title, checks, how):
    """Calculations that must be complete. checks is a list of None / problem sentences."""
    return dict(kind='results', exercise=exercise, title=title, problems=[c for c in checks if c], how=how)


def fill_in(exercise, title, columns, rows, note='', widths=None):
    """A table to complete by hand. rows: list of lists; short rows are padded with blanks."""
    rows = [list(r) + [''] * (len(columns) - len(r)) for r in rows]
    return dict(kind='table', exercise=exercise, title=title, columns=columns, rows=rows, note=note, widths=widths)


def workspace(exercise, title, text):
    """A page with a problem statement and lined space for the working."""
    return dict(kind='work', exercise=exercise, title=title, text=text)


# ---------------------------------------------------------------- drawing pages
def _new_page(exercise, title):
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.965, exercise, fontsize=10, color='0.35', va='top')
    fig.text(0.07, 0.94, textwrap.fill(title, 62), fontsize=14, weight='bold', va='top')
    return fig


def _lines(fig, top, bottom, step=0.036):
    y = top
    while y > bottom:
        fig.add_artist(plt.Line2D([0.07, 0.93], [y, y], color='0.75', linewidth=0.6))
        y -= step


def _page_figure(pdf, item, status):
    fig = _new_page(item['exercise'], item['title'])
    write = item['write']
    bottom = 0.30 if write else 0.06
    ax = fig.add_axes([0.07, bottom, 0.86, 0.89 - bottom])
    ax.imshow(plt.imread(_path(item['path'])))
    ax.axis('off')
    ax.set_anchor('N')
    if status == STALE:
        fig.text(0.07, 0.89, 'WARNING: older than its data. Make the figure again.', color='firebrick', fontsize=10)
    if write:
        text = 'Write on this page:\n' + '\n'.join(textwrap.fill('- ' + w, 95, subsequent_indent='  ') for w in write)
        fig.text(0.07, 0.27, text, fontsize=10.5, va='top')
        _lines(fig, 0.17, 0.04)
    pdf.savefig(fig)
    plt.close(fig)


def _page_missing(pdf, item, problems):
    fig = _new_page(item['exercise'], item['title'])
    fig.text(0.5, 0.72, 'NOT DONE', ha='center', fontsize=40, weight='bold', color='firebrick')
    shown = problems[:12] + (['... and %d more' % (len(problems) - 12)] if len(problems) > 12 else [])
    text = ('What is missing:\n' + '\n'.join(textwrap.fill(p, 85, initial_indent='  ', subsequent_indent='    ') for p in shown)
            + '\n\nWhat to do:\n' + textwrap.fill(item['how'], 85, initial_indent='  ', subsequent_indent='  '))
    fig.text(0.07, 0.62, text, fontsize=10.5, va='top')
    pdf.savefig(fig)
    plt.close(fig)


def _page_table(pdf, item):
    fig = _new_page(item['exercise'], item['title'])
    height = min(0.042 * (len(item['rows']) + 1), 0.62)
    ax = fig.add_axes([0.07, 0.88 - height, 0.86, height])
    ax.axis('off')
    t = ax.table(cellText=item['rows'], colLabels=item['columns'], cellLoc='center', bbox=[0, 0, 1, 1])
    t.auto_set_font_size(False)
    t.set_fontsize(9.5)
    n = len(item['columns'])
    widths = item['widths'] or ([0.28] + [0.72 / (n - 1)] * (n - 1))
    for (row, col), cell in t.get_celld().items():
        cell.set_width(widths[col])
        if row == 0:
            cell.set_facecolor('#e4e4f4')
    y = 0.88 - height - 0.035
    if item['note']:
        text = '\n'.join(textwrap.fill(line, 95) for line in item['note'].split('\n'))
        fig.text(0.07, y, text, fontsize=10.5, va='top')
        y -= 0.022 * (text.count('\n') + 1) + 0.03
    _lines(fig, y, 0.05)
    pdf.savefig(fig)
    plt.close(fig)


def _page_work(pdf, item):
    fig = _new_page(item['exercise'], item['title'])
    text = '\n'.join(textwrap.fill(line, 90) for line in item['text'].split('\n'))
    fig.text(0.07, 0.89, text, fontsize=11, va='top')
    _lines(fig, 0.89 - 0.022 * (text.count('\n') + 1) - 0.04, 0.05)
    pdf.savefig(fig)
    plt.close(fig)


def _page_checklist(pdf, number, title, rows):
    done = sum(1 for r in rows if r[2] in (OK, BYHAND))
    for start in range(0, len(rows), 28):
        fig = _new_page('Assignment %d' % number, title)
        if start == 0:
            bad = len(rows) - done
            msg = 'Everything the computer can check is complete.' if not bad else '%d item(s) are not complete. Do not print yet.' % bad
            fig.text(0.07, 0.895, msg, fontsize=12, weight='bold', color='darkgreen' if not bad else 'firebrick')
            fig.text(0.07, 0.865, 'Name: ______________________________     Student number: ________________', fontsize=11)
        chunk = rows[start:start + 28]
        h = 0.027 * (len(chunk) + 1)
        ax = fig.add_axes([0.07, 0.83 - h, 0.86, h])
        ax.axis('off')
        t = ax.table(cellText=[[r[0], r[1], r[2]] for r in chunk], colLabels=['exercise', 'item', 'status'],
                     cellColours=[[COLOUR[r[2]]] * 3 for r in chunk], cellLoc='left', bbox=[0, 0, 1, 1])
        t.auto_set_font_size(False)
        t.set_fontsize(8.5)
        for (row, col), cell in t.get_celld().items():
            cell.set_width([0.22, 0.58, 0.20][col])
        pdf.savefig(fig)
        plt.close(fig)


# ---------------------------------------------------------------- check and build
def build(number, title, items):
    """Check every item, print the result, and write assignment<number>_report.pdf."""
    rows, pages, todo = [], [], []
    for item in items:
        kind = item['kind']
        if kind == 'figure':
            problem = None
            if not _exists(item['path']):
                problem = '%s is missing' % item['path']
            else:
                try:
                    plt.imread(_path(item['path']))
                except Exception:
                    problem = '%s cannot be read as a PNG picture' % item['path']
            if problem:
                status = MISSING
                pages.append((_page_missing, (item, [problem])))
                todo.append((item, [problem]))
            else:
                data = [os.path.getmtime(_path(d)) for d in item['data'] if os.path.exists(_path(d))]
                status = STALE if data and os.path.getmtime(_path(item['path'])) + 1 < max(data) else OK
                pages.append((_page_figure, (item, status)))
                if status == STALE:
                    todo.append((item, ['%s is older than the data it was made from' % item['path']]))
        elif kind == 'results':
            status = MISSING if item['problems'] else OK
            if item['problems']:
                pages.append((_page_missing, (item, item['problems'])))
                todo.append((item, item['problems']))
        else:
            status = BYHAND
            pages.append((_page_table if kind == 'table' else _page_work, (item,)))
        rows.append((item['exercise'], item['title'] if len(item['title']) <= 62 else item['title'][:59] + '...', status))

    out = 'assignment%d_report.pdf' % number
    with PdfPages(_path(out)) as pdf:
        _page_checklist(pdf, number, title, rows)
        for function, args in pages:
            function(pdf, *args)

    print()
    print('Assignment %d: %s' % (number, title))
    for ex, name, status in rows:
        print('  %-16s %-18s %s' % (status, ex, name))
    if todo:
        print('\nTO DO:')
        for item, problems in todo:
            print('* %s: %s' % (item['exercise'], item['title']))
            for p in problems[:5]:
                print('     ' + p)
            if len(problems) > 5:
                print('     ... and %d more' % (len(problems) - 5))
            print('     -> ' + item['how'])
        print('\nNOT COMPLETE: %d item(s) still to do. %s was written, with those pages marked NOT DONE.' % (len(todo), out))
    else:
        print('\nCOMPLETE. Download %s, print it one-sided, and fill in the tables by hand.' % out)
    sys.exit(1 if todo else 0)
