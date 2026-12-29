"""Minimal TrueType reader: turns text in the four allowed system fonts into SVG path data.
Reads glyf outlines only (no hinting), cmap format 4, hmtx, and the old 'kern' table if present.
The fonts are read from C:/Windows/Fonts at build time; no font file is copied or shipped."""
import struct

FONT_DIR = 'C:/Windows/Fonts/'
FILES = {
    'arial': 'arial.ttf', 'arial-b': 'arialbd.ttf', 'arial-i': 'ariali.ttf', 'arial-bi': 'arialbi.ttf',
    'black': 'ariblk.ttf', 'impact': 'impact.ttf',
    'georgia': 'georgia.ttf', 'georgia-b': 'georgiab.ttf', 'georgia-i': 'georgiai.ttf', 'georgia-bi': 'georgiaz.ttf',
}


class Font:
    def __init__(self, path):
        self.d = d = open(path, 'rb').read()
        n = struct.unpack('>H', d[4:6])[0]
        self.t = {}
        for i in range(n):
            tag, _, off, ln = struct.unpack('>4sIII', d[12 + 16 * i: 28 + 16 * i])
            self.t[tag.decode('latin1')] = (off, ln)
        h = self.t['head'][0]
        self.upem = struct.unpack('>H', d[h + 18:h + 20])[0]
        self.locfmt = struct.unpack('>h', d[h + 50:h + 52])[0]
        self.nglyph = struct.unpack('>H', d[self.t['maxp'][0] + 4:self.t['maxp'][0] + 6])[0]
        hh = self.t['hhea'][0]
        self.ascent, self.descent = struct.unpack('>hh', d[hh + 4:hh + 8])
        self.nhm = struct.unpack('>H', d[hh + 34:hh + 36])[0]
        self._cmap()
        self._loca()
        self._kern()
        self.cache = {}
        o = self.t.get('OS/2')
        self.cap = self.upem * 0.716
        if o and struct.unpack('>H', d[o[0]:o[0] + 2])[0] >= 2:
            self.cap = struct.unpack('>h', d[o[0] + 88:o[0] + 90])[0] or self.cap

    def _cmap(self):
        d, base = self.d, self.t['cmap'][0]
        n = struct.unpack('>H', d[base + 2:base + 4])[0]
        sub = None
        for i in range(n):
            pid, eid, off = struct.unpack('>HHI', d[base + 4 + 8 * i: base + 12 + 8 * i])
            if pid == 3 and eid in (1, 0):
                sub = base + off
                break
        self.cmap = {}
        fmt = struct.unpack('>H', d[sub:sub + 2])[0]
        assert fmt == 4
        seg2 = struct.unpack('>H', d[sub + 6:sub + 8])[0]
        seg = seg2 // 2
        ends = struct.unpack('>%dH' % seg, d[sub + 14: sub + 14 + seg2])
        p = sub + 16 + seg2
        starts = struct.unpack('>%dH' % seg, d[p:p + seg2])
        deltas = struct.unpack('>%dh' % seg, d[p + seg2:p + 2 * seg2])
        ro_pos = p + 2 * seg2
        ros = struct.unpack('>%dH' % seg, d[ro_pos:ro_pos + seg2])
        for i in range(seg):
            for c in range(starts[i], min(ends[i], 0x2FFF) + 1):
                if ros[i] == 0:
                    g = (c + deltas[i]) & 0xFFFF
                else:
                    a = ro_pos + 2 * i + ros[i] + 2 * (c - starts[i])
                    g = struct.unpack('>H', d[a:a + 2])[0]
                    if g:
                        g = (g + deltas[i]) & 0xFFFF
                if g:
                    self.cmap[c] = g

    def _loca(self):
        d, o = self.d, self.t['loca'][0]
        if self.locfmt == 0:
            self.loca = [x * 2 for x in struct.unpack('>%dH' % (self.nglyph + 1), d[o:o + 2 * (self.nglyph + 1)])]
        else:
            self.loca = list(struct.unpack('>%dI' % (self.nglyph + 1), d[o:o + 4 * (self.nglyph + 1)]))

    def _kern(self):
        self.kern = {}
        if 'kern' not in self.t:
            return
        d, o = self.d, self.t['kern'][0]
        nt = struct.unpack('>H', d[o + 2:o + 4])[0]
        p = o + 4
        for _ in range(nt):
            _, ln, cov = struct.unpack('>HHH', d[p:p + 6])
            if cov >> 8 == 0:
                np_ = struct.unpack('>H', d[p + 6:p + 8])[0]
                q = p + 14
                for i in range(np_):
                    l, r, v = struct.unpack('>HHh', d[q + 6 * i:q + 6 * i + 6])
                    self.kern[(l, r)] = v
            p += ln

    def adv(self, g):
        d, o = self.d, self.t['hmtx'][0]
        i = min(g, self.nhm - 1)
        return struct.unpack('>H', d[o + 4 * i:o + 4 * i + 2])[0]

    def contours(self, g):
        """list of contours, each a list of (x, y, on_curve)"""
        if g in self.cache:
            return self.cache[g]
        d = self.d
        base = self.t['glyf'][0]
        a, b = self.loca[g], self.loca[g + 1]
        res = []
        if b > a:
            p = base + a
            nc = struct.unpack('>h', d[p:p + 2])[0]
            if nc >= 0:
                ends = struct.unpack('>%dH' % nc, d[p + 10:p + 10 + 2 * nc])
                il = struct.unpack('>H', d[p + 10 + 2 * nc:p + 12 + 2 * nc])[0]
                q = p + 12 + 2 * nc + il
                npts = ends[-1] + 1 if nc else 0
                flags = []
                while len(flags) < npts:
                    f = d[q]; q += 1
                    flags.append(f)
                    if f & 8:
                        r = d[q]; q += 1
                        flags.extend([f] * r)
                xs, ys = [], []
                v = 0
                for f in flags:
                    if f & 2:
                        dx = d[q]; q += 1
                        v += dx if f & 16 else -dx
                    elif not f & 16:
                        v += struct.unpack('>h', d[q:q + 2])[0]; q += 2
                    xs.append(v)
                v = 0
                for f in flags:
                    if f & 4:
                        dy = d[q]; q += 1
                        v += dy if f & 32 else -dy
                    elif not f & 32:
                        v += struct.unpack('>h', d[q:q + 2])[0]; q += 2
                    ys.append(v)
                s = 0
                for e in ends:
                    res.append([(xs[i], ys[i], flags[i] & 1) for i in range(s, e + 1)])
                    s = e + 1
            else:
                q = p + 10
                while True:
                    fl, gi = struct.unpack('>HH', d[q:q + 4]); q += 4
                    if fl & 1:
                        dx, dy = struct.unpack('>hh', d[q:q + 4]); q += 4
                    else:
                        dx, dy = struct.unpack('>bb', d[q:q + 2]); q += 2
                    sx, sy, r01, r10 = 1, 1, 0, 0
                    if fl & 8:
                        sx = sy = struct.unpack('>h', d[q:q + 2])[0] / 16384; q += 2
                    elif fl & 0x40:
                        sx, sy = [v / 16384 for v in struct.unpack('>hh', d[q:q + 4])]; q += 4
                    elif fl & 0x80:
                        sx, r01, r10, sy = [v / 16384 for v in struct.unpack('>hhhh', d[q:q + 8])]; q += 8
                    for c in self.contours(gi):
                        res.append([(x * sx + y * r10 + dx, x * r01 + y * sy + dy, on) for x, y, on in c])
                    if not fl & 0x20:
                        break
        self.cache[g] = res
        return res


_fonts = {}


def font(name):
    if name not in _fonts:
        _fonts[name] = Font(FONT_DIR + FILES[name])
    return _fonts[name]


def _fmt(v):
    s = '%.1f' % v
    if s.endswith('.0'):
        s = s[:-2]
    if s == '-0':
        s = '0'
    return s


def _n(v):
    """compact number: one decimal, no leading zero"""
    s = '%.1f' % v
    if s.endswith('.0'):
        s = s[:-2]
    if s.startswith('0.'):
        s = s[1:]
    elif s.startswith('-0.'):
        s = '-' + s[2:]
    return '0' if s in ('-0', '') else s


def _join(nums):
    out = ''
    for t in nums:
        if out and not t.startswith('-') and not (t.startswith('.') and ('.' in out.rsplit(' ', 1)[-1].lstrip('-').split('-')[-1])):
            out += ' '
        out += t
    return out


def contour_d(c, tf, nd=1):
    """quadratic TrueType contour -> compact relative path data, with point transform tf"""
    n = len(c)
    if n == 0:
        return ''
    pts = c
    start = None
    for i, p in enumerate(pts):
        if p[2]:
            start = i
            break
    if start is None:
        x0 = (pts[0][0] + pts[1][0]) / 2; y0 = (pts[0][1] + pts[1][1]) / 2
        pts = [(x0, y0, 1)] + pts[1:] + [pts[0]]
        start = 0
    seq = pts[start:] + pts[:start]
    r = lambda v: round(v, nd) if nd else float(round(v))
    X, Y = tf(seq[0][0], seq[0][1])
    cx_, cy_ = r(X), r(Y)
    out = ['M' + _join([_n(cx_), _n(cy_)])]
    last = 'M'
    i = 1
    seq = seq + [seq[0]]
    while i < len(seq):
        x, y, on = seq[i]
        if on:
            X, Y = tf(x, y)
            X, Y = r(X), r(Y)
            if i == len(seq) - 1:
                break  # closing point: Z does it
            body = _join([_n(X - cx_), _n(Y - cy_)])
            out.append(('' if last == 'l' else 'l') + ('' if last != 'l' or body.startswith('-') else ' ') + body)
            last = 'l'
            cx_, cy_ = X, Y
            i += 1
        else:
            nx, ny, non = seq[i + 1] if i + 1 < len(seq) else seq[0]
            if non:
                ex, ey = nx, ny
                i += 2
            else:
                ex, ey = (x + nx) / 2, (y + ny) / 2
                i += 1
            QX, QY = tf(x, y)
            EX, EY = tf(ex, ey)
            QX, QY, EX, EY = r(QX), r(QY), r(EX), r(EY)
            body = _join([_n(QX - cx_), _n(QY - cy_), _n(EX - cx_), _n(EY - cy_)])
            out.append(('' if last == 'q' else 'q') + ('' if last != 'q' or body.startswith('-') else ' ') + body)
            last = 'q'
            cx_, cy_ = EX, EY
    out.append('Z')
    return ''.join(out)


def measure(text, fname, size, track=0.0, sx=1.0):
    f = font(fname)
    sc = size / f.cap
    w = 0
    prev = None
    for ch in text:
        g = f.cmap.get(ord(ch), 0)
        if prev is not None:
            w += f.kern.get((prev, g), 0) * sc * sx
        w += f.adv(g) * sc * sx + track
        prev = g
    return w - track if text else 0


def text_d(text, fname, size, x, y, anchor='middle', track=0.0, sx=1.0, skew=0.0, maxw=None, arc=None):
    """Path data for text whose CAP HEIGHT is `size`, baseline at y.
    anchor: start|middle|end. sx: horizontal scale. skew: x shift per unit height (italic, 0.2 = ~11 deg).
    maxw: squeeze horizontally to fit. arc: (cx, cy, r) bends the baseline around a circle (r>0 text on top)."""
    f = font(fname)
    w = measure(text, fname, size, track, sx)
    if maxw and w > maxw:
        k = maxw / w
        sx *= k
        track *= k
        w = maxw
    x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
    sc = size / f.cap
    parts = []
    pen = 0
    prev = None
    import math
    for ch in text:
        g = f.cmap.get(ord(ch), 0)
        if prev is not None:
            pen += f.kern.get((prev, g), 0) * sc * sx
        ox = x0 + pen
        if arc:
            cx, cy, r = arc
            aw = f.adv(g) * sc * sx
            R = abs(r)
            b_ = (ox + aw / 2 - x) / R
            ca, sa = math.cos(b_), math.sin(b_)
            if r > 0:
                gx, gy = cx + R * sa, cy - R * ca
            else:
                gx, gy = cx + R * sa, cy + R * ca
                sa = -sa

            def tf(px, py, aw=aw, ca=ca, sa=sa, gx=gx, gy=gy):
                lx = (px * sc * sx + py * sc * skew) - aw / 2
                ly = -py * sc
                return gx + lx * ca - ly * sa, gy + lx * sa + ly * ca
        else:
            def tf(px, py, ox=ox):
                return ox + px * sc * sx + py * sc * skew, y - py * sc
        for c in f.contours(g):
            parts.append(contour_d(c, tf))
        pen += f.adv(g) * sc * sx + track
        prev = g
    return ''.join(parts)
