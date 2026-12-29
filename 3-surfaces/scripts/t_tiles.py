"""Ceramic and glass tile surfaces: subway tile, diner checker, terracotta
octagon-and-dot, pool mosaic. Run: python t_tiles.py [name ...]"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from lib import (N, ao_from_height, blur, clamp01, fnoise, grid, hash01, hexrgb, lerp,
                 save_tile, smoothstep, voronoi, white)
from t_brick import course_layout, rect_fields


def wrap_lines(seed, count, length, width, n=N, angle_spread=np.pi, curvy=0.0):
    """Random thin scratches drawn with wrap-around. Returns float mask 0..1."""
    r = np.random.default_rng(seed)
    S = 2
    im = Image.new("L", (n * S, n * S), 0)
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = r.random(2) * n
        a = r.random() * angle_spread
        L = length * (0.3 + r.random())
        pts = []
        steps = 6
        for k in range(steps + 1):
            t = k / steps
            aa = a + curvy * np.sin(t * 3 + r.random())
            pts.append((x + np.cos(aa) * L * t, y + np.sin(aa) * L * t))
        val = int(80 + r.random() * 175)
        wdt = max(1, int(width * S * (0.5 + r.random())))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                d.line([((px + ox) * S, (py + oy) * S) for px, py in pts], fill=val, width=wdt)
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255.0


def ceramic(seed, x0, y0, w, h, bid, grout, glaze_cols, grout_col, *, cushion=4.0, var=0.05,
            craze=0.15, chip=0.6, dirt=0.4, gloss=0.1, biscuit="#d9cfc0", wave=1.0):
    u, v, d = rect_fields(x0, y0, w, h)
    return ceramic_from_d(seed, d, bid, grout, glaze_cols, grout_col, cushion=cushion, var=var,
                          craze=craze, chip=chip, dirt=dirt, gloss=gloss, biscuit=biscuit, wave=wave)


def ceramic_from_d(seed, d, bid, grout, glaze_cols, grout_col, *, cushion=4.0, var=0.05, craze=0.15,
                   chip=0.6, dirt=0.4, gloss=0.1, biscuit="#d9cfc0", wave=1.0, pick=None):
    r1 = hash01(bid, seed)
    r2 = hash01(bid, seed + 1)
    r3 = hash01(bid, seed + 2)
    half = grout / 2
    chipn = np.maximum(0, fnoise(seed + 5, 2.0, 10, 160) - 2.0) * 6 * chip
    dd = d - chipn
    face = smoothstep(half, half + cushion, dd)
    chipped = (chipn > 0.5) & (d < half + cushion + 4)
    pal = np.array([hexrgb(c) for c in glaze_cols])
    if pick is None:
        pick = np.minimum((r1 * len(pal)).astype(int), len(pal) - 1)
    col = pal[pick] * (1 + var * (r2 - 0.5) * 2)[..., None]
    # glaze: slight pooling darker near edges, tiny pinholes
    col = col * (0.93 + 0.07 * smoothstep(half, half + cushion * 2.5, dd))[..., None]
    pin = blur(white(seed + 6), 0.6)
    col = np.where((pin > 0.5 + 0.46)[..., None], col * 0.85, col)
    # crazing on some tiles
    if craze > 0:
        F1, F2, *_ = voronoi(seed + 7, 40)
        cr = (1 - smoothstep(0.0, 1.3, F2 - F1)) * (r3 < craze)
        col = col * (1 - 0.18 * cr)[..., None]
    else:
        cr = 0
    gc = hexrgb(grout_col) * (1 + 0.07 * fnoise(seed + 8, 1.2, 40, 400))[..., None]
    grime = clamp01(0.5 + 0.5 * fnoise(seed + 9, 2.4, 1, 14))
    gc = lerp(gc, hexrgb("#4a4238"), grime * dirt)
    color = lerp(gc, col, face)
    color = np.where((chipped & (face > 0.2))[..., None], hexrgb(biscuit), color)
    # surface grime film on glaze
    film = clamp01(0.5 + 0.5 * fnoise(seed + 10, 2.0, 2, 60))
    color = lerp(color, hexrgb("#6f6556"), film * dirt * 0.12 * face)
    # height: glazed face with a gentle wave per tile
    wv = fnoise(seed + 11, 2.6, 6, 40) * 0.025 * wave
    height = lerp(0.25 + 0.03 * fnoise(seed + 12, 1.0, 60, 400), 0.85 + wv, face)
    height = height - 0.3 * chipped * face
    ao = ao_from_height(height, 3, 1.0)
    color = color * ao[..., None]
    rough = lerp(np.full_like(d, 0.92), gloss + 0.06 * film * dirt + 0.04 * (r2 - 0.5), face)
    rough = np.where(chipped, 0.85, rough)
    return clamp01(color), clamp01(height), clamp01(rough), dict(face=face, grime=grime)


# ----------------------------------------------------------------- tiles
def tile_subway():
    S = N / 8  # 150 mm -> tile 1.2 m
    ch = N / 16
    pat = [(0 if k % 2 == 0 else S / 2, [S] * 8) for k in range(16)]
    x0, y0, w, h, bid = course_layout(pat, ch, N)
    c, hh, r, info = ceramic(701, x0, y0, w, h, bid, grout=2.5 * N / 1200,
                             glaze_cols=["#e9e6dc", "#ece9e1", "#e4e0d4", "#efede6"],
                             grout_col="#bdb5a6", cushion=3.5, var=0.03, craze=0.08, dirt=0.45)
    save_tile("tile_subway_white", c, hh, r,
              "Bar toilets and kitchens, diner back walls, metro-style underpasses, prison showers",
              [1.2, 1.2],
              "150x75 mm glazed white wall tiles, running bond, cushion edges, greyed grout, "
              "faint crazing on a few tiles, glaze waviness in the height map for wobbly reflections.")


def tile_checker():
    S = N / 4  # 300 mm squares, tile 1.2 m
    pat = [(0, [S] * 4) for _ in range(4)]
    x0, y0, w, h, bid = course_layout(pat, S, N)
    ix = np.round(x0 / S).astype(int)
    iy = np.round(y0 / S).astype(int)
    pick = (ix + iy) % 2
    u, v, d = rect_fields(x0, y0, w, h)
    c, hh, r, info = ceramic_from_d(702, d, bid, grout=3 * N / 1200, glaze_cols=["#e6e1d3", "#1d1c1b"],
                                    grout_col="#8a8478", cushion=2.5, var=0.04, craze=0.0, dirt=0.6,
                                    gloss=0.18, pick=pick, chip=0.8)
    # foot traffic: worn matte patches and fine scratches, black heel scuffs
    wear = clamp01(0.5 + 0.5 * fnoise(703, 2.2, 1, 8))
    scr = wrap_lines(704, 1400, 50, 0.5) * 0.8
    scuff = wrap_lines(705, 140, 14, 1.6, curvy=0.25)
    scuff = blur(scuff, 1.4) * 0.8
    face = info["face"]
    c = lerp(c, np.where((pick == 1)[..., None], c * 1.5 + 0.05, c * 0.9), scr * 0.35 * face)
    c = lerp(c, hexrgb("#2a2622"), scuff * 0.5 * (pick == 0) * face)
    c = lerp(c, hexrgb("#7a7264"), wear * 0.12 * face)
    r = clamp01(r + 0.25 * wear * face + 0.3 * scr * face)
    hh = hh - 0.02 * scr * face
    save_tile("tile_checker_diner", c, hh, r,
              "Diners, bar floors, the Velvet Mirage washrooms, barber shop",
              [1.2, 1.2],
              "300 mm black and cream glazed floor tiles in a checkerboard, dirty grout, foot-worn matte "
              "zones, fine scratches and black heel scuffs on the light squares.")


def tile_octagon_terracotta():
    C = N / 4  # 300 mm octagons, tile 1.2 m
    x, y = grid()
    cx = np.floor(x / C)
    cy = np.floor(y / C)
    dx = x - (cx + 0.5) * C
    dy = y - (cy + 0.5) * C
    ax, ay = np.abs(dx), np.abs(dy)
    s = ax + ay
    b = 0.19 * C
    a = C - b
    oct_ = s < a
    d_oct = np.minimum(np.minimum(C / 2 - ax, C / 2 - ay), (a - s) / np.sqrt(2))
    d_dot = (s - a) / np.sqrt(2)
    d = np.where(oct_, d_oct, d_dot)
    # ids: octagon = cell, dot = nearest corner
    kx = np.where(dx > 0, cx + 1, cx) % 4
    ky = np.where(dy > 0, cy + 1, cy) % 4
    bid = np.where(oct_, (cx % 4) * 4 + (cy % 4), 100 + kx * 4 + ky).astype(np.int64)
    # hand-made edges: wobble the distance
    d = d + 1.6 * fnoise(711, 1.8, 10, 200)
    grout = 10 * N / 1200
    half = grout / 2
    face = smoothstep(half, half + 3, d)
    r1 = hash01(bid, 712)
    r2 = hash01(bid, 713)
    base_oct = np.array([hexrgb(c) for c in ["#b8643b", "#c0703f", "#a85a35", "#c87b4a", "#9e5232"]])
    pi = np.minimum((r1 * 5).astype(int), 4)
    col = base_oct[pi] * (0.9 + 0.2 * r2)[..., None]
    # saltillo-style clouding, dark burn spots, lime pops
    cloud = fnoise(714, 2.2, 6, 120)
    col = col * (1 + 0.1 * cloud)[..., None]
    burn = smoothstep(1.4, 2.4, fnoise(715, 2.4, 8, 90))
    col = lerp(col, col * np.array([0.55, 0.45, 0.4]), burn * 0.7)
    pops = blur(white(716), 0.9)
    col = np.where((pops > 0.5 + 0.36)[..., None], col * 1.18 + 0.04, col)
    dotc = np.array([hexrgb(c) for c in ["#2f6f86", "#2a6a80", "#33788c"]])
    dc = dotc[np.minimum((r1 * 3).astype(int), 2)] * (0.92 + 0.12 * r2)[..., None]
    dc = dc * (1 + 0.05 * fnoise(717, 1.5, 30, 300))[..., None]
    col = np.where(oct_[..., None], col, dc)
    gc = hexrgb("#9d968a") * (1 + 0.08 * fnoise(718, 1.0, 40, 400))[..., None]
    gc = lerp(gc, hexrgb("#5d554a"), clamp01(0.5 + 0.5 * fnoise(719, 2.4, 1, 12)) * 0.5)
    color = lerp(gc, col, face)
    # patchy sealer: glossy and slightly darker in places, worn dull in traffic
    seal = clamp01(0.5 + 0.6 * fnoise(720, 2.3, 2, 40))
    color = color * (1 - 0.08 * seal * face * oct_)[..., None]
    pits = np.maximum(0, fnoise(721, 1.0, 120, 600) - 2.3)
    color = color * (1 - 0.4 * np.minimum(pits, 1) * face)[..., None]
    height = lerp(0.2 + 0.05 * fnoise(722, 1.0, 50, 400),
                  0.8 + 0.05 * cloud * 0.5 + 0.03 * fnoise(723, 2.4, 4, 40) - 0.3 * np.minimum(pits, 1), face)
    height = np.where(oct_ | (face < 0.5), height, height + 0.03)
    color = color * ao_from_height(height, 4, 1.0)[..., None]
    rough = lerp(np.full_like(d, 0.95), np.where(oct_, 0.75 - 0.35 * seal, 0.2), face)
    save_tile("tile_octagon_terracotta", clamp01(color), clamp01(height), clamp01(rough),
              "Desert diners and motels on the highway, Mexican-style cantina floors, courtyard patios",
              [1.2, 1.2],
              "Hand-made terracotta octagons (300 mm) with small teal glazed dot inserts, wide grey grout, "
              "clouding, burn marks and lime pops, patchy worn sealer (roughness varies).")


def tile_pool_mosaic():
    # 25 mm glass mosaic on 300 mm sheets; sheets sit 1-2 px out of line
    n_t = 24
    S = N / n_t
    x, y = grid()
    sheet_x = np.floor(x / (N / 2))
    sheet_y = np.floor(y / (N / 2))
    sid = (sheet_x * 2 + sheet_y).astype(np.int64)
    offx = (hash01(sid, 731) - 0.5) * 2.5
    offy = (hash01(sid, 732) - 0.5) * 2.5
    xs = x - offx
    ys = y - offy
    ix = np.floor(xs / S)
    iy = np.floor(ys / S)
    x0 = ix * S + offx
    y0 = iy * S + offy
    bid = ((ix % n_t) * n_t + (iy % n_t)).astype(np.int64)
    u, v, d = rect_fields(x0, y0, np.full_like(x, S), np.full_like(x, S))
    cols = ["#2f8fb0"] * 5 + ["#3593b3"] * 4 + ["#2a87a9"] * 4 + ["#4aaccb", "#1f7397", "#5bb7d0", "#16627f"]
    c, hh, r, info = ceramic_from_d(733, d, bid, grout=2.2 * N / 600, glaze_cols=cols, grout_col="#c9c6bb",
                                    cushion=2.0, var=0.05, craze=0.0, dirt=0.35, gloss=0.05, chip=0.3,
                                    biscuit="#9cc9d4", wave=2.5)
    # glass: lighter flecks inside each tile, slight sparkle
    fl = smoothstep(1.6, 2.4, fnoise(734, 1.2, 60, 500)) * info["face"]
    c = lerp(c, hexrgb("#b7e4ef"), fl * 0.35)
    # limescale line where water sits + green tint in grout
    algae = clamp01(0.5 + 0.5 * fnoise(735, 2.3, 2, 30)) * (1 - info["face"])
    c = lerp(c, hexrgb("#6d8a6a"), algae * 0.4)
    save_tile("tile_pool_mosaic", c, hh, r,
              "Penthouse pool, hotel pools, seaside showers, bar back splash",
              [0.6, 0.6],
              "25 mm glass mosaic in eight blues, laid in 300 mm sheets that sit slightly out of line "
              "(visible as faint grout jogs), greenish grout, glassy flecks.")


ALL = {f.__name__: f for f in [tile_subway, tile_checker, tile_octagon_terracotta, tile_pool_mosaic]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
