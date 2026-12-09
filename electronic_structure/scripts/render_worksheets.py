"""Render worksheets/*.md to letter-size PDFs (pandoc + LuaLaTeX).

Student versions get blank answer space after each question; the space is
reduced until the worksheet fits on two pages. Prints the page count of each.
usage: python render_worksheets.py
"""
import glob, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.join(HERE, '..', 'worksheets')
HDR = r'''
\usepackage{fontspec}
\setmainfont{DejaVu Sans}[Scale=0.92]
\setmonofont{DejaVu Sans Mono}[Scale=0.85]
\usepackage{titlesec}
\titlespacing*{\section}{0pt}{0pt}{6pt}
\titlespacing*{\subsection}{0pt}{8pt}{3pt}
\titleformat*{\section}{\large\bfseries}
\titleformat*{\subsection}{\normalsize\bfseries}
\setlength{\parskip}{3pt}
\pagestyle{empty}
'''


def pages(pdf):
    out = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    return int(re.search(r'Pages:\s+(\d+)', out).group(1))


def render(md_text, pdf):
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'w.md'); hdr = os.path.join(tmp, 'h.tex')
        open(src, 'w').write(md_text); open(hdr, 'w').write(HDR)
        r = subprocess.run(['pandoc', src, '-o', pdf, '--pdf-engine=lualatex', '-H', hdr,
                            '-V', 'papersize=letter', '-V', 'geometry:margin=0.7in',
                            '-V', 'fontsize=11pt'], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr)
    return pages(pdf)


def pretty(md):
    """PDF only: R_e -> R~e~ (pandoc subscript), outside code blocks."""
    out, code = [], False
    for line in md.split('\n'):
        if line.startswith('```'):
            code = not code
        elif not code:
            line = re.sub(r'(?<=[A-Za-zΔεψαβ])_([A-Za-z0-9]{1,6})(?![A-Za-z0-9_])', r'~\1~', line)
        out.append(line)
    return '\n'.join(out)


def with_space(md, cm):
    # blank space after each question (before the next "## Q" heading and at the end)
    sp = '\n\n```{=latex}\n\\vspace{%.1fcm}\n```\n\n' % cm
    parts = re.split(r'(?m)^(?=## Q)', md)
    return parts[0] + ''.join(p.rstrip() + sp for p in parts[1:])


for md in sorted(glob.glob(os.path.join(WS, 'worksheet-*.md'))):
    pdf = md[:-3] + '.pdf'
    text = pretty(open(md).read())
    if md.endswith('-key.md'):
        n = render(text, pdf); print(f'{os.path.basename(pdf)}: {n} pages'); continue
    n0 = render(text, pdf)
    best = 0.0
    for cm in (5.0, 4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.0):
        if render(with_space(text, cm), pdf) <= 2:
            best = cm; break
    n = render(with_space(text, best), pdf) if best else render(text, pdf)
    print(f'{os.path.basename(pdf)}: {n} pages (no space: {n0}; answer space {best} cm per question)')
