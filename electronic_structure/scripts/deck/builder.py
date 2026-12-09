"""Slide-deck builder on top of the CHEM 3102 PowerPoint template.

The template's slide master, layouts, theme and fonts are kept; all the
original slides are removed and new ones are added from the layouts.

Content blocks (used by Deck.content):
    "text"                 level-0 bullet
    ("-", "text")          level-1 bullet
    ("p", "text")          paragraph, no bullet
    ("eq", r"latex", s)    display equation (s = scale, default 1)
    ("key", "text")        highlighted take-home box
    ("code", "text")       monospace box (ORCA input, shell)
    ("table", rows, dict)  table; first row is the header
    ("img", path, w_in)    inline picture
    ("gap", h_in)          vertical space

Inline markup in text: **bold**, *italic*, _{sub}, ^{sup}, !!red!!

Fonts: Nunito Sans (body) and Nunito Sans Black (titles), set in the theme,
master and every run (the template's Avenir is replaced when saving).
Nunito Sans has no Greek, arrows or math symbols, so add_runs puts those
characters in explicit Arial (Arial Black in titles) or Cambria Math runs,
both shipped with Office, instead of leaving it to each computer's font
fallback. Superscript/subscript plus and minus become ^{...}/_{...} runs.
"""
import copy, hashlib, os, re, subprocess, uuid, zipfile, shutil
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
EQDIR = os.path.join(ROOT, 'figures', 'eq')
os.makedirs(EQDIR, exist_ok=True)

NAVY = RGBColor(0x2D, 0x2D, 0x8A)
TEAL = RGBColor(0x00, 0x80, 0x80)
RED = RGBColor(0xC0, 0x39, 0x2B)
GREY = RGBColor(0x60, 0x60, 0x60)
TINT = RGBColor(0xEA, 0xF4, 0xF5)      # light tint of the template accent DAEDEF
TINT2 = RGBColor(0xEE, 0xEE, 0xF8)     # light navy tint for key boxes
BODY_FONT = 'Nunito Sans'
TITLE_FONT = 'Nunito Sans Black'
FALLBACK_FONT = {BODY_FONT: 'Arial', TITLE_FONT: 'Arial Black'}
MATH_FONT = 'Cambria Math'
FONT_DIR = os.path.join(HERE, '..', '..', 'fonts')


def _cmap(path):
    from fontTools.ttLib import TTFont
    return set(TTFont(path).getBestCmap())


NUNITO = _cmap(os.path.join(FONT_DIR, 'NunitoSans-Regular.ttf'))
# Arial coverage, approximated by its metric clone Liberation Sans
_LIB = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
ARIAL = _cmap(_LIB) if os.path.exists(_LIB) else set(range(0x370, 0x400)) | set(range(0x2190, 0x2196))
MATH_ONLY = set('∝∇∠≳≲∈∉≡∂∞')


def glyph_font(ch, font):
    """Font for one character: the run's font if Nunito Sans draws it, else a fallback."""
    if font not in FALLBACK_FONT or ch.isspace():
        return font
    o = ord(ch)
    greek = 0x370 <= o < 0x400 or 0x1F00 <= o < 0x2000
    if not greek and o in NUNITO:
        return font
    if ch in MATH_ONLY or 0x2190 <= o < 0x2200 or o not in ARIAL:   # arrows: Arial's are tiny
        return MATH_FONT
    return FALLBACK_FONT[font]


SUPS = dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻', '0123456789+−'))
SUBS = dict(zip('₀₁₂₃₄₅₆₇₈₉₊₋', '0123456789+−'))


def sign_scripts(text):
    """Superscript/subscript runs that contain ⁺⁻₊₋ (not in Nunito Sans) -> ^{...}/_{...} markup."""
    def conv(s):
        s = re.sub('[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]*[⁺⁻][⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]*', lambda m: '^{' + ''.join(SUPS[c] for c in m.group()) + '}', s)
        return re.sub('[₀₁₂₃₄₅₆₇₈₉₊₋]*[₊₋][₀₁₂₃₄₅₆₇₈₉₊₋]*', lambda m: '_{' + ''.join(SUBS[c] for c in m.group()) + '}', s)
    return ''.join(p if p.startswith('`') else conv(p) for p in re.split(r'(`[^`]+`)', text))
CODE_FONT = 'Courier New'

SLIDE_W, SLIDE_H = 10.0, 5.625
TOP = 1.05            # first content y (in)
BOTTOM = 5.05         # content must end above the slide-number line
LEFT = 0.55


# ---------------------------------------------------------------- equations
def render_eq(latex, size=20, color='000000', bg=None):
    """Render LaTeX to PNG; returns (path, width_in, height_in) at true size."""
    key = hashlib.md5(f'{latex}|{size}|{color}|{bg}'.encode()).hexdigest()[:16]
    png = os.path.join(EQDIR, key + '.png')
    meta = png + '.size'
    if not (os.path.exists(png) and os.path.exists(meta)):
        tex = r'''\documentclass[border=2pt]{standalone}
\usepackage{lmodern}\usepackage{amsmath,amssymb,bm,braket}\usepackage[dvipsnames]{xcolor}
\definecolor{navy}{HTML}{2D2D8A}\definecolor{red}{HTML}{C0392B}\definecolor{teal}{HTML}{008080}
\begin{document}%s\fontsize{%d}{%d}\selectfont\color[HTML]{%s}$\displaystyle %s$\end{document}
''' % ((r'\pagecolor[HTML]{%s}' % bg) if bg else '', size, int(size * 1.2), color, latex)
        tmp = os.path.join(EQDIR, key)
        open(tmp + '.tex', 'w').write(tex)
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
                            '-output-directory', EQDIR, tmp + '.tex'],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError('LaTeX failed for: ' + latex + '\n' + r.stdout[-1500:])
        info = subprocess.run(['pdfinfo', tmp + '.pdf'], capture_output=True, text=True).stdout
        w, h = map(float, re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info).groups())
        subprocess.run(['pdftoppm', '-png', '-r', '400', '-singlefile', tmp + '.pdf', tmp],
                       check=True)
        open(meta, 'w').write(f'{w / 72} {h / 72}')
        for ext in ('.aux', '.log', '.tex', '.pdf'):
            try:
                os.remove(tmp + ext)
            except FileNotFoundError:
                pass
    w, h = map(float, open(meta).read().split())
    return png, w, h


# ---------------------------------------------------------------- rich text
TOKEN = re.compile(r'(`[^`]+`|\*\*.+?\*\*|!!.+?!!|\*.+?\*|_\{.+?\}|\^\{.+?\})')
MINUS = re.compile(r'(?<![\w.])-(?=\d)')


def add_runs(par, text, size, color=None, bold=False, font=BODY_FONT):
    for piece in TOKEN.split(sign_scripts(text)):
        if not piece:
            continue
        r = par.add_run()
        f = r.font
        f.size = Pt(size); f.name = font
        b, it, col, base = bold, False, color, None
        if piece.startswith('`') and piece.endswith('`') and len(piece) > 2:
            r.text = piece[1:-1]
            f.name = CODE_FONT; f.size = Pt(size * 0.92)
            f.bold = bold
            f.color.rgb = RGBColor(0x8B, 0x1A, 0x1A) if color is None else color
            continue
        piece = MINUS.sub('−', piece)
        if piece.startswith('**'):
            piece = piece[2:-2]; b = True; col = NAVY
        elif piece.startswith('!!'):
            piece = piece[2:-2]; b = True; col = RED
        elif piece.startswith('*') and len(piece) > 2:
            piece = piece[1:-1]; it = True
        elif piece.startswith('_{'):
            piece = piece[2:-1]; base = '-25000'
        elif piece.startswith('^{'):
            piece = piece[2:-1]; base = '30000'
        piece = piece.replace('∗', '*')        # ∗ only dodges the *italic* markup
        segs = []                               # [font, text, baseline] runs
        for sp in re.split(r'(_\{.+?\}|\^\{.+?\})', piece):   # scripts nested in **..** etc.
            bs = base
            if sp.startswith('_{') and sp.endswith('}'):
                sp, bs = sp[2:-1], '-25000'
            elif sp.startswith('^{') and sp.endswith('}'):
                sp, bs = sp[2:-1], '30000'
            for ch in sp:
                g = glyph_font(ch, font)
                if segs and segs[-1][0] == g and segs[-1][2] == bs:
                    segs[-1][1] += ch
                else:
                    segs.append([g, ch, bs])
        for k, (g, txt, bs) in enumerate(segs):
            if k:
                r = par.add_run(); f = r.font; f.size = Pt(size)
            f.name = g
            r.text = txt
            f.bold = b; f.italic = it
            if col is not None:
                f.color.rgb = col
            if bs:
                r._r.get_or_add_rPr().set('baseline', bs)


def plain(text):
    text = text.replace('`', '')
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    t = re.sub(r'!!(.+?)!!', r'\1', t)
    t = re.sub(r'\*(.+?)\*', r'\1', t)
    return re.sub(r'[_^]\{(.+?)\}', r'\1', t)


def est_lines(text, size, width_in, indent_in=0.0):
    chars_per_line = max(8, (width_in - indent_in) * 72 / (0.53 * size))
    n = 0
    for para in plain(text).split('\n'):
        n += max(1, -(-len(para) // int(chars_per_line)))
    return n


def unstyle(shape):
    """Drop the theme style reference (removes the template's default shadow)."""
    st = shape._element.find(qn('p:style'))
    if st is not None:
        shape._element.remove(st)
    return shape


def set_bullet(par, level, size):
    pPr = par._p.get_or_add_pPr()
    for tag in ('a:buNone', 'a:buChar', 'a:buAutoNum', 'a:buFont'):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    if level is None:
        pPr.set('marL', '0'); pPr.set('indent', '0')
        etree.SubElement(pPr, qn('a:buNone'))
        return
    mar = [0.24, 0.55][level]; ind = [-0.22, -0.2][level]
    pPr.set('marL', str(int(Inches(mar)))); pPr.set('indent', str(int(Inches(ind))))
    if level == 1:
        bf = etree.SubElement(pPr, qn('a:buFont')); bf.set('typeface', 'Arial')
        etree.SubElement(pPr, qn('a:buChar')).set('char', '–')
    else:
        bf = etree.SubElement(pPr, qn('a:buFont')); bf.set('typeface', 'Arial')
        etree.SubElement(pPr, qn('a:buChar')).set('char', '•')


# ---------------------------------------------------------------- deck
class Deck:
    def __init__(self, template):
        self.prs = Presentation(template)
        sld = self.prs.slides._sldIdLst
        for s in list(sld):
            self.prs.part.drop_rel(s.rId)
            sld.remove(s)
        self.L = {l.name: l for l in self.prs.slide_layouts}
        self.sections = []
        self.warnings = []
        self.size = dict(body=18, sub=15, small=14)

    # ---- bookkeeping
    def section(self, name):
        self.sections.append([name, []])

    def _new(self, layout):
        s = self.prs.slides.add_slide(self.L[layout])
        for ph in self.L[layout].placeholders:
            if ph.placeholder_format.type is not None and 'SLIDE_NUMBER' in str(ph.placeholder_format.type):
                s.shapes._spTree.append(copy.deepcopy(ph._element))
        if self.sections:
            self.sections[-1][1].append(s.slide_id)
        return s

    def _title(self, s, text, size=None):
        t = s.shapes.title
        t.text_frame.clear()
        p = t.text_frame.paragraphs[0]
        n = len(plain(text))
        sz = size or (24 if n <= 44 else 21 if n <= 52 else 19)
        add_runs(p, text, sz, font=TITLE_FONT)
        for r in p.runs:
            if r.font.name == TITLE_FONT:
                r.font.name = None      # inherit the title font from the master
        if n > 60:
            self.warnings.append(f'long title: {text}')
        return t

    def notes(self, s, text):
        if text:
            s.notes_slide.notes_text_frame.text = text

    # ---- slide types
    def lecture_title(self, num, title, notes=None):
        s = self._new('Title Slide')
        tf = s.shapes.title.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        r = p.add_run(); r.text = 'CHEM 3102'
        r.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
        p2 = tf.add_paragraph(); r = p2.add_run(); r.text = f'Lecture {num}'
        p3 = tf.add_paragraph()
        add_runs(p3, title, 24, font=TITLE_FONT)
        for r in p3.runs:                 # inherit size, and the title font, from the layout
            r.font.size = None
            if r.font.name == TITLE_FONT:
                r.font.name = None
        # subtitle: section name
        for ph in s.placeholders:
            if ph.placeholder_format.idx == 1:
                ph.text_frame.text = 'Electronic Structure Methods'
                for r in ph.text_frame.paragraphs[0].runs:
                    r.font.size = Pt(16); r.font.color.rgb = RGBColor(0x60, 0x60, 0x60)
        self.notes(s, notes)
        return s

    def divider(self, title, sub=None, notes=None):
        s = self._new('Section Header')
        s.shapes.title.text = title
        for ph in s.placeholders:
            if ph.placeholder_format.idx == 1:
                ph.text_frame.text = sub or ''
        self.notes(s, notes)
        return s

    def content(self, title, blocks, fig=None, fig_w=4.3, fig_side='auto',
                fig_caption=None, notes=None, text_w=None, size=None, fig_top=None):
        s = self._new('Title Only')
        self._title(s, title)
        if fig and fig_side == 'auto':
            from PIL import Image
            im = Image.open(fig)
            fig_side = 'bottom' if im.height / im.width < 0.5 else 'right'
        if fig and fig_side == 'bottom':
            yend = self.flow(s, blocks, LEFT, TOP, SLIDE_W - 2 * LEFT, size=size, bottom=BOTTOM - 2.7)
            from PIL import Image
            im = Image.open(fig); ar = im.height / im.width
            h = BOTTOM - yend - 0.05
            w = min(SLIDE_W - 2 * LEFT, h / ar); h = w * ar
            pic = s.shapes.add_picture(fig, Inches((SLIDE_W - w) / 2), Inches(yend + 0.02),
                                       Inches(w), Inches(h))
            pic.name = os.path.basename(fig)
            self.notes(s, notes)
            return s
        if fig:
            avail_w = SLIDE_W - 2 * LEFT
            if text_w is None:
                text_w = avail_w - fig_w - 0.3
            if fig_side == 'right':
                tx, fx = LEFT, SLIDE_W - LEFT - fig_w
            else:
                fx, tx = LEFT, LEFT + fig_w + 0.3
            self.picture(s, fig, fx, fig_top, fig_w, caption=fig_caption)
        else:
            tx = LEFT
            text_w = text_w or SLIDE_W - 2 * LEFT
        if blocks:
            self.flow(s, blocks, tx, TOP, text_w, size=size)
        self.notes(s, notes)
        return s

    def figure(self, title, fig, w=None, h=None, caption=None, notes=None, blocks=None,
               blocks_w=None):
        """Big centred figure, optional short text under/beside it."""
        s = self._new('Title Only')
        self._title(s, title)
        from PIL import Image
        im = Image.open(fig); ar = im.height / im.width
        max_h = (BOTTOM - TOP) - (0.3 if caption else 0)
        if blocks:
            bw = blocks_w or 3.2
            w = w or (SLIDE_W - 2 * LEFT - bw - 0.3)
            hh = min(max_h, w * ar); w = hh / ar
            self.picture(s, fig, LEFT, None, w, caption=caption)
            self.flow(s, blocks, LEFT + w + 0.3, TOP, SLIDE_W - LEFT - (LEFT + w + 0.3))
        else:
            if w is None:
                w = min(SLIDE_W - 2 * LEFT, max_h / ar)
            x = (SLIDE_W - w) / 2
            self.picture(s, fig, x, None, w, caption=caption)
        self.notes(s, notes)
        return s

    def picture(self, s, path, x, y, w, caption=None):
        from PIL import Image
        im = Image.open(path); ar = im.height / im.width
        h = w * ar
        max_h = (BOTTOM - TOP) - (0.32 if caption else 0)
        if h > max_h:
            h = max_h; w = h / ar
        if y is None:
            y = TOP + max(0, (max_h - h) / 2) if h < max_h - 0.6 else TOP
        pic = s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
        pic.name = os.path.basename(path)
        if caption:
            self.textbox(s, caption, x, y + h + 0.03, max(w, 3.0), 0.3, size=11, color=GREY,
                         italic=True)
        return pic

    def textbox(self, s, text, x, y, w, h, size=14, color=None, bold=False, italic=False,
                align=None, font=BODY_FONT, anchor=None):
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(0.02)
        tf.margin_top = tf.margin_bottom = Inches(0.0)
        if anchor:
            tf.vertical_anchor = anchor
        for i, line in enumerate(text.split('\n')):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            if align:
                p.alignment = align
            add_runs(p, line, size, color=color, bold=bold, font=font)
            if italic:
                for r in p.runs:
                    r.font.italic = True
        return tb

    # ---- vertical flow of blocks
    def flow(self, s, blocks, x, y, w, size=None, eq_bg=None, fit=True, bottom=None):
        """Lay out blocks; if they overflow, retry with smaller text (down to 14 pt)."""
        size = size or self.size['body']
        bottom = bottom or BOTTOM
        tree = s.shapes._spTree
        n0 = len(tree)
        nwarn = len(self.warnings)
        while True:
            yend = self._flow(s, blocks, x, y, w, size, eq_bg)
            if yend <= bottom + 0.05 or not fit or size <= 14:
                break
            for el in list(tree)[n0:]:
                tree.remove(el)
            size -= 1
        del self.warnings[nwarn:]
        if yend > bottom + 0.05:
            self.warnings.append(f'overflow ({yend:.2f} in): {self.slide_title(s)}')
        return yend

    def _flow(self, s, blocks, x, y, w, size, eq_bg=None):
        sub = max(14, size - 3)
        pending = []            # consecutive bullet paragraphs share a text box

        def flush(y):
            if not pending:
                return y
            h = 0.0
            for lvl, txt in pending:
                sz = size if lvl in (0, None) else sub
                ind = 0.24 if lvl == 0 else 0.55 if lvl == 1 else 0
                h += est_lines(txt, sz, w, ind) * sz * 1.18 / 72 + sz * 0.35 / 72
            tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
            tf = tb.text_frame; tf.word_wrap = True
            tf.margin_left = tf.margin_right = Inches(0.02)
            tf.margin_top = tf.margin_bottom = Inches(0)
            for i, (lvl, txt) in enumerate(pending):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                sz = size if lvl in (0, None) else sub
                set_bullet(p, lvl, sz)
                p.space_before = Pt(sz * 0.35) if i else Pt(0)
                add_runs(p, txt, sz)
            pending.clear()
            return y + h + 0.06

        for b in blocks:
            if isinstance(b, str):
                pending.append((0, b)); continue
            kind = b[0]
            if kind == '-':
                pending.append((1, b[1])); continue
            if kind == 'p':
                pending.append((None, b[1])); continue
            y = flush(y)
            if kind == 'eq':
                scale = b[2] if len(b) > 2 else 1.0
                png, ew, eh = render_eq(b[1], size=int(20 * scale * min(1.0, size / 18)), bg=eq_bg)
                if ew > w - 0.1:
                    eh *= (w - 0.1) / ew; ew = w - 0.1
                xx = x + (w - ew) / 2 if (len(b) < 4 or b[3] != 'left') else x + 0.1
                s.shapes.add_picture(png, Inches(xx), Inches(y + 0.02), Inches(ew), Inches(eh))
                y += eh + 0.1
            elif kind == 'key':
                sz = b[2] if len(b) > 2 else size - 1
                h = est_lines(b[1], sz, w - 0.3) * sz * 1.2 / 72 + 0.18
                box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                                         Inches(w), Inches(h))
                box.adjustments[0] = 0.12
                box.fill.solid(); box.fill.fore_color.rgb = TINT2
                box.line.fill.background(); unstyle(box)
                box.name = 'Key point'
                tf = box.text_frame; tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.15)
                tf.margin_top = tf.margin_bottom = Inches(0.06)
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                for i, line in enumerate(b[1].split('\n')):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.alignment = PP_ALIGN.LEFT
                    add_runs(p, line, sz, color=NAVY)
                y += h + 0.1
            elif kind == 'code':
                sz = b[2] if len(b) > 2 else 13
                lines = b[1].split('\n')
                h = len(lines) * sz * 1.15 / 72 + 0.16
                box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                         Inches(w), Inches(h))
                box.fill.solid(); box.fill.fore_color.rgb = RGBColor(0xF3, 0xF3, 0xF3)
                box.line.color.rgb = RGBColor(0xBB, 0xBB, 0xBB); box.line.width = Pt(0.75)
                unstyle(box)
                box.name = 'Code'
                tf = box.text_frame; tf.word_wrap = False
                tf.margin_left = Inches(0.12); tf.margin_top = tf.margin_bottom = Inches(0.06)
                tf.vertical_anchor = MSO_ANCHOR.TOP
                for i, line in enumerate(lines):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.alignment = PP_ALIGN.LEFT
                    r = p.add_run(); r.text = line
                    r.font.name = CODE_FONT; r.font.size = Pt(sz)
                    r.font.color.rgb = RGBColor(0x10, 0x10, 0x10)
                y += h + 0.1
            elif kind == 'table':
                y = self.table(s, b[1], x, y, w, **(b[2] if len(b) > 2 else {}))
            elif kind == 'img':
                from PIL import Image
                im = Image.open(b[1]); iw = b[2]; ih = iw * im.height / im.width
                xx = x + (w - iw) / 2
                s.shapes.add_picture(b[1], Inches(xx), Inches(y), Inches(iw), Inches(ih))
                y += ih + 0.08
            elif kind == 'gap':
                y += b[1]
            else:
                raise ValueError(kind)
        return flush(y)

    def slide_title(self, s):
        try:
            return s.shapes.title.text_frame.text
        except Exception:
            return '?'

    def table(self, s, rows, x, y, w, size=14, col_w=None, highlight_rows=(),
              highlight_cols=(), align=None, row_h=None):
        nr, nc = len(rows), len(rows[0])
        rh = row_h or (size * 1.55 / 72)
        tot = sum(col_w) if col_w else nc
        cws = [w * (c / tot) for c in (col_w or [1] * nc)]
        heights = []
        for row in rows:
            nl = max(est_lines(str(v), size, cw - 0.12) for v, cw in zip(row, cws))
            heights.append(max(rh, nl * size * 1.2 / 72 + 0.06))
        h = sum(heights)
        gt = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(h))
        gt.name = 'Table'
        tbl = gt.table
        # plain style: no banding
        tblPr = tbl._tbl.tblPr
        tblPr.set('bandRow', '0'); tblPr.set('firstRow', '1')
        if col_w:
            tot = sum(col_w)
            for j, cw in enumerate(col_w):
                tbl.columns[j].width = Inches(w * cw / tot)
        for i, row in enumerate(rows):
            tbl.rows[i].height = Inches(heights[i])
            for j, val in enumerate(row):
                c = tbl.cell(i, j)
                c.margin_left = c.margin_right = Inches(0.06)
                c.margin_top = c.margin_bottom = Inches(0.02)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = c.text_frame; tf.word_wrap = True
                p = tf.paragraphs[0]
                p.alignment = (align[j] if align else (PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER))
                add_runs(p, str(val), size, color=(RGBColor(255, 255, 255) if i == 0 else None),
                         bold=(i == 0))
                c.fill.solid()
                if i == 0:
                    c.fill.fore_color.rgb = NAVY
                elif i in highlight_rows or j in highlight_cols:
                    c.fill.fore_color.rgb = RGBColor(0xFF, 0xF2, 0xCC)
                else:
                    c.fill.fore_color.rgb = (RGBColor(0xFF, 0xFF, 0xFF) if i % 2
                                             else RGBColor(0xF2, 0xF2, 0xF7))
        return y + h + 0.12

    def exercise(self, lec, q, title, blocks, minutes, notes=None, fig=None, fig_w=3.6,
                 size=None):
        """In-class exercise slide (mirrors a worksheet question)."""
        s = self._new('Title Only')
        self._title(s, f'In-Class Exercise {lec}.{q}: {title}')
        # badge with worksheet reference
        badge = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(SLIDE_W - LEFT - 2.7),
                                   Inches(0.98), Inches(2.7), Inches(0.32))
        badge.adjustments[0] = 0.5
        badge.fill.solid(); badge.fill.fore_color.rgb = NAVY
        badge.line.fill.background(); unstyle(badge)
        badge.name = 'Worksheet badge'
        tf = badge.text_frame
        tf.margin_top = tf.margin_bottom = Inches(0); tf.word_wrap = False
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        add_runs(p, f'Worksheet {lec}, Q{q}  ·  ~{minutes} min', 12,
                 color=RGBColor(255, 255, 255), bold=True)
        # tinted card
        y0 = 1.42
        card_w = SLIDE_W - 2 * LEFT - ((fig_w + 0.25) if fig else 0)
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(LEFT), Inches(y0),
                                  Inches(card_w), Inches(BOTTOM - y0 + 0.05))
        card.adjustments[0] = 0.04
        card.fill.solid(); card.fill.fore_color.rgb = TINT
        card.line.fill.background(); unstyle(card)
        card.name = 'Exercise card'
        yend = self.flow(s, blocks, LEFT + 0.2, y0 + 0.15, card_w - 0.4, size=size or 16,
                         eq_bg='EAF4F5')
        if fig:
            self.picture(s, fig, SLIDE_W - LEFT - fig_w, y0, fig_w)
        self.notes(s, notes)
        return s

    # ---- sections + save
    def _write_sections(self):
        pres = self.prs.part._element
        P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
        extLst = pres.find(qn('p:extLst'))
        if extLst is None:
            extLst = etree.SubElement(pres, qn('p:extLst'))
        for ext in list(extLst):
            if ext.get('uri') == '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}':
                extLst.remove(ext)
        ext = etree.Element(qn('p:ext')); ext.set('uri', '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}')
        sl = etree.SubElement(ext, '{%s}sectionLst' % P14, nsmap={'p14': P14})
        for name, ids in self.sections:
            sec = etree.SubElement(sl, '{%s}section' % P14)
            sec.set('name', name); sec.set('id', '{%s}' % str(uuid.uuid4()).upper())
            lst = etree.SubElement(sec, '{%s}sldIdLst' % P14)
            for i in ids:
                etree.SubElement(lst, '{%s}sldId' % P14).set('id', str(i))
        extLst.insert(0, ext)
        # extLst must be the last child of p:presentation
        pres.remove(extLst); pres.append(extLst)

    def save(self, path):
        self._write_sections()
        self.prs.save(path)
        swap_fonts(path)
        for w in self.warnings:
            print('WARNING', w)


def swap_fonts(path):
    """Replace the template's Avenir with Nunito Sans in every XML part (theme, master,
    layouts, notes/handout masters, app.xml) and make Nunito Sans the theme fonts.

    The template embeds subset Avenir fonts (ppt/fonts/*.fntdata). They are no longer
    used, so they are removed with their relationships and list entries. The template's
    other embedded fonts are kept, and "embed all characters" is switched on so that
    PowerPoint embeds the installed Nunito Sans in full the next time the deck is saved."""
    with zipfile.ZipFile(path) as zin:
        pres = zin.read('ppt/presentation.xml').decode('utf-8')
        rels = zin.read('ppt/_rels/presentation.xml.rels').decode('utf-8')
    drop_ids = []
    for m in re.finditer(r'<p:embeddedFont>.*?</p:embeddedFont>', pres):
        if re.search(r'<p:font typeface="Avenir', m.group()):
            drop_ids += re.findall(r'r:id="([^"]+)"', m.group())
    pres = re.sub(r'<p:embeddedFont><p:font typeface="Avenir.*?</p:embeddedFont>', '', pres)
    pres = pres.replace('<p:embeddedFontLst></p:embeddedFontLst>', '')
    pres = pres.replace('saveSubsetFonts="1"', 'saveSubsetFonts="0"')
    drop_files = set()
    for rid in drop_ids:
        m = re.search(r'<Relationship [^>]*Id="%s"[^>]*/>' % rid, rels)
        drop_files.add('ppt/' + re.search(r'Target="([^"]+)"', m.group()).group(1))
        rels = rels.replace(m.group(), '')
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in drop_files:
                continue
            if item.filename == 'ppt/presentation.xml':
                data = pres.encode('utf-8')
            elif item.filename == 'ppt/_rels/presentation.xml.rels':
                data = rels.encode('utf-8')
            else:
                data = zin.read(item.filename)
            if item.filename.endswith('.xml') or item.filename.endswith('.rels'):
                s = data.decode('utf-8')
                s = s.replace('typeface="Avenir Black"', f'typeface="{TITLE_FONT}"')
                s = re.sub(r'typeface="Avenir[^"]*"', f'typeface="{BODY_FONT}"', s)
                s = s.replace('>Avenir Black<', f'>{TITLE_FONT}<')
                s = re.sub(r'>Avenir[^<]*<', f'>{BODY_FONT}<', s)
                if '/theme/' in item.filename:
                    s = re.sub(r'(<a:majorFont><a:latin typeface=")[^"]*"', rf'\g<1>{TITLE_FONT}"', s)
                    s = re.sub(r'(<a:minorFont><a:latin typeface=")[^"]*"', rf'\g<1>{BODY_FONT}"', s)
                data = s.encode('utf-8')
            zout.writestr(item, data)
    shutil.move(tmp, path)
