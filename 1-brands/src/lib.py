"""Shared building blocks for the brand pieces."""
import math
import random
from svg import *
import mono

SIGN_W, SIGN_H = 600, 90      # 6 x 0.9 m, units are centimetres
VAN_W, VAN_H = 700, 240       # 7 x 2.4 m


def uid(doc, base='p'):
    doc._ids[base] = doc._ids.get(base, 0) + 1
    return '%s%d' % (base, doc._ids[base])


def fx(doc, s, font, size, x, y, fill='#000', anchor='middle', track=0, sx=1, skew=0, maxw=None, arc=None,
       shadow=None, outline=None, extrude=None, inline=None, mono_sw=None, opacity=None):
    """lettering with effects, defined once and reused with <use>.
    font: one of ttf names, or 'mono' (stroked monoline alphabet).
    shadow=(dx, dy, colour[, opacity]); outline=(width, colour) drawn behind; extrude=(dx, dy, steps, colour);
    inline=(width, colour): a thin stroke on top (for 'inline' lettering)."""
    out = []
    if font == 'mono':
        sw = mono_sw or size * 0.14
        d = mono.mono_d(s, size, x, y, anchor, track, sw, skew, sx, maxw)
        id_ = uid(doc, 't')
        doc.defn(P(d, fill=None, id=id_))
        base = dict(fill='none', stroke_linecap='round', stroke_linejoin='round')
        if extrude:
            dx, dy, n, c = extrude
            for i in range(n, 0, -1):
                out.append(Use(id_, dx * i / n, dy * i / n, stroke=c, stroke_width=sw, **base))
        if shadow:
            out.append(Use(id_, shadow[0], shadow[1], stroke=shadow[2], stroke_width=sw, opacity=shadow[3] if len(shadow) > 3 else None, **base))
        if outline:
            out.append(Use(id_, stroke=outline[1], stroke_width=sw + 2 * outline[0], **base))
        out.append(Use(id_, stroke=fill, stroke_width=sw, opacity=opacity, **base))
        if inline:
            out.append(Use(id_, stroke=inline[1], stroke_width=inline[0], **base))
        return G(*out) if len(out) > 1 else out[0]
    tg = T(s, font, size, x, y, fill=None, anchor=anchor, track=track, sx=sx, skew=skew, maxw=maxw, arc=arc)
    k = size / 100.0   # glyphs are drawn at cap height 100, so strokes inside them are scaled by k
    if not (shadow or outline or extrude or inline):
        tg.a['fill'] = fill
        if opacity is not None:
            tg.a['opacity'] = opacity
        return tg
    id_ = uid(doc, 't')
    tg.a['id'] = id_
    doc.defn(tg)
    if extrude:
        dx, dy, n, c = extrude
        for i in range(n, 0, -1):
            out.append(Use(id_, dx * i / n, dy * i / n, fill=c, stroke=c, stroke_width=round(0.6 / k, 2)))
    if shadow:
        out.append(Use(id_, shadow[0], shadow[1], fill=shadow[2], opacity=shadow[3] if len(shadow) > 3 else None))
    if outline:
        out.append(Use(id_, fill=outline[1], stroke=outline[1], stroke_width=round(outline[0] * 2 / k, 2), stroke_linejoin='round'))
    out.append(Use(id_, fill=fill, opacity=opacity))
    if inline:
        out.append(Use(id_, fill='none', stroke=inline[1], stroke_width=round(inline[0] / k, 2)))
    return G(*out)


def width_of(s, font, size, track=0, sx=1, mono_sw=None):
    if font == 'mono':
        return mono.width(s, size, track, mono_sw)
    return ttf.measure(s, font, size, track, sx)


def mark(doc, brand, x, y, size, **a):
    """place the brand's logo mark (drawn in a 100 x 100 box centred on 0,0) at x, y with the given size"""
    if 'mk' not in doc._ids:
        doc._ids['mk'] = 1
        g = brand.mark(doc)
        g.a['id'] = 'mk'
        doc.defn(g)
    return Use('mk', transform='translate(%s %s) scale(%s)' % (f1(x), f1(y), '%.4f' % (size / 100)), **a)


def chains(x1, x2, y_top, y_board, col='#3a3a3a'):
    """two short chains (oval links) from a bracket at y_top down to the board"""
    out = []
    for x in (x1, x2):
        n = max(2, int((y_board - y_top) / 3.2))
        for i in range(n):
            y = y_top + (y_board - y_top) * (i + 0.5) / n
            if i % 2 == 0:
                out.append(E(x, y, 0.9, 1.9, fill='none', stroke=col, stroke_width=0.7))
            else:
                out.append(line(x, y - 1.6, x, y + 1.6, stroke=col, w=1.0))
        out.append(C(x, y_board + 0.4, 0.9, fill='none', stroke=col, stroke_width=0.6))
    return out


def board_d(shape, x, y, w, h):
    if shape == 'rect':
        return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    if shape == 'round':
        return rrect_d(x, y, w, h, min(w, h) * 0.12)
    if shape == 'oval':
        return circ_d(x + w / 2, y + h / 2, w / 2, h / 2)
    if shape == 'shield':
        return ('M%s %s' % (f1(x), f1(y)) + 'L%s %s' % (f1(x + w), f1(y)) + 'L%s %s' % (f1(x + w), f1(y + h * 0.55))
                + 'C%s %s %s %s %s %s' % (f1(x + w), f1(y + h * 0.8), f1(x + w * 0.7), f1(y + h * 0.9), f1(x + w / 2), f1(y + h))
                + 'C%s %s %s %s %s %s' % (f1(x + w * 0.3), f1(y + h * 0.9), f1(x), f1(y + h * 0.8), f1(x), f1(y + h * 0.55)) + 'Z')
    if shape == 'arch':
        r = w / 2
        return ('M%s %s' % (f1(x), f1(y + h)) + 'L%s %s' % (f1(x), f1(y + r * 0.7))
                + arc_c(x + w / 2, y + r * 0.7, w / 2, r * 0.7, 180, 360, False) + 'L%s %s' % (f1(x + w), f1(y + h)) + 'Z')
    if shape == 'diamond':
        return poly([(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)])
    if shape == 'octagon':
        c = min(w, h) * 0.28
        return poly([(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c), (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)])
    if shape == 'notch':  # classic cut-corner enamel plate
        c = min(w, h) * 0.1
        return ('M%s %s' % (f1(x + c), f1(y)) + 'L%s %s' % (f1(x + w - c), f1(y)) + arc_c(x + w, y, c, c, 180, 90, False)
                + 'L%s %s' % (f1(x + w), f1(y + h - c)) + arc_c(x + w, y + h, c, c, 270, 180, False)
                + 'L%s %s' % (f1(x + c), f1(y + h)) + arc_c(x, y + h, c, c, 0, -90, False)
                + 'L%s %s' % (f1(x), f1(y + c)) + arc_c(x, y, c, c, 90, 0, False) + 'Z')
    raise ValueError(shape)


def hanging(doc, shape, w, h, fill, edge=None, edge_w=2.0, chain_col='#2f2f2f', top=14, wood=None):
    """board hanging from two chains; returns (elements, (x, y, w, h) of the board). Canvas is (w + 8) x (h + top + 4)."""
    x, y = 4, top
    d = board_d(shape, x, y, w, h)
    out = []
    out += chains(x + w * 0.2, x + w * 0.8, 1, y + (h * 0.04 if shape not in ('oval', 'diamond', 'arch') else h * 0.12))
    out.append(P(d, fill='#000', opacity=0.25, transform='translate(0.8 1.2)'))
    out.append(P(d, fill=fill))
    if wood:
        out.append(woodgrain(x, y, w, h, wood[0], wood[1], clip=None))
    if edge:
        out.append(P(d, fill='none', stroke=edge, stroke_width=edge_w))
    return out, (x, y, w, h)


def woodgrain(x, y, w, h, col, seed, clip=None, step=3.2, op=0.35):
    rnd = random.Random(seed)
    g = G(opacity=op)
    yy = y + 1
    while yy < y + h - 1:
        pts = []
        amp = rnd.uniform(0.2, 0.8)
        ph = rnd.uniform(0, 6)
        for i in range(25):
            xx = x + w * i / 24
            pts.append((xx, yy + amp * math.sin(ph + i * 0.7) + (1.2 * math.sin(i * 0.3 + ph) if rnd.random() < 0.1 else 0)))
        g.add(P(poly(pts, False), fill='none', stroke=col, stroke_width=rnd.uniform(0.25, 0.6)))
        yy += rnd.uniform(step * 0.6, step * 1.4)
    return g


def planks(x, y, w, h, n, col, gap_col):
    out = []
    for i in range(1, n):
        yy = y + h * i / n
        out.append(line(x, yy, x + w, yy, stroke=gap_col, w=0.8))
    return out


def seams(w, h, every=118, col='#000', op=0.12, top=0, bottom=None):
    out = []
    x = every
    while x < w - 10:
        out.append(line(x, top, x, h if bottom is None else bottom, stroke=col, w=0.6, opacity=op))
        x += every
    return out


def chevron_tape(x, y, w, h, c1='#d62b2b', c2='#ffffff', step=14):
    """rear-marking / conspicuity tape: alternating blocks"""
    out = [R(x, y, w, h, fill=c2)]
    i = 0
    xx = x
    while xx < x + w:
        if i % 2 == 0:
            out.append(R(xx, y, min(step, x + w - xx), h, fill=c1))
        xx += step
        i += 1
    return out


def fleet_plate(x, y, txt, fg='#222', size=4.2, anchor='start', font='arial-b'):
    return T(txt, font, size, x, y, fill=fg, anchor=anchor)


def rub_strip(w, y, h=6, col='#1e1e1e'):
    return [R(0, y, w, h, fill=col), R(0, y, w, 0.8, fill='#ffffff', opacity=0.12)]


def stripe_set(x0, x1, y, hs, cols, gap=0):
    out = []
    yy = y
    for hh, c in zip(hs, cols):
        out.append(R(x0, yy, x1 - x0, hh, fill=c))
        yy += hh + gap
    return out


def starburst(cx, cy, r1, r2, n=8, fill='#fff', rot=0, **a):
    return P(poly(star_pts(cx, cy, n, r1, r2, rot)), fill=fill, **a)


def sparkle(cx, cy, r, fill='#fff', **a):
    """four-point googie sparkle"""
    k = r * 0.18
    return P(poly([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)]), fill=fill, **a)


def metal(doc, base, light, dark, vertical=True):
    """a brushed/polished metal gradient, returns url"""
    id_ = uid(doc, 'm')
    doc.defn(lin(id_, [(0, light), (0.45, base), (0.55, dark), (1, light)], 0, 0, 0 if not vertical else 0, 1 if vertical else 0))
    return 'url(#%s)' % id_


def grad(doc, stops, x1=0, y1=0, x2=0, y2=1):
    id_ = uid(doc, 'g')
    doc.defn(lin(id_, stops, x1, y1, x2, y2))
    return 'url(#%s)' % id_


def rgrad(doc, stops, cx=0.5, cy=0.5, r=0.5):
    id_ = uid(doc, 'r')
    doc.defn(rad(id_, stops, cx, cy, r))
    return 'url(#%s)' % id_


def screws(pts, r=1.0, fill='#8a8a8a'):
    out = []
    for x, y in pts:
        out.append(C(x, y, r, fill=fill))
        out.append(line(x - r * 0.6, y - r * 0.3, x + r * 0.6, y + r * 0.3, stroke='#333', w=r * 0.3))
    return out


def corner_screws(x, y, w, h, inset=3, r=1.0, fill='#8a8a8a'):
    return screws([(x + inset, y + inset), (x + w - inset, y + inset), (x + inset, y + h - inset), (x + w - inset, y + h - inset)], r, fill)


def neon_use(doc, d, color, w=2.0, core='#ffffff', glow=True):
    """neon tubes along path data d, defined once and reused (keeps files small)"""
    id_ = uid(doc, 'n')
    doc.defn(P(d, fill=None, id=id_))
    b = dict(fill='none', stroke_linecap='round', stroke_linejoin='round')
    out = []
    if glow:
        out.append(Use(id_, stroke=color, stroke_width=w * 4.5, opacity=0.13, **b))
        out.append(Use(id_, stroke=color, stroke_width=w * 2.4, opacity=0.3, **b))
    out.append(Use(id_, stroke=color, stroke_width=w, **b))
    out.append(Use(id_, stroke=core, stroke_width=w * 0.32, opacity=0.8, **b))
    return G(*out)


def neon_text(doc, s, size, x, y, color, w=None, anchor='middle', track=0, skew=0, maxw=None, core='#ffffff', font='mono'):
    if font == 'mono':
        d = mono.mono_d(s, size, x, y, anchor, track, w or size * 0.1, skew, 1, maxw)
    else:
        d = ttf.text_d(s, font, size, x, y, anchor, track, 1, skew, maxw)
    return neon_use(doc, d, color, w or size * 0.1, core)


class Brand:
    id = name = kind = where = era = notes = ''
    c1 = c2 = acc = '#000'
    wear = 0
    logo_box = (100, 100)
    hang_box = (60, 60)          # canvas size for the hanging sign
    hang_real = (0.6, 0.6)

    def mark(self, doc):
        raise NotImplementedError

    def logo(self, doc):
        w, h = self.logo_box
        doc.add(mark(doc, self, w / 2, h / 2, min(w, h)))

    def sign(self, doc):
        raise NotImplementedError

    def hang(self, doc):
        raise NotImplementedError

    def van(self, doc):
        raise NotImplementedError
