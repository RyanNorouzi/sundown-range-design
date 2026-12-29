"""Wood surfaces: weathered pier decking, varnished bar panelling, painted
clapboard, oak herringbone parquet. Run: python t_wood.py [name ...]"""
import sys

import numpy as np

from lib import (N, ao_from_height, blur, clamp01, fnoise, grid, hash01, hexrgb, lerp, sample,
                 save_tile, smoothstep, white)
from t_brick import herringbone_layout, rect_fields


class Grain:
    """Periodic base fields reused for every board; each board samples them at its
    own random offset so no two boards look alike."""

    def __init__(self, seed):
        self.warp = fnoise(seed, 2.2, 1, 60, sx=14, sy=0.8)      # long wavy figure
        self.fib = fnoise(seed + 1, 1.0, 30, 500, sx=25, sy=1)   # fibres / pores
        self.chk = fnoise(seed + 2, 1.6, 4, 300, sx=30, sy=1)    # checks (cracks)
        self.mot = fnoise(seed + 3, 2.4, 2, 40, sx=3, sy=1)      # colour mottle
        self.seed = seed

    def board(self, u, v, bid, ring_k=0.09, along_x=True, knots=0.25, board_w=None):
        if not along_x:
            u, v = v, u
        ox = hash01(bid, self.seed + 10) * N
        oy = hash01(bid, self.seed + 11) * N
        su = u + ox
        sv = v * 0.9 + oy
        w = sample(self.warp, su, sv)
        f = sample(self.fib, su, sv)
        ck = sample(self.chk, su, sv)
        mo = sample(self.mot, su, sv)
        # ring coordinate: distance from a pith line off the board + figure warp
        pith = (hash01(bid, self.seed + 12) - 0.5) * 3 * (board_w or 100)
        cut = 0.4 + 1.6 * hash01(bid, self.seed + 13)    # flat vs quarter sawn look
        r = np.sqrt((v - pith) ** 2 + (cut * 40) ** 2) * ring_k + w * 1.4
        ring = r - np.floor(r)
        late = smoothstep(0.55, 0.9, ring) * (1 - smoothstep(0.93, 1.0, ring))
        # knots: a few dark ellipses with swirling rings
        kn = np.zeros_like(u)
        if knots > 0:
            has = hash01(bid, self.seed + 14) < knots
            kx = hash01(bid, self.seed + 15) * 1024
            ky = (hash01(bid, self.seed + 16) * 0.6 + 0.2) * (board_w or 100)
            du = (np.mod(u - kx, 1024) - 512) / 9.0
            dv = (v - ky) / 6.0
            dk = np.sqrt(du * du + dv * dv)
            kn = (1 - smoothstep(0.6, 1.3, dk)) * has
            halo = np.exp(-dk / 3) * has
            late = clamp01(late + 0.6 * halo * (0.5 + 0.5 * np.sin(dk * 3)))
        return dict(late=late, fib=f, check=ck, mot=mo, knot=kn, ring=ring)


# -------------------------------------------------------------- decking
def deck_layout(board_px, gap_px, joist_px, seed):
    """Boards along x, staggered butt joints over joists. Returns x0, y0, w, h, bid."""
    x, y = grid()
    row = np.floor(y / board_px).astype(np.int64)
    nrows = int(round(N / board_px))
    njo = int(round(N / joist_px))
    r = np.random.default_rng(seed)
    x0 = np.zeros_like(x)
    w = np.zeros_like(x)
    bid = np.zeros(x.shape, np.int64)
    for k in range(nrows):
        m = row == k
        # 1 or 2 butt joints per row, on joists
        nj = 1 + (r.random() < 0.5)
        js = np.sort(r.choice(njo, nj, replace=False)) * joist_px + joist_px * 0.5
        edges = np.concatenate([js, [js[0] + N]])
        xs = x[m]
        xx = np.where(xs < js[0], xs + N, xs)
        j = np.searchsorted(edges, xx, side="right") - 1
        x0[m] = edges[j] - np.where(xs < js[0], N, 0)
        w[m] = edges[j + 1] - edges[j]
        bid[m] = k * 16 + j
    y0 = row * board_px
    return x0, y0.astype(np.float32), w, np.full_like(x, board_px), bid


def wood_deck():
    bp = N / 12.0             # 146 mm board pitch -> tile 1.752 m
    gap = 6 * N / 1168
    jp = N / 6.0              # joists every 292 mm, nails at each
    x0, y0, w, h, bid = deck_layout(bp, gap, jp, 901)
    u, v, d = rect_fields(x0, y0, w, h)
    G = Grain(902)
    g = G.board(u, v, bid, ring_k=0.06, board_w=bp, knots=0.35)
    # gap is only along the long edges + a hairline at butt joints
    dl = np.minimum(v, h - v)
    de = np.minimum(u, w - u)
    gapm = 1 - smoothstep(gap / 2, gap / 2 + 1.5, dl)
    butt = 1 - smoothstep(0.8, 2.0, de)
    rb = hash01(bid, 903)
    silver = hexrgb("#9a948a")
    tan = hexrgb("#8d7660")
    base = lerp(silver, tan, (rb * 0.6 + 0.25 * g["mot"]).clip(0, 1))
    col = base * (1 - 0.34 * g["late"] + 0.08 * g["fib"])[..., None]
    col = col * (0.88 + 0.2 * hash01(bid, 904))[..., None]
    # checks: thin dark cracks along the grain, more near board ends
    endzone = 1 - smoothstep(10, 90, de)
    chk = smoothstep(2.1 - 0.6 * endzone, 2.5 - 0.6 * endzone, g["check"])
    col = col * (1 - 0.55 * chk)[..., None]
    # rounded worn arrises catch dirt; edges darker
    edge = 1 - smoothstep(gap / 2, gap / 2 + 7, dl)
    col = col * (1 - 0.25 * edge)[..., None]
    col = lerp(col, hexrgb("#3d2f24"), g["knot"] * 0.8)
    # nails: pairs at each joist line
    x, y = grid()
    nails = np.zeros_like(x)
    for jx in np.arange(6) * jp + jp * 0.5 + 6:
        for frac in (0.28, 0.72):
            for ox in (-N, 0, N):
                cy = (np.floor(y / bp) + frac) * bp
                dn = np.sqrt((x - jx - ox) ** 2 + (y - cy) ** 2)
                nails = np.maximum(nails, 1 - smoothstep(1.8, 3.0, dn))
    halo = blur(nails, 3) * 2
    col = lerp(col, hexrgb("#4b3a2c"), clamp01(halo) * 0.5)
    col = lerp(col, hexrgb("#2b2926"), nails)
    # salt, gull droppings, sun bleaching
    bleach = clamp01(0.5 + 0.5 * fnoise(905, 2.5, 1, 8))
    col = lerp(col, hexrgb("#b9b4aa"), bleach * 0.18)
    drop = smoothstep(3.0, 3.3, fnoise(906, 0.6, 40, 400))
    col = lerp(col, hexrgb("#e4e2da"), drop * 0.6)
    gapc = hexrgb("#17130f")
    col = lerp(col, gapc, gapm)
    col = lerp(col, gapc, butt * 0.8)
    height = (0.82 - 0.1 * g["late"] * 0.5 + 0.03 * g["fib"] - 0.25 * chk - 0.15 * edge
              - 0.05 * g["knot"])
    height = lerp(height, 0.0, gapm)
    height = lerp(height, 0.3, butt * 0.8) + nails * 0.02
    rough = clamp01(0.85 + 0.08 * g["fib"] * 0.5 + 0.1 * chk - 0.1 * nails)
    color = col * ao_from_height(height, 4, 0.6)[..., None]
    sh = int(bp / 2)  # put the tile edge mid-board rather than in a gap
    color, height, rough = (np.roll(a_, sh, axis=0) for a_ in (color, height, rough))
    save_tile("wood_deck_weathered", clamp01(color), clamp01(height), rough,
              "Ashford pier and boardwalk, harbour jetties, beach bar terrace, desert motel porch",
              [1.752, 1.752],
              "Sun- and salt-silvered hardwood deck boards (140 mm + 6 mm gaps) running along U, "
              "staggered butt joints, nail pairs over joists, end checks, knots, gull droppings.",
              normal_depth=10)


# -------------------------------------------------------------- panelling
def wood_panel():
    bw = N / 8.0             # 95 mm boards, vertical -> tile 0.76 m
    x, y = grid()
    col_i = np.floor(x / bw).astype(np.int64)
    x0 = col_i * bw
    u = x - x0
    v = y
    bid = col_i % 8
    G = Grain(911)
    g = G.board(u, v, bid, ring_k=0.07, along_x=False, board_w=bw, knots=0.15)
    honey = hexrgb("#7a4a26")
    dark = hexrgb("#4a2a16")
    rb = hash01(bid, 912)
    base = lerp(hexrgb("#93603a"), dark, (0.1 + 0.6 * rb + 0.2 * g["mot"]).clip(0, 1))
    col = base * (1 - 0.45 * g["late"] + 0.07 * g["fib"])[..., None]
    col = lerp(col, hexrgb("#24140b"), g["knot"] * 0.8)
    # V-groove and a bead line in the middle of each board
    dv = np.minimum(u, bw - u)
    groove = 1 - smoothstep(0, 5, dv)
    bead = np.exp(-((u - bw / 2) / 1.6) ** 2)
    col = col * (1 - 0.45 * groove)[..., None]
    # varnish: amber, darker built-up near the groove, sticky grime at hand height is avoided
    # (tile repeats vertically); smoke-yellowed overall
    col = lerp(col, hexrgb("#3a2414"), 0.05 + 0.08 * clamp01(0.5 + 0.5 * fnoise(913, 2.2, 2, 12)))
    scr = 0
    from t_tiles import wrap_lines
    scr = wrap_lines(914, 120, 40, 0.6, angle_spread=np.pi)
    col = lerp(col, col * 1.35 + 0.03, scr * 0.35)
    height = 0.85 - 0.05 * g["late"] + 0.015 * g["fib"] - 0.75 * groove - 0.08 * bead
    rough = clamp01(0.28 + 0.1 * g["fib"] * 0.3 + 0.4 * groove + 0.25 * scr
                    + 0.1 * clamp01(fnoise(915, 2.2, 2, 30)))
    color = col * ao_from_height(height, 3, 0.6)[..., None]
    save_tile("wood_panel_varnished", clamp01(color), clamp01(height), rough,
              "Bar and pub walls, the Velvet Mirage booths, Ashford Herald offices, prison chapel",
              [0.76, 0.76],
              "Vertical tongue-and-groove pine boards (95 mm) with V-grooves and a centre bead, deep amber "
              "varnish yellowed by years of smoke, fine scratches. Glossy (roughness ~0.3).",
              normal_depth=10)


# -------------------------------------------------------------- clapboard
def wood_clapboard():
    bp = N / 8.0             # 150 mm exposure -> tile 1.2 m
    x0, y0, w, h, bid = deck_layout(bp, 0, N / 4.0, 921)
    u, v, d = rect_fields(x0, y0, w, h)
    G = Grain(922)
    g = G.board(u, v, bid, ring_k=0.05, board_w=bp, knots=0.2)
    t = v / h
    # lap: board gets thicker toward its bottom edge, shadow line under the lap
    lap = 0.25 + 0.65 * t
    shadow = smoothstep(0.0, 0.07, t)
    de = np.minimum(u, w - u)
    butt = 1 - smoothstep(0.8, 2.0, de)
    paint = hexrgb("#c9d6d4")   # sea-air faded duck-egg blue
    pcol = paint * (1 + 0.03 * fnoise(923, 1.4, 20, 300))[..., None]
    # paint cracks along grain (alligatoring) and peels on the lower lip of boards
    crack = smoothstep(1.8, 2.2, g["check"]) + 0.6 * g["late"] * smoothstep(0.3, 1.2, fnoise(924, 2, 2, 30))
    peel_n = 0.6 * fnoise(925, 2.2, 6, 100) + 1.2 * smoothstep(0.82, 1.0, t) + 0.25 * fnoise(926, 2.5, 1, 8)
    peeled = smoothstep(1.35, 1.42, peel_n)
    lift = smoothstep(1.2, 1.35, peel_n) - peeled
    bare = hexrgb("#8a8174") * (1 - 0.25 * g["late"])[..., None]
    col = lerp(pcol, bare, peeled)
    col = col * (1 - 0.3 * clamp01(crack) * (1 - peeled))[..., None]
    col = col * (1 - 0.2 * lift)[..., None]
    dirt = clamp01(0.5 + 0.45 * fnoise(927, 2.4, 1, 16, sx=0.5, sy=6))
    col = lerp(col, hexrgb("#6f6a5e"), dirt * 0.25)
    col = col * (0.55 + 0.45 * shadow)[..., None]
    col = lerp(col, hexrgb("#2a2622"), butt * 0.5)
    height = lap + 0.02 * g["fib"] - 0.04 * clamp01(crack) - 0.03 * peeled + 0.03 * lift
    height = height * shadow
    rough = clamp01(0.6 + 0.3 * peeled + 0.1 * dirt)
    color = col * ao_from_height(height, 4, 0.4)[..., None]
    # shift half a board so the tile edge falls mid-board (lap edges stay inside the tile)
    sh = int(bp / 2)
    color, height, rough = (np.roll(a_, sh, axis=0) for a_ in (color, height, rough))
    save_tile("wood_clapboard_painted", clamp01(color), clamp01(height), rough,
              "Seaside houses, beach huts, bait shop, old railway halt, desert ranch house",
              [1.2, 1.2],
              "Lapped weatherboards (150 mm exposure) painted a sea-faded duck-egg blue, cracking along the "
              "grain, peeling at the lower lips to grey timber, staggered butt joints, shadow line under each lap.",
              normal_depth=12)


# -------------------------------------------------------------- parquet
def wood_parquet():
    W = N / 16.0             # 70 mm x 140 mm blocks -> tile 1.12 m
    x0, y0, w, h, bid, kind = herringbone_layout(W)
    u, v, d = rect_fields(x0, y0, w, h)
    G = Grain(931)
    horiz = kind == 0
    g1 = G.board(u, v, bid, ring_k=0.12, along_x=True, board_w=W, knots=0.03)
    g2 = G.board(u, v, bid, ring_k=0.12, along_x=False, board_w=W, knots=0.03)
    late = np.where(horiz, g1["late"], g2["late"])
    fib = np.where(horiz, g1["fib"], g2["fib"])
    mot = np.where(horiz, g1["mot"], g2["mot"])
    oak = hexrgb("#a87b4f")
    oak2 = hexrgb("#8a5f3a")
    rb = hash01(bid, 932)
    base = lerp(oak, oak2, clamp01(0.05 + 0.9 * rb + 0.2 * mot))
    col = base * (1 - 0.32 * late + 0.08 * fib)[..., None]
    # medullary ray flecks typical of oak
    fl = smoothstep(2.2, 2.6, fnoise(933, 1.0, 60, 500, sx=4, sy=1)) * horiz + \
        smoothstep(2.2, 2.6, fnoise(934, 1.0, 60, 500, sx=1, sy=4)) * (~horiz)
    col = lerp(col, col * 1.25, fl * 0.6)
    joint = 1 - smoothstep(0.5, 1.6, d)
    col = col * (1 - 0.65 * joint)[..., None]
    wear = clamp01(0.5 + 0.5 * fnoise(935, 2.3, 1, 8))
    from t_tiles import wrap_lines
    scr = wrap_lines(936, 700, 40, 0.5)
    col = lerp(col, col * 0.85 + 0.06, wear * 0.25)
    col = lerp(col, col * 1.2 + 0.03, scr * 0.3)
    height = 0.8 - 0.04 * late + 0.01 * fib - 0.5 * joint + 0.01 * (rb - 0.5)
    rough = clamp01(0.32 + 0.3 * wear + 0.25 * scr + 0.4 * joint)
    color = col * ao_from_height(height, 3, 0.6)[..., None]
    save_tile("wood_parquet_oak", clamp01(color), clamp01(height), rough,
              "Halcyon Tower penthouse, hotel lobby, bank manager's office, airport VIP lounge",
              [1.12, 1.12],
              "Oak block parquet (70x140 mm) in 90-degree herringbone, lacquered, with ray flecks, a few "
              "lighter scratched paths and duller worn zones in the roughness map.",
              normal_depth=8)


ALL = {f.__name__: f for f in [wood_deck, wood_panel, wood_clapboard, wood_parquet]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
