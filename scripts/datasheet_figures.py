#!/usr/bin/env python3
"""Regenerate the datasheet figures from the hardware repository.

    python3 scripts/datasheet_figures.py --hw ../libreboard

Needs KiCad 10 (kicad-cli and its bundled Python with pcbnew), cwebp,
and Pillow in the Python that runs this script. Output goes to
public/datasheet/. Run it after any board change, then `just pdf`.

Figures that come straight from the design files:
  board-top.webp, board-angle.webp, board-bottom.webp   3D renders
  connector-map.svg     top render with numbered callouts
  mechanical.svg        outline, holes, connector centres
  schematic-*.svg, libreboard-schematic.pdf

Figures drawn by this script from the netlist facts in the datasheet:
  block-diagram.svg, power-tree.svg
"""
import argparse
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / 'public' / 'datasheet'

KICAD_APP = Path('/Applications/KiCad/KiCad.app/Contents')
BRAND = '#1d4e89'
INK = '#1b1f27'
MUTED = '#5c6470'
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"

GEO_SNIPPET = r'''
import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = lambda v: round(pcbnew.ToMM(v), 3)
out = {'edges': [], 'fps': [], 'holes': []}
for d in b.GetDrawings():
    if d.GetLayerName() == 'Edge.Cuts':
        out['edges'].append([mm(d.GetStart().x), mm(d.GetStart().y), mm(d.GetEnd().x), mm(d.GetEnd().y)])
for f in b.GetFootprints():
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    out['fps'].append({'ref': f.GetReference(), 'x': mm(f.GetPosition().x), 'y': mm(f.GetPosition().y),
                       'box': [mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetWidth()), mm(bb.GetHeight())]})
    for p in f.Pads():
        d = p.GetDrillSize()
        if mm(d.x) >= 1.9:
            out['holes'].append({'ref': f.GetReference(), 'x': mm(p.GetPosition().x), 'y': mm(p.GetPosition().y),
                                 'd': mm(d.x), 'plated': p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH})
json.dump(out, open(sys.argv[2], 'w'))
'''


def run(cmd, **kw):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kw)
    if r.returncode != 0:
        sys.exit(f'failed: {" ".join(map(str, cmd))}\n{r.stdout}')
    return r.stdout


def find_kicad():
    cli = shutil.which('kicad-cli') or str(KICAD_APP / 'MacOS' / 'kicad-cli')
    pys = sorted((KICAD_APP / 'Frameworks' / 'Python.framework' / 'Versions').glob('*/bin/python3'))
    py = os.environ.get('KICAD_PYTHON') or (str(pys[0]) if pys else sys.executable)
    return cli, py


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ---------------------------------------------------------------- geometry

class Board:
    def __init__(self, geo):
        xs = [v for e in geo['edges'] for v in (e[0], e[2])]
        ys = [v for e in geo['edges'] for v in (e[1], e[3])]
        self.x0, self.y0 = min(xs), min(ys)
        self.w, self.h = round(max(xs) - self.x0, 2), round(max(ys) - self.y0, 2)
        # corner radius: the arcs start one radius in from the corner
        inner = sorted(set(round(x - self.x0, 3) for x in xs))
        self.r = inner[1] if len(inner) > 2 else 0
        self.fp = {}
        for f in geo['fps']:
            bx, by, bw, bh = f['box']
            self.fp[f['ref']] = {'x': f['x'] - self.x0, 'y': f['y'] - self.y0,
                                 'box': (bx - self.x0, by - self.y0, bw, bh),
                                 'cx': bx - self.x0 + bw / 2, 'cy': by - self.y0 + bh / 2}
        self.holes = [{**h, 'x': h['x'] - self.x0, 'y': h['y'] - self.y0} for h in geo['holes']]


# ---------------------------------------------------------------- renders

def renders(cli, pcb, tmp):
    jobs = {
        'top': ['--side', 'top', '-w', '2000', '-h', '2000'],
        'bottom': ['--side', 'bottom', '-w', '2000', '-h', '2000'],
        'angle': ['--side', 'top', '-w', '2400', '-h', '1700', '--perspective',
                  '--rotate', '-42,0,-22', '--zoom', '0.82'],
    }
    for name, opts in jobs.items():
        png = tmp / f'{name}.png'
        run([cli, 'pcb', 'render', '-o', str(png), '--quality', 'high',
             '--background', 'transparent', *opts, str(pcb)])
    return {n: tmp / f'{n}.png' for n in jobs}


def crop_alpha(png, pad=24):
    from PIL import Image
    im = Image.open(png).convert('RGBA')
    box = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.width), min(box[3] + pad, im.height))
    return im.crop(box)


def save_webp(im, path, width):
    from PIL import Image
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    tmp = path.with_suffix('.png')
    im.save(tmp)
    run(['cwebp', '-quiet', '-q', '86', '-alpha_q', '90', str(tmp), '-o', str(path)])
    tmp.unlink()


def board_pixels(png):
    """Pixel rectangle of the PCB itself in the orthographic top render.

    Connectors overhang the edges, so the bounding box of the alpha
    channel is too wide. The board edge is where most rows (and columns)
    start, so take the most common first and last opaque pixel."""
    from PIL import Image
    from collections import Counter
    a = Image.open(png).convert('RGBA').getchannel('A')
    w, h = a.size
    px = a.load()

    def extent(n, m, get):
        first, last = Counter(), Counter()
        for i in range(0, n, 3):
            line = [j for j in range(m) if get(i, j) > 128]
            if line:
                first[line[0]] += 1
                last[line[-1]] += 1
        return first.most_common(1)[0][0], last.most_common(1)[0][0]

    left, right = extent(h, w, lambda y, x: px[x, y])
    top, bottom = extent(w, h, lambda x, y: px[x, y])
    return left, top, right, bottom


# ---------------------------------------------------------------- connector map

# number, references, short label (the legend table is in the datasheet page)
CALLOUTS = [
    (1, ['J100', 'J101']), (2, ['J1', 'J6', 'J10', 'J17']), (3, ['D1']), (4, ['U9']),
    (5, ['J11']), (6, ['SW1']), (7, ['SW2']), (8, ['J8']), (9, ['J7']), (10, ['J2']),
    (11, ['J19']), (12, ['J16']), (13, ['BT1']), (14, ['J51', 'J52', 'J53', 'J54']),
    (15, ['J5']), (16, ['J22']), (17, ['U3']), (18, ['J15']), (19, ['J4']), (20, ['D3']),
    (21, ['Module2', 'Module1']), (22, ['J14']), (23, ['J3']),
]
# nudge a badge off the part it marks where the part is small or the
# badge would cover a silkscreen label (mm, in board coordinates)
NUDGE = {'D1': (0.9, 3.1), 'J1': (0.7, 0), 'U9': (4.6, 0.6), 'D3': (-4.4, 0),
         'J19': (3.6, -5.2), 'J14': (-4.8, 1.2), 'SW1': (5.2, 0), 'SW2': (5.2, 0),
         'J11': (6.0, -4.2), 'J100': (0, 5.5), 'J101': (0, 5.5), 'J2': (0, -2.0), 'J7': (0, -2.5)}
KEY_ICS = [('A', 'U11'), ('B', 'U14'), ('C', 'U4'), ('D', 'U17'), ('E', 'U10'), ('F', 'U21')]
IC_NUDGE = {'U14': (0, -4.6), 'U4': (-4.8, 0), 'U21': (0, -5.6), 'U10': (0, -5.4), 'U17': (0, 0), 'U11': (0, 0)}


def connector_map(board, top_png, out):
    from PIL import Image
    left, top, right, bottom = board_pixels(top_png)
    im = Image.open(top_png).convert('RGBA')
    sx = (right - left) / board.w                     # px per mm
    pad = round(4 * sx)                               # keep overhanging connectors
    crop = im.crop((left - pad, top - pad, right + pad, bottom + pad))
    size = 1500
    crop = crop.resize((size, size), Image.LANCZOS)
    bg = Image.new('RGB', crop.size, '#ffffff')
    bg.paste(crop, mask=crop.getchannel('A'))
    buf = io.BytesIO()
    bg.save(buf, 'JPEG', quality=84, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()

    span = board.w + 8                                # mm shown, 4 mm margin each side
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {span} {span}" '
         f'font-family="{FONT}" role="img" aria-label="Libre Board Rev 3, top side, with numbered callouts">',
         f'<rect x="-4" y="-4" width="{span}" height="{span}" fill="#fff"/>',
         f'<image x="-4" y="-4" width="{span}" height="{span}" href="data:image/jpeg;base64,{b64}"/>']

    def badge(x, y, text, fill, shape='circle'):
        if shape == 'circle':
            s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.25" fill="{fill}" stroke="#fff" stroke-width="0.45"/>')
        else:
            s.append(f'<rect x="{x - 2.1:.2f}" y="{y - 2.1:.2f}" width="4.2" height="4.2" rx="0.8" '
                     f'fill="{fill}" stroke="#fff" stroke-width="0.45"/>')
        s.append(f'<text x="{x:.2f}" y="{y + 0.95:.2f}" font-size="2.7" font-weight="700" fill="#fff" '
                 f'text-anchor="middle">{text}</text>')

    for n, refs in CALLOUTS:
        for ref in refs:
            f = board.fp[ref]
            dx, dy = NUDGE.get(ref, (0, 0))
            badge(f['cx'] + dx, f['cy'] + dy, n, BRAND)
    for letter, ref in KEY_ICS:
        f = board.fp[ref]
        dx, dy = IC_NUDGE.get(ref, (0, 0))
        badge(f['cx'] + dx, f['cy'] + dy, letter, '#b4541a', 'square')
    s.append('</svg>')
    out.write_text('\n'.join(s))


# ---------------------------------------------------------------- mechanical drawing

OUTLINE_PARTS = ['J1', 'J6', 'J10', 'J17', 'J100', 'J101', 'J11', 'SW1', 'SW2', 'J7', 'J8', 'J2', 'J16', 'J19',
                 'BT1', 'J51', 'J52', 'J53', 'J54', 'J5', 'J22', 'U3', 'J15', 'J4', 'J14', 'J3', 'Module1', 'Module2']
# ordinate dimensions: which connector centres are called out on which edge
EDGE_TOP = ['J1', 'J6', 'J10', 'J17', 'J100', 'J101', 'Module2', 'Module1']
EDGE_BOTTOM = ['J5', 'J22', 'U3', 'J15']
EDGE_LEFT = ['J11', 'SW1', 'SW2', 'J7']
EDGE_RIGHT = ['J14', 'J4']


def mechanical(board, out):
    W, H, r = board.w, board.h, board.r
    m = 34                                            # margin for dimensions
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-m} {-m} {W + 2 * m} {H + 2 * m}" '
         f'font-family="{FONT}" role="img" aria-label="Mechanical drawing of Libre Board Rev 3">',
         f'<rect x="{-m}" y="{-m}" width="{W + 2 * m}" height="{H + 2 * m}" fill="#fff"/>',
         '<defs><marker id="a" viewBox="0 0 6 6" refX="5.4" refY="3" markerWidth="5" markerHeight="5" '
         f'orient="auto-start-reverse"><path d="M0 0.6 L6 3 L0 5.4z" fill="{BRAND}"/></marker></defs>']
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="{r}" fill="#f4f6f9" stroke="{INK}" stroke-width="0.35"/>')

    for ref in OUTLINE_PARTS:
        x, y, w, h = board.fp[ref]['box']
        s.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#fff" '
                 f'stroke="{MUTED}" stroke-width="0.18"/>')
        label = {'Module1': 'CM5 A', 'Module2': 'CM5 B'}.get(ref, ref)
        fs = 2.0 if min(w, h) > 5 else 1.5
        cx, cy = x + w / 2, y + h / 2
        rot = f' transform="rotate(-90 {cx:.2f} {cy:.2f})"' if h > w * 1.6 and ref not in ('J8',) else ''
        s.append(f'<text x="{cx:.2f}" y="{cy + fs * 0.35:.2f}" font-size="{fs}" fill="{MUTED}" '
                 f'text-anchor="middle"{rot}>{label}</text>')

    corner, hat, m2 = [], [], []
    for h in board.holes:
        if h['ref'] in ('H1', 'H6', 'H7', 'H8'):
            corner.append(h)
        elif h['ref'].startswith('H'):
            hat.append(h)
        elif h['ref'] == 'J4':
            m2.append(h)
        else:
            continue
        s.append(f'<circle cx="{h["x"]:.2f}" cy="{h["y"]:.2f}" r="{h["d"] / 2:.2f}" fill="#fff" '
                 f'stroke="{INK}" stroke-width="0.3"/>')
        s.append(f'<path d="M{h["x"] - 2.4:.2f} {h["y"]:.2f}h4.8M{h["x"]:.2f} {h["y"] - 2.4:.2f}v4.8" '
                 f'stroke="{INK}" stroke-width="0.1"/>')

    def text(x, y, t, size=2.3, anchor='middle', rot=None, fill=BRAND, weight='500'):
        tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ''
        s.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}"{tr}>{esc(t)}</text>')

    def hdim(x1, x2, y, label, ext_from):
        for x in (x1, x2):
            s.append(f'<path d="M{x:.2f} {ext_from:.2f}V{y + (1.2 if y > ext_from else -1.2):.2f}" '
                     f'stroke="{BRAND}" stroke-width="0.1"/>')
        s.append(f'<path d="M{x1:.2f} {y:.2f}H{x2:.2f}" stroke="{BRAND}" stroke-width="0.18" '
                 'marker-start="url(#a)" marker-end="url(#a)"/>')
        if abs(x2 - x1) < 9:
            text(x1 - 1.6, y + 0.8, label, anchor='end')
        else:
            text((x1 + x2) / 2, y - 0.9, label)

    def vdim(y1, y2, x, label, ext_from):
        for y in (y1, y2):
            s.append(f'<path d="M{ext_from:.2f} {y:.2f}H{x + (1.2 if x > ext_from else -1.2):.2f}" '
                     f'stroke="{BRAND}" stroke-width="0.1"/>')
        s.append(f'<path d="M{x:.2f} {y1:.2f}V{y2:.2f}" stroke="{BRAND}" stroke-width="0.18" '
                 'marker-start="url(#a)" marker-end="url(#a)"/>')
        text(x - 0.9, (y1 + y2) / 2, label, rot=-90)

    # overall size
    hdim(0, W, -27, f'{W:.2f}', 0)
    vdim(0, H, -27, f'{H:.2f}', 0)

    # corner mounting holes
    cx = sorted(set(round(h['x'], 2) for h in corner))
    cy = sorted(set(round(h['y'], 2) for h in corner))
    hdim(0, cx[0], H + 19, f'{cx[0]:.2f}', H)
    hdim(cx[0], cx[-1], H + 19, f'{cx[-1] - cx[0]:.2f}', H)
    vdim(0, cy[0], W + 19, f'{cy[0]:.2f}', W)
    vdim(cy[0], cy[-1], W + 19, f'{cy[-1] - cy[0]:.2f}', W)

    # HAT mounting holes (dimensioned inside the board)
    hy = sorted(h['y'] for h in hat)
    hy0, hy1 = (hy[0] + hy[1]) / 2, (hy[2] + hy[3]) / 2
    lower = sorted(h['x'] for h in hat if h['y'] > (hy0 + hy1) / 2)
    hx0, hx1 = lower[0], lower[1]
    ymid = hy0 + 12.5
    s.append(f'<path d="M{hx0:.2f} {ymid:.2f}H{hx1:.2f}" stroke="{BRAND}" stroke-width="0.18" '
             'marker-start="url(#a)" marker-end="url(#a)"/>')
    text((hx0 + hx1) / 2, ymid - 0.9, f'{hx1 - hx0:.2f} (HAT)')
    xmid = hx1 - 6.5
    s.append(f'<path d="M{xmid:.2f} {hy0:.2f}V{hy1:.2f}" stroke="{BRAND}" stroke-width="0.18" '
             'marker-start="url(#a)" marker-end="url(#a)"/>')
    text(xmid - 0.9, (hy0 + hy1) / 2, f'{hy1 - hy0:.2f}', rot=-90)
    for x in (hx0, hx1):
        s.append(f'<path d="M{x:.2f} {hy0:.2f}V{ymid + 1.2:.2f}" stroke="{BRAND}" stroke-width="0.1" stroke-dasharray="0.6 0.5"/>')
    for y in (hy0, hy1):
        s.append(f'<path d="M{hx1:.2f} {y:.2f}H{xmid - 1.2:.2f}" stroke="{BRAND}" stroke-width="0.1" stroke-dasharray="0.6 0.5"/>')

    # ordinate dimensions for connector centres, measured from the top-left corner
    def ordinate_x(refs, y_edge, direction):
        last = -99
        for ref in sorted(refs, key=lambda q: board.fp[q]['cx']):
            c = board.fp[ref]['cx']
            lx = max(c, last + 3.3)                  # keep labels apart
            last = lx
            y1 = y_edge + direction * 2.5
            y2 = y_edge + direction * 7.5
            s.append(f'<path d="M{c:.2f} {y_edge:.2f}V{y1:.2f}L{lx:.2f} {y2:.2f}" fill="none" '
                     f'stroke="{INK}" stroke-width="0.12"/>')
            ty = y2 + direction * 0.8
            text(lx + 0.8, ty, f'{c:.1f}', size=2.2, anchor='end' if direction > 0 else 'start', rot=-90, fill=INK)

    def ordinate_y(refs, x_edge, direction):
        last = -99
        for ref in sorted(refs, key=lambda q: board.fp[q]['cy']):
            c = board.fp[ref]['cy']
            ly = max(c, last + 3.3)
            last = ly
            x1 = x_edge + direction * 2.5
            x2 = x_edge + direction * 7.5
            s.append(f'<path d="M{x_edge:.2f} {c:.2f}H{x1:.2f}L{x2:.2f} {ly:.2f}" fill="none" '
                     f'stroke="{INK}" stroke-width="0.12"/>')
            text(x2 + direction * 0.8, ly + 0.8, f'{c:.1f}', size=2.2, anchor='start' if direction > 0 else 'end', fill=INK)

    ordinate_x(EDGE_TOP, 0, -1)
    ordinate_x(EDGE_BOTTOM, H, 1)
    ordinate_y(EDGE_LEFT, 0, -1)
    ordinate_y(EDGE_RIGHT, W, 1)

    # origin marker and notes
    s.append(f'<circle cx="0" cy="0" r="1.1" fill="none" stroke="{INK}" stroke-width="0.25"/>')
    s.append(f'<path d="M-2.2 0h4.4M0 -2.2v4.4" stroke="{INK}" stroke-width="0.25"/>')
    text(-3, -3, '0,0', size=2.2, anchor='end', fill=INK)
    text(-m + 2, H + m - 6.5, 'All dimensions in mm. Top side shown. Black figures are connector centre lines, '
         'measured from the top-left corner (0,0).', size=2.3, anchor='start', fill=MUTED, weight='400')
    text(-m + 2, H + m - 3, f'Corner radius {r:.2f}. Corner holes and HAT holes {corner[0]["d"]:.1f} diameter (M2.5). '
         'Board thickness 1.6 nominal.', size=2.3, anchor='start', fill=MUTED, weight='400')
    s.append('</svg>')
    out.write_text('\n'.join(s))
    return {'corner_x': cx, 'corner_y': cy, 'hat': (hx0, hx1, hy0, hy1), 'm2': sorted(m2, key=lambda h: h['y'])}


# ---------------------------------------------------------------- block diagrams

class Diagram:
    """A small box-and-line drawing helper. Units are px at 1:1."""

    def __init__(self, w, h, label):
        self.w, self.h = w, h
        self.s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{FONT}" '
                  f'role="img" aria-label="{esc(label)}">',
                  f'<rect width="{w}" height="{h}" fill="#fff"/>',
                  '<defs>'
                  f'<marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                  f'<path d="M0 0.8 L8 4 L0 7.2z" fill="{MUTED}"/></marker>'
                  f'<marker id="ap" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                  f'<path d="M0 0.8 L8 4 L0 7.2z" fill="#b4541a"/></marker></defs>']

    def box(self, x, y, w, h, title, sub=None, kind='part'):
        fill, stroke, tfill = {
            'part': ('#f4f6f9', '#aab3bf', INK),
            'cm5': (BRAND, BRAND, '#fff'),
            'conn': ('#fff', BRAND, INK),
            'rail': ('#fdf3ea', '#b4541a', INK),
            'ext': ('#fff', '#aab3bf', MUTED),
        }[kind]
        dash = ' stroke-dasharray="5 4"' if kind == 'ext' else ''
        self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" '
                      f'stroke-width="1.4"{dash}/>')
        lines = title.split('\n')
        subs = sub.split('\n') if sub else []
        total = len(lines) * 16 + len(subs) * 13
        ty = y + h / 2 - total / 2 + 12
        for ln in lines:
            self.s.append(f'<text x="{x + w / 2}" y="{ty}" font-size="13" font-weight="600" fill="{tfill}" '
                          f'text-anchor="middle">{esc(ln)}</text>')
            ty += 16
        ty -= 2
        for ln in subs:
            sf = '#dbe6f5' if kind == 'cm5' else MUTED
            self.s.append(f'<text x="{x + w / 2}" y="{ty}" font-size="10.5" fill="{sf}" text-anchor="middle">{esc(ln)}</text>')
            ty += 13

    def line(self, pts, label=None, power=False, both=False, lx=None, ly=None, anchor='middle', dashed=False):
        col = '#b4541a' if power else MUTED
        mk = 'ap' if power else 'ar'
        d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
        start = f' marker-start="url(#{mk})"' if both else ''
        dash = ' stroke-dasharray="4 3"' if dashed else ''
        self.s.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{1.8 if power else 1.4}"'
                      f'{start} marker-end="url(#{mk})"{dash}/>')
        if label:
            if lx is None:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 5
            self.text(lx, ly, label, anchor=anchor)

    def text(self, x, y, t, size=10.5, anchor='middle', fill=MUTED, weight='400'):
        for i, ln in enumerate(str(t).split('\n')):
            self.s.append(f'<text x="{x}" y="{y + i * (size + 2)}" font-size="{size}" font-weight="{weight}" '
                          f'fill="{fill}" text-anchor="{anchor}">{esc(ln)}</text>')

    def save(self, path):
        path.write_text('\n'.join(self.s + ['</svg>']))


def block_diagram(out):
    d = Diagram(1120, 760, 'Libre Board block diagram')
    # compute module in the middle
    d.box(430, 250, 260, 250, 'Compute module', 'Raspberry Pi CM5\non two 100-pin connectors\n\nBCM2712, RP1 I/O controller,\nRAM, eMMC, Wi-Fi, Bluetooth, PMIC', 'cm5')

    # left column: USB and boot
    d.box(40, 40, 170, 56, 'J1, J6, J10, J17', '4 × USB-C, USB 2.0\nhashboard ports', 'conn')
    d.box(250, 40, 150, 56, 'U11 TUSB4041', '4-port USB 2.0 hub', 'part')
    d.line([(400, 68), (480, 68), (480, 250)], 'USB 2.0', both=True, lx=488, ly=110, anchor='start')
    d.line([(210, 68), (250, 68)], both=True)

    d.box(40, 130, 170, 50, 'J15', 'USB-C, USB 3.0 host', 'conn')
    d.box(250, 130, 150, 50, 'U21 HD3SS3220', 'orientation mux', 'part')
    d.line([(400, 155), (545, 155), (545, 250)], 'USB 3.0', both=True, lx=553, ly=196, anchor='start')
    d.line([(210, 155), (250, 155)], both=True)

    d.box(40, 214, 170, 50, 'J11', 'USB-C, USB 2.0\nflash (rpiboot) port', 'conn')
    d.line([(210, 239), (330, 239), (330, 290), (430, 290)], 'USB 2.0 OTG', both=True, lx=320, ly=231)

    d.box(40, 298, 170, 46, 'SW1, SW2', 'power, flash mode', 'conn')
    d.line([(210, 321), (430, 321)], 'PWR_BUT, nRPIBOOT', lx=320, ly=314)

    d.box(40, 378, 170, 46, 'J7', 'microSD (CM5 Lite)', 'conn')
    d.line([(210, 401), (430, 401)], 'SDIO', both=True, lx=320, ly=394)

    d.box(40, 458, 170, 46, 'J2, J3', 'configuration headers', 'conn')
    d.line([(210, 481), (430, 481)], 'boot, EEPROM, radio control', lx=320, ly=474)

    d.box(40, 538, 170, 46, 'BT1', 'RTC coin cell', 'conn')
    d.line([(210, 561), (460, 561), (460, 500)], 'VBAT', power=True, lx=320, ly=554)

    # right column: network, video, storage
    d.box(910, 40, 170, 50, 'U3', 'Gigabit Ethernet RJ45', 'conn')
    d.line([(672, 250), (672, 65), (910, 65)], '4 pairs, 1000BASE-T', both=True, lx=790, ly=57)

    d.box(910, 124, 170, 50, 'J22', 'HDMI Type A', 'conn')
    d.line([(640, 250), (640, 149), (910, 149)], 'HDMI 0', lx=790, ly=141)

    d.box(910, 208, 170, 50, 'J5', 'CAM/DISP 22-pin FPC', 'conn')
    d.line([(690, 280), (800, 280), (800, 233), (910, 233)], 'MIPI DSI / CSI-2, 4 lanes', both=True, lx=800, ly=225)

    d.box(910, 292, 170, 50, 'J4', 'M.2 M key, NVMe', 'conn')
    d.line([(690, 317), (910, 317)], 'PCIe ×1', both=True, lx=800, ly=309)

    d.box(910, 376, 170, 50, 'J8', '40-pin HAT header', 'conn')
    d.line([(690, 401), (910, 401)], 'GPIO 2 to 27, ID I2C', both=True, lx=800, ly=393)

    d.box(910, 460, 170, 50, 'J16', 'Qwiic (I2C)', 'conn')
    d.line([(690, 470), (760, 470), (760, 485), (910, 485)], 'I2C1 on GPIO 2 and 3', both=True, lx=836, ly=477)

    d.box(910, 544, 170, 50, 'J14', 'CM5 fan, 5 V', 'conn')
    d.line([(660, 500), (660, 569), (910, 569)], 'PWM, tacho', both=True, lx=790, ly=561)

    # bottom: on-board I2C devices and the LED
    d.box(420, 620, 150, 56, 'U10 EMC2305', 'fan controller\nI2C 0x4D', 'part')
    d.box(420, 706, 150, 40, 'J51 to J54', '4 × 12 V fan', 'conn')
    d.line([(495, 676), (495, 706)], both=True)
    d.box(610, 620, 150, 56, 'U17 TCA9538', 'I/O expander\nI2C 0x70', 'part')
    d.line([(560, 500), (560, 590), (495, 590), (495, 620)], both=True)
    d.line([(560, 590), (685, 590), (685, 620)], both=True)
    d.text(550, 583, 'I2C0 (ID_SD, ID_SC)', anchor='end')
    d.box(800, 630, 130, 46, 'U9 SK6812', 'status LED', 'conn')
    d.box(800, 706, 130, 40, 'U16 buffer', 'gate for GPIO10', 'part')
    d.line([(865, 706), (865, 676)])
    d.line([(760, 660), (780, 660), (780, 726), (800, 726)], dashed=True)
    d.text(770, 700, 'P0', anchor='end')
    d.line([(610, 660), (590, 660), (590, 690), (230, 690), (230, 112), (285, 112), (285, 96)], dashed=True)
    d.text(244, 684, 'P7: hub reset', anchor='start')
    d.line([(620, 500), (620, 606), (1010, 606), (1010, 726), (930, 726)])
    d.text(1016, 668, 'GPIO10\n(SPI0 MOSI)', anchor='start')
    d.save(out)


def power_tree(out):
    d = Diagram(1200, 640, 'Libre Board power tree')
    d.box(30, 275, 150, 70, 'DC input', 'screw terminals\nJ100 (+), J101 (−)\n12 to 24 V DC', 'conn')
    d.text(105, 366, 'net +VDC', fill='#b4541a')

    d.box(250, 150, 190, 76, 'U14 TPS552892', 'buck-boost converter\n5.2 V rail, "+5v"', 'rail')
    d.box(250, 470, 190, 76, 'U4 TPS552892', 'buck-boost converter\n12.1 V rail, "+12V"', 'rail')
    d.line([(180, 310), (215, 310), (215, 188), (250, 188)], power=True)
    d.line([(215, 310), (215, 508), (250, 508)], power=True)
    d.text(345, 244, 'on above 9.4 V, off below 7.9 V', size=10)
    d.text(345, 564, 'on above 9.4 V, off below 7.9 V', size=10)

    # 12 V branch
    d.box(520, 479, 230, 58, '12 V fan headers', 'four 4-pin PWM fan headers\nJ51, J52, J53, J54', 'conn')
    d.line([(440, 508), (520, 508)], power=True)
    d.text(635, 556, 'PWM and tacho from the fan controller (U10)', size=10)

    # 5 V branch
    x5 = 480
    d.line([(440, 188), (x5, 188)], power=True)
    rows = [
        (20, 'Compute module', 'CM5 +5 V input\npins 77 to 87', 'cm5'),
        (86, 'U6 USB power switch', 'VBUS for the four hashboard USB-C\nports (J1, J6, J10, J17)\nshared limit, about 1.7 A', 'part'),
        (152, 'U15 USB power switch', 'VBUS for the USB 3.0 Type-C\nhost port (J15)\nlimit about 1.7 A', 'part'),
        (218, 'U12 HDMI power switch', '5 V for the HDMI connector (J22)\nlimit 500 mA', 'part'),
        (284, 'U8 buck converter', '3.3 V for the M.2 SSD socket (J4)\nnet "M2_3v3"', 'part'),
        (350, 'U20 linear regulator', '3.3 V for the USB hub, always on\nnet "HUB_3V3"', 'part'),
    ]
    for y, t, sub, kind in rows:
        d.box(520, y, 230, 58, t, sub, kind)
        d.line([(x5, 188), (x5, y + 29), (520, y + 29)], power=True)
    d.text(766, 196, 'also direct from the 5.2 V rail:', anchor='start', size=10)
    d.text(766, 209, 'HAT header (J8 pins 2 and 4), compute module fan (J14),', anchor='start', size=10)
    d.text(766, 222, 'status LED (U9), Type-C controller for J15 (U21)', anchor='start', size=10)

    # second level
    d.box(840, 4, 330, 90, 'CM5 regulators (outputs)',
          '3.3 V, 600 mA: HAT header (J8 pins 1 and 17),\nQwiic (J16), camera and display connector (J5),\n'
          'fan controller (U10), Ethernet LEDs, microSD switch (U18)\n'
          '1.8 V, 600 mA: hub clock (Y1), enable for U13', 'rail')
    d.line([(750, 49), (840, 49)], power=True)

    d.box(840, 342, 330, 74, 'HUB_3V3 loads',
          'USB hub (U11), 1.2 V hub core regulator (U13),\nI/O expander (U17), hub reset supervisor (U19),\n'
          'power and activity LEDs', 'rail')
    d.line([(750, 379), (840, 379)], power=True)

    d.text(30, 600, 'There is no fuse, reverse-polarity protection, or surge clamp between the screw terminals and the two converters.',
           anchor='start', size=11.5, fill=INK)
    d.text(30, 618, 'Names in quotes are the net names in the schematic. Section 4 describes each connector.', anchor='start', size=10.5)
    d.save(out)


def miner_anatomy(out):
    """What is inside a miner, for the explanation pages."""
    d = Diagram(1120, 520, 'The parts of a Bitcoin miner and where the control board sits')
    d.s.append('<rect x="250" y="30" width="620" height="460" rx="14" fill="#fafbfc" stroke="#aab3bf" '
               'stroke-width="1.4" stroke-dasharray="6 5"/>')
    d.text(270, 56, 'One miner', size=13, anchor='start', fill=MUTED, weight='600')

    d.box(30, 60, 170, 64, 'Mining pool', 'sends work,\ncounts shares', 'ext')
    d.box(30, 206, 170, 64, 'You', 'web page, API,\nscreen, buttons', 'ext')
    d.box(30, 352, 170, 64, 'The room', 'thermostat, sensors,\nrelays', 'ext')

    d.box(300, 150, 230, 180, 'Control board', 'the computer in the miner\n\nruns the mining firmware\nwatches temperatures\nsets fan speeds', 'cm5')
    d.box(640, 70, 190, 60, 'Hashboards', 'the chips that do the hashing', 'part')
    d.box(640, 210, 190, 60, 'Fans', 'move the heat out', 'part')
    d.box(640, 400, 190, 60, 'Power supply', 'mains to low-voltage DC', 'part')

    d.line([(200, 92), (350, 92), (350, 150)], 'network', both=True, lx=275, ly=84)
    d.line([(200, 238), (300, 238)], both=True)
    d.line([(200, 384), (350, 384), (350, 330)], 'I2C, GPIO', both=True, lx=275, ly=376)
    d.line([(530, 190), (590, 190), (590, 100), (640, 100)], 'work and results', both=True, lx=598, ly=160, anchor='start')
    d.line([(530, 240), (640, 240)], 'speed, tacho', both=True, lx=585, ly=232)
    d.line([(800, 400), (800, 130)], power=True)
    d.text(808, 340, 'DC power', anchor='start', fill='#b4541a')
    d.line([(640, 430), (415, 430), (415, 330)], power=True)

    d.box(920, 70, 170, 60, 'Ember One', 'open hashboard', 'conn')
    d.box(920, 150, 170, 60, 'Libre Board', 'open control board', 'conn')
    d.box(920, 230, 170, 60, 'Mujina', 'open mining firmware', 'conn')
    d.box(920, 310, 170, 60, 'Hydrapool', 'open pool software', 'conn')
    d.text(1005, 52, 'The open stack', size=13, weight='600')
    d.save(out)


# ---------------------------------------------------------------- schematics

SHEETS = {
    'libreboard': 'schematic-1-top',
    'libreboard-CM5_HighSpeed': 'schematic-2-highspeed',
    'libreboard-CM5_GPIO ( Ethernet, GPIO, SDCARD)': 'schematic-3-gpio',
    'libreboard-PCIe-M2': 'schematic-4-m2',
}


def schematics(cli, sch, tmp):
    d = tmp / 'sch'
    d.mkdir()
    run([cli, 'sch', 'export', 'svg', '--no-background-color', '-o', str(d), str(sch)])
    for src, dst in SHEETS.items():
        svg = (d / f'{src}.svg').read_text()
        # white page, so the sheet reads in dark mode too
        svg = svg.replace('<title>', '<rect width="100%" height="100%" fill="#ffffff"/>\n<title>', 1)
        (OUT / f'{dst}.svg').write_text(svg)
    run([cli, 'sch', 'export', 'pdf', '-o', str(OUT / 'libreboard-schematic.pdf'), str(sch)])


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--hw', required=True, help='checkout of 256foundation/libreboard')
    ap.add_argument('--only', nargs='*', default=[], help='renders, map, mechanical, diagrams, schematics')
    a = ap.parse_args()
    hw = Path(a.hw).resolve()
    pcb, sch = hw / 'libreboard.kicad_pcb', hw / 'libreboard.kicad_sch'
    cli, kpy = find_kicad()
    OUT.mkdir(parents=True, exist_ok=True)
    want = lambda k: not a.only or k in a.only

    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        geo_py, geo_json = tmp / 'geo.py', tmp / 'geo.json'
        geo_py.write_text(GEO_SNIPPET)
        run([kpy, str(geo_py), str(pcb), str(geo_json)])
        board = Board(json.loads(geo_json.read_text()))
        print(f'board {board.w} x {board.h} mm, corner radius {board.r}')

        if want('renders') or want('map'):
            png = renders(cli, pcb, tmp)
            if want('renders'):
                save_webp(crop_alpha(png['top']), OUT / 'board-top.webp', 1600)
                save_webp(crop_alpha(png['bottom']), OUT / 'board-bottom.webp', 1600)
                save_webp(crop_alpha(png['angle']), OUT / 'board-angle.webp', 1800)
            if want('map'):
                connector_map(board, png['top'], OUT / 'connector-map.svg')
        if want('mechanical'):
            info = mechanical(board, OUT / 'mechanical.svg')
            print('corner holes x', info['corner_x'], 'y', info['corner_y'])
            print('HAT holes', [round(v, 2) for v in info['hat']])
            print('M.2 holes', [(round(h['x'], 2), round(h['y'], 2), h['d']) for h in info['m2']])
            for ref in EDGE_TOP + EDGE_BOTTOM + EDGE_LEFT + EDGE_RIGHT + ['J8', 'J2', 'J16', 'BT1', 'J51', 'J52', 'J53', 'J54']:
                f = board.fp[ref]
                print(f'  {ref:8} centre {f["cx"]:7.2f} {f["cy"]:7.2f}')
        if want('diagrams'):
            block_diagram(OUT / 'block-diagram.svg')
            power_tree(OUT / 'power-tree.svg')
            miner_anatomy(SITE / 'public' / 'miner-anatomy.svg')
        if want('schematics'):
            schematics(cli, sch, tmp)
    rev = run(['git', '-C', str(hw), 'log', '-1', '--format=%h %ad', '--date=short']).strip()
    print('figures from hardware commit', rev)


if __name__ == '__main__':
    main()
