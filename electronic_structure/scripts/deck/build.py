"""Build the electronic-structure deck, worksheets and answer keys.

usage: python build.py [lec ...]      (default: all eight lectures)

Outputs
  ../../CHEM3102-ElectronicStructure.pptx
  ../../worksheets/worksheet-N.md          (student version)
  ../../worksheets/worksheet-N-key.md      (answers)
"""
import importlib, os, re, sys, textwrap
from builder import Deck
from common import ROOT, Data

TEMPLATE = os.path.join(ROOT, '..', 'CHEM3102-Lecture7.pptx')
OUT = os.path.join(ROOT, 'CHEM3102-ElectronicStructure.pptx')
WS = os.path.join(ROOT, 'worksheets')
os.makedirs(WS, exist_ok=True)


def md_text(s):
    """Convert slide markup (_{x}, ^{x}, **b**) to markdown-friendly text."""
    s = re.sub(r'_\{([^}]*)\}', r'_\1', s)
    s = re.sub(r'\^\{([^}]*)\}', r'^\1', s)
    s = s.replace('!!', '**')
    return s


def paragraphs(body):
    """Put each sub-question (a), (b), ... and each table/code block on its own paragraph."""
    out, in_code = [], False
    for line in body.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            if in_code and out and out[-1] != '':
                out.append('')
            out.append(line); continue
        if not in_code and re.match(r'^\((?:[a-h]|i{1,3}|iv)\)', s) and out and out[-1] != '':
            out.append('')
        out.append(line)
    return '\n'.join(out)


def write_worksheet(num, ws):
    head = [f'# CHEM 3102 — Worksheet {num}: {ws["title"]}', '',
            'Name: ______________________________     Date: ______________', '']
    if ws.get('intro'):
        head += [f'*{md_text(ws["intro"])}*', '']
    stu, key = list(head), [f'# CHEM 3102 — Worksheet {num} ANSWER KEY: {ws["title"]}', '']
    for i, q in enumerate(ws['questions'], 1):
        h = f'## Q{i}. {q["title"]} (~{q["minutes"]} min)'
        body = paragraphs(md_text(textwrap.dedent(q['md']).strip()))
        stu += [h, '', body, '']
        key += [h, '', body, '', '**Answer.** ' + md_text(q['answer']), '']
    open(os.path.join(WS, f'worksheet-{num}.md'), 'w').write('\n'.join(stu))
    open(os.path.join(WS, f'worksheet-{num}-key.md'), 'w').write('\n'.join(key))


def main(lecs):
    D = Data()
    d = Deck(TEMPLATE)
    for n in lecs:
        m = importlib.import_module(f'lec{n}')
        ws = m.worksheet(D)
        write_worksheet(n, ws)
        d.section(f'Lecture {n}: {m.SECTION}')
        m.slides(d, D, ws)
        tot = sum(q['minutes'] for q in ws['questions'])
        print(f'lecture {n}: {len(d.sections[-1][1])} slides, worksheet {tot} min')
    d.save(OUT)
    print('wrote', OUT)


if __name__ == '__main__':
    main([int(a) for a in sys.argv[1:]] or list(range(1, 9)))
