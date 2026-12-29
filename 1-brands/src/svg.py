"""Tiny SVG element tree. The same tree is serialised to SVG and drawn by raster.py for previews.
Only absolute M L Q C Z path commands are ever emitted (arcs are converted to cubics here)."""
import math
import random
import ttf


def f1(v):
    s = '%.1f' % v
    if s.endswith('.0'):
        s = s[:-2]
    return '0' if s == '-0' else s


class El:
    def __init__(self, tag, children=None, **a):
        self.tag = tag
        self.a = {}
        for k, v in a.items():
            if v is None:
                continue
            k = k.rstrip('_').replace('_', '-')
            if k == 'href':
                k = 'href'
            self.a[k] = v
        self.ch = [c for c in (children or []) if c is not None]

    def add(self, *c):
        for x in c:
            if x is None:
                continue
            if isinstance(x, (list, tuple)):
                self.add(*x)
            else:
                self.ch.append(x)
        return self

    def xml(self):
        at = ''.join(' %s="%s"' % (k, f1(v) if isinstance(v, float) else v) for k, v in self.a.items())
        if not self.ch:
            return '<%s%s/>' % (self.tag, at)
        return '<%s%s>%s</%s>' % (self.tag, at, ''.join(c.xml() for c in self.ch), self.tag)


# ---------- primitives ----------
def P(d, fill='#000', **a):
    return El('path', d=d, fill=fill, **a)


def R(x, y, w, h, fill='#000', rx=None, **a):
    return El('rect', x=float(x), y=float(y), width=float(w), height=float(h), fill=fill, rx=None if rx is None else float(rx), **a)


def C(cx, cy, r, fill='#000', **a):
    return El('circle', cx=float(cx), cy=float(cy), r=float(r), fill=fill, **a)


def E(cx, cy, rx, ry, fill='#000', **a):
    return El('ellipse', cx=float(cx), cy=float(cy), rx=float(rx), ry=float(ry), fill=fill, **a)


def G(*ch, **a):
    g = El('g', **a)
    g.add(*ch)
    return g


def Use(id_, x=0, y=0, **a):
    t = a.pop('transform', None)
    tr = 'translate(%s %s)' % (f1(x), f1(y)) if (x or y) else None
    if t:
        tr = (tr + ' ' if tr else '') + t
    return El('use', href='#' + id_, transform=tr, **a)


def line(x1, y1, x2, y2, stroke='#000', w=1, **a):
    return P('M%s %sL%s %s' % (f1(x1), f1(y1), f1(x2), f1(y2)), fill='none', stroke=stroke, stroke_width=w, **a)


# ---------- path data builders ----------
def poly(pts, close=True):
    s = 'M' + 'L'.join('%s %s' % (f1(x), f1(y)) for x, y in pts)
    return s + ('Z' if close else '')


def arc_pts(cx, cy, rx, ry, a0, a1, n=None):
    """points along an ellipse arc, angles in degrees, 0 = right, 90 = down"""
    if n is None:
        n = max(4, int(abs(a1 - a0) / 8))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def arc_c(cx, cy, rx, ry, a0, a1, move=True):
    """ellipse arc as cubic segments (absolute). Angles in degrees."""
    segs = max(1, int(math.ceil(abs(a1 - a0) / 90)))
    da = (a1 - a0) / segs
    out = []
    t0 = math.radians(a0)
    x0, y0 = cx + rx * math.cos(t0), cy + ry * math.sin(t0)
    if move:
        out.append('M%s %s' % (f1(x0), f1(y0)))
    for i in range(segs):
        ta = math.radians(a0 + da * i)
        tb = math.radians(a0 + da * (i + 1))
        k = 4 / 3 * math.tan((tb - ta) / 4)
        x1 = cx + rx * (math.cos(ta) - k * math.sin(ta)); y1 = cy + ry * (math.sin(ta) + k * math.cos(ta))
        x2 = cx + rx * (math.cos(tb) + k * math.sin(tb)); y2 = cy + ry * (math.sin(tb) - k * math.cos(tb))
        x3 = cx + rx * math.cos(tb); y3 = cy + ry * math.sin(tb)
        out.append('C%s %s %s %s %s %s' % tuple(f1(v) for v in (x1, y1, x2, y2, x3, y3)))
    return ''.join(out)


def circ_d(cx, cy, r, ry=None):
    return arc_c(cx, cy, r, ry or r, 0, 360) + 'Z'


def rrect_d(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    return ('M%s %s' % (f1(x + r), f1(y)) + 'L%s %s' % (f1(x + w - r), f1(y)) + arc_c(x + w - r, y + r, r, r, -90, 0, False)
            + 'L%s %s' % (f1(x + w), f1(y + h - r)) + arc_c(x + w - r, y + h - r, r, r, 0, 90, False)
            + 'L%s %s' % (f1(x + r), f1(y + h)) + arc_c(x + r, y + h - r, r, r, 90, 180, False)
            + 'L%s %s' % (f1(x), f1(y + r)) + arc_c(x + r, y + r, r, r, 180, 270, False) + 'Z')


def star_pts(cx, cy, n, r1, r2, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + 180 * i / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def wave_d(x0, x1, y, amp, period, close_to=None):
    """sine wave line from x0 to x1; if close_to is given, closes down to that y (filled band)"""
    pts = []
    n = max(8, int((x1 - x0) / period * 12))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((x, y + amp * math.sin((x - x0) / period * 2 * math.pi)))
    if close_to is not None:
        pts += [(x1, close_to), (x0, close_to)]
        return poly(pts)
    return poly(pts, False)


# ---------- text ----------
CUR_DOC = None   # set by build.py; when set, lettering reuses one path per glyph per file


def _m(v):
    s = '%.4g' % v
    if 'e' in s:
        s = '%.6f' % v
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    if s.startswith('0.'):
        s = s[1:]
    elif s.startswith('-0.'):
        s = '-' + s[2:]
    return s or '0'


def glyph_uses(doc, s, font, size, x, y, anchor='middle', track=0, sx=1, skew=0, maxw=None, arc=None):
    """list of <use> elements, one per glyph; glyph outlines live once in doc.defs at cap height 100"""
    f = ttf.font(font)
    w = ttf.measure(s, font, size, track, sx)
    if maxw and w > maxw:
        kq = maxw / w   # half the fit from a smaller size, half from condensing: less distortion
        size *= kq ** 0.5; sx *= kq ** 0.5; track *= kq; w = maxw
    x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
    sc = size / f.cap
    k = size / 100.0
    s100 = 100.0 / f.cap
    gl = doc._ids.setdefault('_glyphs', {})
    out = []
    pen = 0
    prev = None
    for ch in s:
        g = f.cmap.get(ord(ch), 0)
        if prev is not None:
            pen += f.kern.get((prev, g), 0) * sc * sx
        aw = f.adv(g) * sc * sx
        cons = f.contours(g)
        if cons:
            key = (font, g)
            if key not in gl:
                gid = 'g%s%d' % (''.join(c for c in font if c.isalpha())[:2], g)
                gl[key] = gid
                tf = lambda px, py: (px * s100, -py * s100)
                doc.defs.append(P(''.join(ttf.contour_d(c, tf, 0) for c in cons), fill=None, id=gid))
            gid = gl[key]
            ox = x0 + pen
            if arc:
                cx, cy, r = arc
                R_ = abs(r)
                b = (ox + aw / 2 - x) / R_
                ca, sa = math.cos(b), math.sin(b)
                if r > 0:
                    gx, gy = cx + R_ * sa, cy - R_ * ca
                else:
                    gx, gy = cx + R_ * sa, cy + R_ * ca
                    sa = -sa
                m = (ca * k * sx, sa * k * sx, -ca * k * skew - sa * k, -sa * k * skew + ca * k, gx - ca * aw / 2, gy - sa * aw / 2)
            else:
                m = (k * sx, 0, -k * skew, k, ox, y)
            out.append(El('use', href='#' + gid, transform='matrix(%s %s %s %s %s %s)' % (
                _m(m[0]), _m(m[1]), _m(m[2]), _m(m[3]), f1(m[4]), f1(m[5]))))
        pen += aw + track
        prev = g
    return out


def T(s, font, size, x, y, fill='#000', anchor='middle', track=0, sx=1, skew=0, maxw=None, arc=None, **a):
    """lettering converted to paths. size = cap height in drawing units."""
    if CUR_DOC is not None:
        return G(*glyph_uses(CUR_DOC, s, font, size, x, y, anchor, track, sx, skew, maxw, arc), fill=fill, **a)
    return P(ttf.text_d(s, font, size, x, y, anchor, track, sx, skew, maxw, arc), fill=fill, **a)


def tw(s, font, size, track=0, sx=1):
    return ttf.measure(s, font, size, track, sx)


# ---------- gradients ----------
def lin(id_, stops, x1=0, y1=0, x2=0, y2=1, user=False):
    g = El('linearGradient', id=id_, x1=float(x1), y1=float(y1), x2=float(x2), y2=float(y2),
           gradientUnits='userSpaceOnUse' if user else None)
    for st in stops:
        off, col = st[0], st[1]
        op = st[2] if len(st) > 2 else None
        g.add(El('stop', offset=float(off), stop_color=col, stop_opacity=op))
    return g


def rad(id_, stops, cx=0.5, cy=0.5, r=0.5):
    g = El('radialGradient', id=id_, cx=float(cx), cy=float(cy), r=float(r))
    for st in stops:
        g.add(El('stop', offset=float(st[0]), stop_color=st[1], stop_opacity=st[2] if len(st) > 2 else None))
    return g


# ---------- document ----------
class Doc:
    def __init__(self, w, h, title=''):
        self.w, self.h = w, h
        self.defs = []
        self.body = []
        self.title = title
        self._ids = {}

    def defn(self, el):
        self.defs.append(el)
        return el

    def path_def(self, id_, d, **a):
        """define a reusable path once (for extrudes, shadows, repeats)"""
        self.defs.append(P(d, id=id_, **a))
        return id_

    def add(self, *els):
        for e in els:
            if isinstance(e, (list, tuple)):
                self.add(*e)
            elif e is not None:
                self.body.append(e)
        return self

    def root(self):
        r = El('svg', xmlns='http://www.w3.org/2000/svg', viewBox='0 0 %s %s' % (f1(self.w), f1(self.h)),
               width=f1(self.w * 2) if self.w < 200 else f1(self.w), height=f1(self.h * 2) if self.w < 200 else f1(self.h))
        if self.title:
            r.add(El('title', [Raw(self.title)]))
        if self.defs:
            r.add(El('defs', self.defs))
        r.add(*self.body)
        return r

    def xml(self):
        return self.root().xml()


class Raw:
    def __init__(self, s):
        self.s = s.replace('&', '&amp;').replace('<', '&lt;')
        self.tag = '#text'
        self.a = {}
        self.ch = []

    def xml(self):
        return self.s


# ---------- wear (no filters: chips, rust runs, scratches, fade) ----------
def wear(w, h, level, seed, base='#000', rust='#7a4a26', chip='#d8d2c4', fade='#ffffff', scale=1.0):
    """returns a group of weathering marks for a w x h panel. level 0..3. Marks of one kind share one path."""
    if level <= 0:
        return None
    rnd = random.Random(seed)
    g = G()
    s = scale
    if level >= 2 and fade:
        g.add(R(0, 0, w, h, fill=fade, opacity=round(0.05 * level, 2)))
    chips = [[], [], []]
    for _ in range(int(5 * level * (w * h) ** 0.5 / 120)):
        cx, cy = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.uniform(0.4, 1.4 + level * 0.8) * s
        n = rnd.choice((5, 6, 7))
        pts = [(cx + r * rnd.uniform(0.45, 1.3) * math.cos(a), cy + r * rnd.uniform(0.45, 1.3) * math.sin(a))
               for a in [i * 2 * math.pi / n for i in range(n)]]
        chips[rnd.randrange(3)].append(poly(pts))
    for i, ch in enumerate(chips):
        if ch:
            g.add(P(''.join(ch), fill=chip, opacity=(0.4, 0.6, 0.85)[i]))
    if level >= 2:
        runs = []
        for _ in range(int(level * w / 120) + 1):
            x = rnd.uniform(0.03, 0.97) * w
            y = rnd.choice([rnd.uniform(0, h * 0.3), 0])
            L = rnd.uniform(0.15, 0.6) * h
            wd = rnd.uniform(0.6, 1.8) * s
            runs.append(poly([(x - wd, y), (x + wd, y), (x + wd * 0.3, y + L), (x - wd * 0.2, y + L * 0.9)]))
        g.add(P(''.join(runs), fill=rust, opacity=0.35))
    sc = []
    for _ in range(int(level * 3 * w / 200) + 1):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        L = rnd.uniform(4, 22) * s
        a = rnd.uniform(-0.4, 0.4)
        sc.append('M%s %sL%s %s' % (f1(x), f1(y), f1(x + L * math.cos(a)), f1(y + L * math.sin(a))))
    g.add(P(''.join(sc), fill='none', stroke=chip, stroke_width=round(0.35 * s, 2), opacity=0.5))
    return g


def rivets(x0, x1, y, n, r, fill='#999', hi='#ddd'):
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        out.append(C(x, y, r, fill=fill))
        out.append(C(x - r * 0.3, y - r * 0.3, r * 0.35, fill=hi, opacity=0.7))
    return out


def bulbs(x0, y0, x1, y1, n, r, on='#fff3c4', glow='#ffd36a'):
    """row of marquee light bulbs with a cheap glow (layered circles, no filters)"""
    out = []
    for i in range(n):
        t = i / max(1, n - 1)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        out.append(C(x, y, r * 2.0, fill=glow, opacity=0.18))
        out.append(C(x, y, r * 1.3, fill=glow, opacity=0.35))
        out.append(C(x, y, r, fill=on))
    return out


def neon(d, color, core='#fff', w=2.0):
    """a neon tube along path data d: layered strokes for glow, white-hot core"""
    return [P(d, fill='none', stroke=color, stroke_width=w * 4, stroke_opacity=0.15, stroke_linecap='round', stroke_linejoin='round'),
            P(d, fill='none', stroke=color, stroke_width=w * 2.2, stroke_opacity=0.35, stroke_linecap='round', stroke_linejoin='round'),
            P(d, fill='none', stroke=color, stroke_width=w, stroke_linecap='round', stroke_linejoin='round'),
            P(d, fill='none', stroke=core, stroke_width=w * 0.35, stroke_opacity=0.85, stroke_linecap='round', stroke_linejoin='round')]
