"""Brick and block tiles: several bonds, herringbone paving, prison blockwork.

Layouts are analytic: every pixel finds its brick rectangle (x0, y0, w, h)
in tile-periodic coordinates, so courses always close exactly at the tile edge.
Run: python t_brick.py [id ...]
"""
import sys

import numpy as np

from lib import (N, ao_from_height, blur, clamp01, fnoise, grid, hash01, hexrgb,
                 lerp, save_tile, smoothstep, white)


# --------------------------------------------------------------- layouts
def course_layout(pattern, course_h, period_w):
    """pattern: list per course of (offset_px, [brick widths px]) - widths sum to period_w.
    Returns x0, y0, w, h, id arrays (px)."""
    x, y = grid()
    nc = len(pattern)
    c = np.floor(y / course_h).astype(np.int64) % nc
    x0 = np.zeros_like(x)
    w = np.zeros_like(x)
    bid = np.zeros(x.shape, np.int64)
    for k, (off, widths) in enumerate(pattern):
        m = c == k
        edges = np.concatenate([[0], np.cumsum(widths)])
        xs = (x[m] - off) % period_w
        j = np.searchsorted(edges, xs, side="right") - 1
        x0[m] = x[m] - (xs - edges[j])
        w[m] = np.asarray(widths)[j]
        bid[m] = k * 1000 + j
    y0 = np.floor(y / course_h) * course_h
    h = np.full_like(x, course_h)
    return x0, y0, w, h, bid


def herringbone_layout(W):
    """90-degree herringbone of 2:1 pavers; W = short side px. Period 4W must divide N."""
    x, y = grid()
    X = x / W
    Y = y / W
    j = np.floor(Y)
    xp = X - j
    r = np.mod(xp, 4.0)
    base = X - r  # x where the 4-wide row segment starts (in W)
    horiz = r < 2
    vA = (r >= 2) & (r < 3)
    # horizontal: [base, base+2] x [j, j+1]
    x0 = np.where(horiz, base, 0)
    y0 = np.where(horiz, j, 0)
    w = np.where(horiz, 2.0, 1.0)
    h = np.where(horiz, 1.0, 2.0)
    # vertical V_{j-2}: x in [base+2, base+3], y in [j-1, j+1]
    x0 = np.where(vA, base + 2, x0)
    y0 = np.where(vA, j - 1, y0)
    vB = r >= 3
    x0 = np.where(vB, base + 3, x0)
    y0 = np.where(vB, j, y0)
    kind = np.where(horiz, 0, 1)
    bid = (np.mod(np.round(x0), 64) * 64 + np.mod(np.round(y0), 64)).astype(np.int64) * 2 + kind
    return x0 * W, y0 * W, w * W, h * W, bid, kind


def rect_fields(x0, y0, w, h):
    x, y = grid()
    u = x - x0
    v = y - y0
    d = np.minimum(np.minimum(u, w - u), np.minimum(v, h - v))
    return u, v, d


# --------------------------------------------------------------- material
def brick_surface(seed, layout, joint, palette, mortar_col, *, size_m, chip=1.0, grime=0.5,
                  bevel=5.0, mortar_recess=0.32, rough_brick=0.88, clinker=0.06, speck=1.0,
                  flash=0.35, face_noise=1.0, header_tint=None, header_mask=None, speck_c=1.0, pit_amt=1.0, face_h=1.0):
    x0, y0, w, h, bid = layout[:5]
    u, v, d = rect_fields(x0, y0, w, h)
    r1 = hash01(bid, seed)
    r2 = hash01(bid, seed + 1)
    r3 = hash01(bid, seed + 2)
    r4 = hash01(bid, seed + 3)

    # ragged edges: perturb distance with noise so arrises are chipped
    edge_n = fnoise(seed + 10, beta=1.6, fmin=8, fmax=260) * 1.2 + fnoise(seed + 11, 1.0, 60, 500) * 0.5
    chips = np.maximum(0, fnoise(seed + 12, beta=2.2, fmin=6, fmax=90) - 1.75) * 7 * chip
    dd = d + edge_n * chip - chips
    half = joint / 2.0
    face = smoothstep(half, half + bevel, dd)             # 0 in joint, 1 on face
    in_mortar = 1 - smoothstep(half - 0.6, half + 0.8, dd)

    # per-brick colour: palette pick + jitter
    pal = np.array([hexrgb(c) for c in palette])
    pi = np.minimum((r1 * len(pal)).astype(int), len(pal) - 1)
    col = pal[pi]
    col = col * (0.86 + 0.28 * r2)[..., None]
    if clinker > 0:
        cl = (r3 < clinker)[..., None]
        col = np.where(cl, col * np.array([0.66, 0.6, 0.62]), col)
    if header_tint is not None and header_mask is not None:
        col = np.where(header_mask[..., None], col * hexrgb(header_tint) / 0.7, col)
    # fire flash: one end of each brick darker
    t = np.where(r4 > 0.5, u / w, 1 - u / w)
    col = col * (1 - flash * smoothstep(0.55, 1.0, t) * (r3 > 0.4))[..., None]
    # mottling and sand speckle
    mott = fnoise(seed + 20, beta=2.4, fmin=10, fmax=200)
    col = col * (1 + 0.07 * mott * face_noise)[..., None]
    sp = blur(white(seed + 21), 0.8)
    sp = (sp - sp.mean()) / sp.std()
    sp = 0.5 + 0.5 * np.tanh(sp * 0.6)
    dark_sp = (sp < 0.5 - 0.42 + 0.03 * speck)
    light_sp = (sp > 0.5 + 0.44 - 0.02 * speck)
    col = np.where(dark_sp[..., None], col * (1 - 0.14 * speck_c), col)
    col = np.where(light_sp[..., None], np.minimum(col * (1 + 0.12 * speck_c) + 0.02, 1), col)
    fine = fnoise(seed + 22, beta=1.2, fmin=100, fmax=420)
    col = col * (1 + 0.04 * fine)[..., None]
    # pits on the face
    pits = np.maximum(0, fnoise(seed + 23, beta=1.0, fmin=120, fmax=700) - 2.6) * pit_amt
    col = col * (1 - 0.5 * np.minimum(pits, 1))[..., None]

    # mortar: grainy, slightly darker in the shadow under each brick
    mc = hexrgb(mortar_col)
    mn = fnoise(seed + 30, beta=1.2, fmin=60, fmax=400) * 0.06 + fnoise(seed + 31, 2.0, 4, 60) * 0.05
    mortar = mc * (1 + mn)[..., None]
    mspk = blur(white(seed + 32), 0.7) < 0.36
    mortar = np.where(mspk[..., None], mortar * 0.8, mortar)

    color = lerp(mortar, col, face)

    # height
    fh = 0.82 + (0.05 * mott * face_noise + 0.04 * fine) * face_h - 0.35 * np.minimum(pits, 1)
    mh = mortar_recess + 0.06 * fnoise(seed + 33, beta=1.2, fmin=40)
    height = lerp(mh, fh, face)
    height = height - 0.12 * np.minimum(chips, 1.0) * (1 - in_mortar)

    # grime: large-scale dirt + run-off streaks, gathers in mortar joints
    big = fnoise(seed + 40, beta=2.6, fmin=1, fmax=12)
    streak = fnoise(seed + 41, beta=2.0, fmin=2, fmax=120, sx=0.6, sy=8)
    g = clamp01(0.5 + 0.35 * big + 0.25 * streak)
    ao = ao_from_height(height, 4, 1.2)
    color = color * ao[..., None]
    dirt = hexrgb("#3a3128")
    color = lerp(color, dirt, (g * grime * 0.45) * (0.6 + 0.6 * in_mortar))

    rough = clamp01(rough_brick + 0.06 * mott - 0.1 * (r3 < clinker) + 0.07 * in_mortar)
    return clamp01(color), clamp01(height), rough, dict(face=face, mortar=in_mortar, d=d, bid=bid, u=u, v=v, w=w, h=h)


# --------------------------------------------------------------- tiles
def brick_stretcher():
    P = N
    cw = N / 8.0
    ch = N / 24.0
    pat = [(0 if k % 2 == 0 else cw / 2, [cw] * 8) for k in range(24)]
    lay = course_layout(pat, ch, P)
    c, h, r, _ = brick_surface(101, lay, joint=10 * N / 1800, size_m=1.8, chip=0.6, bevel=2.5,
                               palette=["#9a4a32", "#a5553a", "#8c4430", "#b0603f", "#94503a", "#7e3d2c"],
                               mortar_col="#b9b0a2", grime=0.55)
    save_tile("brick_stretcher_red", c, h, r,
              "Ashford City terraces, shop backs, bar exteriors, alley walls",
              [1.8, 1.8],
              "Running (stretcher) bond, 215x65 mm red-brown bricks, 10 mm recessed grey mortar, "
              "fire-flashed ends, chipped arrises, rain grime streaks. 8 bricks x 24 courses per tile.")


def brick_flemish():
    P = N
    S = N * 225 / 1350
    H = S / 2
    ch = N / 18.0
    pat = []
    for k in range(18):
        off = 0 if k % 2 == 0 else (S + H) / 2
        pat.append((off, [S, H] * 4))
    lay = course_layout(pat, ch, P)
    x0, y0, w, hh, bid = lay
    header = w < S * 0.75
    c, h, r, _ = brick_surface(202, lay, joint=10 * N / 1350, size_m=1.35,
                               palette=["#c2925c", "#b98654", "#cc9e68", "#ad7a4b", "#c69a6e"],
                               mortar_col="#d4cbb8", grime=0.45, bevel=2.5, header_tint="#857060", chip=0.6, speck_c=0.6,
                               header_mask=header, flash=0.2, clinker=0.03)
    save_tile("brick_flemish_buff", c, h, r,
              "Old seafront buildings, the Ashford Herald building, harbour master's house",
              [1.35, 1.35],
              "Flemish bond: stretcher + header in every course, buff/yellow stock bricks with darker "
              "burnt headers (a classic decorative look), lime mortar. 4 pairs x 18 courses per tile.")


def brick_english():
    P = N
    S = N / 8.0
    H = S / 2
    ch = N / 24.0
    pat = []
    for k in range(24):
        if k % 2 == 0:
            pat.append((0, [S] * 8))
        else:
            pat.append((H / 2, [H] * 16))
    lay = course_layout(pat, ch, P)
    c, h, r, info = brick_surface(303, lay, joint=10 * N / 1800, size_m=1.8, chip=0.6,
                                  palette=["#6b2f24", "#7a372a", "#5d2a22", "#84402f", "#4f2620"],
                                  mortar_col="#8f8a80", grime=1.0, bevel=2.5, clinker=0.1, flash=0.45,
                                  rough_brick=0.8)
    # soot / industrial blackening, heavier toward the top of each tile period is NOT wanted
    # (would show repetition) -> use isotropic large noise only
    soot = clamp01(0.5 + 0.5 * fnoise(333, beta=2.4, fmin=2, fmax=20))
    c = lerp(c, hexrgb("#1d1a18"), soot * 0.16)
    save_tile("brick_english_engineering", c, h, r,
              "Container port warehouses, rail sheds, Fort Redmesa outbuildings, prison outer wall",
              [1.8, 1.8],
              "English bond (alternate stretcher and header courses), dark engineering bricks with "
              "clinker blacks, sooty industrial grime, grey cement mortar.")


def brick_common_painted():
    P = N
    S = N / 8.0
    H = S / 2
    ch = N / 24.0
    pat = []
    for k in range(24):
        if k % 6 == 0:
            pat.append((H / 2 if (k // 6) % 2 else 0, [H] * 16))
        else:
            pat.append((0 if k % 2 else S / 2, [S] * 8))
    lay = course_layout(pat, ch, P)
    c0, h, r, info = brick_surface(404, lay, joint=10 * N / 1800, size_m=1.8,
                                   palette=["#93503a", "#a0583e", "#87472f"],
                                   mortar_col="#a9a294", grime=0.2, bevel=2.5, chip=0.6)
    # thick white paint, peeling in a few coherent patches to reveal brick
    paint = hexrgb("#e8e2d4")
    half = 10 * N / 1800 / 2
    arr = (1 - smoothstep(half, half + 7, info["d"])) * smoothstep(0.2, 0.6, info["face"])
    zones = fnoise(412, 2.6, 1, 6)
    pn = (0.55 * fnoise(405, beta=2.2, fmin=6, fmax=60) + 0.22 * fnoise(406, 1.4, 40, 350)
          + 1.1 * arr + 0.12 * zones + 0.5 * (hash01(info["bid"], 77) > 0.9))
    peeled = smoothstep(1.4, 1.47, pn)
    edge = smoothstep(1.25, 1.4, pn) - peeled  # lifted, cracked paint rim
    crack = smoothstep(2.0, 2.4, fnoise(410, 1.0, 80, 500)) * smoothstep(0.9, 1.4, pn)
    pcol = paint * (1 + 0.03 * fnoise(407, 1.2, 50, 400))[..., None]
    pcol = pcol * (0.86 + 0.14 * info["face"])[..., None]  # paint pools darker in joints
    dirt = clamp01(0.5 + 0.4 * fnoise(408, 2.5, 1, 10) + 0.35 * fnoise(409, 2, 2, 100, sx=0.6, sy=8))
    pcol = lerp(pcol, hexrgb("#8b8272"), dirt * 0.28)
    # thin, worn paint on brick arrises lets the red ghost through
    worn = clamp01(0.5 + 0.5 * fnoise(411, 2.0, 4, 120)) * smoothstep(0.85, 0.95, h) * 0.35
    pcol = lerp(pcol, c0 * 1.3 + 0.1, worn)
    pcol = pcol * (1 - 0.3 * crack)[..., None]
    c = lerp(pcol, c0, peeled)
    c = c * (1 - 0.3 * edge)[..., None]
    h = h + 0.05 * (1 - peeled) + 0.06 * edge
    r = lerp(np.full_like(r, 0.6) + 0.1 * dirt, r, peeled)
    save_tile("brick_common_whitewashed", c, h, r,
              "Seaside cafes, beach hut backs, bar courtyards, motel walls",
              [1.8, 1.8],
              "Common (American) bond with a header course every sixth course, painted off-white "
              "and peeling in a few patches to show the red brick underneath, dirty run-off streaks.")


def paving_herringbone():
    W = N / 16  # 100 mm -> tile 1.6 m
    lay = herringbone_layout(W)
    c, h, r, info = brick_surface(505, lay, joint=4 * N / 1600, size_m=1.6, speck_c=0.6,
                                  palette=["#9c5a3e", "#a8664a", "#8a4e37", "#b07050", "#7d4532", "#956048"],
                                  mortar_col="#8a8173", grime=0.7, bevel=2.5, chip=0.9, mortar_recess=0.25,
                                  flash=0.15)
    # foot traffic wear: smooth, lighter, less rough tops; sand in joints
    wear = clamp01(0.5 + 0.5 * fnoise(506, 2.4, 1, 10))
    c = lerp(c, c * 1.12 + 0.02, wear * info["face"] * 0.5)
    sand = hexrgb("#b9a27c")
    c = lerp(c, sand * (1 + 0.1 * fnoise(507, 0.8, 100))[..., None], info["mortar"] * 0.7)
    # gum spots
    gum = smoothstep(2.9, 3.1, fnoise(508, 0.5, 60, 300)) * info["face"]
    c = lerp(c, hexrgb("#5b5650"), gum * 0.7)
    r = clamp01(r - 0.15 * wear * info["face"])
    save_tile("paving_herringbone_clay", c, h, r,
              "Pedestrian streets, Ashford plaza, bar terraces, airport forecourt",
              [1.6, 1.6],
              "90-degree herringbone clay pavers 200x100 mm, sand-swept joints, worn smooth where people "
              "walk, a few flattened gum spots.")


def block_prison():
    S = N / 4.0  # 400 mm module, tile 1.6 m
    ch = N / 8.0
    pat = [(0 if k % 2 == 0 else S / 2, [S] * 4) for k in range(8)]
    lay = course_layout(pat, ch, N)
    c, h, r, info = brick_surface(606, lay, joint=10 * N / 1600, size_m=1.6,
                                  palette=["#9d9a92", "#a3a098", "#96938b"], mortar_col="#8d8a83",
                                  grime=0.3, bevel=2.5, chip=0.6, clinker=0.0, flash=0.0, speck=3.0,
                                  face_noise=0.6, mortar_recess=0.55, face_h=0.5, pit_amt=0.5, speck_c=0.5)
    # many coats of institutional paint: pale green-grey, glossy-ish, pores still show
    paint = hexrgb("#a9b7a0")
    pores = np.maximum(0, fnoise(607, 0.7, 150) - 1.6)
    pc = paint * (1 + 0.025 * fnoise(608, 1.5, 20, 400))[..., None]
    pc = pc * (1 - 0.35 * np.minimum(pores, 1))[..., None]
    pc = pc * (0.85 + 0.15 * info["face"])[..., None]
    # scuffs at random heights (tile repeats vertically every 1.6 m, keep them faint)
    scuff = clamp01(fnoise(609, 1.8, 6, 300, sx=3, sy=0.25) - 1.4)
    pc = lerp(pc, hexrgb("#6d6f66"), scuff * 0.4)
    grime = clamp01(0.5 + 0.5 * fnoise(610, 2.2, 2, 20))
    pc = lerp(pc, hexrgb("#7d8476"), grime * 0.12)
    h = h - 0.15 * np.minimum(pores, 1)
    r = clamp01(0.45 + 0.1 * grime + 0.3 * np.minimum(pores, 1) + 0.1 * scuff)
    save_tile("block_painted_prison", pc, h, r,
              "Prison cell blocks and corridors, Fort Redmesa barracks, service corridors",
              [1.6, 1.6],
              "390x190 mm concrete blocks in running bond with flush struck joints, under thick coats "
              "of pale green institutional paint; open pores, scuffs, grime.")


ALL = {f.__name__: f for f in [brick_stretcher, brick_flemish, brick_english, brick_common_painted,
                               paving_herringbone, block_prison]}

if __name__ == "__main__":
    names = sys.argv[1:] or list(ALL)
    for n in names:
        ALL[n]()
