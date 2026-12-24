"""Small block-diagram drawing kit. Writes SVG with no dependencies except Pillow (text measuring).

Rules follow the figures in Harris & Harris, Digital Design and Computer Architecture:
heavy lines are buses with a slash and a wire or bit count, thin lines are single wires, blue is control,
a triangle marks a clock input, a trapezoid is a multiplexer, a dot joins lines, a crossing without a dot does not.
"""
import os
from html import escape
from PIL import ImageFont

FONT = "Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
INK = '#14181f'
# kind: fill, border
KINDS = {
    'sensor': ('#c9f2e6', '#0b7a5e'), 'compute': ('#d3e2ff', '#1d4fb8'), 'memory': ('#e6daff', '#6a3cc4'),
    'power': ('#ffd9cf', '#c23b1c'), 'radio': ('#c8efff', '#0a6f96'), 'app': ('#ffd6e8', '#b82068'),
    'io': ('#ffefb8', '#8f6a00'), 'world': ('#e4e6ea', '#4c5460'),
}
# link: colour, width, dash
LINKS = {
    'bus': (INK, 5.5, None), 'wire': (INK, 2, None), 'control': ('#1550e0', 2.2, None),
    'power': ('#d23a16', 4, None), 'radio': ('#0a86b5', 3.2, '3 7'), 'world': ('#6b7380', 2.4, '9 6'),
}
_cands = [('/usr/share/fonts/opentype/inter/Inter-%s.otf', 'Bold', 'Medium'),
          ('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf', 'Bold', 'Regular')]
_cache = {}


def tw(s, size, bold=False):
    """Widest text width over the fonts a viewer may fall back to."""
    w = 0
    for pat, b, r in _cands:
        p = pat % (b if bold else r)
        if not os.path.exists(p):
            continue
        f = _cache.setdefault((p, size), ImageFont.truetype(p, size))
        w = max(w, f.getlength(s))
    return w or len(s) * size * .58


class Block:
    def __init__(s, x, y, w, h, title):
        s.x, s.y, s.w, s.h, s.title = x, y, w, h, title

    def l(s, f=.5): return (s.x, s.y + s.h * f)
    def r(s, f=.5): return (s.x + s.w, s.y + s.h * f)
    def t(s, f=.5): return (s.x + s.w * f, s.y)
    def b(s, f=.5): return (s.x + s.w * f, s.y + s.h)
    def box(s): return (s.x, s.y, s.x + s.w, s.y + s.h)


class Diagram:
    def __init__(s, name, w, h, alt):
        s.name, s.w, s.h, s.alt = name, w, h, alt
        s.back, s.lines, s.front = [], [], []
        s.blocks, s.segs, s.labels, s.warn = [], [], [], []

    # ---- text
    def text(s, x, y, t, size=14, bold=False, color=INK, anchor='start', check=True, layer=None):
        """y is the vertical middle of the text."""
        w = tw(t, size, bold)
        x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
        (layer if layer is not None else s.front).append(
            f'<text x="{x:g}" y="{y + size * .355:.1f}" font-size="{size}" font-weight="{700 if bold else 500}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(t)}</text>')
        if check:
            s.labels.append((t, (x0, y - size * .5, x0 + w, y + size * .5)))
        return w

    # ---- blocks
    def block(s, x, y, w, h, title, sub='', kind='compute', clock=False, note=None, tsize=17):
        fill, edge = KINDS[kind]
        s.front.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{edge}" stroke-width="2.4"/>')
        rows = [(t, tsize, True, INK) for t in title.split('\n')] + [(t, 14, False, '#3a424e') for t in sub.split('\n') if t]
        tot = sum(r[1] * 1.28 for r in rows)
        cy = y + h / 2 - tot / 2 + (4 if clock else 0)
        for t, z, b, c in rows:
            cy += z * .64
            if tw(t, z, b) > w - 12: s.warn.append(f'text too wide in {title!r}: {t!r} {tw(t, z, b):.0f}>{w-12}')
            s.text(x + w / 2, cy, t, z, b, c, 'middle', check=False)
            cy += z * .64
        if tot > h - 8: s.warn.append(f'text too tall in {title!r}')
        if clock:
            cx = x + w * (.5 if clock is True else clock)
            s.front.append(f'<path d="M{cx-9} {y}L{cx} {y+13}L{cx+9} {y}" fill="none" stroke="{edge}" stroke-width="2"/>')
        b = Block(x, y, w, h, title.replace('\n', ' '))
        s.blocks.append(b)
        return b

    def mux(s, x, y, w, h, title, inputs, kind='compute', show=True):
        """Trapezoid; inputs listed top to bottom on the left, select enters from below."""
        fill, edge = KINDS[kind]
        k = 20
        s.front.append(f'<path d="M{x} {y}L{x+w} {y+k}V{y+h-k}L{x} {y+h}Z" fill="{fill}" stroke="{edge}" stroke-width="2.4" stroke-linejoin="round"/>')
        for i, t in enumerate(inputs):
            s.text(x + 9, y + h * (i + 1) / (len(inputs) + 1), t, 15, True, check=False)
        if show: s.text(x + w / 2 + 6, y + h / 2, title, 15, True, anchor='middle', check=False)
        b = Block(x, y, w, h, title)
        s.blocks.append(b)
        return b

    def bubble(s, cx, cy, rx, ry, title, sub, kind):
        fill, edge = KINDS[kind]
        s.front.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{edge}" stroke-width="2.4"/>')
        rows = [(title, 18, True, INK)] + [(t, 14, False, '#3a424e') for t in sub.split('\n')]
        yy = cy - sum(r[1] * 1.28 for r in rows) / 2
        for t, z, b, c in rows:
            yy += z * .64; s.text(cx, yy, t, z, b, c, 'middle', check=False); yy += z * .64
        k = .72  # the checks use a box that stays inside the ellipse
        s.blocks.append(Block(cx - rx * k, cy - ry * k, 2 * rx * k, 2 * ry * k, title))
        class E:  # points on the outline
            left = staticmethod(lambda y: (cx - rx * (1 - ((y - cy) / ry) ** 2) ** .5, y))
            right = staticmethod(lambda y: (cx + rx * (1 - ((y - cy) / ry) ** 2) ** .5, y))
            top = staticmethod(lambda x: (x, cy - ry * (1 - ((x - cx) / rx) ** 2) ** .5))
            bottom = staticmethod(lambda x: (x, cy + ry * (1 - ((x - cx) / rx) ** 2) ** .5))
        return E

    def group(s, x, y, w, h, title, sub=''):
        s.back.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#f5f6f8" stroke="#9aa2ad" stroke-width="1.6" stroke-dasharray="7 5"/>')
        a = s.text(x + 16, y + 20, title, 16, True)
        if sub: s.text(x + 16 + a + 10, y + 20, sub, 14, False, '#4c5460')

    # ---- links
    def link(s, pts, kind='wire', label='', at=None, n=None, slash=None, start=False, end=True, anchor='middle', size=14, into=False):
        """pts: corners. into: the line may touch a sloping edge inside a block's box. n: count written beside the slash. at: label position. slash: (x, y) or segment index."""
        col, sw, dash = LINKS[kind]
        pts = [tuple(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) > .01 and abs(a[1] - b[1]) > .01: s.warn.append(f'{label!r}: slanted segment {a}->{b}')
            s.segs.append((a, b, label, 'skip' if into else kind))
        AL, AW = {'bus': (17, 9), 'power': (15, 8)}.get(kind, (12, 6))

        def head(a, b):  # arrow at b, coming from a; returns the shortened end
            L = abs(b[0] - a[0]) + abs(b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            q = (b[0] - ux * AL, b[1] - uy * AL)
            s.lines.append(f'<path d="M{b[0]:g} {b[1]:g}L{q[0]-uy*AW:g} {q[1]+ux*AW:g}L{q[0]+uy*AW:g} {q[1]-ux*AW:g}Z" fill="{col}"/>')
            return (b[0] - ux * (AL - 2), b[1] - uy * (AL - 2))
        q = list(pts)
        if end: q[-1] = head(pts[-2], pts[-1])
        if start: q[0] = head(pts[1], pts[0])
        d = 'M' + 'L'.join(f'{x:g} {y:g}' for x, y in q)
        s.lines.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}" stroke-linecap="round"' if dash else '') + '/>')
        if n is not None:
            i = slash if isinstance(slash, int) else 0
            if isinstance(slash, tuple):  # find the segment the slash sits on
                i = next(j for j, (a, b) in enumerate(zip(pts, pts[1:])) if min(a[0], b[0]) - .6 <= slash[0] <= max(a[0], b[0]) + .6 and min(a[1], b[1]) - .6 <= slash[1] <= max(a[1], b[1]) + .6)
            a, b = pts[i], pts[i + 1]
            x, y = slash if isinstance(slash, tuple) else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            s.front.append(f'<path d="M{x-6} {y+11}L{x+6} {y-11}" stroke="{col}" stroke-width="2.4"/>')
            if a[1] == b[1]: s.text(x + 7, y + 17, str(n), 14, True, col, 'middle')
            else: s.text(x + 13, y + 2, str(n), 14, True, col)
        if label:
            if at is None:
                a, b = pts[0], pts[1]
                at = ((a[0] + b[0]) / 2, a[1] - 15)
            for i, t in enumerate(label.split('\n')):
                s.text(at[0], at[1] + i * size * 1.25, t, size, False, col if kind != 'world' else '#4c5460', anchor)

    def dot(s, x, y, kind='wire'):
        s.front.append(f'<circle cx="{x}" cy="{y}" r="{6 if kind in ("bus","power") else 4.5}" fill="{LINKS[kind][0]}"/>')

    def raw(s, svg): s.front.append(svg)

    # ---- checks
    def lint(s):
        out = list(s.warn)
        hit = lambda a, b, m=0: a[0] < b[2] - m and b[0] < a[2] - m and a[1] < b[3] - m and b[1] < a[3] - m
        B = [(b.title, b.box()) for b in s.blocks]
        for i, (t, b) in enumerate(B):
            for t2, b2 in B[i + 1:]:
                if hit(b, b2): out.append(f'blocks overlap: {t} / {t2}')
        S = [(l, k, (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))) for a, b, l, k in s.segs]
        for l, k, g in [q for q in S if q[1] != 'skip']:
            for t, b in B:
                if hit((g[0], g[1], g[2] + .1, g[3] + .1), b, 1.5): out.append(f'line {l!r} runs through block {t}')
        for i, (t, r) in enumerate(s.labels):
            if r[0] < 4 or r[1] < 2 or r[2] > s.w - 4 or r[3] > s.h - 2: out.append(f'label off canvas: {t}')
            for t2, b in B:
                if hit(r, b, 1): out.append(f'label {t!r} on block {t2}')
            for l, k, g in S:
                p = LINKS.get(k, (0, 2))[1] / 2 + 1
                if hit(r, (g[0] - p, g[1] - p, g[2] + p, g[3] + p)): out.append(f'label {t!r} on line {l!r}')
            for t2, r2 in s.labels[i + 1:]:
                if hit(r, r2): out.append(f'labels overlap: {t!r} / {t2!r}')
        return out

    def save(s, folder):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{escape(s.alt, True)}" font-family="{FONT}">'
               f'<title>{escape(s.alt)}</title><rect width="{s.w}" height="{s.h}" fill="#ffffff"/>' + '\n'.join(s.back + s.lines + s.front) + '</svg>\n')
        open(os.path.join(folder, s.name + '.svg'), 'w').write(svg)
        return s.lint()
