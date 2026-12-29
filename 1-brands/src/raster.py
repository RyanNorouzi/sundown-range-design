"""Preview rasteriser for the subset of SVG that svg.py emits. Only for judging the work (contact sheets);
approximate: group opacity multiplies down, dashes are ignored, strokes use round joins."""
import math
import re
import numpy as np
from PIL import Image, ImageDraw

NAMED = {'none': None, 'white': '#ffffff', 'black': '#000000', 'transparent': None}


def col(c):
    c = NAMED.get(c, c)
    if c is None:
        return None
    c = c.lstrip('#')
    if len(c) == 3:
        c = ''.join(x * 2 for x in c)
    return np.array([int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)], float) / 255.0


def mat_mul(a, b):
    return a @ b


def parse_tf(s):
    m = np.eye(3)
    if not s:
        return m
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', s):
        v = [float(x) for x in re.split(r'[\s,]+', args.strip()) if x]
        t = np.eye(3)
        if name == 'translate':
            t[0, 2] = v[0]; t[1, 2] = v[1] if len(v) > 1 else 0
        elif name == 'scale':
            t[0, 0] = v[0]; t[1, 1] = v[1] if len(v) > 1 else v[0]
        elif name == 'rotate':
            a = math.radians(v[0]); c, s_ = math.cos(a), math.sin(a)
            r = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
            if len(v) == 3:
                t1 = np.eye(3); t1[0, 2] = v[1]; t1[1, 2] = v[2]
                t2 = np.eye(3); t2[0, 2] = -v[1]; t2[1, 2] = -v[2]
                r = t1 @ r @ t2
            t = r
        elif name == 'matrix':
            t = np.array([[v[0], v[2], v[4]], [v[1], v[3], v[5]], [0, 0, 1]])
        elif name == 'skewX':
            t[0, 1] = math.tan(math.radians(v[0]))
        elif name == 'skewY':
            t[1, 0] = math.tan(math.radians(v[0]))
        m = m @ t
    return m


def path_polys(d):
    """flatten path data into list of (points, closed)"""
    toks = re.findall(r'[MLHVQCZmlhvqcz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?', d)
    out = []
    cur = []
    i = 0
    cmd = None
    x = y = 0
    sx = sy = 0

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in 'Zz':
                if cur:
                    out.append((cur, True))
                cur = []
                x, y = sx, sy
                continue
        rel = cmd.islower()
        cu = cmd.upper()
        bx, by = (x, y) if rel else (0, 0)
        if cu == 'M':
            if cur:
                out.append((cur, False))
            x, y = bx + num(), by + num(); sx, sy = x, y
            cur = [(x, y)]
            cmd = 'l' if rel else 'L'
        elif cu == 'L':
            x, y = bx + num(), by + num(); cur.append((x, y))
        elif cu == 'H':
            x = bx + num(); cur.append((x, y))
        elif cu == 'V':
            y = by + num(); cur.append((x, y))
        elif cu == 'Q':
            cx, cy, ex, ey = bx + num(), by + num(), bx + num(), by + num()
            for k in range(1, 7):
                tt = k / 6
                cur.append(((1 - tt) ** 2 * x + 2 * (1 - tt) * tt * cx + tt * tt * ex, (1 - tt) ** 2 * y + 2 * (1 - tt) * tt * cy + tt * tt * ey))
            x, y = ex, ey
        elif cu == 'C':
            c1x, c1y, c2x, c2y, ex, ey = [v + (bx if j % 2 == 0 else by) for j, v in enumerate([num() for _ in range(6)])]
            for k in range(1, 11):
                tt = k / 10; u = 1 - tt
                cur.append((u ** 3 * x + 3 * u * u * tt * c1x + 3 * u * tt * tt * c2x + tt ** 3 * ex,
                            u ** 3 * y + 3 * u * u * tt * c1y + 3 * u * tt * tt * c2y + tt ** 3 * ey))
            x, y = ex, ey
        else:
            i += 1
    if cur:
        out.append((cur, False))
    return out


def shape_polys(el):
    a = el.a
    t = el.tag
    g = lambda k, dflt=0.0: float(a.get(k, dflt))
    if t == 'path':
        return path_polys(a['d'])
    if t == 'rect':
        x, y, w, h = g('x'), g('y'), g('width'), g('height')
        rx = float(a['rx']) if 'rx' in a else 0
        if rx:
            import svg
            return path_polys(svg.rrect_d(x, y, w, h, rx))
        return [([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)]
    if t in ('circle', 'ellipse'):
        cx, cy = g('cx'), g('cy')
        rx = g('r') if t == 'circle' else g('rx')
        ry = g('r') if t == 'circle' else g('ry')
        n = 48
        return [([(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)], True)]
    return []


class Ctx:
    def __init__(self, w, h, scale, bg):
        self.W, self.H = int(w * scale), int(h * scale)
        self.img = np.ones((self.H, self.W, 3)) * col(bg)
        self.ids = {}
        self.grads = {}


def bbox_of(polys):
    xs = [p[0] for pl, _ in polys for p in pl]
    ys = [p[1] for pl, _ in polys for p in pl]
    return min(xs), min(ys), max(xs), max(ys)


def paint(ctx, mask, paint_spec, op, polys_user, M):
    if paint_spec is None or op <= 0:
        return
    if mask is None:
        return
    m, (x0, y0) = mask
    if m.size == 0:
        return
    h, w = m.shape
    if isinstance(paint_spec, str) and paint_spec.startswith('url('):
        gid = paint_spec[5:-1]
        gr = ctx.grads.get(gid)
        if gr is None:
            return
        colimg = grad_fill(ctx, gr, polys_user, M, x0, y0, w, h)
    else:
        c = col(paint_spec)
        if c is None:
            return
        colimg = c[None, None, :]
    region = ctx.img[y0:y0 + h, x0:x0 + w]
    if colimg.ndim == 3 and colimg.shape[0] == h and colimg.shape[-1] == 4:
        a = m[..., None] * op * colimg[..., 3:4]
        region[:] = region * (1 - a) + colimg[..., :3] * a
    else:
        a = m[..., None] * op
        region[:] = region * (1 - a) + colimg * a


def grad_fill(ctx, gr, polys_user, M, x0, y0, w, h):
    el = gr
    stops = []
    for s in el.ch:
        if s.tag == 'stop':
            stops.append((float(s.a['offset']), col(s.a['stop-color']), float(s.a.get('stop-opacity', 1))))
    ys, xs = np.mgrid[y0:y0 + h, x0:x0 + w]
    # pixel -> user space
    Mi = np.linalg.inv(M)
    ux = Mi[0, 0] * xs + Mi[0, 1] * ys + Mi[0, 2]
    uy = Mi[1, 0] * xs + Mi[1, 1] * ys + Mi[1, 2]
    if el.a.get('gradientUnits') != 'userSpaceOnUse':
        bx0, by0, bx1, by1 = bbox_of(polys_user)
        ux = (ux - bx0) / max(1e-6, bx1 - bx0)
        uy = (uy - by0) / max(1e-6, by1 - by0)
    if el.tag == 'linearGradient':
        X1, Y1 = float(el.a.get('x1', 0)), float(el.a.get('y1', 0))
        X2, Y2 = float(el.a.get('x2', 1)), float(el.a.get('y2', 0))
        dx, dy = X2 - X1, Y2 - Y1
        t = ((ux - X1) * dx + (uy - Y1) * dy) / max(1e-9, dx * dx + dy * dy)
    else:
        cx, cy, r = float(el.a.get('cx', .5)), float(el.a.get('cy', .5)), float(el.a.get('r', .5))
        t = np.sqrt((ux - cx) ** 2 + (uy - cy) ** 2) / r
    t = np.clip(t, 0, 1)
    out = np.zeros((h, w, 4))
    offs = [s[0] for s in stops]
    for ch in range(3):
        out[..., ch] = np.interp(t, offs, [s[1][ch] for s in stops])
    out[..., 3] = np.interp(t, offs, [s[2] for s in stops])
    return out


def fill_mask(ctx, polys_px, rule='nonzero'):
    xs = [p[0] for pl in polys_px for p in pl]
    ys = [p[1] for pl in polys_px for p in pl]
    if not xs:
        return None
    x0, y0 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1)
    x1, y1 = min(ctx.W, int(max(xs)) + 2), min(ctx.H, int(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0:
        return None
    acc = np.zeros((y1 - y0, x1 - x0), bool)
    for pl in polys_px:
        if len(pl) < 3:
            continue
        im = Image.new('1', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(im).polygon([(px - x0, py - y0) for px, py in pl], fill=1)
        acc ^= np.array(im, bool)
    return acc.astype(float), (x0, y0)


def stroke_mask(ctx, polys_px, width, cap):
    xs = [p[0] for pl, _ in polys_px for p in pl]
    ys = [p[1] for pl, _ in polys_px for p in pl]
    if not xs:
        return None
    pad = width + 2
    x0, y0 = max(0, int(min(xs) - pad)), max(0, int(min(ys) - pad))
    x1, y1 = min(ctx.W, int(max(xs) + pad) + 1), min(ctx.H, int(max(ys) + pad) + 1)
    if x1 <= x0 or y1 <= y0:
        return None
    im = Image.new('L', (x1 - x0, y1 - y0), 0)
    dr = ImageDraw.Draw(im)
    wi = max(1, int(round(width)))
    for pl, closed in polys_px:
        pts = [(px - x0, py - y0) for px, py in pl]
        if closed:
            pts = pts + [pts[0]]
        if len(pts) >= 2:
            dr.line(pts, fill=255, width=wi, joint='curve')
        r = width / 2
        if (cap == 'round' or len(pts) == 1 or (len(pts) == 2 and pts[0] == pts[1])) and not closed:
            for (px, py) in (pts[0], pts[-1]):
                dr.ellipse([px - r, py - r, px + r, py + r], fill=255)
    return np.array(im, float) / 255.0, (x0, y0)


def render_el(ctx, el, M, op, inherited):
    t = el.tag
    if t in ('title', 'defs', '#text', 'linearGradient', 'radialGradient', 'stop'):
        return
    a = el.a
    st = dict(inherited)
    for k in ('fill', 'stroke', 'stroke-width', 'stroke-linecap', 'fill-rule'):
        if k in a:
            st[k] = a[k]
    M2 = M @ parse_tf(a.get('transform'))
    op2 = op * float(a.get('opacity', 1))
    if t in ('g', 'svg'):
        for c in el.ch:
            render_el(ctx, c, M2, op2, st)
        return
    if t == 'use':
        ref = ctx.ids.get(a['href'][1:])
        if ref is not None:
            # attributes on <use> are inherited by the referenced element when it lacks them
            render_el(ctx, ref, M2, op2, st)
        return
    polys = shape_polys(el)
    if not polys:
        return
    S = ctx.scale

    def tx(pl):
        return [(M2[0, 0] * x + M2[0, 1] * y + M2[0, 2], M2[1, 0] * x + M2[1, 1] * y + M2[1, 2]) for x, y in pl]
    px = [(tx(pl), cl) for pl, cl in polys]
    fill = a.get('fill', st.get('fill', '#000'))
    if fill not in (None, 'none'):
        fo = float(a.get('fill-opacity', 1))
        paint(ctx, fill_mask(ctx, [p for p, _ in px]), fill, op2 * fo, polys, M2)
    stroke = a.get('stroke', st.get('stroke'))
    if stroke not in (None, 'none'):
        sw = float(a.get('stroke-width', st.get('stroke-width', 1)))
        scale = math.sqrt(abs(np.linalg.det(M2[:2, :2])))
        so = float(a.get('stroke-opacity', 1))
        paint(ctx, stroke_mask(ctx, px, sw * scale, a.get('stroke-linecap', st.get('stroke-linecap', 'butt'))), stroke, op2 * so, polys, M2)


def collect(ctx, el):
    if 'id' in getattr(el, 'a', {}):
        if el.tag in ('linearGradient', 'radialGradient'):
            ctx.grads[el.a['id']] = el
        else:
            ctx.ids[el.a['id']] = el
    for c in getattr(el, 'ch', []):
        collect(ctx, c)


def render(doc, px_width, bg='#ffffff', ss=2):
    scale = px_width * ss / doc.w
    ctx = Ctx(doc.w, doc.h, scale, bg)
    ctx.scale = scale
    root = doc.root()
    collect(ctx, root)
    M = np.diag([scale, scale, 1.0])
    for c in root.ch:
        if c.tag == 'defs':
            continue
        render_el(ctx, c, M, 1.0, {})
    im = Image.fromarray((np.clip(ctx.img, 0, 1) * 255).astype(np.uint8))
    return im.resize((max(1, ctx.W // ss), max(1, ctx.H // ss)), Image.LANCZOS)
