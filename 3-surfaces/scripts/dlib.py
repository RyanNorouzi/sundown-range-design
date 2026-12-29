"""Helpers for transparent decals (non-tiling)."""
import numpy as np

from lib import blur, clamp01, fnoise, hexrgb, lerp, smoothstep


def cnoise(seed, w, h, beta=2.0, fmin=1.0, fmax=None, sx=1.0, sy=1.0):
    n = max(w, h)
    return fnoise(seed, beta, fmin, fmax, sx, sy, n=n)[:h, :w]


def cgrid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y


def border_fade(w, h, margin=12):
    x, y = cgrid(w, h)
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    return smoothstep(0, margin, d)


def cblur(img, sigma):
    """Blur for non-square arrays: pad to square, periodic blur, crop (margins are empty anyway)."""
    h, w = img.shape[:2]
    n = max(h, w)
    if img.ndim == 2:
        pad = np.zeros((n, n), np.float32)
        pad[:h, :w] = img
    else:
        pad = np.zeros((n, n, img.shape[2]), np.float32)
        pad[:h, :w] = img
    return blur(pad, sigma)[:h, :w]


def rgba(col, alpha, w, h, margin=10):
    col = np.broadcast_to(col, (h, w, 3)).astype(np.float32) if np.ndim(col) == 1 else col
    a = clamp01(alpha) * border_fade(w, h, margin)
    return np.concatenate([clamp01(col), a[..., None]], -1)


def over(dst_rgb, dst_a, src_rgb, src_a):
    """Porter-Duff over for building layered decals (straight alpha)."""
    out_a = src_a + dst_a * (1 - src_a)
    out_rgb = (src_rgb * src_a[..., None] + dst_rgb * (dst_a * (1 - src_a))[..., None]) / np.maximum(out_a, 1e-6)[..., None]
    return out_rgb, out_a
