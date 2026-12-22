"""Check whether slide text fits the content box of the user's slide template.

Usage:
    python check_slides.py draft.ipynb      # each Markdown cell = one slide
    python check_slides.py deck.pptx        # measure an existing deck (validation)
Needs only the Python standard library and aptos_widths.json next to this file (any OS); python-pptx
for .pptx only. Exit code 1 if any slide or table fails.

Template (measured from the user's decks, all PowerPoint defaults):
    16:9 slide, content box 11.5 x 4.759 in, insets 0.1 in left/right and 0.05 in top/bottom,
    Aptos 20 pt, no bullets (marL = indent = 0), line spacing 90 %, space before 10 pt,
    tab stops every 1 in, "shrink text on overflow" off.
Indentation typed in the text (spaces, tabs) is measured.

In a notebook cell, a first line starting with '#' is the slide title and is not measured.
Every other source line is one paragraph; blank lines are skipped.
The first paragraph gets no space before (matches PowerPoint's own autofit on the user's decks).
For a pptx, the font size is read from the runs (master default 28 pt if none), and PowerPoint's
autofit shrink (fontScale, lnSpcReduction) is applied when the slide has it.
Verdicts: ok <= 101 % of the box (1 % model error); soft = sticks out by less than one line (the user accepts it
on their own decks, but not to be overused); OVER = more than one line out.
Markdown tables ('|' lines) are not counted in the text height (the user inserts them in free space);
each table alone must fit the content box at 18 pt.
A notebook draft fails on any soft or OVER slide; soft is only the user's leeway when editing the pptx.
"""
import json
import os
import re
import sys

# Character widths of Aptos Regular and Bold, read once from the font files (metrics only, no glyphs),
# so the check needs no font file and runs the same on any operating system.
WIDTHS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aptos_widths.json'),
                        encoding='utf-8'))
UPM = WIDTHS['units_per_em']
AVG = {st: sum(WIDTHS[st].values()) / len(WIDTHS[st]) for st in ('Regular', 'Bold')}
unknown = set()                                     # characters missing from the table

PT_PER_IN = 72.0
FONT_PT = 20.0                                      # notebook drafts are always 20 pt
MASTER_PT = 28.0                                    # master default when a pptx run has no size
BOX_W = 11.5 * PT_PER_IN - 2 * 0.1 * PT_PER_IN      # usable width, pt
BOX_H = 4.759 * PT_PER_IN - 2 * 0.05 * PT_PER_IN    # usable height, pt
EM_HEIGHT = (WIDTHS['ascent'] + WIDTHS['descent']) / UPM   # line height per em (hhea ascent + descent)
LINE_SPACING = 0.90                                 # line spacing 90 %
SPACE_BEFORE = 10.0
TAB = 1.0 * PT_PER_IN
TOLERANCE = 1.01                                    # model error: PowerPoint-shrunk slides measure 100.0-100.4 %


def width(text, pt, style='Regular'):
    """Width in pt: the sum of the characters' advance widths (kerning ignored, about 0.03 % off)."""
    table, total = WIDTHS[style], 0
    for ch in text:
        if ch in table:
            total += table[ch]
        else:
            unknown.add(ch)
            total += AVG[style]
    return total * pt / UPM


# Tables: PowerPoint default text 18 pt (presentation defaultTextStyle), cell margins 0.1 in left/right and
# 0.05 in top/bottom, single line spacing; one line per cell (cells are short). Row height checked against
# the user's deck: 18 pt row = 29.2 pt. The header row is measured in bold (default table styles bold it).
TABLE_PT = 18.0
BOX_W_FULL = 11.5 * PT_PER_IN
BOX_H_FULL = 4.759 * PT_PER_IN


def table_size(rows):
    """Smallest width and height (pt) of a table whose cells do not wrap."""
    ncol = max(len(r) for r in rows)
    col_w = [0.0] * ncol
    for k, r in enumerate(rows):
        for j, c in enumerate(r):
            col_w[j] = max(col_w[j], width(c, TABLE_PT, 'Bold' if k == 0 else 'Regular'))
    w = sum(col_w) + ncol * 2 * 0.1 * PT_PER_IN
    h = len(rows) * (EM_HEIGHT * TABLE_PT + 2 * 0.05 * PT_PER_IN)
    return w, h


def parse_tables(lines):
    """Split Markdown table lines ('|' rows) into tables; the |---| separator row is dropped."""
    tables, cur = [], []
    for l in lines + ['']:
        if l.strip().startswith('|'):
            cells = [c.strip() for c in l.strip().strip('|').split('|')]
            if not all(set(c) <= set('-: ') for c in cells):
                cur.append(cells)
        elif cur:
            tables.append(cur)
            cur = []
    return tables


def lines_of(par, pt):
    """Number of visual lines of one paragraph; a line break inside it (shift+enter, read as \\v) starts a new line."""
    return sum(_lines_of_segment(seg, pt) for seg in par.split('\v'))


def _lines_of_segment(par, pt):
    """Number of visual lines of one piece of text, with greedy word wrap."""
    lead = re.match(r'[ \t]*', par).group(0)
    x = 0.0
    for ch in lead:                                  # leading indentation
        x = (x // TAB + 1) * TAB if ch == '\t' else x + width(' ', pt)
    words = par[len(lead):].replace('\t', ' ').split(' ')
    n, at_start = 1, True
    for w in words:
        add = width(w, pt) if at_start else width(' ' + w, pt)
        if at_start or x + add <= BOX_W:
            x += add
        else:                                        # wrap: the next line starts at the margin
            n += 1
            x = width(w, pt)
        at_start = False
        while x > BOX_W:                             # a word longer than a whole line
            n += 1
            x -= BOX_W
    return n


def line_h(pt, spacing=LINE_SPACING):
    return EM_HEIGHT * pt * spacing


def measure(paragraphs, pt=FONT_PT, spacing=LINE_SPACING):
    lines = [lines_of(p, pt) for p in paragraphs]
    height, over_at = 0.0, None
    for i, k in enumerate(lines):
        height += (SPACE_BEFORE if i else 0.0) + k * line_h(pt, spacing)   # no space before the first paragraph
        if over_at is None and height > BOX_H * TOLERANCE:
            over_at = i
    return sum(lines), height, over_at


def slides_from_ipynb(path):
    nb = json.load(open(path, encoding='utf-8'))
    out = []
    for cell in nb['cells']:
        if cell['cell_type'] != 'markdown':
            continue
        src = ''.join(cell['source']).replace('**', '').split('\n')
        title = src[0].lstrip('#').strip() if src and src[0].startswith('#') else ''
        body = src[1:] if title else src
        text = [l.rstrip() for l in body if l.strip() and not l.strip().startswith('|')]
        out.append((title, text, FONT_PT, LINE_SPACING, '', parse_tables(body)))
    return out


def slides_from_pptx(path):
    from pptx import Presentation
    out = []
    for s in Presentation(path).slides:
        box = [sh for sh in s.shapes if sh.is_placeholder and sh.placeholder_format.idx == 1]
        title = s.shapes.title.text_frame.text if s.shapes.title is not None else ''
        if not box:
            out.append((title, [], FONT_PT, LINE_SPACING, '', []))
            continue
        tf = box[0].text_frame
        pars = [p.text for p in tf.paragraphs if p.text.strip()]
        sizes = [r.font.size.pt for p in tf.paragraphs for r in p.runs if r.font.size and r.text.strip()]
        pt = max(set(sizes), key=sizes.count) if sizes else MASTER_PT
        note = f'{pt:g} pt'
        fit = tf._txBody.bodyPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}normAutofit')
        spacing = LINE_SPACING
        if fit is not None and (fit.get('fontScale') or fit.get('lnSpcReduction')):
            scale = int(fit.get('fontScale', '100000')) / 100000
            red = int(fit.get('lnSpcReduction', '0')) / 100000
            pt, spacing = pt * scale, LINE_SPACING - red
            note += f', PowerPoint shrank it to {pt:.1f} pt, spacing {spacing:.0%}'
        out.append((title, pars, pt, spacing, note, []))
    return out


def main(path):
    slides = slides_from_ipynb(path) if path.endswith('.ipynb') else slides_from_pptx(path)
    bad = soft = 0
    for i, (title, pars, pt, spacing, note, tables) in enumerate(slides, 1):
        for t, rows in enumerate(tables, 1):
            w, h = table_size(rows)
            fits = w <= BOX_W_FULL and h <= BOX_H_FULL
            bad += not fits
            print(f'slide {i:2d}  table {t}: {len(rows)} rows x {max(len(r) for r in rows)} cols, '
                  f'at least {w / PT_PER_IN:.1f} x {h / PT_PER_IN:.1f} in -> {"fits" if fits else "TOO BIG"} '
                  f'(box {BOX_W_FULL / PT_PER_IN:.1f} x {BOX_H_FULL / PT_PER_IN:.2f} in)')
        if not pars:
            continue
        n, h, over_at = measure(pars, pt, spacing)
        fill = 100 * h / BOX_H
        flag = 'ok' if over_at is None else ('soft' if h - BOX_H <= line_h(pt, spacing) else 'OVER')
        bad += flag == 'OVER'
        soft += flag == 'soft'
        line = f'slide {i:2d}  {flag:4s}  {fill:5.0f}%  {len(pars):2d} paragraphs, {n:2d} lines  {title[:40]}'
        if note:
            line += f'  [{note}]'
        if over_at is not None:
            line += f'  <- overflows at paragraph {over_at + 1}: {pars[over_at][:50]!r}'
        print(line)
    print(f'{bad} slide(s) over, {soft} soft (sticks out by less than one line, avoid overusing); box holds about {int((BOX_H + SPACE_BEFORE) // (SPACE_BEFORE + line_h(FONT_PT)))} single-line paragraphs')
    if unknown:
        print('not in the width table (average width used): ' + ' '.join(sorted(unknown)))
    if path.endswith('.ipynb'):
        if bad or soft:
            print('FAIL: a draft must have every slide ok and every table fitting; cut and check again.')
        return 1 if bad or soft else 0     # a draft must be all ok: soft is only the user's leeway when editing the pptx
    return 1 if bad else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1]))
