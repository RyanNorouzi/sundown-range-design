"""A tiny original single-stroke font (no outside font files).

Glyphs live on a 4 x 6 grid (x right, y down). Each glyph is a list of
polylines. layout() turns text into pixel-space polylines with optional
slant, jitter, Chaikin smoothing and per-letter bounce, so the same skeleton
serves hand tags, bubble letters, stencils and clean sticker type."""
import numpy as np

G = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.8, 3.8), (3.2, 3.8)]],
    "B": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)], [(3, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6), (2.5, 6), (4, 4.5), (4, 1.5), (2.5, 0), (0, 0)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3.5), (2.2, 3.5)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(1, 0), (3, 0)], [(1, 6), (3, 6)]],
    "J": [[(4, 0), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3.6)], [(1.4, 2.6), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3.5), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)]],
    "Q": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)], [(2.6, 4.6), (4.2, 6.4)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    "S": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 2.5), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)], [(3.6, 1.2), (0.4, 4.8)]],
    "1": [[(0.8, 1.2), (2, 0), (2, 6)], [(0.8, 6), (3.2, 6)]],
    "2": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2.2), (0, 6), (4, 6)]],
    "3": [[(0, 0.6), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1.5, 3)], [(3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5.4)]],
    "4": [[(3, 6), (3, 0), (0, 4), (4, 4)]],
    "5": [[(4, 0), (0.4, 0), (0, 2.8), (3, 2.6), (4, 3.6), (4, 5), (3, 6), (0.6, 6), (0, 5.4)]],
    "6": [[(3.6, 0), (1.5, 0), (0, 2), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3.8), (3, 3), (0.2, 3.2)]],
    "7": [[(0, 0), (4, 0), (1.4, 6)]],
    "8": [[(1, 3), (0, 2), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 4), (0, 5), (1, 6), (3, 6),
           (4, 5), (4, 4), (3, 3)]],
    "9": [[(3.8, 2.8), (1, 3), (0, 2), (0, 1), (1, 0), (3, 0), (4, 1), (4, 4), (2.5, 6), (0.4, 6)]],
    "!": [[(2, 0), (2, 4.2)], [(2, 5.6), (2, 6)]],
    "?": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (2, 3.4), (2, 4.4)], [(2, 5.6), (2, 6)]],
    "-": [[(0.6, 3.2), (3.4, 3.2)]],
    ".": [[(2, 5.6), (2, 6)]],
    "'": [[(2, 0), (1.6, 1.6)]],
    "&": [[(4, 6), (0.6, 2.2), (0.6, 0.9), (1.5, 0), (2.5, 0), (3.1, 0.9), (2.9, 1.9), (0, 4.2), (0, 5.2), (1, 6),
           (2.6, 6), (4, 4)]],
    "*": [[(2, 1), (2, 5)], [(0.3, 2), (3.7, 4)], [(3.7, 2), (0.3, 4)]],
    "+": [[(2, 1.5), (2, 4.5)], [(0.5, 3), (3.5, 3)]],
    "/": [[(4, 0), (0, 6)]],
    "#": [[(1.4, 0.5), (1, 5.5)], [(3, 0.5), (2.6, 5.5)], [(0, 2), (4, 2)], [(0, 4), (4, 4)]],
    " ": [],
}


def chaikin(pts, it=2):
    p = np.asarray(pts, np.float64)
    if len(p) < 3:
        return p
    closed = np.allclose(p[0], p[-1])
    for _ in range(it):
        q = []
        rng = range(len(p) - 1)
        if not closed:
            q.append(p[0])
        for i in rng:
            a, b = p[i], p[i + 1]
            q.append(0.75 * a + 0.25 * b)
            q.append(0.25 * a + 0.75 * b)
        if closed:
            q.append(q[0])
        else:
            q.append(p[-1])
        p = np.asarray(q)
    return p


def layout(text, x, y, h, *, spacing=1.25, slant=0.0, jitter=0.0, smooth=0, bounce=0.0, rot=0.0,
           widths=None, seed=0, squash=1.0):
    """Return list of polylines (Nx2 float arrays) in pixel coords.
    h: cap height in px; x, y: top-left of the first letter."""
    r = np.random.default_rng(seed)
    u = h / 6.0
    out = []
    cx = x
    for i, ch in enumerate(text.upper()):
        g = G.get(ch, G["?"])
        wmul = (widths[i] if widths else 1.0) * squash
        by = (r.random() - 0.5) * 2 * bounce * h
        lr = (r.random() - 0.5) * 2 * rot
        for stroke in g:
            p = np.array(stroke, np.float64)
            p[:, 0] = p[:, 0] * wmul
            if jitter:
                p = p + r.normal(0, jitter, p.shape)
            # per-letter rotation about letter centre
            if lr:
                c = np.array([2 * wmul, 3])
                ca, sa = np.cos(lr), np.sin(lr)
                d = p - c
                p = c + np.stack([d[:, 0] * ca - d[:, 1] * sa, d[:, 0] * sa + d[:, 1] * ca], 1)
            if smooth:
                p = chaikin(p, smooth)
            px = cx + (p[:, 0] + (6 - p[:, 1]) * slant) * u
            py = y + by + p[:, 1] * u
            out.append(np.stack([px, py], 1))
        cx += (4 * wmul + (spacing - 1) * 4 + 1.0) * u if ch != " " else 3.0 * u
    return out


def text_width(text, h, spacing=1.25, widths=None, squash=1.0):
    u = h / 6.0
    w = 0
    for i, ch in enumerate(text.upper()):
        wmul = (widths[i] if widths else 1.0) * squash
        w += (4 * wmul + (spacing - 1) * 4 + 1.0) * u if ch != " " else 3.0 * u
    return w - ((spacing - 1) * 4 + 1.0) * u


def draw_polylines(d, lines, width, fill, scale=1.0, ox=0.0, oy=0.0):
    """Round-capped thick polylines with PIL ImageDraw."""
    rad = width / 2.0
    for p in lines:
        pts = [((a + ox) * scale, (b + oy) * scale) for a, b in p]
        if len(pts) >= 2:
            d.line(pts, fill=fill, width=max(1, int(round(width * scale))), joint="curve")
        for (a, b) in pts:
            d.ellipse([a - rad * scale, b - rad * scale, a + rad * scale, b + rad * scale], fill=fill)
