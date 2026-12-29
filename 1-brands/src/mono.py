"""An original monoline capital alphabet (drawn here, not traced from any font).
Each glyph is strokes on a 10-unit cap-height grid, y down. Rendered as stroked paths:
thin = neon tube, thick with round caps = 1970s rounded lettering."""
import math

G = {
    'A': (8, 'M0 10 L4 0 L8 10 M1.6 6 L6.4 6'),
    'B': (7, 'M0 5 L4 5 A4 2.5 2.5 2.5 90 -90 L0 0 L0 10 L4.3 10 A4.3 7.5 2.7 2.5 90 -90 L4 5'),
    'C': (8.6, 'A5 5 5 5 -42 -318'),
    'D': (8, 'M0 0 L0 10 L3 10 A3 5 5 5 90 -90 L0 0'),
    'E': (6.8, 'M6.8 0 L0 0 L0 10 L6.8 10 M0 5 L5.4 5'),
    'F': (6.5, 'M6.5 0 L0 0 L0 10 M0 5 L5.2 5'),
    'G': (9.6, 'A5 5 5 5 -45 -360 L5.6 5'),
    'H': (8, 'M0 0 L0 10 M8 0 L8 10 M0 5 L8 5'),
    'I': (0, 'M0 0 L0 10'),
    'J': (6, 'M6 0 L6 7 A3 7 3 3 0 180'),
    'K': (7.4, 'M0 0 L0 10 M7 0 L0 6.2 M2.6 4.1 L7.4 10'),
    'L': (6, 'M0 0 L0 10 L6 10'),
    'M': (10, 'M0 10 L0 0 L5 7.5 L10 0 L10 10'),
    'N': (8, 'M0 10 L0 0 L8 10 L8 0'),
    'O': (10, 'A5 5 5 5 0 360'),
    'P': (7, 'M0 10 L0 0 L4 0 A4 2.75 3 2.75 -90 90 L0 5.5'),
    'Q': (10, 'A5 5 5 5 0 360 M6.2 6.8 L10 10.6'),
    'R': (7.2, 'M0 10 L0 0 L4 0 A4 2.75 3 2.75 -90 90 L0 5.5 M3.6 5.5 L7.2 10'),
    'S': (7.2, 'A3.6 2.6 3.4 2.6 -15 -270 A3.6 7.4 3.6 2.6 -90 165'),
    'T': (8, 'M0 0 L8 0 M4 0 L4 10'),
    'U': (8, 'M0 0 L0 6 A4 6 4 4 180 0 L8 0'),
    'V': (8, 'M0 0 L4 10 L8 0'),
    'W': (11, 'M0 0 L2.8 10 L5.5 2.2 L8.2 10 L11 0'),
    'X': (8, 'M0 0 L8 10 M8 0 L0 10'),
    'Y': (8, 'M0 0 L4 5 L8 0 M4 5 L4 10'),
    'Z': (8, 'M0 0 L8 0 L0 10 L8 10'),
    '0': (7, 'A3.5 5 3.5 5 0 360'),
    '1': (3, 'M0 2 L3 0 L3 10'),
    '2': (7, 'A3.5 3.3 3.5 3.3 -170 25 L0 10 L7 10'),
    '3': (6.8, 'M0.4 0 L6.4 0 L3 3.9 A3.4 7 3.4 3 -95 150'),
    '4': (7.4, 'M5.6 10 L5.6 0 L0 7 L7.4 7'),
    '5': (7, 'M6.6 0 L1.1 0 L0.6 4.6 A3.6 6.7 3.4 3.3 -135 150'),
    '6': (7, 'M5.6 0.3 L1 5.6 A3.5 6.7 3.4 3.3 180 540'),
    '7': (7, 'M0 0 L7 0 L2.5 10'),
    '8': (7, 'A3.5 2.6 2.9 2.6 90 450 A3.5 7.3 3.4 2.7 -90 270'),
    '9': (7, 'A3.5 3.3 3.4 3.3 0 360 M6.9 3.6 L2.2 10'),
    '.': (0, 'M0 10 L0 9.95'),
    ',': (0.6, 'M0.6 9.6 L0 11.4'),
    '-': (4, 'M0 5.6 L4 5.6'),
    "'": (0, 'M0 0 L0 3'),
    '!': (0, 'M0 0 L0 6.6 M0 10 L0 9.95'),
    '&': (8, 'M8 10 L1.4 3.8 A3.3 2.4 2 2.1 150 -150 L4.6 3.6 L0.8 6.8 A3.4 7.7 2.6 2.3 180 90 A3.2 6 4.5 4 90 -10'),
    '/': (5, 'M0 10 L5 0'),
    '+': (6, 'M0 5 L6 5 M3 2 L3 8'),
    '$': (7.2, 'A3.6 2.9 3.4 2.3 -15 -270 A3.6 7.1 3.6 2.3 -90 165 M3.6 -1 L3.6 11'),
    '%': (8, 'M0 10 L8 0 M1.6 0.4 L1.6 2.8 M6.4 7.2 L6.4 9.6'),
    '#': (8, 'M2.6 0 L1.4 10 M6.6 0 L5.4 10 M0 3.4 L8 3.4 M0 6.6 L8 6.6'),
    ':': (0, 'M0 3.4 L0 3.35 M0 10 L0 9.95'),
}


def _parse(src):
    """returns list of polylines (lists of (x, y))"""
    toks = src.replace('M', ' M ').replace('L', ' L ').replace('A', ' A ').split()
    lines = []
    cur = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == 'M':
            cur = [(float(toks[i + 1]), float(toks[i + 2]))]
            lines.append(cur)
            i += 3
        elif t == 'L':
            cur.append((float(toks[i + 1]), float(toks[i + 2])))
            i += 3
        elif t == 'A':
            cx, cy, rx, ry, a0, a1 = [float(v) for v in toks[i + 1:i + 7]]
            n = max(6, int(abs(a1 - a0) / 9))
            pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                    cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
            if cur is None:
                cur = pts
                lines.append(cur)
            else:
                cur.extend(pts)
            i += 7
        else:
            i += 1
    return lines


_cache = {}


def glyph(ch):
    if ch not in _cache:
        if ch == ' ':
            _cache[ch] = (3.2, [])
        else:
            w, s = G.get(ch, G.get(ch.upper(), (6, 'M0 0 L6 0 L6 10 L0 10 L0 0')))
            _cache[ch] = (w, _parse(s))
    return _cache[ch]


def width(text, size, track=None, sw=None):
    k = size / 10.0
    sw = size * 0.14 if sw is None else sw
    gap = (track if track is not None else 0) + sw * 0.75 + 2.0 * k
    w = sum(glyph(c)[0] * k for c in text) + gap * (len(text) - 1)
    return w


def mono_d(text, size, x, y, anchor='middle', track=0, sw=None, skew=0.0, sx=1.0, maxw=None):
    """path data (open polylines) for text with cap height `size`, baseline y. Stroke it with width sw."""
    k = size / 10.0
    sw = size * 0.14 if sw is None else sw
    gap = track + sw * 0.75 + 2.0 * k
    w = sum(glyph(c)[0] * k * sx for c in text) + gap * (len(text) - 1)
    if maxw and w > maxw:
        f = maxw / w
        sx *= f
        gap *= f
        w = maxw
    x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
    out = []
    pen = x0
    top = y - size
    for c in text:
        gw, lines = glyph(c)
        for ln in lines:
            pts = [(pen + px * k * sx + (10 - py) * k * skew, top + py * k) for px, py in ln]
            out.append('M' + 'L'.join('%.1f %.1f' % p for p in pts))
        pen += gw * k * sx + gap
    return ''.join(out).replace('.0 ', ' ').replace('.0L', 'L').replace('.0M', 'M')
