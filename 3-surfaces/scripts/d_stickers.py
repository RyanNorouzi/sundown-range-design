"""Original sticker decals (invented names only: GRAVY MOTH, NOPE CLUB, FIZZWICK,
DUSKO, HALIBUT SUNDAY, MOLK). Run: python d_stickers.py [name ...]"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from dlib import cblur, cgrid, cnoise, rgba
from font import draw_polylines, layout, text_width
from lib import clamp01, hexrgb, lerp, save_decal, smoothstep

SS = 3
C = 340  # cell size px


def text_center(d, word, cx, cy, cap, lw, fill, spacing=1.15, **kw):
    tw = text_width(word, cap, spacing)
    lines = layout(word, cx - tw / 2, cy - cap / 2, cap, spacing=spacing, **kw)
    draw_polylines(d, lines, lw, fill, SS)


def S(pts):
    return [(x * SS, y * SS) for x, y in pts]


def sticker(kind):
    im = Image.new("RGBA", (C * SS, C * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = C / 2
    W = (255, 255, 255, 255)
    if kind == "gravy":
        d.rounded_rectangle(S([(20, 70), (320, 270)]), radius=22 * SS, fill=W)
        d.rounded_rectangle(S([(28, 78), (312, 262)]), radius=16 * SS, fill=(22, 20, 22, 255))
        # moth: four wings + body
        mx, my = 75, 170
        cream = (226, 214, 180, 255)
        d.polygon(S([(mx, my - 5), (mx - 38, my - 42), (mx - 44, my - 6)]), fill=cream)
        d.polygon(S([(mx, my - 5), (mx + 38, my - 42), (mx + 44, my - 6)]), fill=cream)
        d.polygon(S([(mx, my), (mx - 30, my + 30), (mx - 12, my + 34)]), fill=cream)
        d.polygon(S([(mx, my), (mx + 30, my + 30), (mx + 12, my + 34)]), fill=cream)
        d.ellipse(S([(mx - 5, my - 22), (mx + 5, my + 28)]), fill=(22, 20, 22, 255))
        for sx in (-1, 1):
            d.line(S([(mx, my - 20), (mx + sx * 14, my - 44)]), fill=cream, width=2 * SS)
        text_center(d, "GRAVY", 215, 140, 42, 8, W, spacing=1.1)
        text_center(d, "MOTH", 215, 205, 42, 8, (230, 120, 60, 255), spacing=1.1)
    elif kind == "nope":
        d.ellipse(S([(30, 30), (310, 310)]), fill=W)
        d.ellipse(S([(38, 38), (302, 302)]), fill=(200, 38, 44, 255))
        d.ellipse(S([(56, 56), (284, 284)]), outline=W, width=4 * SS)
        text_center(d, "NOPE", c, c - 14, 70, 15, W, spacing=1.05)
        text_center(d, "CLUB", c, c + 62, 30, 6, W, spacing=1.4)
    elif kind == "fizz":
        pts = []
        for k in range(28):
            a = k * np.pi / 14
            r = 150 if k % 2 == 0 else 118
            pts.append((c + np.cos(a) * r, c + np.sin(a) * r))
        pts2 = [(c + (x - c) * 0.94, c + (y - c) * 0.94) for x, y in pts]
        d.polygon(S(pts), fill=W)
        d.polygon(S(pts2), fill=(250, 206, 40, 255))
        text_center(d, "FIZZ", c, c - 34, 58, 12, (196, 30, 40, 255), spacing=1.05, slant=0.15)
        text_center(d, "WICK!", c, c + 40, 50, 11, (196, 30, 40, 255), spacing=1.05, slant=0.15)
    elif kind == "slap":
        d.rectangle(S([(25, 75), (315, 265)]), fill=(246, 244, 238, 255))
        d.rectangle(S([(25, 75), (315, 118)]), fill=(38, 88, 170, 255))
        for i in range(5):  # dotted fill-in lines printed on the label
            d.line(S([(40, 250 - i * 0), (300, 250)]), fill=(180, 186, 196, 255), width=1 * SS)
        text_center(d, "*", 45, 96, 22, 4, W)
        lines = layout("DUSKO", 42, 150, 62, spacing=1.0, slant=0.35, jitter=0.12, smooth=2, bounce=0.06,
                       rot=0.1, seed=5005)
        draw_polylines(d, lines, 9, (16, 16, 16, 255), SS)
    elif kind == "halibut":
        d.rounded_rectangle(S([(20, 60), (320, 280)]), radius=110 * SS, fill=W)
        d.rounded_rectangle(S([(28, 68), (312, 272)]), radius=102 * SS, fill=(34, 120, 124, 255))
        fx, fy = c, 125
        d.ellipse(S([(fx - 55, fy - 22), (fx + 40, fy + 22)]), fill=(240, 230, 200, 255))
        d.polygon(S([(fx + 30, fy), (fx + 70, fy - 26), (fx + 64, fy), (fx + 70, fy + 26)]), fill=(240, 230, 200, 255))
        d.ellipse(S([(fx - 38, fy - 8), (fx - 28, fy + 2)]), fill=(34, 120, 124, 255))
        text_center(d, "HALIBUT", c, 195, 34, 7, W, spacing=1.1)
        text_center(d, "SUNDAY", c, 240, 26, 5, (250, 206, 120, 255), spacing=1.3)
    elif kind == "molk":
        d.ellipse(S([(25, 25), (315, 315)]), fill=W)
        d.ellipse(S([(33, 33), (307, 307)]), fill=(236, 120, 160, 255))
        cap = 70
        tw = text_width("MOLK", cap, 0.95)
        lines = layout("MOLK", c - tw / 2, c - cap / 2, cap, spacing=0.95, smooth=3, seed=5006)
        draw_polylines(d, lines, cap * 0.42, (16, 16, 16, 255), SS)
        draw_polylines(d, lines, cap * 0.3, (205, 210, 216, 255), SS)
    return np.asarray(im.resize((C, C), Image.LANCZOS), np.float32) / 255.0


def weather(img, seed, amount):
    """Sun fade, dirt, scratches and torn/peeled edges on a sticker RGBA float."""
    h, w = img.shape[:2]
    col = img[..., :3].copy()
    a = img[..., 3].copy()
    fade = amount * (0.5 + 0.5 * clamp01(0.5 + 0.5 * cnoise(seed, w, h, 2.4, 1, 8)))
    # UV fade: reds and yellows go pale and bluish first
    pale = col * 0.55 + np.array([0.42, 0.45, 0.48])
    col = lerp(col, pale, fade * 0.8)
    dirt = clamp01(0.5 + 0.5 * cnoise(seed + 1, w, h, 2.0, 3, 60))
    col = lerp(col, hexrgb("#6b6558"), dirt * amount * 0.3)
    # scratches
    r = np.random.default_rng(seed + 2)
    sc = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(sc)
    for _ in range(int(25 * amount) + 3):
        x0, y0 = r.random(2) * [w, h]
        ang = r.random() * np.pi
        L = 20 + r.random() * 80
        sd.line([(x0, y0), (x0 + np.cos(ang) * L, y0 + np.sin(ang) * L)], fill=int(120 + r.random() * 120), width=1)
    sc = np.asarray(sc, np.float32) / 255.0
    col = lerp(col, np.array([0.92, 0.92, 0.9]), sc * a * 0.7)
    # torn edges: erode alpha near the outline with noise, leave white paper backing in tears
    edge = a - cblur(a, 6)
    tear_n = cnoise(seed + 3, w, h, 1.8, 6, 80)
    inner = cblur(a, 9)
    q = (1 - inner) * 1.5 + 0.35 * tear_n * amount
    torn = smoothstep(0.62, 0.7, q) * (a > 0.05)
    backing = smoothstep(0.45, 0.6, q) * (1 - torn)
    col = lerp(col, hexrgb("#e8e4da"), clamp01(backing) * 0.85 * (a > 0.5))
    a = a * (1 - torn)
    return np.concatenate([clamp01(col), a[..., None]], -1)


KINDS = ["gravy", "nope", "fizz", "slap", "halibut", "molk"]


def sticker_atlas():
    w, h = 1024, 682
    out = np.zeros((h, w, 4), np.float32)
    for i, k in enumerate(KINDS):
        s = weather(sticker(k), 5100 + i, 0.25)
        cx, cy = (i % 3) * 341, (i // 3) * 341
        out[cy:cy + C, cx:cx + C] = s
    save_decal("sticker_atlas", out,
               "Lamp posts, bus stops, bar mirrors, phone boxes, car bumpers, bins (pick one cell)",
               [0.3, 0.2], "3x2 atlas of six original stickers, each cell 341 px ~ 10 cm: GRAVY MOTH (band), "
                           "NOPE CLUB, FIZZWICK! (soda), a blue-header label with a DUSKO tag, HALIBUT SUNDAY, "
                           "MOLK. Lightly sun-faded and scratched.", kind="decal-sticker")


def sticker_cluster():
    w, h = 512, 1024
    out_c = np.zeros((h, w, 3), np.float32)
    out_a = np.zeros((h, w), np.float32)
    r = np.random.default_rng(5200)
    order = ["slap", "halibut", "nope", "gravy", "fizz", "molk", "slap", "nope", "gravy", "fizz", "halibut"]
    for i, k in enumerate(order):
        s = weather(sticker(k), 5210 + i, 0.4 + 0.6 * r.random())
        scale = 0.55 + r.random() * 0.4
        im = Image.fromarray((s * 255).astype(np.uint8), "RGBA").resize((int(C * scale), int(C * scale)), Image.LANCZOS)
        im = im.rotate(r.normal(0, 18), resample=Image.BICUBIC, expand=True)
        s2 = np.asarray(im, np.float32) / 255.0
        sh, sw = s2.shape[:2]
        x0 = int(r.random() * (w - sw - 20)) + 10
        y0 = int(60 + i * (h - 200 - sh * 0.5) / len(order) + r.normal(0, 20))
        y0 = int(np.clip(y0, 10, h - sh - 10))
        region_c = out_c[y0:y0 + sh, x0:x0 + sw]
        region_a = out_a[y0:y0 + sh, x0:x0 + sw]
        sa = s2[..., 3]
        na = sa + region_a * (1 - sa)
        region_c[:] = (s2[..., :3] * sa[..., None] + region_c * (region_a * (1 - sa))[..., None]) / np.maximum(na, 1e-6)[..., None]
        region_a[:] = na
    # scraped-off remnants: patches of white backing paper with glue grime
    near = smoothstep(0.05, 0.3, cblur(out_a, 30))
    rem = smoothstep(1.2, 1.3, cnoise(5250, w, h, 2.2, 6, 60)) * near * (1 - out_a)
    out_c = lerp(out_c, hexrgb("#dcd6c8"), rem)
    out_a = np.maximum(out_a, rem * 0.85)
    save_decal("sticker_cluster_pole", rgba(out_c, out_a, w, h, margin=4),
               "Lamp posts and sign poles in the bar district, the pier railings, bus shelter frames",
               [0.25, 0.5], "Layered, rotated, torn and sun-bleached stickers from the atlas plus scraped-off white "
                            "backing remnants, as found on a busy lamp post.", kind="decal-sticker")


ALL = {f.__name__: f for f in [sticker_atlas, sticker_cluster]}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(ALL):
        ALL[n]()
