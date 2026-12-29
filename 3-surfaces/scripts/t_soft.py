"""Terrazzo, carpet and wallpaper tiles. All patterns are original and drawn
procedurally with Pillow at 2x then reduced (anti-aliasing); every shape is
drawn at the nine wrap offsets so the tile is seamless.
Run: python t_soft.py [name ...]"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from lib import (N, ao_from_height, blur, clamp01, fnoise, grid, hash01, hexrgb, lerp, sample,
                 save_tile, smoothstep, warp, white)

S2 = 2  # supersampling


def wrapped(draw_fn, size=N, mode="RGB", bg=0):
    """Return (image, draw-helper). draw_fn(d, ox, oy) is called at nine offsets."""
    im = Image.new(mode, (size * S2, size * S2), bg)
    d = ImageDraw.Draw(im)
    for ox in (-size, 0, size):
        for oy in (-size, 0, size):
            draw_fn(d, ox * S2, oy * S2)
    return im


def to_arr(im):
    a = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255.0
    return a


def rand_poly(r, cx, cy, rad, k=None):
    k = k or r.integers(5, 9)
    ang = np.sort(r.random(k) * 2 * np.pi)
    rr = rad * (0.55 + 0.45 * r.random(k))
    return [(cx + np.cos(a) * q, cy + np.sin(a) * q) for a, q in zip(ang, rr)]


# -------------------------------------------------------------- terrazzo
def terrazzo(tid, seed, matrix_hex, chips, size_m, where, notes, brass=False, chip_scale=1.0,
             count=5200):
    r = np.random.default_rng(seed)
    pxmm = N / (size_m * 1000)
    shapes = []
    for _ in range(count):
        # log-normal size, mostly small, few big
        mm = np.exp(r.normal(np.log(6 * chip_scale), 0.55))
        mm = min(mm, 40 * chip_scale)
        rad = mm * pxmm / 2
        cx, cy = r.random(2) * N
        cols, weights = zip(*chips)
        ci = r.choice(len(cols), p=np.array(weights) / sum(weights))
        c = hexrgb(cols[ci]) * (0.85 + 0.3 * r.random())
        shapes.append((rand_poly(r, cx, cy, rad), tuple(int(v * 255) for v in np.clip(c, 0, 1)), rad))
    shapes.sort(key=lambda s: -s[2])   # big first, small chips fill in around them

    def draw(d, ox, oy):
        for poly, col, rad in shapes:
            px = [((x * S2) + ox, (y * S2) + oy) for x, y in poly]
            xs = [p[0] for p in px]
            ys = [p[1] for p in px]
            if max(xs) < 0 or min(xs) > N * S2 or max(ys) < 0 or min(ys) > N * S2:
                continue
            d.polygon(px, fill=col)

    mask_shapes = wrapped(lambda d, ox, oy: [d.polygon([((x * S2) + ox, (y * S2) + oy) for x, y in p], fill=255)
                                               for p, _, _ in shapes], mode="L")
    chip_im = wrapped(draw)
    chip = to_arr(chip_im)
    m = to_arr(mask_shapes)
    mc = hexrgb(matrix_hex)
    mat = mc * (1 + 0.04 * fnoise(seed + 1, 1.2, 30, 450) + 0.015 * fnoise(seed + 2, 2.4, 1, 12))[..., None]
    sand = blur(white(seed + 3), 0.6)
    mat = mat * (0.95 + 0.1 * sand)[..., None]
    col = lerp(mat, chip, m)
    # polish: tiny pits in matrix, faint swirl marks from grinder
    pits = smoothstep(0.9, 0.97, sand) * (1 - m)
    col = col * (1 - 0.25 * pits)[..., None]
    x, y = grid()
    swirl = np.zeros_like(x)
    rr = np.random.default_rng(seed + 4)
    for _ in range(10):
        cx, cy = rr.random(2) * N
        R = 60 + rr.random() * 120
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                dd = np.sqrt((x - cx - ox) ** 2 + (y - cy - oy) ** 2)
                swirl = np.maximum(swirl, np.exp(-((dd - R) / 1.2) ** 2) * 0.5)
    dirt = clamp01(0.5 + 0.5 * fnoise(seed + 5, 2.5, 1, 8))
    col = lerp(col, hexrgb("#7a756c"), dirt * 0.05)
    height = 0.8 + 0.01 * m - 0.25 * pits
    rough = clamp01(0.16 + 0.06 * (1 - m) + 0.4 * pits + 0.12 * dirt + 0.12 * swirl)
    if brass:
        de = np.minimum(np.minimum(x, N - 1 - x), np.minimum(y, N - 1 - y))
        strip = 1 - smoothstep(1.2, 2.2, de)
        bc = hexrgb("#a8894a") * (0.9 + 0.15 * fnoise(seed + 6, 1.0, 50, 400))[..., None]
        col = lerp(col, bc, strip)
        rough = lerp(rough, 0.3, strip)
        height = height + 0.03 * strip
    save_tile(tid, clamp01(col), clamp01(height), rough, where, [size_m, size_m], notes, normal_depth=4)


def terrazzo_airport():
    terrazzo("terrazzo_airport_grey", 1001, "#cfcbc2",
             [("#f2efe8", 4), ("#3b3a38", 3), ("#8d8a83", 3), ("#b7a48a", 2), ("#6f7f86", 1), ("#a14b37", 0.4)],
             1.2, "Sundown Regional Airport concourse, bank hall, Halcyon Tower lobby, city hall",
             "Polished cement terrazzo, light grey matrix with white marble, black, grey, buff and a few "
             "slate-blue and red chips; brass divider strips on the tile edges (a 1.2 m grid), grinder swirls "
             "in the roughness map.", brass=True, chip_scale=1.5, count=14000)


def terrazzo_rose():
    terrazzo("terrazzo_rose_bar", 1002, "#c49a8c",
             [("#f4ece6", 3), ("#7d2e2b", 2), ("#2a2224", 2), ("#d9b48c", 2), ("#9e6b62", 2)],
             1.0, "Velvet Mirage club floor, old cinema foyer, hotel bar, diner entrance",
             "Warm rose-pink terrazzo with cream, oxblood, near-black and sand chips, larger chip mix, no "
             "divider strips.", chip_scale=2.4, count=4200)


# -------------------------------------------------------------- carpet
def fibre(seed, strength=1.0):
    """Cut-pile fibre look: high frequency noise + tuft clusters."""
    a = fnoise(seed, 0.8, 120, 520)
    b = fnoise(seed + 1, 1.6, 40, 200)
    return a * 0.7 + b * 0.3


def carpet_hotel():
    """Original art-deco 'sunburst lattice' carpet: burgundy field, gold fans, teal pips."""
    T = N * S2
    field = (92, 22, 34)
    gold = (196, 150, 72)
    teal = (40, 96, 98)
    dark = (52, 12, 22)
    cream = (220, 196, 150)
    rep = 2           # motif repeats per tile (each ~0.45 m)
    C = T // rep

    def draw(d, ox, oy):
        for i in range(rep):
            for j in range(rep):
                cx = i * C + ox
                cy = j * C + oy
                # diamond lattice lines (double line)
                for w, col in ((int(C * 0.035), gold), (int(C * 0.012), dark)):
                    d.line([(cx, cy + C / 2), (cx + C / 2, cy), (cx + C, cy + C / 2), (cx + C / 2, cy + C),
                            (cx, cy + C / 2)], fill=col, width=w, joint="curve")
                # centre medallion: fan of rays (sunburst) in the middle of each diamond
                mx, my = cx + C / 2, cy + C / 2
                R = C * 0.27
                d.ellipse([mx - R * 1.05, my - R * 1.05, mx + R * 1.05, my + R * 1.05], fill=dark)
                for k in range(16):
                    a0 = k * np.pi / 8
                    a1 = a0 + np.pi / 16
                    col = gold if k % 2 == 0 else cream
                    d.polygon([(mx, my), (mx + np.cos(a0) * R, my + np.sin(a0) * R),
                               (mx + np.cos(a1) * R, my + np.sin(a1) * R)], fill=col)
                r2 = R * 0.38
                d.ellipse([mx - r2, my - r2, mx + r2, my + r2], fill=teal)
                r3 = R * 0.16
                d.ellipse([mx - r3, my - r3, mx + r3, my + r3], fill=gold)
                # half-fans at lattice corners (a fan opening up from each node)
                for (nx, ny, base) in ((cx, cy, 0), (cx + C, cy, 0), (cx, cy + C, 0), (cx + C, cy + C, 0)):
                    rr = C * 0.12
                    d.ellipse([nx - rr, ny - rr, nx + rr, ny + rr], fill=teal)
                    rr2 = rr * 0.55
                    d.ellipse([nx - rr2, ny - rr2, nx + rr2, ny + rr2], fill=cream)
                # pips along the lattice
                for t in np.linspace(0.18, 0.82, 4):
                    for (ax, ay, bx, by) in ((cx, cy + C / 2, cx + C / 2, cy), (cx + C / 2, cy, cx + C, cy + C / 2),
                                             (cx + C, cy + C / 2, cx + C / 2, cy + C), (cx + C / 2, cy + C, cx, cy + C / 2)):
                        px = ax + (bx - ax) * t
                        py = ay + (by - ay) * t
                        # pips sit inside the diamond, offset toward its centre
                        qx = px + (mx - px) * 0.14
                        qy = py + (my - py) * 0.14
                        rp = C * 0.012
                        d.ellipse([qx - rp, qy - rp, qx + rp, qy + rp], fill=cream)
                # small scattered stars in the side triangles
                for (sx, sy) in ((cx + C / 2, cy + C * 0.06), (cx + C / 2, cy + C * 0.94),
                                 (cx + C * 0.06, cy + C / 2), (cx + C * 0.94, cy + C / 2)):
                    pass

    im = wrapped(draw, bg=field)
    pat = to_arr(im)
    # tufting: wobble the pattern edges by a few px, soften
    dx = fnoise(1101, 1.5, 30, 300) * 1.4
    dy = fnoise(1102, 1.5, 30, 300) * 1.4
    pat = warp(pat, dx, dy)
    pat = blur(pat, 0.9)
    fb = fibre(1103)
    col = pat * (1 + 0.12 * fb)[..., None]
    # pile shading (crushed patches look lighter/darker)
    shade = fnoise(1104, 2.4, 2, 30)
    col = col * (1 + 0.06 * shade)[..., None]
    grime = clamp01(0.5 + 0.5 * fnoise(1105, 2.5, 1, 8))
    col = lerp(col, hexrgb("#2a1c18"), grime * 0.12)
    height = clamp01(0.6 + 0.2 * fb + 0.05 * shade)
    rough = clamp01(0.95 + 0.04 * fb)
    save_tile("carpet_hotel_sunburst", clamp01(col), height, rough,
              "Hotel corridors, the casino-style back room of the Velvet Mirage, cinema, airport lounge",
              [0.9, 0.9],
              "Original art-deco carpet: burgundy field, gold double diamond lattice, sunburst medallions with "
              "teal centres, cream pips. Tufted edges, cut-pile fibre noise, pile shading.", normal_depth=3)


def carpet_office():
    """Loop-pile carpet tiles (500 mm) laid quarter-turn: direction alternates."""
    T = N // 2
    x, y = grid()
    ci = (np.floor(x / T) + np.floor(y / T)).astype(int) % 2
    lu = np.where(ci == 0, x, y)
    lv = np.where(ci == 0, y, x)
    rows = 512 / 120.0  # ~4 px per loop row
    pitch = T / 128.0
    loopv = 0.5 + 0.5 * np.sin(2 * np.pi * lv / pitch)
    loopu = 0.5 + 0.5 * np.sin(2 * np.pi * lu / (pitch * 1.3) + 1.7 * np.sin(2 * np.pi * lv / pitch))
    loops = loopv * (0.6 + 0.4 * loopu)
    fb = fibre(1201)
    hue = fnoise(1202, 1.0, 60, 500)  # heather: random mix of two yarns
    base_a = hexrgb("#4f5660")
    base_b = hexrgb("#6a717a")
    col = lerp(base_a, base_b, smoothstep(-0.3, 0.6, hue))
    fleck = smoothstep(2.0, 2.4, fnoise(1203, 0.8, 100, 500))
    col = lerp(col, hexrgb("#2f5a7a"), fleck * 0.8)
    col = col * (0.72 + 0.4 * loops)[..., None] * (1 + 0.1 * fb)[..., None]
    # tile seams: hairline where 500 mm tiles butt, slight shade difference per tile (pile direction)
    de = np.minimum(np.mod(x, T), T - np.mod(x, T))
    de = np.minimum(de, np.minimum(np.mod(y, T), T - np.mod(y, T)))
    seam = 1 - smoothstep(0.3, 1.5, de)
    col = col * np.where(ci == 0, 1.0, 0.94)[..., None]
    col = col * (1 - 0.35 * seam)[..., None]
    # traffic soiling and one or two faint spills
    soil = clamp01(0.5 + 0.5 * fnoise(1204, 2.4, 1, 6))
    col = lerp(col, hexrgb("#3b372f"), soil * 0.15)
    spill = np.zeros_like(soil)
    height = clamp01(0.4 + 0.4 * loops + 0.1 * fb - 0.3 * seam)
    rough = clamp01(0.96 + 0.03 * fb)
    save_tile("carpet_office_loop", clamp01(col), height, rough,
              "Ashford Parcel depot office, police station, bank back office, airport admin, fort HQ",
              [1.0, 1.0],
              "Grey heather loop-pile carpet tiles, 500 mm, laid quarter-turn so the loop rows alternate "
              "direction and every other tile reads slightly darker; blue flecks, traffic soiling, no spills (add stains as decals so they do not repeat).", normal_depth=3)


# -------------------------------------------------------------- wallpaper
def paper_fibre(seed):
    return fnoise(seed, 1.2, 80, 500) * 0.6 + fnoise(seed + 1, 2.0, 10, 100) * 0.4


def roll_seam(x, at):
    d = np.abs(x - at)
    d = np.minimum(d, N - d)
    return 1 - smoothstep(0.3, 1.6, d), np.exp(-d / 6)


def damask_motif(d, cx, cy, W, H, col, rnd):
    """Mirror-symmetric ornament drawn around (cx, cy); W, H motif box."""
    def mirror(pts):
        return [(2 * cx - x, y) for x, y in pts]

    def leaf(x0, y0, length, ang, wid):
        pts = []
        for t in np.linspace(0, 1, 14):
            w = np.sin(np.pi * t) ** 0.8 * wid
            px = x0 + np.cos(ang) * length * t
            py = y0 + np.sin(ang) * length * t
            pts.append((px - np.sin(ang) * w, py + np.cos(ang) * w))
        for t in np.linspace(1, 0, 14):
            w = np.sin(np.pi * t) ** 0.8 * wid
            px = x0 + np.cos(ang) * length * t
            py = y0 + np.sin(ang) * length * t
            pts.append((px + np.sin(ang) * w, py - np.cos(ang) * w))
        return pts

    def scroll(x0, y0, r0, turns, ang0, width):
        pts = []
        for t in np.linspace(0, 1, 40):
            a = ang0 + t * turns * 2 * np.pi
            rr = r0 * (1 - 0.75 * t)
            pts.append((x0 + np.cos(a) * rr, y0 + np.sin(a) * rr))
        return pts

    # stem
    d.line([(cx, cy - H * 0.42), (cx, cy + H * 0.38)], fill=col, width=int(W * 0.025))
    # crown of petals on top
    for k in range(5):
        a = -np.pi / 2 + (k - 2) * 0.32
        p = leaf(cx, cy - H * 0.28, H * 0.17, a, W * 0.035)
        d.polygon(p, fill=col)
    # pairs of leaves along the stem (mirrored)
    specs = [(-0.14, -2.45, 0.3, 0.085), (0.04, -2.85, 0.34, 0.1), (0.2, 2.6, 0.27, 0.075), (0.31, -2.2, 0.18, 0.06)]
    for (yy, ang, ln, wd) in specs:
        ang = ang + (rnd.random() - 0.5) * 0.2
        p = leaf(cx, cy + H * yy, H * ln, ang, W * wd)
        d.polygon(p, fill=col)
        d.polygon(mirror(p), fill=col)
    # scrolls
    for (yy, rr, ang0) in ((-0.02, 0.12, 0.3), (0.25, 0.09, -0.5)):
        sc = scroll(cx - W * 0.22, cy + H * yy, W * rr, 1.1, ang0, 3)
        d.line(sc, fill=col, width=int(W * 0.02), joint="curve")
        d.line(mirror(sc), fill=col, width=int(W * 0.02), joint="curve")
    # base: urn-like lozenge
    base = [(cx, cy + H * 0.34), (cx - W * 0.09, cy + H * 0.42), (cx, cy + H * 0.47)]
    d.polygon(base + mirror(base[::-1]), fill=col)
    # ogee cartouche frame: two mirrored S-curves with leaflets along them
    fr = []
    for tt in np.linspace(0, 1, 60):
        fx = cx - W * (0.44 * np.sin(np.pi * tt) ** 0.85 + 0.04 * np.sin(3 * np.pi * tt))
        fy = cy - H * 0.5 + H * tt
        fr.append((fx, fy))
    d.line(fr, fill=col, width=int(W * 0.022), joint="curve")
    d.line(mirror(fr), fill=col, width=int(W * 0.022), joint="curve")
    for tt in np.linspace(0.12, 0.88, 7):
        k = int(tt * 59)
        fx, fy = fr[k]
        p = leaf(fx, fy, H * 0.07, np.pi + 0.6 * (tt - 0.5) * 2 + 2.2, W * 0.022)
        d.polygon(p, fill=col)
        d.polygon(mirror(p), fill=col)
        p = leaf(fx, fy, H * 0.06, -0.4 - 0.5 * (tt - 0.5), W * 0.02)
        d.polygon(p, fill=col)
        d.polygon(mirror(p), fill=col)
    # little dots
    for (xx, yy) in ((0.3, -0.3), (0.36, 0.1), (0.18, 0.42)):
        r_ = W * 0.018
        for sx in (-1, 1):
            px = cx + sx * W * xx
            py = cy + H * yy
            d.ellipse([px - r_, py - r_, px + r_, py + r_], fill=col)


def wallpaper_damask():
    T = N * S2
    ground = (88, 28, 34)
    flock = (122, 42, 46)
    rnd = np.random.default_rng(1301)

    def draw(d, ox, oy):
        W = T / 2
        H = T / 2
        # drop match: motifs at (W/2, H/2) and (W, H) spacing on a half-drop grid
        for (cx, cy) in ((W * 0.5, H * 0.5), (W * 1.5, H * 1.5), (W * 1.5, H * 0.5 - H * 0), (W * 0.5, H * 1.5)):
            pass
        for i in range(2):
            for j in range(2):
                cx = (i + 0.5) * W + ox
                cy = (j + 0.5) * H + (H / 2 if i % 2 else 0) + oy
                damask_motif(d, cx, cy, W * 0.95, H * 0.95, flock, np.random.default_rng(1301))
                # small filler sprig between motifs
                fx = cx + W / 2
                fy = cy + H / 2 * (1 if i % 2 == 0 else -1) * 0 + (H / 2 if i % 2 == 0 else 0)

    im = wrapped(draw, bg=ground)
    mask_im = wrapped(lambda d, ox, oy: draw_mask(d, ox, oy, T), mode="L")
    pat = to_arr(im)
    m = to_arr(mask_im)
    pf = paper_fibre(1302)
    col = pat * (1 + 0.04 * pf)[..., None]
    # flock is velvety: fine noise on motif only
    fl = fnoise(1303, 0.6, 150, 500)
    col = col * (1 + 0.08 * fl * m)[..., None]
    # fading, nicotine, a roll seam every 0.53 m (tile width), seam slightly lifted
    x, y = grid()
    seam, near = roll_seam(x, 0)
    fade = clamp01(0.5 + 0.5 * fnoise(1304, 2.5, 1, 6))
    col = lerp(col, hexrgb("#6e4a3c"), fade * 0.15)
    col = col * (1 - 0.35 * seam)[..., None] * (1 + 0.05 * near)[..., None]
    height = clamp01(0.5 + 0.25 * m + 0.03 * pf + 0.15 * near * 0.5 - 0.2 * seam)
    rough = clamp01(0.75 + 0.2 * m)
    save_tile("wallpaper_damask_oxblood", clamp01(col), height, rough,
              "Velvet Mirage lounge, hotel rooms, Mason's mother's front room, old bank boardroom",
              [0.53, 0.53],
              "Original mirror-symmetric damask ornament in raised oxblood flock on a deep red ground, "
              "half-drop repeat, faded patches, one vertical roll seam per 0.53 m width (slightly lifted).",
              normal_depth=4)


def draw_mask(d, ox, oy, T):
    W = T / 2
    H = T / 2
    for i in range(2):
        for j in range(2):
            cx = (i + 0.5) * W + ox
            cy = (j + 0.5) * H + (H / 2 if i % 2 else 0) + oy
            damask_motif(d, cx, cy, W * 0.95, H * 0.95, 255, np.random.default_rng(1301))


def wallpaper_stripe():
    x, y = grid()
    u = x / N  # one tile = one 0.53 m roll width
    # stripe recipe across the roll (fractions)
    bands = [(0.0, 0.12, "#c9a24f"), (0.12, 0.135, "#7c5a2a"), (0.135, 0.36, "#e8dcc0"),
             (0.36, 0.375, "#7c5a2a"), (0.375, 0.5, "#c9a24f"), (0.5, 0.62, "#c9a24f"),
             (0.62, 0.635, "#7c5a2a"), (0.635, 0.86, "#e8dcc0"), (0.86, 0.875, "#7c5a2a"), (0.875, 1.0, "#c9a24f")]
    col = np.zeros(x.shape + (3,), np.float32)
    for a, b, c in bands:
        m = smoothstep(a - 0.0008, a + 0.0008, u) * (1 - smoothstep(b - 0.0008, b + 0.0008, u))
        col += m[..., None] * hexrgb(c)
    # small printed diamonds in the cream bands
    di = np.abs(np.mod(u * 8, 1.0) - 0.5) * 2
    dj = np.abs(np.mod(y / N * 16, 1.0) - 0.5) * 2
    diamond = (di + dj < 0.22) & (((u > 0.135) & (u < 0.36)) | ((u > 0.635) & (u < 0.86)))
    col = np.where(diamond[..., None], hexrgb("#b88f45"), col)
    pf = paper_fibre(1401)
    col = col * (1 + 0.035 * pf)[..., None]
    # sun fading in tall soft bands + nicotine yellowing + water tide mark is avoided (would repeat)
    fade = clamp01(0.5 + 0.5 * fnoise(1402, 2.4, 1, 10, sx=0.3, sy=4))
    col = lerp(col, col * 0.85 + hexrgb("#e0d4b0") * 0.2, fade * 0.5)
    col = lerp(col, hexrgb("#9a7a3c"), 0.08 + 0.08 * clamp01(0.5 + 0.5 * fnoise(1403, 2.5, 1, 6)))
    seam, near = roll_seam(x, 0)
    col = col * (1 - 0.3 * seam)[..., None]
    height = clamp01(0.5 + 0.05 * pf + 0.1 * near - 0.2 * seam)
    rough = clamp01(0.8 + 0.05 * pf)
    save_tile("wallpaper_motel_stripe", clamp01(col), height, rough,
              "Highway motel rooms, diner back office, taxi firm waiting room, prison visitors' room",
              [0.53, 0.53],
              "Regency-style stripe in mustard and cream with brown pinstripes and small printed diamonds, "
              "sun-faded in soft vertical bands, nicotine-yellowed, roll seam at the tile edge.", normal_depth=3)


def wallpaper_geo70():
    T = N * S2
    ground = (226, 210, 176)
    c1 = (196, 104, 40)
    c2 = (122, 66, 34)
    c3 = (214, 160, 60)
    rep = 2
    C = T / rep

    def draw(d, ox, oy):
        for i in range(rep):
            for j in range(rep):
                cx = i * C + ox
                cy = j * C + oy
                # quarter-circle arcs from each corner -> interlocking rounded cross
                for (ax, ay, start) in ((cx, cy, 0), (cx + C, cy, 90), (cx + C, cy + C, 180), (cx, cy + C, 270)):
                    for k, (rr, col) in enumerate(((0.5, c2), (0.42, c1), (0.34, c3), (0.26, ground))):
                        R = C * rr
                        d.pieslice([ax - R, ay - R, ax + R, ay + R], start, start + 90, fill=col)
                # centre disc with rings
                mx, my = cx + C / 2, cy + C / 2
                for rr, col in ((0.2, c2), (0.16, ground), (0.12, c1), (0.06, c3)):
                    R = C * rr
                    d.ellipse([mx - R, my - R, mx + R, my + R], fill=col)

    pat = to_arr(wrapped(draw, bg=ground))
    pf = paper_fibre(1501)
    col = pat * (1 + 0.04 * pf)[..., None]
    # slightly off-register print: shift the dark ink a pixel
    col = lerp(col, np.roll(col, 1, axis=1), 0.15)
    fade = clamp01(0.5 + 0.5 * fnoise(1502, 2.5, 1, 8))
    col = lerp(col, col * 0.8 + 0.18, fade * 0.25)
    x, y = grid()
    seam, near = roll_seam(x, 0)
    col = col * (1 - 0.3 * seam)[..., None]
    lum = pat.mean(-1)
    height = clamp01(0.5 + 0.04 * pf + 0.04 * (lum < 0.6) + 0.1 * near - 0.2 * seam)
    rough = clamp01(0.55 + 0.1 * (lum > 0.7) + 0.05 * pf)   # vinyl-coated, a bit shiny
    save_tile("wallpaper_geo_seventies", clamp01(col), height, rough,
              "Ashford Parcel break room, cheap flats, the bait shop back room, old radio studio",
              [0.53, 0.53],
              "Original 1970s-style vinyl wallpaper: interlocking quarter-circle rings and target discs in "
              "orange, brown and mustard on cream, slightly off-register print, faded, roll seam at tile edge.",
              normal_depth=3)


ALL = {f.__name__: f for f in [terrazzo_airport, terrazzo_rose, carpet_hotel, carpet_office,
                               wallpaper_damask, wallpaper_stripe, wallpaper_geo70]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
