"""Original graffiti decals. Every word is invented (DUSKO, ZARV, MOLK, RAVLO,
DRIFTO, VOSK, ONO, KWEB, BLIMS); lettering comes from font.py strokes, no font files.
Run: python d_graffiti.py [name ...]"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from dlib import cblur, cgrid, cnoise, rgba
from font import chaikin, draw_polylines, layout, text_width
from lib import clamp01, hexrgb, lerp, save_decal, smoothstep

SS = 2


def mask_from(w, h, painter):
    """painter(draw, scale) draws white on black at SSx. Returns float mask (h, w)."""
    im = Image.new("L", (w * SS, h * SS), 0)
    painter(ImageDraw.Draw(im), SS)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def spray(mask, seed, w, h, soft=0.8, over=0.18, cover=0.12):
    """Turn a hard mask into sprayed paint: soft edge, speckled overspray, uneven cover."""
    m = cblur(mask, soft)
    halo = cblur(mask, 5.0)
    sp = cnoise(seed, w, h, 0.4, 150, 520)
    speck = smoothstep(0.6, 1.4, sp)
    a = np.maximum(m, halo * over * speck)
    a = a * clamp01(1 - cover + cover * cnoise(seed + 1, w, h, 1.6, 8, 200))
    return clamp01(a)


def drips(lines, seed, width, count, minlen=15, maxlen=110):
    """Pick low points on strokes and hang drips under them. Returns list of (x, y, len, w)."""
    r = np.random.default_rng(seed)
    pts = np.concatenate(lines)
    out = []
    for _ in range(count):
        p = pts[r.integers(len(pts))]
        out.append((p[0] + r.normal(0, 1), p[1] + width * 0.3, minlen + r.random() * (maxlen - minlen),
                    width * (0.25 + 0.2 * r.random())))
    return out


def paint_drips(d, s, dr):
    for (x, y, L, wd) in dr:
        d.line([(x * s, y * s), (x * s, (y + L) * s)], fill=255, width=max(1, int(wd * s)))
        rr = wd * 0.9
        d.ellipse([(x - rr) * s, (y + L - rr) * s, (x + rr) * s, (y + L + rr) * s], fill=255)


# ----------------------------------------------------------------- tags
def tag(did, word, seed, w, h, colour, size_m, where, notes, cap=None, lw=None, slant=0.4, swoosh=True,
        crown=False):
    cap = cap or h * 0.5
    fit = (w * 0.86) / (text_width(word, cap, spacing=1.05) + slant * cap)
    if fit < 1:
        cap *= fit
    lw = lw or cap * 0.09
    tw = text_width(word, cap, spacing=1.05)
    x0 = (w - tw - slant * cap) / 2
    y0 = (h - cap) / 2 - cap * 0.08
    lines = layout(word, x0, y0, cap, spacing=1.05, slant=slant, jitter=0.12, smooth=2, bounce=0.07,
                   rot=0.12, seed=seed)
    extra = []
    r = np.random.default_rng(seed + 5)
    if swoosh:
        xs = np.linspace(x0 - cap * 0.1, x0 + tw + cap * 0.3, 9)
        ys = y0 + cap * 1.18 + np.sin(np.linspace(0, 3.2, 9)) * cap * 0.08 - np.linspace(0, cap * 0.15, 9)
        sw = chaikin(np.stack([xs, ys], 1), 3)
        extra.append(sw)
        tip = sw[-1]
        extra.append(np.array([tip + [-cap * 0.12, -cap * 0.08], tip, tip + [-cap * 0.13, cap * 0.07]]))
    if crown:
        cx = x0 + tw * 0.55 + slant * cap
        cy = y0 - cap * 0.36
        k = cap * 0.13
        extra.append(np.array([[cx - 2 * k, cy + k], [cx - 2 * k, cy - k], [cx - k, cy], [cx, cy - 1.4 * k],
                               [cx + k, cy], [cx + 2 * k, cy - k], [cx + 2 * k, cy + k], [cx - 2 * k, cy + k]]))
    low = [p[p[:, 1] > y0 + cap * 0.85] for p in lines]
    low = [p for p in low if len(p)]
    dr = drips(low, seed + 1, lw, 4)

    def painter(d, s):
        draw_polylines(d, lines, lw, 255, s)
        draw_polylines(d, extra, lw * 0.8, 255, s)
        paint_drips(d, s, dr)

    m = mask_from(w, h, painter)
    a = spray(m, seed + 2, w, h, soft=0.7, over=0.14, cover=0.05)
    col = np.broadcast_to(hexrgb(colour), (h, w, 3)).copy()
    col = col * (0.95 + 0.06 * cnoise(seed + 3, w, h, 2.2, 3, 40))[..., None]
    save_decal(did, rgba(col, a * 0.96, w, h), where, size_m, notes, kind="decal-graffiti")


def tag_dusko():
    tag("graffiti_tag_dusko", "DUSKO", 4001, 1024, 512, "#151515", [2.0, 1.0],
        "Alley walls, shutters, train sides, bar back doors, underpasses",
        "Black spray-can hand style tag of the invented writer name DUSKO, slanted, with underline swoosh, "
        "arrow tip and drips.", crown=True)


def tag_zarv():
    tag("graffiti_tag_zarv_chrome", "ZARV", 4011, 1024, 512, "#c9ccd1", [1.6, 0.8],
        "Container sides, port fences, rail sheds, highway bridge piers",
        "Chrome (silver) spray tag of the invented writer name ZARV, rounder hand, swoosh underline.",
        cap=230, lw=26, slant=0.25)


# ----------------------------------------------------------------- throw-up
def letter_groups(word, x0, y0, cap, spacing, widths, seed, **kw):
    groups = []
    for i, ch in enumerate(word):
        off = text_width(word[:i] + "I", cap, spacing, widths=(widths[:i] + [1.0]) if widths else None)             - text_width("I", cap, spacing) if i else 0.0
        groups.append(layout(ch, x0 + off, y0, cap, spacing=spacing, widths=[widths[i]] if widths else None,
                             seed=seed + i, **kw))
    return groups


def throwup_molk():
    w, h = 1024, 512
    word = "MOLK"
    widths = [1.25, 1.1, 1.0, 1.1]
    cap = 250
    tw = text_width(word, cap, spacing=0.95, widths=widths)
    fw = cap * 0.34
    ow = fw + cap * 0.1
    x0 = (w - tw) / 2
    y0 = (h - cap) / 2
    groups = letter_groups(word, x0, y0, cap, 0.95, widths, 4021, smooth=3, bounce=0.06, rot=0.08, jitter=0.06)
    x, y = cgrid(w, h)
    col = np.zeros((h, w, 3), np.float32)
    A = np.zeros((h, w), np.float32)
    silver = hexrgb("#c3c7cc")
    for gi, lines in enumerate(groups):
        def p_out(d, s, lines=lines):
            draw_polylines(d, lines, ow, 255, s)

        def p_fill(d, s, lines=lines):
            draw_polylines(d, lines, fw, 255, s)

        hl_lines = [p + np.array([-fw * 0.2, -fw * 0.2]) for p in lines]

        def p_hl(d, s, hl_lines=hl_lines):
            draw_polylines(d, hl_lines, fw * 0.1, 255, s)

        o = cblur(mask_from(w, h, p_out), 0.8)
        f = cblur(mask_from(w, h, p_fill), 0.7)
        hl = mask_from(w, h, p_hl) * smoothstep(0.7, 1.0, f) * smoothstep(0.3, 0.9, cnoise(4022 + gi, w, h, 2.0, 4, 40) + 0.5)
        passes = 0.5 + 0.5 * np.sin((x + y) / 16.0 + 1.5 * cnoise(4024, w, h, 2.2, 3, 30))
        fc = silver * (0.9 + 0.08 * passes)[..., None]
        lc = np.broadcast_to(hexrgb("#101010"), (h, w, 3)).copy()
        lc = lerp(lc, fc, f)
        lc = lerp(lc, hexrgb("#ffffff"), hl * 0.9)
        col = (lc * o[..., None] + col * (A * (1 - o))[..., None]) / np.maximum(o + A * (1 - o), 1e-6)[..., None]
        A = o + A * (1 - o)
    a = spray(A, 4023, w, h, soft=0.5, over=0.12, cover=0.04)
    save_decal("graffiti_throwup_molk", rgba(col, a * 0.97, w, h),
               "Long walls, freight containers, roller shutters, the rail cutting, highway sound walls",
               [3.0, 1.5], "Silver bubble-letter throw-up of the invented name MOLK, each letter outlined in black "
                           "and overlapping the one before, quick diagonal fill passes and white shine marks.",
               kind="decal-graffiti")


# ----------------------------------------------------------------- piece
def piece_ravlo():
    w, h = 1024, 512
    cap = 260
    word = "RAVLO"
    widths = [1.2, 1.25, 1.15, 1.0, 1.2]
    tw = text_width(word, cap, spacing=1.0, widths=widths)
    cap *= (w * 0.72) / (tw + 0.12 * cap + cap * 0.23 + 22)
    tw = text_width(word, cap, spacing=1.0, widths=widths)
    x0 = (w - tw) / 2 - 20
    y0 = (h - cap) / 2 - 15
    lines = layout(word, x0, y0, cap, spacing=1.0, widths=widths, smooth=1, bounce=0.05, rot=0.06,
                   seed=4031, slant=0.12)
    # arrows off a few letters
    arr = []
    p = lines[0][-1]
    arr.append(np.array([p, p + [-60, 50]]))
    p2 = lines[-1][2]
    arr.append(np.array([p2, p2 + [80, -60]]))
    heads = []
    for a_ in arr:
        tip = a_[-1]
        dv = (a_[-1] - a_[0]) / np.linalg.norm(a_[-1] - a_[0])
        nv = np.array([-dv[1], dv[0]])
        heads.append(np.array([tip - dv * 30 + nv * 26, tip + dv * 12, tip - dv * 30 - nv * 26]))
    fw = cap * 0.23
    allines = lines + arr

    def p_fill(d, s):
        draw_polylines(d, allines, fw, 255, s)
        for hd in heads:
            d.polygon([(a * s, b * s) for a, b in hd], fill=255)

    fill = mask_from(w, h, p_fill)
    # 3D extrusion: fill shifted down-right repeatedly
    ext = np.zeros_like(fill)
    for k in range(1, 22):
        ext = np.maximum(ext, np.roll(np.roll(fill, k, 0), k, 1))
    ext = ext * (1 - fill)
    body = np.maximum(fill, ext)

    def dil(m, r):
        b = cblur(m, r)
        return smoothstep(0.08, 0.3, b)

    outline = dil(body, 5)
    outer = dil(body, 11)
    # background cloud of blobs
    x, y = cgrid(w, h)
    cloud_n = cnoise(4032, w, h, 2.4, 2, 30)
    cx, cy = w / 2, h / 2
    ell = ((x - cx) / (w * 0.47)) ** 2 + ((y - cy) / (h * 0.44)) ** 2
    cloud = smoothstep(1.05, 0.95, ell + 0.25 * cloud_n)
    # colours
    t = clamp01((y - y0) / cap)
    grad = lerp(hexrgb("#ffd23a"), hexrgb("#ff7a1a"), smoothstep(0.2, 0.55, t))
    grad = lerp(grad, hexrgb("#e2306a"), smoothstep(0.55, 0.9, t))
    band = (np.abs(np.mod(y - y0 + 0.4 * x, 90) - 45) < 3)
    grad = np.where(band[..., None], grad * 1.12 + 0.05, grad)
    shine = smoothstep(0.75, 0.95, 1 - np.abs(np.mod((x - y) / 70.0, 1.0) - 0.5) * 2) * fill * \
        smoothstep(0.2, 1.0, cnoise(4033, w, h, 2.0, 3, 30) + 0.4)
    col = np.broadcast_to(hexrgb("#2e8fb8"), (h, w, 3)).copy()          # cloud blue
    col = lerp(col, hexrgb("#1f6f9a"), clamp01(0.5 + 0.5 * cloud_n) * 0.5)
    col = lerp(col, hexrgb("#f4f4f0"), outer)                            # white outer line
    col = lerp(col, hexrgb("#141014"), outline)                          # black line
    col = lerp(col, hexrgb("#4a1d5c") * (0.8 + 0.2 * t)[..., None], ext * (1 - fill))  # purple 3D
    col = lerp(col, grad, fill)
    col = lerp(col, hexrgb("#ffffff"), shine * 0.7)
    # sparkles
    r = np.random.default_rng(4034)
    sp = np.zeros_like(x)
    for _ in range(9):
        sx_, sy_ = r.random() * w, r.random() * h
        s_ = 10 + r.random() * 14
        sp = np.maximum(sp, np.exp(-((x - sx_) / 1.6) ** 2) * (np.abs(y - sy_) < s_) * (1 - np.abs(y - sy_) / s_))
        sp = np.maximum(sp, np.exp(-((y - sy_) / 1.6) ** 2) * (np.abs(x - sx_) < s_) * (1 - np.abs(x - sx_) / s_))
    sp = sp * (outer < 0.5)
    col = lerp(col, hexrgb("#ffffff"), sp)
    a = np.maximum.reduce([cloud * 0.95, outer, sp])
    a = spray(a, 4035, w, h, soft=0.9, over=0.12, cover=0.06)
    save_decal("graffiti_piece_ravlo", rgba(col, a, w, h),
               "Big legal-wall pieces: the skate spot under the highway, rail yard, port perimeter wall",
               [4.0, 2.0], "Full-colour piece of the invented word RAVLO: yellow-orange-pink fade fill, purple 3D "
                           "drop, black and white outlines, arrows, shine marks and sparkles on a blue cloud.",
               kind="decal-graffiti")


# ----------------------------------------------------------------- stencil
def stencil_drifto():
    w = h = 1024
    def painter(d, s):
        S = lambda pts: [(a * s, b * s) for a, b in pts]
        # setting sun (half disc) with rays
        cx, cy, R = 512, 470, 190
        d.pieslice(S([(cx - R, cy - R), (cx + R, cy + R)]), 180, 360, fill=255)
        for k in range(9):
            a0 = np.pi + (k + 0.5) * np.pi / 9
            r0, r1 = R + 30, R + 110 + (k % 2) * 40
            p = [(cx + np.cos(a0 - 0.05) * r0, cy + np.sin(a0 - 0.05) * r0),
                 (cx + np.cos(a0) * r1, cy + np.sin(a0) * r1),
                 (cx + np.cos(a0 + 0.05) * r0, cy + np.sin(a0 + 0.05) * r0)]
            d.polygon(S(p), fill=255)
        # sunglasses cut out of the sun (stencil islands)
        for gx in (cx - 85, cx + 15):
            d.rounded_rectangle(S([(gx, cy - 110), (gx + 70, cy - 62)]), radius=14 * s, fill=0)
        d.rectangle(S([(cx - 15, cy - 100), (cx + 15, cy - 92)]), fill=0)
        # grin
        d.arc(S([(cx - 70, cy - 90), (cx + 70, cy - 20)]), 20, 160, fill=0, width=int(12 * s))
        # horizon bars (stencil bridges between them)
        for i, yy in enumerate((cy + 20, cy + 52, cy + 78)):
            hw = 300 - i * 50
            d.rectangle(S([(cx - hw, yy), (cx + hw, yy + 16 - i * 3)]), fill=255)
        # cactus silhouette on the right
        kx = cx + 230
        d.rounded_rectangle(S([(kx - 22, cy - 150), (kx + 22, cy + 100)]), radius=22 * s, fill=255)
        d.rounded_rectangle(S([(kx - 80, cy - 80), (kx - 50, cy - 10)]), radius=15 * s, fill=255)
        d.rectangle(S([(kx - 80, cy - 25), (kx - 20, cy - 5)]), fill=255)
        d.rounded_rectangle(S([(kx + 48, cy - 120), (kx + 76, cy - 40)]), radius=14 * s, fill=255)
        d.rectangle(S([(kx + 20, cy - 55), (kx + 76, cy - 37)]), fill=255)
    m = mask_from(w, h, painter)
    # stencil lettering with bridges: draw strokes then cut small gaps
    cap = 120
    word = "DRIFTO"
    tw = text_width(word, cap, spacing=1.2)
    lines = layout(word, (w - tw) / 2, 640, cap, spacing=1.2, seed=4041)

    def ptext(d, s):
        draw_polylines(d, lines, 22, 255, s)
        # bridges: thin horizontal cuts through every letter at 1/3 and 2/3 height
        for yy in (640 + cap * 0.33, 640 + cap * 0.7):
            d.rectangle([(0, (yy - 2.5) * s), (w * s, (yy + 2.5) * s)], fill=0)
    m = np.maximum(m, mask_from(w, h, ptext))
    # double print slightly offset (stencil moved), overspray halo
    m2 = np.roll(np.roll(m, 4, 0), -3, 1) * 0.35
    a = spray(np.maximum(m, m2), 4042, w, h, soft=1.1, over=0.3, cover=0.1)
    col = np.broadcast_to(hexrgb("#121212"), (h, w, 3)).copy()
    save_decal("graffiti_stencil_drifto", rgba(col, a * 0.94, w, h),
               "Electrical boxes, bus shelters, pillars, the bar district, airport car park",
               [1.0, 1.0], "Original one-colour stencil: a grinning setting sun in sunglasses over the horizon with "
                           "a cactus, and the invented word DRIFTO in bridged stencil letters; slight double print.",
               kind="decal-graffiti")


# ----------------------------------------------------------------- tag cluster
def tag_cluster():
    w, h = 1024, 1024
    r = np.random.default_rng(4051)
    words = ["VOSK", "ONO", "KWEB", "BLIMS 26", "ZARV", "ONO", "KWEB", "DUSKO", "VOSK"]
    cols = ["#141414", "#1d3f9e", "#141414", "#b31f2a", "#141414", "#2f7d3a", "#6b2a8c", "#141414", "#c9ccd1"]
    col = np.zeros((h, w, 3), np.float32)
    A = np.zeros((h, w), np.float32)
    for i, (wd, c) in enumerate(zip(words, cols)):
        cap = 60 + r.random() * 90
        lw = cap * (0.08 + r.random() * 0.06)
        tw = text_width(wd, cap, spacing=1.0)
        x0 = r.random() * max(10, w - tw - 80) + 20
        y0 = 40 + i * 105 + r.normal(0, 15)
        lines = layout(wd, x0, y0, cap, spacing=1.0, slant=0.2 + r.random() * 0.4, jitter=0.15, smooth=2,
                       bounce=0.08, rot=0.15, seed=4052 + i)

        def p(d, s, lines=lines, lw=lw):
            draw_polylines(d, lines, lw, 255, s)

        m = mask_from(w, h, p)
        marker = i % 3 != 0
        a = cblur(m, 0.5) if marker else spray(m, 4060 + i, w, h, soft=0.7, over=0.15)
        a = a * (0.75 + 0.25 * r.random())
        cc = np.broadcast_to(hexrgb(c), (h, w, 3))
        col = (cc * a[..., None] + col * (A * (1 - a))[..., None]) / np.maximum(a + A * (1 - a), 1e-6)[..., None]
        A = a + A * (1 - a)
    # scratched (etched) tags: light thin lines
    lines = layout("ONO", 600, 880, 90, spacing=1.0, slant=0.3, jitter=0.2, seed=4070)

    def p2(d, s):
        draw_polylines(d, lines, 2.2, 255, s)

    sc = mask_from(w, h, p2)
    col = lerp(col, hexrgb("#e6e2d8"), sc)
    A = np.maximum(A, sc * 0.8)
    save_decal("graffiti_tag_cluster", rgba(col, A, w, h),
               "Bar toilet doors, phone boxes, bus shelters, prison cell walls, the back of road signs",
               [1.0, 1.0], "Layered marker and spray tags of invented names (VOSK, ONO, KWEB, BLIMS 26, ZARV, DUSKO) "
                           "plus one scratched tag. Use small (around 1 m) on doors and booths.", kind="decal-graffiti")


ALL = {f.__name__: f for f in [tag_dusko, tag_zarv, throwup_molk, piece_ravlo, stencil_drifto, tag_cluster]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
