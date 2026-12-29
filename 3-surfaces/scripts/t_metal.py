"""Sheet metal: galvanised corrugated sheet, painted container side panels,
roller shutters. Run: python t_metal.py [name ...]"""
import sys

import numpy as np

from lib import (N, ao_from_height, blur, blur_dir, clamp01, fnoise, grid, hash01, hexrgb, lerp,
                 save_tile, smoothstep, voronoi, white)


def drip_streaks(seed, sources, length, n=N, width=3.0):
    """Vertical run-off streaks hanging below source mask (wraps vertically).
    sources: 2-D float mask. Returns 0..1 streak strength."""
    # smear downward by accumulating shifted copies with decay
    acc = np.zeros_like(sources)
    cur = sources.copy()
    steps = int(length)
    jit = fnoise(seed, 2.0, 4, 200, sx=0.2, sy=6)
    for k in range(0, steps, 2):
        acc = np.maximum(acc, np.roll(cur, k, axis=0) * (1 - k / steps) ** 1.3)
    acc = blur_dir(acc, width * 0.6, 2.0)
    return clamp01(acc * (0.8 + 0.4 * jit))


def zinc_spangle(seed, cells=70):
    F1, F2, ID, *_ = voronoi(seed, cells, jitter=1.0)
    r = hash01(ID, seed + 1)
    # each spangle grain catches light differently; dendrite hint from F2-F1
    edge = 1 - smoothstep(0, 1.5, F2 - F1)
    return r, edge


def corrugated_galv():
    pitch = N / 20.0          # 76 mm -> tile 1.52 m
    x, y = grid()
    ph = 2 * np.pi * x / pitch
    prof = 0.5 + 0.5 * np.sin(ph)                       # crest = 1
    # dents and oil-canning: big soft bumps
    dent = fnoise(801, 2.8, 1, 10) * 0.05 + np.minimum(0, fnoise(802, 2.6, 3, 30) + 1.2) * 0.06
    height = prof * 0.8 + 0.1 + dent
    sp, spe = zinc_spangle(803, 60)
    zinc = hexrgb("#a7abab")
    col = zinc * (0.86 + 0.22 * sp)[..., None]
    col = col * (1 - 0.06 * spe)[..., None]
    # tone shifts, darker in troughs (dirt), streaky weathering along the corrugations
    streak = fnoise(804, 2.0, 2, 60, sx=0.3, sy=8)
    trough = 1 - prof
    dirt = clamp01(0.45 + 0.3 * streak + 0.25 * fnoise(805, 2.5, 1, 8))
    col = lerp(col, hexrgb("#5d5a52"), dirt * (0.25 + 0.35 * trough))
    # white rust (zinc oxide) blooms
    wr = smoothstep(0.8, 1.8, fnoise(806, 2.2, 4, 80)) * clamp01(0.4 + trough)
    col = lerp(col, hexrgb("#d4d6cf"), wr * 0.45)
    # fastener row: screws on every second crest, one row per tile (purlin spacing 1.52 m)
    row_y = N * 0.12
    crest_x = (np.arange(20) + 0.25) * pitch
    screw = np.zeros_like(x)
    washer = np.zeros_like(x)
    for i, cx in enumerate(crest_x[::2]):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                dd = np.sqrt((x - cx - ox) ** 2 + (y - row_y - oy) ** 2)
                washer = np.maximum(washer, 1 - smoothstep(9, 10.5, dd))
                screw = np.maximum(screw, 1 - smoothstep(4.5, 6, dd))
    # rust from fasteners runs down
    rust_src = blur(washer, 2) * 1.0
    rs = drip_streaks(807, rust_src, 320, width=3)
    rs = rs * (0.6 + 0.4 * clamp01(fnoise(808, 1.5, 10, 300, sx=0.2, sy=4) + 0.5))
    # rust patches in troughs at random
    rp = smoothstep(2.1, 2.8, fnoise(809, 2.4, 3, 60) + 0.5 * trough)
    rp = rp * (0.6 + 0.4 * clamp01(fnoise(811, 1.0, 40, 300) + 0.5))
    rust = hexrgb("#7b4426") * (0.8 + 0.4 * clamp01(0.5 + 0.5 * fnoise(810, 1.0, 60, 500)))[..., None]
    col = lerp(col, rust, clamp01(rs * 0.9 + rp * 0.85))
    col = lerp(col, hexrgb("#6e6f6c"), washer * 0.6)
    col = lerp(col, hexrgb("#4b4d4c"), screw)
    height = height + washer * 0.06 + screw * 0.06
    rough = clamp01(0.42 + 0.18 * sp + 0.25 * dirt + 0.45 * clamp01(rs + rp) + 0.2 * wr)
    color = col * ao_from_height(height, 6, 0.6)[..., None]
    save_tile("corrugated_galvanised", clamp01(color), clamp01(height), rough,
              "Port sheds, desert shacks, fuel station canopies, Fort Redmesa stores, fences",
              [1.52, 1.52], normal_depth=40, notes=
              "Galvanised corrugated sheet, 76 mm pitch, corrugations vertical. Zinc spangle grains, "
              "white-rust blooms, dirt in troughs, one row of screw fasteners per tile with rust "
              "runs below. Height map holds the full sine profile (use as bump or displacement).")


def trapezoid_profile(x, pitch):
    """ISO-container-like trapezoid: flat crest, sloped web, flat valley."""
    t = (x % pitch) / pitch
    # crest 0.26, slope 0.24, valley 0.26, slope 0.24
    a, b, c = 0.26, 0.24, 0.26
    p = np.where(t < a, 1.0,
        np.where(t < a + b, 1 - (t - a) / b,
        np.where(t < a + b + c, 0.0, (t - a - b - c) / b)))
    return blur_dir(p.astype(np.float32), 1.2, 0.01)


def container(cid, paint_hex, seed, label):
    pitch = N / 8.0             # 278 mm -> tile 2.224 m
    x, y = grid()
    prof = trapezoid_profile(x, pitch)
    dents = np.minimum(0, fnoise(seed, 2.6, 2, 20) + 1.0) * 0.08 + fnoise(seed + 1, 3.0, 1, 6) * 0.03
    height = 0.15 + 0.7 * prof + dents
    paint = hexrgb(paint_hex)
    # sun fade and chalking: lighter and less saturated on crests and in blotches
    fade = clamp01(0.5 + 0.5 * fnoise(seed + 2, 2.2, 2, 18))
    grey = paint.mean()
    faded = lerp(paint, np.array([grey] * 3, np.float32) * 1.25 + 0.04, 0.45)
    col = lerp(np.broadcast_to(paint, x.shape + (3,)).copy(), faded, fade * (0.15 + 0.3 * prof))
    col = col * (1 + 0.035 * fnoise(seed + 3, 1.4, 20, 300))[..., None]
    # repaint patches: rectangles rolled on in a slightly different batch of paint
    r = np.random.default_rng(seed + 20)
    patch = np.zeros_like(x)
    for _ in range(4):
        px, py = r.random(2) * N
        pw, ph = 80 + r.random() * 260, 60 + r.random() * 200
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                dx = np.abs(x - px - ox) - pw / 2
                dy = np.abs(y - py - oy) - ph / 2
                patch = np.maximum(patch, 1 - smoothstep(-2, 2, np.maximum(dx, dy)))
    shift = paint * np.array([1.06, 0.97, 0.95]) * (0.96 + 0.06 * r.random())
    col = lerp(col, np.broadcast_to(shift, col.shape), patch * 0.6)
    # streaks of grime running down
    streak = fnoise(seed + 4, 2.0, 3, 50, sx=0.25, sy=10)
    col = lerp(col, hexrgb("#3c342d"), clamp01(0.3 + 0.35 * streak) * 0.35 * (0.5 + 0.5 * (1 - prof)))
    # scrapes: horizontal-ish gouges through paint to primer and steel (forklifts, other boxes)
    from t_tiles import wrap_lines
    scr = wrap_lines(seed + 5, 90, 180, 1.4, angle_spread=0.2)
    scr = scr * smoothstep(0.4, 0.9, prof)  # mostly on crests
    big_scr = blur(wrap_lines(seed + 6, 10, 420, 7, angle_spread=0.15), 1.5) * smoothstep(0.3, 0.9, prof)
    primer = hexrgb("#7d6b5f")
    steel = hexrgb("#5a5550")
    col = lerp(col, primer, clamp01(big_scr * 1.2) * 0.85)
    col = lerp(col, steel, clamp01(scr * 2.0))
    # rust: spots that bleed downward, heavier in valleys
    spots = smoothstep(1.9, 2.6, fnoise(seed + 7, 1.6, 20, 300) + 0.5 * (1 - prof))
    spots = clamp01(spots + clamp01(big_scr - 0.4) * 0.7)
    rs = drip_streaks(seed + 8, blur(spots, 1.5), 140, width=2.5)
    rust = hexrgb("#6d3b22") * (0.8 + 0.4 * clamp01(0.5 + 0.5 * fnoise(seed + 9, 1.0, 60, 500)))[..., None]
    col = lerp(col, rust, clamp01(spots * 0.95 + rs * 0.55))
    height = height - 0.02 * scr - 0.03 * big_scr + 0.02 * spots
    rough = clamp01(0.55 + 0.25 * fade + 0.3 * clamp01(spots + rs) + 0.15 * scr)
    color = col * ao_from_height(height, 8, 0.6)[..., None]
    save_tile(cid, clamp01(color), clamp01(height), rough,
              "Ashford Port stacks, freight yard, prison yard storage, smugglers' lots" ,
              [2.224, 2.224], normal_depth=40, notes=
              f"{label} painted container side panel: trapezoid corrugations (vertical, 278 mm pitch), "
              "sun-faded paint, rectangular repaint patches, grime streaks, forklift scrapes to primer and steel, rust spots bleeding "
              "down. No line markings so any container line logo can go on top as a decal.")


def container_red():
    container("container_panel_red", "#8e2f22", 820, "Oxide red")


def container_blue():
    container("container_panel_blue", "#264e78", 840, "Deep blue")


def container_green():
    container("container_panel_green", "#3d5e45", 860, "Bottle green")


def shutter(cid, seed, base_hex, painted, notes, where):
    pitch = N / 16.0             # 77 mm slats -> tile 1.232 m
    x, y = grid()
    t = (y % pitch) / pitch
    # slat: convex face, deep hinge groove at the joint, small rib in the middle
    face = np.sin(np.pi * t) ** 0.6
    groove = 1 - smoothstep(0.0, 0.09, np.minimum(t, 1 - t))
    rib = np.exp(-((t - 0.5) / 0.04) ** 2) * 0.12
    prof = face * 0.8 - groove * 0.4 + rib
    dents = np.minimum(0, fnoise(seed, 2.6, 2, 25) + 1.2) * 0.1
    height = clamp01(0.2 + 0.7 * prof + dents)
    slat = np.floor(y / pitch).astype(np.int64)
    rs = hash01(slat, seed + 1)
    if painted:
        paint = hexrgb(base_hex)
        col = np.broadcast_to(paint, x.shape + (3,)).copy() * (0.95 + 0.1 * rs)[..., None]
        fade = clamp01(0.5 + 0.5 * fnoise(seed + 2, 2.3, 1, 10))
        col = lerp(col, col * 0.6 + 0.35, fade * 0.35)
        flake = smoothstep(1.55, 1.65, 0.6 * fnoise(seed + 3, 2.2, 6, 120) + 1.4 * groove
                           + 0.5 * fnoise(seed + 8, 2.5, 2, 20))
        under = hexrgb("#8e9190") * (0.85 + 0.25 * zinc_spangle(seed + 4, 90)[0])[..., None]
        col = lerp(col, under, flake)
        r_base = 0.55 + 0.2 * fade
    else:
        sp, _ = zinc_spangle(seed + 4, 120)
        col = hexrgb(base_hex) * (0.88 + 0.2 * sp)[..., None]
        col = col * (0.96 + 0.08 * rs)[..., None]
        flake = np.zeros_like(x)
        r_base = 0.35 + 0.2 * sp
    # vertical brushing / rain streaks (shutters are vertical surfaces)
    streak = fnoise(seed + 5, 2.0, 3, 50, sx=0.25, sy=10)
    col = lerp(col, hexrgb("#403a33"), clamp01(0.3 + 0.35 * streak) * 0.35)
    # dirt packed in the hinge grooves
    col = lerp(col, hexrgb("#2d2925"), groove * 0.55)
    # horizontal scuffs at random heights (bins, bikes, boots)
    from t_tiles import wrap_lines
    sc = wrap_lines(seed + 6, 160, 80, 1.0, angle_spread=0.15)
    col = lerp(col, col * 1.25 + 0.05, sc * 0.4 * (1 - flake))
    rust = smoothstep(1.4, 2.4, fnoise(seed + 7, 1.8, 10, 200) + groove)
    col = lerp(col, hexrgb("#6a3b24"), rust * 0.75)
    rough = clamp01(r_base + 0.2 * streak * 0.5 + 0.4 * rust + 0.2 * groove)
    color = col * ao_from_height(height, 5, 0.6)[..., None]
    save_tile(cid, clamp01(color), height, rough, where, [1.232, 1.232], notes, normal_depth=30)


def shutter_galv():
    shutter("shutter_galvanised", 870, "#a3a7a8", False,
            "Roller shutter of 77 mm galvanised slats with hinge grooves, rain streaks, dirt in the "
            "joints, scuffs and a little rust. Slats horizontal.",
            "Shop fronts after closing, garages, bar back doors, port warehouse doors")


def shutter_painted():
    shutter("shutter_painted_green", 880, "#4a6b5a", True,
            "Roller shutter painted a faded municipal green, flaking back to galvanised steel along the "
            "hinge grooves, grime, scuffs and rust.",
            "Ashford City corner shops, pawn shop, closed kiosks, fort stores")


ALL = {f.__name__: f for f in [corrugated_galv, container_red, container_blue, container_green,
                               shutter_galv, shutter_painted]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
