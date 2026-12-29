"""Road and damage decals: tyre marks, oil, bullet impacts.
Run: python d_road.py [name ...]"""
import sys

import numpy as np

from dlib import border_fade, cblur, cgrid, cnoise, rgba
from lib import clamp01, hexrgb, lerp, save_decal, smoothstep


# ------------------------------------------------------------------ tyres
def skid_straight():
    w, h = 512, 1024          # 2 x 4 m, 256 px/m
    x, y = cgrid(w, h)
    t = y / h
    bend = 18 * np.sin(t * 2.2) + 10 * t * t
    a = np.zeros_like(x)
    tread = 0.75 + 0.25 * np.sin(x * 2 * np.pi / 7.0 + 0.3 * cnoise(3001, w, h, 2, 2, 20))
    for cx, seed in ((64 + 24, 3002), (448 - 24, 3003)):
        u = np.abs(x - cx - bend) / 26.0
        body = 1 - smoothstep(0.75, 1.0, u)
        edge_dark = smoothstep(0.55, 0.9, u) * body
        # starts faint (wheel just locking), peaks, ends abruptly where the car stopped
        prof = smoothstep(0.02, 0.35, t) * (1 - smoothstep(0.93, 0.95, t))
        n = cnoise(seed, w, h, 1.8, 4, 120, sx=0.3, sy=4)
        a = np.maximum(a, body * prof * clamp01(0.8 + 0.15 * n + 0.2 * edge_dark) * tread)
    col = np.broadcast_to(hexrgb("#141312"), (h, w, 3))
    save_decal("tyre_skid_straight", rgba(col, a * 0.85, w, h),
               "Highway, junctions, the police chase routes, airport perimeter road, port yard",
               [2.0, 4.0], "Pair of locked-wheel skid marks 1.5 m apart, faint at the start, abrupt stop at the end.")


def tyre_donut():
    w = h = 1024              # 8 x 8 m, 128 px/m
    x, y = cgrid(w, h)
    a = np.zeros_like(x)
    r = np.random.default_rng(3011)
    for k in range(7):
        cx = 512 + r.normal(0, 40)
        cy = 512 + r.normal(0, 40)
        R = 300 + r.normal(0, 25)
        dx, dy = x - cx, y - cy
        d = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        start = r.random() * 2 * np.pi
        span = (0.6 + r.random() * 0.4) * 2 * np.pi
        rel = np.mod(ang - start, 2 * np.pi)
        on = smoothstep(0, 0.4, rel) * (1 - smoothstep(span - 0.5, span, rel))
        for off in (-95, 95):  # both rear tyres
            u = np.abs(d - R - off) / 15.0
            body = 1 - smoothstep(0.7, 1.0, u)
            stripes = 0.8 + 0.2 * np.sin((d - R - off) * 2 * np.pi / 6.0)
            a = np.maximum(a, body * on * stripes * (0.6 + 0.3 * r.random()))
    a = clamp01(a * (0.95 + 0.1 * cnoise(3012, w, h, 2.0, 4, 60)))
    col = np.broadcast_to(hexrgb("#151413"), (h, w, 3))
    save_decal("tyre_donuts", rgba(col, a * 0.85, w, h),
               "Car parks, the airport apron, desert crossroads, empty lots, the fort parade ground",
               [8.0, 8.0], "Overlapping burnout circles from both rear tyres (track 1.5 m).")


def tyre_dirt_track():
    w, h = 256, 1024          # 0.5 x 4 m, 256 px/m
    x, y = cgrid(w, h)
    cx = 128 + 6 * np.sin(y / h * 2.5)
    u = (x - cx) / 28.0       # tyre 0.22 m
    inside = 1 - smoothstep(0.85, 1.0, np.abs(u))
    # chevron tread blocks
    v = (y + np.abs(u) * 18) / 22.0
    blocks = smoothstep(0.15, 0.25, v - np.floor(v)) * (1 - smoothstep(0.6, 0.7, v - np.floor(v)))
    groove = 1 - smoothstep(0.0, 0.08, np.abs(np.abs(u) - 0.45))
    a = inside * blocks * (1 - groove)
    fade = 1 - smoothstep(0.1, 0.95, y / h)
    n = cnoise(3021, w, h, 1.2, 20, 300)
    a = clamp01(a * fade * clamp01(0.7 + 0.5 * n) + inside * fade * 0.15 * clamp01(n + 0.5))
    col = lerp(hexrgb("#5a4632"), hexrgb("#7d6448"), clamp01(0.5 + 0.4 * n))
    save_decal("tyre_track_dirt", rgba(col, a * 0.9, w, h),
               "Where trucks leave desert tracks onto the highway, port gates, fort gate, building sites",
               [0.5, 4.0], "Muddy chevron tread print fading out over 4 m after a tyre leaves dirt onto tarmac.")


# ------------------------------------------------------------------ oil
def oil_stain():
    w = h = 512               # 0.8 m
    x, y = cgrid(w, h)
    rr = np.sqrt((x - 256) ** 2 + ((y - 250) / 0.8) ** 2) / 170
    f = rr + 0.14 * cnoise(3031, w, h, 2.8, 2, 16)
    core = 1 - smoothstep(0.6, 1.0, f)
    rings = np.exp(-((f - 0.97) / 0.025) ** 2) * 0.45
    r = np.random.default_rng(3032)
    drops = np.zeros_like(x)
    for _ in range(14):
        ang = r.random() * 2 * np.pi
        dist = 170 * (1.0 + r.random() * 0.4)
        px, py = 256 + np.cos(ang) * dist, 250 + np.sin(ang) * dist * 0.8
        rad = 4 + r.random() * 9
        drops = np.maximum(drops, 1 - smoothstep(rad * 0.7, rad, np.sqrt((x - px) ** 2 + (y - py) ** 2)))
    a = clamp01(np.maximum(core * (0.6 + 0.08 * cnoise(3033, w, h, 2.2, 4, 40)), rings) + drops * 0.7)
    col = lerp(hexrgb("#16130f"), hexrgb("#2e2519"), clamp01(f))
    save_decal("oil_stain_old", rgba(col, a * 0.85, w, h),
               "Parking bays, garages, fuel stations, under parked trucks at the port, taxi rank",
               [0.8, 0.8], "Old soaked-in oil drip stain with darker tide rings and scattered drops.")


def oil_spill_fresh():
    w = h = 1024              # 2 m
    x, y = cgrid(w, h)
    rr = np.sqrt((x - 470) ** 2 + ((y - 480) / 0.75) ** 2) / 300
    f = rr + 0.15 * cnoise(3041, w, h, 2.8, 2, 14)
    pool = 1 - smoothstep(0.9, 0.96, f)
    # tyre drove through: two drag streaks leaving the puddle toward the right
    drag = np.zeros_like(x)
    for cy in (330, 690):
        u = np.abs(y - cy - 0.05 * (x - 470)) / 22
        t = clamp01((x - 600) / 400)
        drag = np.maximum(drag, (1 - smoothstep(0.7, 1.0, u)) * smoothstep(560, 640, x) * (1 - t) ** 1.5 *
                          (0.8 + 0.2 * np.sin((y - cy) * 2 * np.pi / 6.0)))
    a = clamp01(np.maximum(pool, drag * 0.6))
    # thin-film iridescence at the puddle rim
    rim = np.exp(-((f - 0.88) / 0.05) ** 2) * pool
    ph = f * 40 + 3 * cnoise(3042, w, h, 2.0, 4, 60)
    irid = np.stack([0.5 + 0.5 * np.sin(ph), 0.5 + 0.5 * np.sin(ph + 2.1), 0.5 + 0.5 * np.sin(ph + 4.2)], -1)
    col = np.broadcast_to(hexrgb("#0b0a09"), (h, w, 3)).copy()
    col = lerp(col, irid * 0.6 + 0.12, rim * 0.8)
    swirl = smoothstep(0.6, 1.0, cnoise(3043, w, h, 1.8, 6, 80)) * pool * (1 - rim)
    col = lerp(col, irid * 0.35 + 0.05, swirl * 0.25)
    save_decal("oil_spill_fresh", rgba(col, a * 0.95, w, h),
               "Crash sites, the port quay, under the Leviathan truck, garage forecourts",
               [2.0, 2.0], "Fresh glossy oil puddle with a rainbow thin-film rim and two tyre drags leading right. "
                           "Use low roughness under it in game (wet).")


# ------------------------------------------------------------------ bullets
def impact_concrete(x, y, cx, cy, size, seed):
    """Returns (alpha, colour) for one spall crater on concrete/render."""
    r = np.random.default_rng(seed)
    dx, dy = x - cx, y - cy
    d = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    lob = 1 + 0.14 * np.sin(ang * r.integers(3, 6) + r.random() * 6) + 0.1 * np.sin(ang * 9 + r.random() * 6)
    rn = d / (size * lob)
    spall = 1 - smoothstep(0.85, 1.0, rn)
    hole = 1 - smoothstep(0.12, 0.2, d / size)
    inner = 1 - smoothstep(0.2, 0.6, d / size)
    dust = (1 - smoothstep(1.0, 2.3, rn)) * (1 - spall)
    cracks = np.zeros_like(x)
    for _ in range(r.integers(3, 6)):
        a0 = r.random() * 2 * np.pi
        L = size * (1.3 + r.random() * 1.2)
        da = np.angle(np.exp(1j * (ang - a0 - 0.15 * np.sin(d / 6))))
        line = np.exp(-((da * d) / 1.1) ** 2) * (d > size * 0.7) * (d < L) * (1 - d / L)
        cracks = np.maximum(cracks, line)
    a = np.maximum.reduce([spall * 0.95, dust * 0.35, cracks * 0.8])
    col = np.stack([np.full_like(x, 0.78), np.full_like(x, 0.76), np.full_like(x, 0.72)], -1)
    col = lerp(col, hexrgb("#9b968e"), inner)          # fresh aggregate inside the crater
    col = lerp(col, hexrgb("#141210"), hole)
    col = lerp(col, hexrgb("#e2ded6"), dust * (1 - spall))
    col = lerp(col, hexrgb("#2b2824"), cracks * (1 - spall))
    return a, col


def bullets_concrete():
    w = h = 1024
    x, y = cgrid(w, h)
    A = np.zeros_like(x)
    C = np.zeros(x.shape + (3,), np.float32)
    grain = cnoise(3051, w, h, 1.0, 80, 500)
    for i, (cx, cy, s) in enumerate(((256, 256, 70), (768, 256, 55), (256, 768, 90), (768, 768, 45))):
        a, c = impact_concrete(x, y, cx, cy, s, 3052 + i)
        m = (np.abs(x - cx) < 250) & (np.abs(y - cy) < 250)
        a = a * m * clamp01(0.85 + 0.3 * grain)
        C = np.where((a > A)[..., None], c, C)
        A = np.maximum(A, a)
    save_decal("bullet_chips_concrete_atlas", rgba(C, A, w, h),
               "Walls, pillars and kerbs hit by gunfire: bank, prison, bars, fort, port",
               [0.5, 0.5], "2x2 atlas, each cell 0.25 m: spalled craters with a dark hole, fresh grey aggregate, "
                           "pale dust ring and hairline cracks. Use UV offsets 0/0.5 to pick a cell.")


def bullets_spray():
    w, h = 1024, 512          # 2 x 1 m
    x, y = cgrid(w, h)
    A = np.zeros_like(x)
    C = np.zeros(x.shape + (3,), np.float32)
    r = np.random.default_rng(3061)
    for i in range(16):
        t = i / 15
        cx = 120 + t * 780 + r.normal(0, 25)
        cy = 300 - 120 * np.sin(t * 2.2) + r.normal(0, 30)
        s = 14 + r.random() * 16
        a, c = impact_concrete(x, y, cx, cy, s, 3062 + i)
        C = np.where((a > A)[..., None], c, C)
        A = np.maximum(A, a)
    save_decal("bullet_spray_concrete", rgba(C, A, w, h),
               "Burst of automatic fire across a wall: shootouts at the bank, bars, port, prison break",
               [2.0, 1.0], "Sixteen small spall craters in a rising arc, as left by a burst.")


def bullets_metal():
    w = h = 1024
    x, y = cgrid(w, h)
    A = np.zeros_like(x)
    C = np.zeros(x.shape + (3,), np.float32)
    for i, (cx, cy, s) in enumerate(((256, 256, 22), (768, 256, 30), (256, 768, 18), (768, 768, 26))):
        r = np.random.default_rng(3071 + i)
        dx, dy = x - cx, y - cy
        d = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        petals = 1 + 0.25 * np.abs(np.sin(ang * r.integers(4, 7) + r.random() * 6))
        hole = 1 - smoothstep(0.9, 1.0, d / (s * petals * 0.7))
        steel = 1 - smoothstep(0.9, 1.0, d / (s * petals * 1.05))
        chip = 1 - smoothstep(0.85, 1.0, d / (s * (2.0 + 0.5 * np.sin(ang * 3 + r.random() * 6))))
        dent = np.exp(-(d / (s * 3)) ** 2)
        a = np.maximum.reduce([hole, steel, chip * 0.9, dent * 0.25])
        a = a * ((np.abs(dx) < 250) & (np.abs(dy) < 250))
        c = np.broadcast_to(hexrgb("#1d1b19"), x.shape + (3,)).copy()          # dent shadow
        c = lerp(c, hexrgb("#7c7d7a"), chip)                                    # primer/zinc under paint
        c = lerp(c, hexrgb("#c9cbc8") * (0.8 + 0.2 * np.cos(ang - 2.3))[..., None], steel)  # torn bright steel
        c = lerp(c, hexrgb("#050505"), hole)
        if i == 3:  # an older hole that has started to rust
            c = lerp(c, hexrgb("#7a3f20"), steel * (1 - hole) * 0.8)
        C = np.where((a > A)[..., None], c, C)
        A = np.maximum(A, a)
    save_decal("bullet_holes_metal_atlas", rgba(C, A, w, h),
               "Car doors, containers, shutters, signs, fuel tanks, the Leviathan truck",
               [0.4, 0.4], "2x2 atlas, each cell 0.2 m: punched holes with torn bright steel lips, chipped paint ring "
                           "and dent shadow; bottom-right hole is old and rusty.")


def bullet_glass():
    w = h = 1024              # 0.8 m
    x, y = cgrid(w, h)
    dx, dy = x - 512, y - 512
    d = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    r = np.random.default_rng(3081)
    a = np.zeros_like(x)
    nr = 22
    angs = np.sort(r.random(nr) * 2 * np.pi)
    lens = 120 + r.random(nr) * 330
    for a0, L in zip(angs, lens):
        da = np.angle(np.exp(1j * (ang - a0 - 0.08 * np.sin(d / 40 + a0))))
        line = np.exp(-((da * d) / 0.9) ** 2) * (d < L) * (1 - (d / L) ** 2)
        a = np.maximum(a, line)
    # concentric cracks between radials
    for R in (55, 110, 190):
        wob = R * (1 + 0.15 * np.sin(ang * 7 + R))
        ring = np.exp(-((d - wob) / 1.0) ** 2) * (np.sin(ang * 11 + R) > -0.2)
        a = np.maximum(a, ring * 0.8)
    crush = 1 - smoothstep(20, 46, d + 8 * np.sin(ang * 9))
    hole = 1 - smoothstep(7, 10, d)
    a = np.maximum.reduce([a * 0.85, crush * 0.75, hole])
    col = np.broadcast_to(hexrgb("#f2f4f2"), x.shape + (3,)).copy()
    col = lerp(col, hexrgb("#d8dddb"), crush)
    col = lerp(col, hexrgb("#0a0a0a"), hole)
    save_decal("bullet_glass_crack", rgba(col, a, w, h),
               "Shop windows, car windscreens, bar mirrors, airport glazing, the bank counter screen",
               [0.8, 0.8], "Bullet strike in glass: crushed white star, radial and ring cracks, small dark hole.")


ALL = {f.__name__: f for f in [skid_straight, tyre_donut, tyre_dirt_track, oil_stain, oil_spill_fresh,
                               bullets_concrete, bullets_spray, bullets_metal, bullet_glass]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
