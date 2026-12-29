"""Weathering decals: rust runs, leaks, soot, peeling paint, moss.
Run: python d_weather.py [name ...]"""
import sys

import numpy as np

from dlib import border_fade, cblur, cgrid, cnoise, over, rgba
from lib import clamp01, hexrgb, lerp, save_decal, smoothstep


def streaks(seed, w, h, sources, *, length=(0.4, 0.9), width=(1.5, 4.0), wig=6.0, count=30):
    """Run-off streaks. sources: list of (x, y, spread). Returns alpha 0..1."""
    r = np.random.default_rng(seed)
    x, y = cgrid(w, h)
    wn = cnoise(seed + 1, w, h, 2.2, 2, 40)
    acc = np.zeros((h, w), np.float32)
    for _ in range(count):
        sx, sy, spread = sources[r.integers(len(sources))]
        x0 = sx + r.normal(0, spread)
        y0 = sy + r.normal(0, 4)
        L = (length[0] + r.random() * (length[1] - length[0])) * (h - sy)
        wd = width[0] + r.random() * (width[1] - width[0])
        ph = r.random() * 100
        t = (y - y0) / L
        inside = (t > 0) & (t < 1)
        xc = x0 + wig * np.sin(t * 3.0 + ph) * t + 3 * wn * t
        wdt = wd * (1 + 1.2 * t)                  # streak spreads as it runs
        prof = np.exp(-((x - xc) / wdt) ** 2)
        fall = np.where(inside, np.clip(1 - t, 0, 1) ** 1.4 * smoothstep(0, 0.03, t), 0)
        acc = np.maximum(acc, prof * fall * (0.5 + 0.5 * r.random()))
    return acc


def rust_run_bolt():
    w, h = 256, 1024
    x, y = cgrid(w, h)
    a = streaks(2001, w, h, [(128, 70, 6)], count=18, length=(0.35, 0.95), width=(1.5, 5), wig=5)
    gran = cnoise(2002, w, h, 1.6, 20, 160)
    a = a * clamp01(0.9 + 0.15 * gran)
    ring = np.exp(-(np.sqrt((x - 128) ** 2 + (y - 70) ** 2) / 26) ** 2)
    a = clamp01(np.maximum(a, ring * 0.9))
    t = clamp01((y - 70) / 700)
    col = lerp(hexrgb("#4a2412"), hexrgb("#9a5226"), t * 0.8 + 0.2 * clamp01(gran))
    col = lerp(col, hexrgb("#b86a30"), clamp01(cnoise(2003, w, h, 1.5, 20, 200) - 0.5) * 0.5)
    a = clamp01(a * 1.35)
    save_decal("rust_run_bolt", rgba(col, a * 0.95, w, h),
               "Below bolts and brackets on containers, shed walls, ship hulls, fuel tanks, signs",
               [0.25, 1.0], "Rust runs hanging from a single fixing; the fixing sits at 7% from the top centre.")


def rust_run_ledge():
    w, h = 1024, 1024
    x, y = cgrid(w, h)
    src = [(xx, 60, 8) for xx in np.linspace(80, 944, 24)]
    a = streaks(2011, w, h, src, count=90, length=(0.2, 0.95), width=(2, 7), wig=8)
    band = smoothstep(30, 60, y) * (1 - smoothstep(60, 140, y)) * smoothstep(40, 120, x) * (1 - smoothstep(904, 984, x))
    mott = cnoise(2012, w, h, 2.0, 6, 200)
    band = band * clamp01(0.6 + 0.5 * mott)
    gran = cnoise(2013, w, h, 1.6, 20, 200)
    a = clamp01(np.maximum(a * clamp01(0.88 + 0.18 * gran), band))
    t = clamp01((y - 60) / 800)
    col = lerp(hexrgb("#5a2c14"), hexrgb("#a35b2b"), clamp01(0.3 + 0.5 * t + 0.25 * gran))
    save_decal("rust_run_ledge", rgba(col, a * 0.85, w, h),
               "Under steel ledges, gantry beams, crane rails, balcony rails, window grilles",
               [1.6, 1.6], "Wide rust band with many runs below a horizontal steel member at the top edge.")


def leak_water_stain():
    w = h = 1024
    x, y = cgrid(w, h)
    cx, cy = 512, 470
    rr = np.sqrt(((x - cx) / 1.0) ** 2 + ((y - cy) / 0.85) ** 2) / 380
    f = rr + 0.13 * cnoise(2021, w, h, 2.6, 2, 20) + 0.02 * cnoise(2022, w, h, 1.6, 10, 80)
    a = np.zeros_like(x)
    for lv, s, k in ((1.0, 0.007, 0.85), (0.86, 0.006, 0.55), (0.72, 0.006, 0.45), (0.55, 0.005, 0.35)):
        # tide marks are sharp on the outside, soft on the inside
        prof = np.where(f > lv, np.exp(-((f - lv) / s) ** 2), np.exp(-((f - lv) / (s * 5)) ** 2))
        a = np.maximum(a, prof * k)
    inner = (1 - smoothstep(0.96, 1.0, f)) * 0.22 * (0.7 + 0.5 * cnoise(2023, w, h, 2.0, 4, 80))
    a = np.maximum(a, inner)
    # drip down from the bottom of the stain
    from d_weather import streaks as _s
    dr = _s(2024, w, h, [(512, 700, 50)], count=6, length=(0.4, 0.9), width=(3, 7), wig=4)
    a = np.maximum(a, dr * 0.35)
    col = lerp(hexrgb("#7a5a30"), hexrgb("#4a3218"), clamp01(a * 1.3))
    save_decal("leak_water_stain", rgba(col, clamp01(a), w, h),
               "Ceilings and walls under leaks: motel rooms, prison cells, bar toilets, old offices",
               [1.2, 1.2], "Tide-mark water stain: brown rings where the water dried, pale fill, a few drip trails.")


def leak_aircon():
    w, h = 512, 1024
    x, y = cgrid(w, h)
    a = streaks(2031, w, h, [(256, 30, 14)], count=22, length=(0.5, 1.0), width=(4, 14), wig=6)
    core = np.exp(-((x - 256 - 6 * cnoise(2032, w, h, 2.0, 2, 20)) / 40) ** 2) * smoothstep(20, 80, y) * (1 - smoothstep(700, 1000, y))
    a = clamp01(np.maximum(a, core * 0.55))
    algae = clamp01(cnoise(2033, w, h, 1.8, 6, 200) * 0.6 + 0.2) * smoothstep(400, 900, y) * a
    col = lerp(hexrgb("#2f2b25"), hexrgb("#3f5a2e"), clamp01(algae * 1.6))
    save_decal("leak_aircon_drip", rgba(col, a * 0.7, w, h),
               "Under wall-mounted air conditioners, pipes and overflow spouts on city buildings and motels",
               [0.5, 1.0], "Dark damp streak with green algae growth lower down; source at the top centre.")


def soot_vent():
    w = h = 1024
    x, y = cgrid(w, h)
    cx, by = 512, 940
    t = clamp01((by - y) / 900)              # 0 at source, 1 at top
    turb = cnoise(2041, w, h, 2.0, 2, 60)
    turb2 = cnoise(2042, w, h, 1.6, 8, 200)
    widthp = 90 + 330 * t ** 0.8
    xc = cx + 60 * np.sin(t * 2.5) * t + 40 * turb * t
    prof = np.exp(-((x - xc) / widthp) ** 2)
    a = prof * (1 - t) ** 1.2 * (y < by + 20) * (0.75 + 0.3 * turb + 0.15 * turb2)
    a = a * smoothstep(by + 40, by - 30, y)
    # a hard dark lip right at the opening
    lip = np.exp(-((y - by + 10) / 14) ** 2) * (np.abs(x - cx) < 230) * (1 - smoothstep(180, 230, np.abs(x - cx)))
    a = clamp01(np.maximum(a * 1.1, cblur(lip, 4) * 0.55))
    col = lerp(hexrgb("#1a1714"), hexrgb("#3a3128"), clamp01(t + 0.2 * turb2))
    save_decal("soot_vent", rgba(col, a, w, h),
               "Above kitchen vents, burnt-out windows, exhaust stacks, fireplaces, the fort generator shed",
               [1.6, 1.6], "Soot plume rising from an opening at the bottom centre (opening ~0.7 m wide).")


def scorch_ground():
    w = h = 1024
    x, y = cgrid(w, h)
    dx, dy = x - 512, y - 512
    rr = np.sqrt(dx * dx + dy * dy) / 460
    ang = np.arctan2(dy, dx)
    rays = 0.5 + 0.5 * np.sin(ang * 23 + 2 * np.sin(ang * 5)) * np.sin(ang * 7 + 1)
    n = cnoise(2051, w, h, 2.6, 2, 30)
    f = rr - 0.16 * rays * rr - 0.08 * n
    a = (1 - smoothstep(0.55, 1.0, f))
    speck = smoothstep(0.6, 0.9, cnoise(2052, w, h, 0.8, 80, 500)) * (1 - smoothstep(0.7, 1.2, f))
    a = clamp01(np.maximum(a, speck * 0.6))
    col = lerp(hexrgb("#0e0c0b"), hexrgb("#4a3626"), smoothstep(0.25, 0.95, f))
    ash = smoothstep(0.5, 1.2, cnoise(2053, w, h, 1.5, 10, 200)) * (1 - smoothstep(0.0, 0.4, f))
    col = lerp(col, hexrgb("#6b6660"), cblur(ash, 2) * 0.35)
    save_decal("scorch_blast", rgba(col, a * 0.95, w, h),
               "Ground and walls after explosions, burnt car wrecks, the fort firing range, molotov hits",
               [3.0, 3.0], "Radial blast scorch with a black core, brown fringe, rays and ash flecks.")


def peel(seed, w, h, under_hex, paint_hex=None, name="", where="", size=(1.0, 1.0), notes=""):
    x, y = cgrid(w, h)
    cx, cy = w / 2, h / 2
    rr = np.sqrt(((x - cx) / (w * 0.36)) ** 2 + ((y - cy) / (h * 0.32)) ** 2)
    n = cnoise(seed, w, h, 2.4, 2, 24) * 0.3 + cnoise(seed + 1, w, h, 1.6, 20, 200) * 0.04
    f = rr + n
    hole = 1 - smoothstep(0.98, 1.0, f)
    islands = smoothstep(1.25, 1.32, cnoise(seed + 2, w, h, 2.4, 3, 30)) * hole   # paint left inside
    exposed = clamp01(hole - islands)
    rim = clamp01((1 - smoothstep(1.0, 1.08, f)) - hole) + clamp01(
        smoothstep(1.12, 1.25, cnoise(seed + 2, w, h, 2.4, 3, 30)) - smoothstep(1.25, 1.32, cnoise(seed + 2, w, h, 2.4, 3, 30))) * hole
    cracks = smoothstep(0.93, 0.97, 1 - np.abs(cnoise(seed + 3, w, h, 1.8, 4, 120))) * smoothstep(0.9, 1.0, f) * (1 - smoothstep(1.05, 1.35, f))
    under = hexrgb(under_hex) * (0.9 + 0.15 * cnoise(seed + 4, w, h, 1.0, 40, 400))[..., None]
    under = under * (1 - 0.25 * smoothstep(0.6, 0.9, cnoise(seed + 5, w, h, 2.0, 5, 80)))[..., None]
    shadow = np.roll(np.roll(rim, 3, 0), 2, 1)
    col = under.copy()
    a = exposed.copy()
    # shadow under lifted edges
    col = lerp(col, hexrgb("#1c1915"), clamp01(shadow) * 0.7)
    a = np.maximum(a, clamp01(shadow) * 0.55)
    if paint_hex:
        pc = hexrgb(paint_hex) * (0.95 + 0.1 * cnoise(seed + 6, w, h, 1.0, 40, 400))[..., None]
        lit = clamp01(rim - shadow * 0.5)
        col = lerp(col, pc * 1.08, lit)
        a = np.maximum(a, lit)
    col = lerp(col, hexrgb("#2a251f"), cracks * 0.8)
    a = np.maximum(a, cracks * 0.6)
    save_decal(name, rgba(col, a, w, h), where, list(size), notes)


def peeling_generic():
    peel(2061, 1024, 1024, "#a39d92", None, "peeling_paint_generic",
         "Any painted render or concrete wall: motels, the prison, fort barracks, city back streets",
         (1.2, 1.2), "Paint loss revealing grey render, dark lifted-edge shadows and hairline cracks around the "
                     "patch. Has no paint colour of its own, so it sits on any wall colour.")


def peeling_green():
    peel(2071, 1024, 1024, "#b4ab9c", "#5f8a6c", "peeling_paint_green",
         "Old green-painted doors, railings, kiosk walls, the railway halt, prison corridors",
         (1.0, 1.0), "Green gloss paint curling back from a pale plaster undercoat, with lit flake edges and "
                     "shadows. Match it to green walls only.")


def moss_base():
    w, h = 1024, 512
    x, y = cgrid(w, h)
    edge = 300 + 55 * cnoise(2081, w, h, 2.6, 1, 6)[0:1, :] + 10 * cnoise(2082, w, h, 2.0, 4, 20)[0:1, :]
    damp = smoothstep(edge - 60, edge + 40, y)
    moss = smoothstep(edge + 40, edge + 180, y) * clamp01(0.4 + 0.8 * cnoise(2083, w, h, 2.0, 6, 120))
    clumps = smoothstep(0.55, 0.75, cnoise(2084, w, h, 1.8, 10, 200)) * smoothstep(edge - 40, edge + 120, y)
    moss = clamp01(np.maximum(moss, clumps))
    grain = cnoise(2085, w, h, 0.8, 100, 500)
    col = lerp(hexrgb("#2f2c24"), hexrgb("#4a5a26"), moss)
    col = lerp(col, hexrgb("#7d8a35"), clamp01(moss * (0.5 + 0.6 * grain)) * 0.5)
    a = clamp01(damp * 0.45 + moss * (0.75 + 0.3 * grain))
    a = a * smoothstep(0, 140, w / 2 - np.abs(x - w / 2))   # fades at the far left/right
    save_decal("moss_wall_base", rgba(col, a, w, h, margin=4),
               "Along the bottom of walls near the sea, harbour walls, shady alleys, the prison yard drain side",
               [2.0, 1.0], "Damp dark band rising from the ground with moss clumps at the base. Bottom edge is the ground line.")


def moss_patch():
    w = h = 512
    x, y = cgrid(w, h)
    rr = np.sqrt((x - 256) ** 2 + (y - 256) ** 2) / 200
    f = rr + 0.3 * cnoise(2091, w, h, 2.0, 3, 60)
    body = 1 - smoothstep(0.75, 1.0, f)
    grain = cnoise(2092, w, h, 0.9, 60, 400)
    tufts = smoothstep(0.3, 0.9, grain)
    sats = smoothstep(0.6, 0.85, cnoise(2093, w, h, 1.4, 20, 200)) * (1 - smoothstep(0.9, 1.5, f))
    a = clamp01(np.maximum(body * (0.8 + 0.25 * grain), sats))
    col = lerp(hexrgb("#33421c"), hexrgb("#6d7c2a"), clamp01(0.4 * tufts + 0.4 * (1 - rr)))
    col = lerp(col, hexrgb("#a8a74a"), smoothstep(0.7, 1.0, grain) * 0.6)
    save_decal("moss_patch", rgba(col, a, w, h),
               "Roof tiles, stone steps, harbour bollards, garden walls, old concrete on the coast",
               [0.5, 0.5], "Cushion of moss with lighter tips and satellite specks around it.")


ALL = {f.__name__: f for f in [rust_run_bolt, rust_run_ledge, leak_water_stain, leak_aircon, soot_vent,
                               scorch_ground, peeling_generic, peeling_green, moss_base, moss_patch]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
