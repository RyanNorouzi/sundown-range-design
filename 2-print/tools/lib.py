"""Tiny SVG writer for Sundown Range printed matter.

Every drawing call is recorded once and rendered twice: to an SVG string (the deliverable)
and to a small PIL preview PNG (so the pieces can be judged without a browser).
Lettering is live text in Arial / Arial Black / Impact / Georgia, measured with the
Windows copies of those fonts so it can be fitted to a width.
"""
import json, math, os, random, re
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = os.path.join(ROOT, '_preview')
FONTDIR = r'C:\Windows\Fonts'
FONTFILES = {
    ('Arial', 0, 0): 'arial.ttf', ('Arial', 1, 0): 'arialbd.ttf',
    ('Arial', 0, 1): 'ariali.ttf', ('Arial', 1, 1): 'arialbi.ttf',
    ('Arial Black', 0, 0): 'ariblk.ttf', ('Arial Black', 1, 0): 'ariblk.ttf',
    ('Impact', 0, 0): 'impact.ttf', ('Impact', 1, 0): 'impact.ttf',
    ('Georgia', 0, 0): 'georgia.ttf', ('Georgia', 1, 0): 'georgiab.ttf',
    ('Georgia', 0, 1): 'georgiai.ttf', ('Georgia', 1, 1): 'georgiaz.ttf',
}
FAMILY = {'Arial': 'Arial', 'Arial Black': "'Arial Black', Arial", 'Impact': 'Impact, Arial',
          'Georgia': 'Georgia'}
_fcache = {}
ALL_TEXT = []          # every string drawn, for the spelling review
INDEX = []


def font(fam, bold=False, italic=False, px=100):
    key = (fam, int(bool(bold)), int(bool(italic)))
    if key not in FONTFILES:
        key = (fam, int(bool(bold)), 0)
    if key not in FONTFILES:
        key = (fam, 0, 0)
    k2 = (key, int(px))
    if k2 not in _fcache:
        _fcache[k2] = ImageFont.truetype(os.path.join(FONTDIR, FONTFILES[key]), max(1, int(px)))
    return _fcache[k2]


def measure(s, size, fam='Arial', bold=False, italic=False, ls=0.0):
    """Width of s in user units at font-size `size`."""
    f = font(fam, bold, italic, 200)
    return f.getlength(s) * size / 200.0 + ls * max(0, len(s) - 1)


def fit(s, size, maxw, fam='Arial', bold=False, italic=False, ls=0.0):
    w = measure(s, size, fam, bold, italic, ls)
    if w > maxw:
        return size * maxw / w
    return size


def wrap(s, size, width, fam='Arial', bold=False, italic=False):
    out = []
    for para in s.split('\n'):
        words, line = para.split(), ''
        for w in words:
            t = (line + ' ' + w).strip()
            if measure(t, size, fam, bold, italic) <= width or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def hexrgb(c):
    c = c.lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def n(v):
    s = ('%.1f' % v)
    return s[:-2] if s.endswith('.0') else s


def rot_pts(pts, ang, cx, cy):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


class Canvas:
    def __init__(self, w, h, bg=None):
        self.w, self.h = w, h
        self.ops = []
        self.fills = {}
        if bg:
            self.rect(0, 0, w, h, bg)

    def _col(self, c, weight):
        if c and c != 'none':
            self.fills[c.lower()] = self.fills.get(c.lower(), 0) + weight

    # ---- primitives -------------------------------------------------------
    def rect(self, x, y, w, h, fill='none', rx=0, stroke=None, sw=0, op=1.0, rot=None):
        self._col(fill, w * h)
        self.ops.append(('rect', dict(x=x, y=y, w=w, h=h, fill=fill, rx=rx, stroke=stroke, sw=sw, op=op, rot=rot)))

    def circle(self, cx, cy, r, fill='none', stroke=None, sw=0, op=1.0):
        self.ellipse(cx, cy, r, r, fill, stroke, sw, op)

    def ellipse(self, cx, cy, rx, ry, fill='none', stroke=None, sw=0, op=1.0):
        self._col(fill, 3.14 * rx * ry)
        self.ops.append(('ellipse', dict(cx=cx, cy=cy, rx=rx, ry=ry, fill=fill, stroke=stroke, sw=sw, op=op)))

    def poly(self, pts, fill='none', stroke=None, sw=0, op=1.0, closed=True, rot=None):
        if rot:
            pts = rot_pts(pts, *rot)
        if len(pts) > 2:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            self._col(fill, (max(xs) - min(xs)) * (max(ys) - min(ys)) * 0.5)
        self.ops.append(('poly', dict(pts=pts, fill=fill, stroke=stroke, sw=sw, op=op, closed=closed)))

    def line(self, x1, y1, x2, y2, stroke='#000', sw=1, op=1.0, dash=None):
        self.ops.append(('line', dict(x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, sw=sw, op=op, dash=dash)))

    def text(self, x, y, s, size, fill='#000', fam='Arial', bold=False, italic=False, anchor='start',
             ls=0.0, maxw=None, rot=None, op=1.0, stroke=None, sw=0, sx=1.0, tl=None):
        """y is the baseline. maxw shrinks the size to fit. sx squeezes horizontally (condensed)."""
        if maxw:
            size = fit(s, size, maxw / sx, fam, bold, italic, ls)
        ALL_TEXT.append(s)
        self._col(fill, measure(s, size, fam, bold, italic, ls) * size * 0.2)
        self.ops.append(('text', dict(x=x, y=y, s=s, size=size, fill=fill, fam=fam, bold=bold, italic=italic,
                                      anchor=anchor, ls=ls, rot=rot, op=op, stroke=stroke, sw=sw, sx=sx, tl=tl)))
        return size

    def lines(self, x, y, rows, size, lead=1.25, **kw):
        for i, r in enumerate(rows):
            self.text(x, y + i * size * lead, r, size, **kw)
        return y + len(rows) * size * lead

    def para(self, x, y, s, size, width, lead=1.25, **kw):
        fam = kw.get('fam', 'Arial'); b = kw.get('bold', False); it = kw.get('italic', False)
        rows = wrap(s, size, width, fam, b, it)
        return self.lines(x, y, rows, size, lead, **kw)

    def justify(self, x, y, s, size, width, lead=1.3, **kw):
        """Newspaper column: full rows are stretched to `width` with SVG textLength (one element per row)."""
        fam = kw.pop('fam', 'Georgia'); b = kw.get('bold', False); it = kw.get('italic', False)
        out_rows = []
        for para in s.split('\n'):
            rows = wrap(para, size, width, fam, b, it)
            for i, r in enumerate(rows):
                last = i == len(rows) - 1
                out_rows.append((r, last))
        for i, (r, last) in enumerate(out_rows):
            yy = y + i * size * lead
            w = measure(r, size, fam, b, it)
            tl = None if last or w < width * 0.8 else width
            self.text(x, yy, r, size, fam=fam, tl=tl, **kw)
        return y + len(out_rows) * size * lead

    # ---- helpers ------------------------------------------------------------
    def barcode(self, x, y, w, h, seed=1, fill='#111'):
        r = random.Random(seed)
        bars, cx = [], x
        while cx < x + w:
            bw = r.choice([1, 1, 1, 2, 2, 3]) * w / 95.0
            if r.random() < 0.55 and cx + bw <= x + w:
                bars.append((cx, bw))
            cx += bw
        for bx, bw in bars:
            self.rect(bx, y, bw, h, fill)

    def tape(self, x, y, w, h, ang, fill='#e8dfb8', op=0.75):
        self.rect(x - w / 2, y - h / 2, w, h, fill, op=op, rot=(ang, x, y))

    def staple(self, x, y, ang=0):
        self.rect(x - 9, y - 1.5, 18, 3, '#8a8f96', rot=(ang, x, y))

    def ngon(self, cx, cy, r, k, start=-90, fill='none', **kw):
        pts = [(cx + r * math.cos(math.radians(start + 360 * i / k)), cy + r * math.sin(math.radians(start + 360 * i / k))) for i in range(k)]
        self.poly(pts, fill, **kw)

    def star(self, cx, cy, r, fill, k=5, inner=0.45, **kw):
        pts = []
        for i in range(k * 2):
            rr = r if i % 2 == 0 else r * inner
            a = math.radians(-90 + 180 * i / k)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        self.poly(pts, fill, **kw)

    def arc_pts(self, cx, cy, rx, ry, a0, a1, steps=24):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
                 cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]

    def torn_edge(self, x0, x1, y, amp, seed, down=True, fill='#fff'):
        r = random.Random(seed)
        pts = [(x0, y)]
        x = x0
        while x < x1:
            x += r.uniform(4, 14)
            pts.append((min(x, x1), y + r.uniform(-amp, amp)))
        pts += [(x1, y + (60 if down else -60)), (x0, y + (60 if down else -60))]
        self.poly(pts, fill)

    # ---- output ---------------------------------------------------------------
    def svg(self):
        out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s" height="%s">' % (n(self.w), n(self.h), n(self.w), n(self.h))]
        for kind, o in self.ops:
            a = []
            fill = o.get('fill')
            if kind == 'poly' and fill is None:
                fill = 'none'
            if fill is not None and kind != 'line':
                a.append('fill="%s"' % fill)
            if o.get('stroke'):
                a.append('stroke="%s" stroke-width="%s"' % (o['stroke'], n(o['sw'])))
                if kind in ('poly', 'line'):
                    a.append('stroke-linejoin="round"')
            if o.get('op', 1) < 1:
                a.append('opacity="%s"' % ('%.2f' % o['op']).rstrip('0').rstrip('.'))
            if kind == 'rect':
                t = ''
                if o['rot']:
                    t = ' transform="rotate(%s %s %s)"' % tuple(n(v) for v in o['rot'])
                rx = ' rx="%s"' % n(o['rx']) if o['rx'] else ''
                out.append('<rect x="%s" y="%s" width="%s" height="%s"%s %s%s/>' % (n(o['x']), n(o['y']), n(o['w']), n(o['h']), rx, ' '.join(a), t))
            elif kind == 'ellipse':
                if o['rx'] == o['ry']:
                    out.append('<circle cx="%s" cy="%s" r="%s" %s/>' % (n(o['cx']), n(o['cy']), n(o['rx']), ' '.join(a)))
                else:
                    out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s/>' % (n(o['cx']), n(o['cy']), n(o['rx']), n(o['ry']), ' '.join(a)))
            elif kind == 'poly':
                pts = ' '.join('%s,%s' % (n(x), n(y)) for x, y in o['pts'])
                tag = 'polygon' if o['closed'] else 'polyline'
                if not o['closed'] and fill in (None, 'none'):
                    a = [x for x in a if not x.startswith('fill=')] + ['fill="none"']
                out.append('<%s points="%s" %s/>' % (tag, pts, ' '.join(a)))
            elif kind == 'line':
                d = ' stroke-dasharray="%s"' % o['dash'] if o['dash'] else ''
                out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s%s/>' % (
                    n(o['x1']), n(o['y1']), n(o['x2']), n(o['y2']), o['stroke'], n(o['sw']), d,
                    (' opacity="%.2f"' % o['op']) if o['op'] < 1 else ''))
            elif kind == 'text':
                anc = {'start': '', 'middle': ' text-anchor="middle"', 'end': ' text-anchor="end"'}[o['anchor']]
                st = ''
                if o['bold'] and o['fam'] in ('Arial', 'Georgia'):
                    st += ' font-weight="bold"'
                if o['italic']:
                    st += ' font-style="italic"'
                if o.get('tl'):
                    st += ' textLength="%s" lengthAdjust="spacing"' % n(o['tl'])
                if o['ls']:
                    st += ' letter-spacing="%s"' % n(o['ls'])
                if o['stroke']:
                    st += ' stroke="%s" stroke-width="%s" paint-order="stroke" stroke-linejoin="round"' % (o['stroke'], n(o['sw']))
                tr = []
                if o['rot']:
                    tr.append('rotate(%s %s %s)' % (n(o['rot']), n(o['x']), n(o['y'])))
                x = o['x']
                if o['sx'] != 1:
                    tr.append('translate(%s 0) scale(%s 1)' % (n(o['x']), ('%.3f' % o['sx']).rstrip('0')))
                    x = 0
                t = ' transform="%s"' % ' '.join(tr) if tr else ''
                opa = (' opacity="%.2f"' % o['op']) if o['op'] < 1 else ''
                out.append('<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s"%s%s%s%s>%s</text>' % (
                    n(x), n(o['y']), FAMILY[o['fam']], n(o['size']), o['fill'], anc, st, opa, t, esc(o['s'])))
        out.append('</svg>')
        return '\n'.join(out)

    def png(self, longside=900):
        s = longside / max(self.w, self.h)
        W, H = max(1, int(self.w * s)), max(1, int(self.h * s))
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for kind, o in self.ops:
            op = o.get('op', 1)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            fill = o.get('fill')
            fc = hexrgb(fill) + (255,) if fill and fill != 'none' else None
            sc = hexrgb(o['stroke']) + (255,) if o.get('stroke') else None
            sw = max(1, int(round(o.get('sw', 0) * s))) if sc else 0
            if kind == 'rect':
                x, y, w, h = o['x'], o['y'], o['w'], o['h']
                if o['rot']:
                    pts = rot_pts([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], *o['rot'])
                    d.polygon([(px * s, py * s) for px, py in pts], fill=fc, outline=sc, width=sw)
                else:
                    box = [x * s, y * s, (x + w) * s, (y + h) * s]
                    if box[2] - box[0] < 1: box[2] = box[0] + 1
                    if box[3] - box[1] < 1: box[3] = box[1] + 1
                    if o['rx']:
                        d.rounded_rectangle(box, radius=o['rx'] * s, fill=fc, outline=sc, width=sw)
                    else:
                        d.rectangle(box, fill=fc, outline=sc, width=sw)
            elif kind == 'ellipse':
                d.ellipse([(o['cx'] - o['rx']) * s, (o['cy'] - o['ry']) * s, (o['cx'] + o['rx']) * s, (o['cy'] + o['ry']) * s], fill=fc, outline=sc, width=sw)
            elif kind == 'poly':
                pts = [(x * s, y * s) for x, y in o['pts']]
                if o['closed'] and fc:
                    d.polygon(pts, fill=fc)
                if sc:
                    d.line(pts + ([pts[0]] if o['closed'] else []), fill=sc, width=sw, joint='curve')
            elif kind == 'line':
                c = hexrgb(o['stroke']) + (255,)
                d.line([o['x1'] * s, o['y1'] * s, o['x2'] * s, o['y2'] * s], fill=c, width=max(1, int(round(o['sw'] * s))))
            elif kind == 'text':
                px = o['size'] * s
                if px < 3:
                    # too small to draw: grey bar of the right length
                    wv = measure(o['s'], o['size'], o['fam'], o['bold'], o['italic'], o['ls']) * o['sx'] * s
                    x0 = o['x'] * s - {'start': 0, 'middle': wv / 2, 'end': wv}[o['anchor']]
                    d.line([x0, o['y'] * s - px * 0.35, x0 + wv, o['y'] * s - px * 0.35], fill=hexrgb(o['fill']) + (140,), width=max(1, int(px * 0.5)))
                else:
                    f = font(o['fam'], o['bold'], o['italic'], px)
                    anc = {'start': 'ls', 'middle': 'ms', 'end': 'rs'}[o['anchor']]
                    stroke = dict(stroke_width=max(1, int(o['sw'] * s)), stroke_fill=hexrgb(o['stroke'])) if o['stroke'] else {}
                    if o['sx'] != 1 or o['ls']:
                        # draw on a scratch layer, then squeeze
                        wv = measure(o['s'], o['size'], o['fam'], o['bold'], o['italic'], o['ls']) * s
                        tl = Image.new('RGBA', (int(wv + px * 2) + 2, int(px * 2) + 2), (0, 0, 0, 0))
                        td = ImageDraw.Draw(tl)
                        cx = px
                        for ch in o['s']:
                            td.text((cx, px * 1.4), ch, font=f, fill=fc, anchor='ls', **stroke)
                            cx += f.getlength(ch) + o['ls'] * s
                        nw = max(1, int(tl.width * o['sx']))
                        tl = tl.resize((nw, tl.height))
                        wv2 = wv * o['sx']
                        x0 = o['x'] * s - {'start': 0, 'middle': wv2 / 2, 'end': wv2}[o['anchor']] - px * o['sx']
                        layer.paste(tl, (int(x0), int(o['y'] * s - px * 1.4)), tl)
                    else:
                        d.text((o['x'] * s, o['y'] * s), o['s'], font=f, fill=fc, anchor=anc, **stroke)
                if o['rot']:
                    layer = layer.rotate(-o['rot'], center=(o['x'] * s, o['y'] * s), resample=Image.BICUBIC)
            if op < 1:
                a = layer.getchannel('A').point(lambda v: int(v * op))
                layer.putalpha(a)
            img.alpha_composite(layer)
        return img

    def save(self, id, kind, where_used, size_m, notes, colours=None):
        os.makedirs(PREV, exist_ok=True)
        fn = id + '.svg'
        data = self.svg()
        with open(os.path.join(ROOT, fn), 'w', encoding='utf-8') as fh:
            fh.write(data)
        im = self.png()
        bg = Image.new('RGBA', im.size, (120, 124, 130, 255))
        bg.alpha_composite(im)
        bg.convert('RGB').save(os.path.join(PREV, id + '.png'))
        if colours is None:
            colours = [c for c, _ in sorted(self.fills.items(), key=lambda kv: -kv[1])][:6]
        INDEX.append(dict(id=id, file=fn, kind=kind, where_used=where_used,
                          real_size_metres=list(size_m), colours=colours, notes=notes))
        kb = len(data.encode('utf-8')) / 1024
        print('%-38s %6.1f KB %s' % (fn, kb, '  <-- TOO BIG' if kb >= 40 else ''))
        return kb


# ---- shared bits used across pieces -------------------------------------------

def port_logo(c, cx, cy, r, ring=None):
    """Ashford Port mark: white 'A' over waves on blue #2c6480."""
    c.circle(cx, cy, r, '#2c6480', stroke=ring, sw=r * 0.06 if ring else 0)
    # the A: two legs and a crossbar, drawn as one polygon
    t = r * 0.62
    pts = [(cx, cy - t), (cx + t * 0.62, cy + t * 0.35), (cx + t * 0.36, cy + t * 0.35), (cx + t * 0.22, cy + t * 0.05),
           (cx - t * 0.22, cy + t * 0.05), (cx - t * 0.36, cy + t * 0.35), (cx - t * 0.62, cy + t * 0.35)]
    c.poly(pts, '#ffffff')
    c.poly([(cx, cy - t * 0.42), (cx + t * 0.13, cy - t * 0.12), (cx - t * 0.13, cy - t * 0.12)], '#2c6480')
    for k in range(2):
        yy = cy + t * (0.52 + k * 0.26)
        w = t * (1.25 - k * 0.25)
        pts = [(cx - w + i * (2 * w / 24), yy + math.sin(i / 24 * math.pi * 4) * t * 0.06) for i in range(25)]
        c.poly(pts, None, stroke='#ffffff', sw=t * 0.09, closed=False)


def iso6346(owner_cat, serial):
    """ISO 6346 check digit for e.g. 'KSTU', '482910'."""
    vals, v = {}, 10
    for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        if v % 11 == 0:
            v += 1
        vals[ch] = v
        v += 1
    s = 0
    for i, ch in enumerate(owner_cat + serial):
        s += (vals[ch] if ch.isalpha() else int(ch)) * (2 ** i)
    return (s % 11) % 10


def write_index():
    with open(os.path.join(ROOT, 'index.json'), 'w', encoding='utf-8') as fh:
        json.dump(INDEX, fh, indent=1)
    kinds = []
    for e in INDEX:
        if e['kind'] not in kinds:
            kinds.append(e['kind'])
    h = ['<!doctype html><html><head><meta charset="utf-8"><title>Sundown Range - printed matter</title><style>',
         'body{font-family:Arial,sans-serif;margin:20px;background:#eee;color:#222}h2{margin-top:40px;border-bottom:2px solid #999}',
         '.g{display:flex;flex-wrap:wrap;gap:16px}.p{width:620px;background:#fff;border:1px solid #ccc;padding:8px}',
         '.pair{display:flex;gap:6px}.pair div{flex:1;display:flex;align-items:center;justify-content:center;padding:10px;min-height:120px}',
         '.l{background:#f4f1ea}.d{background:#1b1d22}.pair img{max-width:100%;max-height:340px}.m{font-size:12px;color:#555;margin-top:6px}',
         '</style></head><body><h1>Sundown Range - printed matter (%d pieces)</h1><p>Each piece is shown on a light and a dark ground. Sizes are real-world metres.</p>' % len(INDEX)]
    for k in kinds:
        h.append('<h2>%s</h2><div class="g">' % esc(k))
        for e in INDEX:
            if e['kind'] != k:
                continue
            h.append('<div class="p"><b>%s</b><div class="pair"><div class="l"><img src="%s" alt=""></div><div class="d"><img src="%s" alt=""></div></div>'
                     '<div class="m">%s x %s m - %s<br>%s</div></div>' % (
                         esc(e['id']), e['file'], e['file'], e['real_size_metres'][0], e['real_size_metres'][1],
                         esc(e['where_used']), esc(e['notes'])))
        h.append('</div>')
    h.append('</body></html>')
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(h))
    with open(os.path.join(ROOT, 'tools', 'all_text.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(ALL_TEXT))
