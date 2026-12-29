"""Foley building blocks shared by the sound-effect scripts."""
import numpy as np
import dsp
from dsp import SR, n_of, tt


def resonate(exc, bank, norm=True):
    """exc through a parallel bank of bandpass resonators: list of (freq, q, gain)."""
    y = np.zeros(len(exc))
    for f, q, g in bank:
        if f < SR * 0.45:
            y += g * dsp.filt(exc, ("bp", f, q))
    return y / (np.max(np.abs(y)) + 1e-12) if norm else y


def stick_slip(dur, r, rate0=25, rate1=60, wander=0.35, amp_wander=0.5, rate_curve=None):
    """pulse train of a creak: each slip is an impulse; rate glides between rate0 and rate1 with random wander."""
    n = n_of(dur)
    t = tt(n)
    if rate_curve is None:
        base = rate0 + (rate1 - rate0) * (0.5 - 0.5 * np.cos(np.pi * t / dur))
    else:
        base = rate_curve(t)
    wob = dsp.lfo_noise(n, r, 6, circular=False)
    rate = np.maximum(4, base * (1 + wander * 0.4 * wob))
    ph = np.cumsum(rate) / SR
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    p = np.zeros(n)
    amp = np.clip(1 + amp_wander * dsp.lfo_noise(n, r, 4, circular=False), 0.1, 3)
    p[idx] = amp[idx] * (0.6 + 0.4 * r.random(len(idx))) * np.where(r.random(len(idx)) < 0.5, 1, -1)
    return p


def creak(dur, r, kind="wood", rate0=20, rate1=55, rate_curve=None):
    p = stick_slip(dur, r, rate0, rate1, rate_curve=rate_curve)
    # each slip is a tiny burst, not a pure impulse
    p = dsp.filt(p, ("lp", 3500, 0.7), ("lp", 5000, 0.7))
    if kind == "wood":
        bank = [(190, 6, 0.8), (340, 8, 1.0), (520, 10, 0.9), (810, 12, 0.6), (1270, 14, 0.4), (2050, 16, 0.25)]
    elif kind == "hinge":  # dry metal hinge: high, nasal, narrow
        bank = [(880, 25, 0.5), (1460, 30, 1.0), (2230, 30, 0.7), (3120, 35, 0.45), (4400, 40, 0.25)]
    else:  # rope / timber under load
        bank = [(110, 5, 0.9), (240, 7, 1.0), (430, 9, 0.6), (700, 11, 0.4), (1200, 12, 0.2)]
    y = resonate(p, bank)
    return y * dsp.env_ad(len(y), 0.03, dur)  # slow attack, ends naturally


def click(r, f=3200, q=6, dur=0.03, body=900):
    """small metal click (latch, switch)."""
    n = n_of(dur + 0.05)
    e = dsp.burst(n, r, 0.002)
    y = dsp.filt(e, ("bp", f, q)) * 1.0 + 0.6 * dsp.filt(e, ("bp", body, 3))
    y += 0.15 * dsp.modal(n, [(f * 1.37, 1, 0.012), (f * 2.11, 0.6, 0.008)], r)
    return y / np.max(np.abs(y))


def thud(r, f=110, dur=0.35, bright=1500, noise=0.5):
    """dull heavy impact: low body + filtered noise."""
    n = n_of(dur)
    t = tt(n)
    body = np.sin(2 * np.pi * (f * t + f * 0.6 * 0.02 * (1 - np.exp(-t / 0.02)))) * np.exp(-t / (dur * 0.25))
    nz = dsp.filt(dsp.burst(n, r, 0.04, -3), ("lp", bright, 0.7))
    y = body + noise * nz / (np.max(np.abs(nz)) + 1e-9)
    return y / np.max(np.abs(y))


def whoosh(dur, r, f0=300, f1=1200, q=1.2):
    """air movement: noise through a band that sweeps, swelled envelope."""
    n = n_of(dur)
    x = r.standard_normal(n)
    def g(f, times):
        fc = f0 + (f1 - f0) * np.clip(times / dur, 0, 1)[:, None]
        return np.exp(-0.5 * (np.log(f[None, :] / fc) / (0.7 / q)) ** 2)
    y = dsp.tv_filter(x, g, circular=False)
    e = np.sin(np.pi * np.clip(tt(n) / dur, 0, 1)) ** 2
    return y * e / (np.max(np.abs(y * e)) + 1e-9)


def metal_plate(r, dur=1.5, f0=180, n_modes=14, spread=1.0, decay=0.8, bright=1.0):
    """inharmonic plate modes (ratios roughly like a clamped steel sheet)."""
    ratios = [1.0, 2.04, 3.01, 4.27, 5.13, 6.40, 7.62, 8.95, 10.3, 11.9, 13.4, 15.2, 17.1, 19.4, 21.8, 24.5]
    modes = []
    for i in range(n_modes):
        f = f0 * ratios[i] * (1 + spread * 0.015 * r.standard_normal())
        a = (0.8 + 0.4 * r.random()) / (1 + i * 0.35 / bright)
        d = decay / (1 + i * 0.18)
        modes.append((f, a, d))
    return dsp.modal(n_of(dur), modes, r)


def motor(dur, r, f0=95, f1=None, harmonics=8, buzz=0.4, curve=None):
    """electric motor whine: harmonic stack with slight wobble; f may glide (curve(t)->0..1)."""
    n = n_of(dur)
    t = tt(n)
    f1 = f1 or f0
    k = curve(t) if curve is not None else np.ones(n)
    f = f0 + (f1 - f0) * k
    f = f * (1 + 0.004 * dsp.lfo_noise(n, r, 8, circular=False))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for h in range(1, harmonics + 1):
        y += np.sin(h * ph + r.uniform(0, 6.28)) / h ** (1.2 - buzz * 0.6)
    return y / np.max(np.abs(y))


def rattle_train(dur, r, rate=22, jitter=0.4, f_range=(1500, 5000), decay=0.03, env=None):
    """many small metal knocks in sequence (shutter slats, loose chains)."""
    n = n_of(dur)
    y = np.zeros(n)
    tpos = 0.0
    while tpos < dur:
        g = 1.0 if env is None else env(tpos)
        if g > 0.01:
            m = n_of(decay * 4)
            f = r.uniform(*f_range)
            hit = dsp.modal(m, [(f, 1, decay), (f * r.uniform(1.4, 1.8), 0.5, decay * 0.6), (f * 0.43, 0.6, decay * 1.5)], r)
            hit += 0.6 * dsp.burst(m, r, 0.002)
            dsp.place(y, hit * g * r.uniform(0.4, 1.0), n_of(tpos))
        tpos += (1 / rate) * (1 + jitter * (r.random() - 0.5) * 2)
    return y


def bell(r, f0=1800, dur=1.2, ratios=(1, 2.32, 4.25, 6.63, 9.38), decay=0.6, amps=None):
    amps = amps or [1, 0.55, 0.35, 0.2, 0.1]
    modes = [(f0 * q * (1 + 0.003 * r.standard_normal()), a, decay / (1 + i * 0.6)) for i, (q, a) in enumerate(zip(ratios, amps))]
    # each mode split in two close frequencies -> beating, like a real bell
    m2 = []
    for f, a, d in modes:
        m2 += [(f, a * 0.6, d), (f * 1.0025, a * 0.4, d)]
    return dsp.modal(n_of(dur), m2, r)


def room(rt=0.5, damp=5000, seed=3, pre=0.004):
    return dsp.reverb_ir(rt60=rt, pre=pre, damp_hz=damp, seed=seed)


def mixdown(n_total, parts):
    """parts: list of (time_s, signal, gain)."""
    y = np.zeros(n_total)
    for ts, s, g in parts:
        dsp.place(y, s, n_of(ts), g)
    return y
