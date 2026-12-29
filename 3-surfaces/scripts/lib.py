"""Shared helpers for Sundown Range surface textures.

Everything here is periodic (wrap-around) so tiles join without seams:
  * noise is made by filtering white noise in the frequency domain (FFT),
    which is periodic by construction;
  * blurs are FFT convolutions (also periodic);
  * sampling / warping wraps coordinates with modulo;
  * shapes are drawn at all nine wrap offsets.
Only numpy and Pillow are used. Keep each run light: 1024x1024 float32 maps.
"""
import io
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = os.path.join(ROOT, "tiles")
DECALS = os.path.join(ROOT, "decals")
INDEX = os.path.join(ROOT, "index.json")
N = 1024
MAX_BYTES = 1_500_000

for _d in (TILES, DECALS):
    os.makedirs(_d, exist_ok=True)


# ----------------------------------------------------------------- basics
def rng(seed):
    return np.random.default_rng(seed)


def clamp01(x):
    return np.clip(x, 0.0, 1.0)


def smoothstep(e0, e1, x):
    t = clamp01((x - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    t = np.asarray(t)
    if t.ndim == 2 and np.ndim(a) >= 1 and np.shape(a)[-1:] == (3,):
        t = t[..., None]
    return a + (b - a) * t


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def norm01(x):
    lo, hi = float(x.min()), float(x.max())
    return ((x - lo) / (hi - lo + 1e-9)).astype(np.float32)


def stdz(x):
    return ((x - x.mean()) / (x.std() + 1e-9)).astype(np.float32)


def grid(n=N):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return x, y


# ----------------------------------------------------------------- noise
_FREQ = {}


def _freqs(n):
    if n not in _FREQ:
        fy = (np.fft.fftfreq(n) * n)[:, None].astype(np.float32)
        fx = (np.fft.rfftfreq(n) * n)[None, :].astype(np.float32)
        _FREQ[n] = (fx, fy)
    return _FREQ[n]


def fnoise(seed, beta=2.0, fmin=1.0, fmax=None, sx=1.0, sy=1.0, n=N):
    """Periodic 1/f^beta noise, zero mean, unit std.

    fmin/fmax: cycles per tile kept (soft high cut at fmax).
    sx, sy:   anisotropy. sx>1 squeezes x-frequencies -> streaks along x.
    """
    fx, fy = _freqs(n)
    w = rng(seed).standard_normal((n, n)).astype(np.float32)
    F = np.fft.rfft2(w)
    f = np.sqrt((fx * sx) ** 2 + (fy * sy) ** 2)
    f[0, 0] = 1.0
    filt = f ** (-beta / 2.0)
    filt[f < fmin] = 0.0
    if fmax:
        filt *= np.exp(-((f / fmax) ** 2))
    filt[0, 0] = 0.0
    return stdz(np.fft.irfft2(F * filt, s=(n, n)))


def white(seed, n=N):
    return rng(seed).random((n, n), dtype=np.float32)


def blur(img, sigma):
    """Periodic Gaussian blur (FFT). Works on 2-D or HxWxC arrays."""
    if sigma <= 0:
        return img
    if img.ndim == 3:
        return np.stack([blur(img[..., c], sigma) for c in range(img.shape[2])], -1)
    n0, n1 = img.shape
    fy = (np.fft.fftfreq(n0))[:, None]
    fx = (np.fft.rfftfreq(n1))[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.fft.irfft2(np.fft.rfft2(img) * g, s=img.shape).astype(np.float32)


def blur_dir(img, sigma_x, sigma_y):
    n0, n1 = img.shape
    fy = (np.fft.fftfreq(n0))[:, None]
    fx = (np.fft.rfftfreq(n1))[None, :]
    g = np.exp(-2 * np.pi ** 2 * ((sigma_x * fx) ** 2 + (sigma_y * fy) ** 2))
    return np.fft.irfft2(np.fft.rfft2(img) * g, s=img.shape).astype(np.float32)


def sample(img, x, y):
    """Bilinear sample with wrap-around. x, y in pixel units."""
    h, w = img.shape[:2]
    x0 = np.floor(x).astype(np.int64)
    y0 = np.floor(y).astype(np.int64)
    fx = (x - x0).astype(np.float32)
    fy = (y - y0).astype(np.float32)
    x0 %= w
    y0 %= h
    x1 = (x0 + 1) % w
    y1 = (y0 + 1) % h
    if img.ndim == 3:
        fx = fx[..., None]
        fy = fy[..., None]
    a = img[y0, x0] * (1 - fx) + img[y0, x1] * fx
    b = img[y1, x0] * (1 - fx) + img[y1, x1] * fx
    return (a * (1 - fy) + b * fy).astype(np.float32)


def warp(img, dx, dy):
    x, y = grid(img.shape[0])
    return sample(img, x + dx, y + dy)


def voronoi(seed, cells, n=N, jitter=1.0):
    """Periodic Voronoi on a cells x cells jittered grid.
    Returns (F1, F2, id, px, py) with distances in pixels; px,py = owning point."""
    r = rng(seed)
    pts = (r.random((cells, cells, 2)) - 0.5) * jitter + 0.5  # inside-cell coords
    cs = n / cells
    x, y = grid(n)
    ci = np.floor(x / cs).astype(np.int64)
    cj = np.floor(y / cs).astype(np.int64)
    F1 = np.full((n, n), 1e9, np.float32)
    F2 = np.full((n, n), 1e9, np.float32)
    ID = np.zeros((n, n), np.int64)
    PX = np.zeros((n, n), np.float32)
    PY = np.zeros((n, n), np.float32)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            ni = ci + di
            nj = cj + dj
            wi = ni % cells
            wj = nj % cells
            p = pts[wj, wi]
            qx = (ni + p[..., 0]) * cs
            qy = (nj + p[..., 1]) * cs
            d = np.sqrt((x - qx) ** 2 + (y - qy) ** 2)
            closer = d < F1
            F2 = np.where(closer, F1, np.minimum(F2, d))
            F1 = np.where(closer, d, F1)
            ID = np.where(closer, wj * cells + wi, ID)
            PX = np.where(closer, qx, PX)
            PY = np.where(closer, qy, PY)
    return F1, F2, ID, PX, PY


def hash01(ids, seed=0):
    """Deterministic per-id random numbers in [0,1)."""
    v = (np.asarray(ids, np.uint64) * np.uint64(2654435761) + np.uint64(seed * 97531 + 12345))
    v ^= v >> np.uint64(13)
    v *= np.uint64(0x5BD1E995)
    v ^= v >> np.uint64(15)
    return ((v & np.uint64(0xFFFFFF)).astype(np.float64) / float(0x1000000)).astype(np.float32)


def roll_grad(h):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    return gx, gy


def ao_from_height(h, sigma=6, strength=1.0):
    """Cheap cavity term: darker where lower than surroundings."""
    d = h - blur(h, sigma)
    return clamp01(1 + d * strength * 1.5)


def lit(color, height, depth=6.0, light=(-0.55, -0.6, 0.58)):
    """Shade colour with a light from the upper left using the height map."""
    gx, gy = roll_grad(height * depth)
    nz = np.ones_like(gx)
    l = np.array(light, np.float32)
    l /= np.linalg.norm(l)
    nrm = np.sqrt(gx * gx + gy * gy + 1)
    nd = (-gx * l[0] - gy * l[1] + nz * l[2]) / nrm
    shade = clamp01(0.35 + 0.85 * nd)
    return clamp01(color * shade[..., None])


# ----------------------------------------------------------------- output
def _to8(a):
    return (clamp01(a) * 255 + 0.5).astype(np.uint8)


def save_png(arr_or_img, path, limit=MAX_BYTES):
    """Save PNG, shaving low bits if needed to stay under the size limit."""
    img = arr_or_img if isinstance(arr_or_img, Image.Image) else Image.fromarray(arr_or_img)
    for bits in (0, 2):
        im = img
        if bits:
            a = np.asarray(img).copy()
            mask = np.uint8((0xFF << bits) & 0xFF)
            if a.ndim == 3 and a.shape[2] == 4:
                a[..., :3] &= mask
            else:
                a &= mask
            im = Image.fromarray(a)
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        if buf.tell() <= limit:
            with open(path, "wb") as f:
                f.write(buf.getvalue())
            return buf.tell(), bits
    # last resort: 256-colour adaptive palette (noise hides any banding)
    if img.mode in ("RGB", "RGBA"):
        q = img.quantize(256, method=Image.Quantize.FASTOCTREE if img.mode == "RGBA" else Image.Quantize.MEDIANCUT,
                         dither=Image.Dither.NONE)
        buf = io.BytesIO()
        q.save(buf, "PNG", optimize=True)
        if buf.tell() <= limit:
            with open(path, "wb") as f:
                f.write(buf.getvalue())
            return buf.tell(), 8
    raise RuntimeError(f"{path} too large even after bit reduction")


def seam_ratio(a):
    """Step across the wrap seam divided by the step between the neighbouring
    rows/columns on each side (same location, so content bias cancels).
    ~1.0 means the seam is as smooth as any other row; a real seam gives >> 2."""
    a = a.astype(np.float32)
    if a.ndim == 3:
        a = a.mean(-1)
    def r(b):
        seam = np.abs(b[:, 0] - b[:, -1]).mean()
        near = 0.5 * (np.abs(b[:, 1] - b[:, 0]).mean() + np.abs(b[:, -1] - b[:, -2]).mean())
        return round(float(seam / (near + 1e-9)), 2)
    return r(a), r(a.T)


def dominant(arr8, k=4):
    im = Image.fromarray(arr8[..., :3]).resize((128, 128), Image.BILINEAR)
    q = im.quantize(k, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: k * 3]
    counts = sorted(q.getcolors(), reverse=True)
    out = []
    for _, idx in counts:
        r, g, b = pal[idx * 3: idx * 3 + 3]
        out.append("#%02x%02x%02x" % (r, g, b))
    return out


def load_index():
    if os.path.exists(INDEX):
        with open(INDEX, encoding="utf-8") as f:
            return json.load(f)
    return []


def upsert(entry):
    idx = [e for e in load_index() if e["id"] != entry["id"]]
    idx.append(entry)
    order = {"tile": 0, "decal": 1}
    idx.sort(key=lambda e: (order.get(e["kind"].split("-")[0], 2), e["id"]))
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=1)


def save_tile(tid, color, height, rough, where_used, size_m, notes, normal_depth=6.0):
    """color HxWx3, height HxW, rough HxW, all float 0..1.
    Writes colour/height/roughness maps, a 3x3 seam preview and a lit preview."""
    c8 = _to8(color)
    h8 = _to8(height)
    r8 = _to8(rough)
    base = os.path.join(TILES, tid)
    sc, bits = save_png(c8, base + "_color.png")
    sh, _ = save_png(h8, base + "_height.png")
    sr, _ = save_png(r8, base + "_rough.png")
    # 3x3 preview at one third scale -> 1020 px
    small = Image.fromarray(c8).resize((340, 340), Image.LANCZOS)
    sheet = Image.new("RGB", (1020, 1020))
    for j in range(3):
        for i in range(3):
            sheet.paste(small, (i * 340, j * 340))
    save_png(sheet, base + "_3x3.png")
    # lit preview (2x2, colour shaded by height) to judge the relief
    lt = _to8(lit(color, height, depth=normal_depth))
    lsm = Image.fromarray(lt).resize((384, 384), Image.LANCZOS)
    sheet2 = Image.new("RGB", (768, 768))
    for j in range(2):
        for i in range(2):
            sheet2.paste(lsm, (i * 384, j * 384))
    save_png(sheet2, base + "_lit.png")
    seams = {"color": seam_ratio(c8), "height": seam_ratio(h8), "rough": seam_ratio(r8)}
    entry = {
        "id": tid,
        "file": f"tiles/{tid}_color.png",
        "kind": "tile",
        "where_used": where_used,
        "real_size_metres": size_m,
        "colours": dominant(c8),
        "notes": notes,
        "maps": {
            "color": f"tiles/{tid}_color.png",
            "height": f"tiles/{tid}_height.png",
            "roughness": f"tiles/{tid}_rough.png",
            "preview_3x3": f"tiles/{tid}_3x3.png",
            "preview_lit": f"tiles/{tid}_lit.png",
        },
        "seam_ratio_xy": seams,
        "bytes": {"color": sc, "height": sh, "rough": sr},
    }
    if bits:
        entry["notes"] += (" (colour map saved as 256-colour palette PNG to fit 1.5 MB)" if bits == 8
                           else f" (colour map low {bits} bits dropped to fit 1.5 MB)")
    upsert(entry)
    print(f"{tid}: color {sc//1024} KB, height {sh//1024} KB, rough {sr//1024} KB, seams {seams}")
    return entry


def save_decal(did, rgba, where_used, size_m, notes, kind="decal"):
    """rgba float HxWx4 (straight alpha)."""
    a8 = _to8(rgba)
    # clear colour under fully transparent pixels -> smaller files, no fringes
    a8[a8[..., 3] == 0, :3] = 0
    path = os.path.join(DECALS, did + ".png")
    sz, bits = save_png(a8, path)
    vis = a8[a8[..., 3] > 40]
    if len(vis) > 50:
        im = vis[:: max(1, len(vis) // 16384)][:16384]
        side = int(np.sqrt(len(im)))
        cols = dominant(im[: side * side].reshape(side, side, 4)[..., :3].copy())
    else:
        cols = []
    entry = {
        "id": did,
        "file": f"decals/{did}.png",
        "kind": kind,
        "where_used": where_used,
        "real_size_metres": size_m,
        "colours": cols,
        "notes": notes + (f" (low {bits} bit(s) dropped to fit 1.5 MB)" if bits else ""),
        "bytes": sz,
    }
    upsert(entry)
    print(f"{did}: {sz//1024} KB {a8.shape[1]}x{a8.shape[0]}")
    return entry
