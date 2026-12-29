"""Tiny SVG -> PNG previewer (Pillow only) used to review this folder's own SVGs without a browser.
Supports: rect, circle, ellipse, line, polyline, polygon, path (all commands incl. arcs), g transforms,
fill/stroke/opacity/fill-opacity/stroke-opacity, paint-order, fill-rule (xor approximation), dasharray (ignored),
text/tspan (system Arial/Impact/Georgia), linear/radial gradients (approximated by mean stop colour), clipPath ignored.
Not a full renderer: previews only.
Usage: python raster.py out.png scale file1.svg [file2.svg ...]   (several files -> contact sheet)
"""
import math, re, sys, os, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, ImageChops

NS = '{http://www.w3.org/2000/svg}'
FONTS = {'arial black': 'ariblk.ttf', 'impact': 'impact.ttf', 'georgia': 'georgia.ttf', 'arial': 'arial.ttf'}
FD = 'C:/Windows/Fonts/'
_fc = {}
def font(fam, size, bold):
    fam = (fam or 'arial').split(',')[0].strip().strip("'\"").lower()
    f = FONTS.get(fam, 'arial.ttf')
    if f == 'arial.ttf' and bold: f = 'arialbd.ttf'
    if f == 'georgia.ttf' and bold: f = 'georgiab.ttf'
    k = (f, int(size))
    if k not in _fc:
        try: _fc[k] = ImageFont.truetype(FD + f, max(1, int(size)))
        except OSError: _fc[k] = ImageFont.load_default()
    return _fc[k]

def mat_mul(a, b):
    return (a[0]*b[0]+a[2]*b[1], a[1]*b[0]+a[3]*b[1], a[0]*b[2]+a[2]*b[3], a[1]*b[2]+a[3]*b[3],
            a[0]*b[4]+a[2]*b[5]+a[4], a[1]*b[4]+a[3]*b[5]+a[5])
def parse_tf(s):
    m = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', s or ''):
        v = [float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?', args)]
        if name == 'translate': t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == 'scale': t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == 'rotate':
            a = math.radians(v[0]); c, s_ = math.cos(a), math.sin(a)
            t = (c, s_, -s_, c, 0, 0)
            if len(v) == 3:
                t = mat_mul(mat_mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == 'matrix': t = tuple(v)
        else: continue
        m = mat_mul(m, t)
    return m
def ap(m, x, y): return (m[0]*x + m[2]*y + m[4], m[1]*x + m[3]*y + m[5])

def colour(s, grads):
    if not s or s == 'none': return None
    s = s.strip()
    if s.startswith('url('):
        return grads.get(s[5:-1].strip(), (128, 128, 128))
    if s.startswith('#'):
        h = s[1:]
        if len(h) == 3: h = ''.join(c*2 for c in h)
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    if s.startswith('rgb'):
        v = [float(x) for x in re.findall(r'[\d.]+', s)]
        return tuple(int(x) for x in v[:3])
    named = {'white': (255, 255, 255), 'black': (0, 0, 0), 'currentColor': (244, 239, 228)}
    return named.get(s, (255, 0, 255))

NUM = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?')
def path_polys(d):
    toks = NUM.findall(d); i = 0; polys = []; cur = []; x = y = 0; sx = sy = 0; cmd = None; lc = None; lq = None
    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    def flag():
        nonlocal i
        t = toks[i]
        if len(t) > 1 and t[0] in '01' and not t.startswith('0.'):
            toks[i] = t[1:]; return float(t[0])
        i += 1; return float(t)
    while i < len(toks):
        if toks[i].isalpha(): cmd = toks[i]; i += 1
        rel = cmd.islower(); C_ = cmd.upper(); ox, oy = (x, y) if rel else (0, 0)
        if C_ == 'Z':
            if cur: cur.append((sx, sy)); polys.append(cur); cur = []
            x, y = sx, sy; lc = lq = None; continue
        if C_ == 'M':
            if len(cur) > 1: polys.append(cur)
            x, y = num() + ox, num() + oy; sx, sy = x, y; cur = [(x, y)]; cmd = 'l' if rel else 'L'; lc = lq = None
        elif C_ == 'L': x, y = num() + ox, num() + oy; cur.append((x, y)); lc = lq = None
        elif C_ == 'H': x = num() + ox; cur.append((x, y)); lc = lq = None
        elif C_ == 'V': y = num() + oy; cur.append((x, y)); lc = lq = None
        elif C_ in 'CS':
            if C_ == 'C': x1, y1 = num() + ox, num() + oy
            else: x1, y1 = (2*x - lc[0], 2*y - lc[1]) if lc else (x, y)
            x2, y2, ex, ey = num() + ox, num() + oy, num() + ox, num() + oy
            for k in range(1, 13):
                t = k/12; u = 1-t
                cur.append((u**3*x + 3*u*u*t*x1 + 3*u*t*t*x2 + t**3*ex, u**3*y + 3*u*u*t*y1 + 3*u*t*t*y2 + t**3*ey))
            lc = (x2, y2); lq = None; x, y = ex, ey
        elif C_ in 'QT':
            if C_ == 'Q': x1, y1 = num() + ox, num() + oy
            else: x1, y1 = (2*x - lq[0], 2*y - lq[1]) if lq else (x, y)
            ex, ey = num() + ox, num() + oy
            for k in range(1, 11):
                t = k/10; u = 1-t
                cur.append((u*u*x + 2*u*t*x1 + t*t*ex, u*u*y + 2*u*t*y1 + t*t*ey))
            lq = (x1, y1); lc = None; x, y = ex, ey
        elif C_ == 'A':
            rx, ry, rot = abs(num()), abs(num()), num(); fa, fs = flag(), flag(); ex, ey = num() + ox, num() + oy
            cur += arc(x, y, rx, ry, rot, fa, fs, ex, ey); x, y = ex, ey; lc = lq = None
        else: i += 1
    if len(cur) > 1: polys.append(cur)
    return polys
def arc(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    if rx == 0 or ry == 0: return [(x2, y2)]
    p = math.radians(phi); cp, sp = math.cos(p), math.sin(p)
    dx, dy = (x1-x2)/2, (y1-y2)/2; x1p, y1p = cp*dx + sp*dy, -sp*dx + cp*dy
    lam = x1p**2/rx**2 + y1p**2/ry**2
    if lam > 1: rx *= math.sqrt(lam); ry *= math.sqrt(lam)
    num_ = rx*rx*ry*ry - rx*rx*y1p*y1p - ry*ry*x1p*x1p; den = rx*rx*y1p*y1p + ry*ry*x1p*x1p
    co = math.sqrt(max(0, num_/den)) if den else 0
    if fa == fs: co = -co
    cxp, cyp = co*rx*y1p/ry, -co*ry*x1p/rx
    cx, cy = cp*cxp - sp*cyp + (x1+x2)/2, sp*cxp + cp*cyp + (y1+y2)/2
    def ang(u, v): return math.atan2(v[1], v[0]) - math.atan2(u[1], u[0])
    t1 = math.atan2((y1p-cyp)/ry, (x1p-cxp)/rx); dt = ang(((x1p-cxp)/rx, (y1p-cyp)/ry), ((-x1p-cxp)/rx, (-y1p-cyp)/ry))
    if not fs and dt > 0: dt -= 2*math.pi
    elif fs and dt < 0: dt += 2*math.pi
    n = max(4, int(abs(dt)/0.2)); out = []
    for k in range(1, n+1):
        t = t1 + dt*k/n
        out.append((cx + rx*math.cos(t)*cp - ry*math.sin(t)*sp, cy + rx*math.cos(t)*sp + ry*math.sin(t)*cp))
    return out
def ellipse_poly(cx, cy, rx, ry, n=48):
    return [[(cx + rx*math.cos(2*math.pi*k/n), cy + ry*math.sin(2*math.pi*k/n)) for k in range(n+1)]]
def rrect(x, y, w, h, rx, ry):
    if rx <= 0: return [[(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]]
    rx = min(rx, w/2); ry = min(ry, h/2); pts = []
    for (cx, cy, a0) in ((x+w-rx, y+ry, -90), (x+w-rx, y+h-ry, 0), (x+rx, y+h-ry, 90), (x+rx, y+ry, 180)):
        for k in range(7):
            a = math.radians(a0 + 15*k); pts.append((cx + rx*math.cos(a), cy + ry*math.sin(a)))
    pts.append(pts[0]); return [pts]

STYLE_KEYS = ('fill', 'stroke', 'stroke-width', 'opacity', 'fill-opacity', 'stroke-opacity', 'paint-order', 'font-family',
              'font-size', 'font-weight', 'text-anchor', 'fill-rule', 'letter-spacing', 'dominant-baseline')
def style_of(el, parent):
    st = dict(parent); st['opacity'] = 1.0 * float(parent.get('_op', 1))
    for k in STYLE_KEYS:
        if el.get(k) is not None: st[k] = el.get(k)
    if el.get('style'):
        for part in el.get('style').split(';'):
            if ':' in part:
                a, b = part.split(':', 1); st[a.strip()] = b.strip()
    st['_op'] = float(parent.get('_op', 1)) * float(el.get('opacity', st.get('opacity', 1)) if el.get('opacity') else 1)
    return st

class R:
    def __init__(self, W, H, scale, bg=None):
        self.s = scale; self.img = Image.new('RGBA', (int(W*scale), int(H*scale)), bg or (0, 0, 0, 0)); self.grads = {}
    def layer(self, polys, rgb, alpha, mode, width=0):
        mask = Image.new('L', self.img.size, 0)
        if mode == 'fill':
            for p in polys:
                if len(p) < 3: continue
                m = Image.new('L', self.img.size, 0); ImageDraw.Draw(m).polygon(p, fill=255)
                mask = ImageChops.logical_xor(mask.convert('1'), m.convert('1')).convert('L')
        else:
            d = ImageDraw.Draw(mask); w = max(1, int(round(width)))
            for p in polys:
                if len(p) < 2: continue
                d.line(p, fill=255, width=w)
                r = w/2
                for (px, py) in p: d.ellipse((px-r, py-r, px+r, py+r), fill=255)
        if alpha < 1: mask = mask.point(lambda v: int(v*alpha))
        col = Image.new('RGBA', self.img.size, rgb + (255,))
        self.img.paste(col, (0, 0), mask) if alpha >= 1 else self.img.alpha_composite(Image.composite(col, Image.new('RGBA', self.img.size, (0, 0, 0, 0)), mask))
    def draw(self, el, m, st):
        tag = el.tag.replace(NS, '')
        if tag in ('defs', 'clipPath', 'mask', 'title', 'desc', 'metadata', 'style', 'symbol'):
            if tag == 'defs': self.collect(el)
            return
        if tag in ('linearGradient', 'radialGradient'): self.collect_one(el); return
        m = mat_mul(m, parse_tf(el.get('transform')))
        st = style_of(el, st)
        if tag in ('svg', 'g', 'a'):
            for c in el: self.draw(c, m, st)
            return
        f = lambda k, d=0: float(el.get(k, d) or d)
        polys = None
        if tag == 'rect':
            rx = f('rx'); ry = f('ry', rx) if el.get('ry') else rx
            polys = rrect(f('x'), f('y'), f('width'), f('height'), rx, ry)
        elif tag == 'circle': polys = ellipse_poly(f('cx'), f('cy'), f('r'), f('r'))
        elif tag == 'ellipse': polys = ellipse_poly(f('cx'), f('cy'), f('rx'), f('ry'))
        elif tag == 'line': polys = [[(f('x1'), f('y1')), (f('x2'), f('y2'))]]; st = dict(st); st['fill'] = 'none'
        elif tag in ('polygon', 'polyline'):
            v = [float(x) for x in re.findall(r'-?[\d.]+', el.get('points', ''))]
            p = list(zip(v[::2], v[1::2]))
            if tag == 'polygon' and p: p.append(p[0])
            polys = [p]
        elif tag == 'path': polys = path_polys(el.get('d', ''))
        elif tag == 'text': self.text(el, m, st); return
        if not polys: return
        dev = [[tuple(c*self.s for c in ap(m, x, y)) for (x, y) in p] for p in polys]
        sc = math.sqrt(abs(m[0]*m[3] - m[1]*m[2])) * self.s
        fill = colour(st.get('fill', '#000000'), self.grads)
        stroke = colour(st.get('stroke'), self.grads)
        sw = float(st.get('stroke-width', 1)) * sc
        op = st.get('_op', 1)
        fo = float(st.get('fill-opacity', 1)) * op; so = float(st.get('stroke-opacity', 1)) * op
        order = ['stroke', 'fill'] if 'stroke' in (st.get('paint-order') or '').split()[:1] else ['fill', 'stroke']
        for o in order:
            if o == 'fill' and fill: self.layer(dev, fill, fo, 'fill')
            if o == 'stroke' and stroke and sw > 0: self.layer(dev, stroke, so, 'stroke', sw)
    def text(self, el, m, st):
        parts = [(el.text or '', st, el)] + [(c.text or '', style_of(c, st), c) for c in el]
        x = float(el.get('x', 0)); y = float(el.get('y', 0))
        sc = math.sqrt(abs(m[0]*m[3] - m[1]*m[2])) * self.s
        segs = []
        for t, s2, node in parts:
            if not t.strip() and node is not el: continue
            if node is not el and node.get('x'): x = float(node.get('x'))
            if node is not el and node.get('y'): y = float(node.get('y'))
            if node is not el and node.get('dy'): y += float(node.get('dy'))
            size = float(re.sub('[^0-9.]', '', str(s2.get('font-size', 16))) or 16)
            bold = str(s2.get('font-weight', '')) in ('bold', '700', '800', '900')
            fnt = font(s2.get('font-family'), size*sc, bold)
            ls = float(re.sub('[^0-9.-]', '', str(s2.get('letter-spacing', 0))) or 0) * sc
            w = fnt.getlength(t) + ls*max(0, len(t)-1)
            segs.append((t, s2, fnt, w, x, y, ls))
            if node is el: pass
        if not segs: return
        anchor = st.get('text-anchor', 'start'); tw = sum(s[3] for s in segs if s[4] == segs[0][4] and s[5] == segs[0][5])
        d = ImageDraw.Draw(self.img)
        cx = None
        for (t, s2, fnt, w, x0, y0, ls) in segs:
            px, py = ap(m, x0, y0); px *= self.s; py *= self.s
            if cx is None or True:
                a = s2.get('text-anchor', anchor)
                if a == 'middle': px -= w/2
                elif a == 'end': px -= w
            col = colour(s2.get('fill', '#000'), self.grads)
            stroke = colour(s2.get('stroke'), self.grads); sw = float(s2.get('stroke-width', 0)) * sc
            asc = fnt.getmetrics()[0]
            kw = dict(font=fnt)
            if stroke and sw: kw.update(stroke_width=int(round(sw/2)), stroke_fill=stroke + (255,))
            if col:
                if ls:
                    xx = px
                    for ch in t:
                        d.text((xx, py - asc), ch, fill=col + (int(255*float(s2.get('fill-opacity', 1))*s2.get('_op', 1)),), **kw); xx += fnt.getlength(ch) + ls
                else:
                    d.text((px, py - asc), t, fill=col + (int(255*float(s2.get('fill-opacity', 1))*s2.get('_op', 1)),), **kw)
    def collect(self, defs):
        for c in defs.iter():
            if c.tag.replace(NS, '') in ('linearGradient', 'radialGradient'): self.collect_one(c)
    def collect_one(self, g):
        stops = [colour((s.get('stop-color') or re.search(r'stop-color:\s*([^;]+)', s.get('style', '') or 'stop-color:#888').group(1)), {}) for s in g.iter(NS + 'stop')]
        stops = [s for s in stops if s]
        if stops: self.grads[g.get('id')] = tuple(int(sum(c[i] for c in stops)/len(stops)) for i in range(3))

def render(path, scale, bg=None):
    root = ET.parse(path).getroot()
    vb = [float(v) for v in re.split(r'[ ,]+', root.get('viewBox').strip())]
    r = R(vb[2], vb[3], scale, bg)
    r.collect(root)
    r.draw(root, (1, 0, 0, 1, -vb[0], -vb[1]), {'fill': '#000000'})
    return r.img

if __name__ == '__main__':
    out, scale, files = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
    if len(files) == 1 and not files[0].endswith('.svg'):
        files = [l.strip() for l in open(files[0]) if l.strip()]
    if len(files) == 1:
        img = render(files[0], scale, (90, 90, 90, 255)); img.convert('RGB').save(out); print(out, img.size); sys.exit()
    # contact sheet: each icon on dark, light and a busy stripe background
    cell = int(24*scale) + 16; cols = int(os.environ.get('COLS', 10))
    rows = math.ceil(len(files)/cols)
    nb = 1 if os.environ.get('NBG') == '1b' else int(os.environ.get('NBG', 3))
    sheet = Image.new('RGB', (cols*cell*nb + 20, rows*(cell+14)), (40, 40, 40))
    d = ImageDraw.Draw(sheet); small = font('arial', 11, False)
    bgs = [(21, 26, 31), (236, 230, 218), None][:int(os.environ.get('NBG', 3))] if os.environ.get('NBG') != '1b' else [None]
    for n, f in enumerate(files):
        im = render(f, scale)
        cx, cy = (n % cols)*cell*nb, (n//cols)*(cell+14)
        for k, bg in enumerate(bgs):
            tile = Image.new('RGB', (cell, cell), bg or (0, 0, 0))
            if bg is None:
                td = ImageDraw.Draw(tile)
                for s in range(-cell, cell*2, 10): td.line((s, 0, s+cell, cell), fill=(200, 140, 70), width=5); td.line((s+5, 0, s+5+cell, cell), fill=(60, 110, 140), width=5)
            tile.paste(im, (8, 8), im); sheet.paste(tile, (cx + k*cell, cy))
        d.text((cx + 2, cy + cell), os.path.basename(f)[:-4][:22], fill=(230, 230, 230), font=small)
    sheet.save(out); print(out, sheet.size)
