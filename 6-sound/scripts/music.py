"""Tiny synth + sequencer for the Sundown Range music loops. numpy only.

Every song renders into circular track buffers whose length is an exact whole number of bars, notes that run past
the end wrap to the start, and reverb / delay are circular too. So the loop point (end -> start) is at a bar
boundary and the waveform across it is exactly what the music would play if it kept going.
"""
import inspect
import numpy as np
import dsp
from dsp import SR, n_of, tt

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
QUAL = {
    "": [0, 4, 7], "maj": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10],
    "9": [0, 4, 7, 10, 14], "m9": [0, 3, 7, 10, 14], "maj9": [0, 4, 7, 11, 14], "6": [0, 4, 7, 9], "m6": [0, 3, 7, 9],
    "69": [0, 4, 7, 9, 14], "sus2": [0, 2, 7], "sus4": [0, 5, 7], "7sus4": [0, 5, 7, 10], "dim": [0, 3, 6], "dim7": [0, 3, 6, 9],
    "m7b5": [0, 3, 6, 10], "13": [0, 4, 7, 10, 14, 21], "add9": [0, 4, 7, 14], "madd9": [0, 3, 7, 14], "7b9": [0, 4, 7, 10, 13],
    "7#9": [0, 4, 7, 10, 15], "aug": [0, 4, 8], "m11": [0, 3, 7, 10, 14, 17], "5": [0, 7],
}


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, dtype=float) - 69) / 12)


def pitch(name):
    """'C#4' -> midi"""
    n = NOTE[name[0]]
    i = 1
    while i < len(name) and name[i] in "#b":
        n += 1 if name[i] == "#" else -1
        i += 1
    return n + 12 * (int(name[i:]) + 1)


def chord(sym):
    """'F#m7' -> (root pitch class, intervals), slash bass allowed 'C/E'."""
    bass = None
    if "/" in sym:
        sym, b = sym.split("/")
        bass = NOTE[b[0]] + (1 if "#" in b else -1 if len(b) > 1 and b[1] == "b" else 0)
    root = NOTE[sym[0]]
    i = 1
    if len(sym) > 1 and sym[1] in "#b":
        root += 1 if sym[1] == "#" else -1
        i = 2
    q = sym[i:]
    return root % 12, QUAL[q], (bass if bass is not None else root) % 12


def voicing(sym, low=52, high=72, max_notes=4):
    root, iv, _ = chord(sym)
    pcs = [(root + x) % 12 for x in iv]
    if len(pcs) > max_notes:  # drop the fifth first, then the root
        fifth = (root + 7) % 12
        if fifth in pcs and len(pcs) > max_notes:
            pcs.remove(fifth)
        if len(pcs) > max_notes:
            pcs.remove(root)
    notes = []
    for pc in pcs:
        m = low + ((pc - low) % 12)
        notes.append(m)
    notes = sorted(notes)
    while notes[-1] > high:
        notes = sorted(notes[:-1] + [notes[-1] - 12])
    return notes


def bass_note(sym, low=33):
    _, _, b = chord(sym)
    return low + ((b - low) % 12)


# ------------------------------------------------------------------ oscillators
_TABLES = {}


def table(shape, fmax):
    K = int(max(1, min(256, (SR / 2 * 0.95) // max(fmax, 1))))
    key = (shape, K)
    if key in _TABLES:
        return _TABLES[key]
    x = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    w = np.zeros(4096)
    for k in range(1, K + 1):
        if shape == "saw":
            w += np.sin(k * x) / k
        elif shape == "square" and k % 2:
            w += np.sin(k * x) / k
        elif shape == "tri" and k % 2:
            w += (-1) ** ((k - 1) // 2) * np.sin(k * x) / k ** 2
        elif shape == "pulse25":
            w += np.sin(k * np.pi * 0.25) * np.cos(k * x) / k
    if shape == "sine":
        w = np.sin(x)
    w /= np.max(np.abs(w)) + 1e-12
    _TABLES[key] = np.concatenate([w, w[:1]])
    return _TABLES[key]


def osc(f, n, shape="saw", phase0=0.0):
    f = np.broadcast_to(np.asarray(f, dtype=float), (n,))
    tab = table(shape, float(np.max(f)))
    ph = (phase0 + np.cumsum(f) / SR) % 1.0
    return np.interp(ph * 4096, np.arange(4097), tab)


def subtractive(f, n, fc, res=0.0, shape="saw", kmax=80):
    """additive model of a lowpass-filtered saw/square: harmonic k weighted by a 2-pole response at fc(t)
    (fc may be an array: the filter envelope). res adds a peak at fc."""
    f = float(f)
    t = tt(n)
    fc = np.broadcast_to(np.asarray(fc, dtype=float), (n,))
    K = int(min(kmax, (SR / 2 * 0.95) // f))
    y = np.zeros(n)
    ph = 2 * np.pi * f * t
    for k in range(1, K + 1):
        if shape == "square" and k % 2 == 0:
            continue
        r_ = k * f / fc
        h = 1 / np.sqrt((1 - r_ ** 2) ** 2 + (r_ / (0.707 + res * 4)) ** 2)
        y += h * np.sin(k * ph) / k
    return y


def adsr(n, a, d, s, r_, gate_s):
    return dsp.env_adsr(n, a, d, s, r_, gate_s)


# ------------------------------------------------------------------ drums
def kick(r, kind="acoustic", vel=1.0):
    if kind == "808":
        m = n_of(1.2); t = tt(m)
        f = 48 + 90 * np.exp(-t / 0.03)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45)
        y = np.tanh(1.5 * y)
    else:
        m = n_of(0.5); t = tt(m)
        f0, f1, dk = {"acoustic": (55, 110, 0.18), "house": (50, 160, 0.22), "soft": (60, 90, 0.14), "boom": (48, 120, 0.3)}[kind]
        f = f0 + f1 * np.exp(-t / 0.025)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dk)
        click = dsp.filt(dsp.burst(m, r, 0.004), ("bp", 3000 if kind != "soft" else 1500, 0.8)) * 0.4
        y = y + click
        if kind == "boom":
            y = np.tanh(1.8 * y)
    y[:14] *= np.linspace(0, 1, 14)
    return y * vel


def snare(r, kind="acoustic", vel=1.0):
    m = n_of(0.6); t = tt(m)
    if kind == "rim":
        y = dsp.modal(n_of(0.1), [(1700, 1, 0.015), (520, 0.6, 0.02), (3300, 0.4, 0.008)], r)
        return y * vel
    if kind == "clap":
        y = np.zeros(m)
        for k, d in enumerate([0, 0.009, 0.018, 0.027]):
            b = dsp.filt(r.standard_normal(n_of(0.2)), ("bp", 1200, 1.0)) * np.exp(-tt(n_of(0.2)) / (0.008 if k < 3 else 0.06))
            dsp.place(y, b, n_of(d))
        return y * vel
    tone_f = {"acoustic": 190, "gated": 170, "lofi": 210, "brush": 200}[kind]
    body = np.sin(2 * np.pi * tone_f * t * (1 + 0.3 * np.exp(-t / 0.01))) * np.exp(-t / 0.05)
    nz = dsp.filt(r.standard_normal(m), ("hp", 1500, 0.7), ("lp", 9000, 0.7))
    dec = {"acoustic": 0.11, "gated": 0.2, "lofi": 0.08, "brush": 0.06}[kind]
    nz *= np.exp(-t / dec)
    if kind == "gated":
        nz *= (t < 0.28) * 1.0 + (t >= 0.28) * np.exp(-(t - 0.28) / 0.01)
    y = 0.8 * body + 0.9 * nz
    if kind == "brush":
        y = 0.3 * body + 0.7 * dsp.filt(nz, ("lp", 5000, 0.7))
    y[:14] *= np.linspace(0, 1, 14)
    return y * vel


def _metal(r, n, base=330):
    # 808-style: six square waves at inharmonic ratios
    t = tt(n)
    y = sum(np.sign(np.sin(2 * np.pi * base * q * t + r.uniform(0, 6))) for q in (1, 1.304, 1.466, 1.787, 1.932, 2.536))
    return y


def hat(r, kind="closed", vel=1.0):
    d = {"closed": 0.045, "open": 0.35, "pedal": 0.03, "tight": 0.02}[kind]
    m = n_of(d * 5); t = tt(m)
    y = 0.6 * _metal(r, m, 400) + r.standard_normal(m)
    y = dsp.filt(y, ("hp", 7000, 0.7), ("peak", 10000, 1.0, 4)) * np.exp(-t / d)
    y[:10] *= np.linspace(0, 1, 10)
    return y * vel * 0.6


def ride(r, vel=1.0, bell=False):
    m = n_of(1.6); t = tt(m)
    modes = [(f, a, d) for f, a, d in [(3950, 1, 0.5), (5280, 0.7, 0.45), (6410, 0.5, 0.4), (7520, 0.4, 0.3), (2870, 0.4 if bell else 0.15, 0.7)]]
    ping = dsp.modal(m, modes, r)
    wash = dsp.filt(r.standard_normal(m), ("hp", 5000, 0.7)) * np.exp(-t / 0.5) * 0.3
    tick = dsp.filt(dsp.burst(m, r, 0.003), ("hp", 3000, 0.7))
    return (0.35 * ping / 2 + wash + 0.5 * tick) * vel * 0.5


def crash(r, vel=1.0):
    m = n_of(2.5); t = tt(m)
    y = dsp.filt(r.standard_normal(m) + 0.4 * _metal(r, m, 290), ("hp", 3000, 0.7)) * np.exp(-t / 0.7)
    y[:20] *= np.linspace(0, 1, 20)
    return y * vel * 0.4


def shaker(r, vel=1.0):
    m = n_of(0.09); t = tt(m)
    y = dsp.filt(r.standard_normal(m), ("bp", 6500, 1.2)) * np.sin(np.pi * t / 0.09) ** 3
    return y * vel * 0.5


def brush_swish(r, dur, vel=1.0):
    m = n_of(dur); t = tt(m)
    y = dsp.filt(r.standard_normal(m), ("bp", 4500, 0.6)) * np.sin(np.pi * t / dur) ** 2
    return y * vel * 0.35


def conga(r, f=220, vel=1.0, slap=False):
    m = n_of(0.5); t = tt(m)
    ff = f * (1 + 0.15 * np.exp(-t / 0.01))
    y = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / (0.07 if slap else 0.16)) + 0.3 * np.sin(2 * np.pi * f * 1.6 * t) * np.exp(-t / 0.05)
    y += (0.6 if slap else 0.2) * dsp.filt(dsp.burst(m, r, 0.005), ("bp", 2500, 1))
    y[:14] *= np.linspace(0, 1, 14)
    return y * vel


def vinyl(r, n, level=1.0):
    crackle = (r.random(n) < 30 / SR).astype(float) * r.standard_normal(n)
    crackle = dsp.cfilt(crackle, ("hp", 1500, 0.7)) * 3
    hiss = dsp.cfilt(r.standard_normal(n), ("bp", 5000, 0.5)) * 0.04
    return (crackle + hiss) * level


# ------------------------------------------------------------------ pitched instruments (f Hz, gate seconds)
def bass_sub(r, f, gate, vel=1.0):
    m = n_of(gate + 0.1); t = tt(m)
    y = np.sin(2 * np.pi * f * t) + 0.15 * np.sin(4 * np.pi * f * t)
    return y * adsr(m, 0.005, 0.3, 0.8, 0.05, gate) * vel


def bass_pluck(r, f, gate, vel=1.0, fc0=1800, fc1=200, dec=0.12, res=0.3, shape="saw"):
    m = n_of(gate + 0.12); t = tt(m)
    fc = fc1 + (fc0 - fc1) * np.exp(-t / dec)
    y = subtractive(f, m, fc, res, shape, 60)
    return y * adsr(m, 0.003, 0.4, 0.7, 0.06, gate) * vel * 0.6


def bass_upright(r, f, gate, vel=1.0):
    y = ks(r, f, gate + 0.3, bright=0.25, damp=0.9975, pick=0.12)
    m = len(y); t = tt(m)
    y = y + 0.4 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.5)
    y = dsp.filt(y, ("lp", 1400, 0.7), ("peak", 110, 1.0, 3))
    y *= adsr(m, 0.004, 1.0, 1.0, 0.08, gate)
    return y * vel


def bass_808(r, f, gate, vel=1.0, glide_from=None, glide_t=0.06):
    m = n_of(gate + 0.15); t = tt(m)
    ff = np.full(m, f) if glide_from is None else f + (glide_from - f) * np.exp(-t / glide_t)
    y = np.sin(2 * np.pi * np.cumsum(ff) / SR)
    y = np.tanh(1.6 * y) * adsr(m, 0.003, 1.5, 0.6, 0.08, gate)
    return y * vel


def bass_finger(r, f, gate, vel=1.0):
    m = n_of(gate + 0.1); t = tt(m)
    y = subtractive(f, m, 600 + 900 * np.exp(-t / 0.05), 0.1, "saw", 30)
    y = dsp.filt(y, ("peak", 90, 1.0, 3))
    return y * adsr(m, 0.004, 0.6, 0.55, 0.05, gate) * vel * 0.7


def ks(r, f, dur, bright=0.6, damp=0.996, pick=0.0):
    """Karplus-Strong plucked string, vectorised one period at a time."""
    N = int(np.ceil(SR / f))
    srk = N * f
    total = int(dur * srk) + N + 2
    y = np.zeros(total + 1)
    exc = r.uniform(-1, 1, N)
    exc = dsp.spec_shape(exc, lambda fr: 1 / (1 + (fr / (500 + 9000 * bright)) ** 2), circular=True)
    if pick > 0:  # pluck position comb
        p = max(1, int(N * pick))
        exc = exc - np.roll(exc, p)
    y[1:N + 1] = exc
    k = 1
    while (k + 1) * N + 1 <= total:
        a = k * N + 1
        y[a:a + N] = damp * (0.5 * y[a - N:a] + 0.5 * y[a - N - 1:a - 1])
        k += 1
    y = y[1:]
    n_out = n_of(dur)
    out = np.interp(np.arange(n_out) * srk / SR, np.arange(len(y)), y)
    out[:20] *= np.linspace(0, 1, 20)
    return out / (np.max(np.abs(out)) + 1e-9)


def guitar(r, f, gate, vel=1.0, bright=0.6, ring=0.997, mute=False, drive=0.0):
    dur = gate + (0.08 if mute else 0.5)
    y = ks(r, f, dur, bright, 0.985 if mute else ring, pick=0.18)
    m = len(y); t = tt(m)
    y = dsp.filt(y, ("peak", 2500, 1.0, 4 * bright), ("hp", 80, 0.7))
    y *= adsr(m, 0.002, 2.0, 1.0, 0.05 if mute else 0.15, gate)
    if drive > 0:
        y = np.tanh(y * (1 + 8 * drive)) / np.tanh(1 + 8 * drive)
    return y * vel


def nylon(r, f, gate, vel=1.0):
    y = ks(r, f, gate + 0.6, 0.3, 0.996, pick=0.2)
    m = len(y)
    y = dsp.filt(y, ("lp", 3500, 0.7), ("peak", 200, 1.0, 3))
    return y * adsr(m, 0.002, 2, 1, 0.2, gate) * vel


def epiano(r, f, gate, vel=1.0, bark=1.0):
    """FM electric piano: 1:1 carrier/modulator with decaying index, plus a bell-like tine."""
    m = n_of(gate + 0.6); t = tt(m)
    idx = (0.6 + 1.8 * vel * bark) * np.exp(-t / 0.35) + 0.2
    mod = np.sin(2 * np.pi * f * t)
    y = np.sin(2 * np.pi * f * t + idx * mod)
    tine = np.sin(2 * np.pi * f * 14.0 * t) * np.exp(-t / 0.03) * 0.15 * vel
    trem = 1 + 0.0 * t
    y = (y + tine) * np.exp(-t / (1.2 + 200 / f)) * adsr(m, 0.002, 5, 1, 0.25, gate) * trem
    return y * vel * 0.5


def organ(r, f, gate, vel=1.0, draw=(1, 0.8, 0.6, 0.3, 0.2), leslie=6.0, perc=True):
    m = n_of(gate + 0.1); t = tt(m)
    harm = [1, 2, 3, 4, 6]  # 8', 4', 2 2/3', 2', 1 1/3'
    vib = 1 + 0.003 * np.sin(2 * np.pi * leslie * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    y = sum(d * np.sin(h * ph) for h, d in zip(harm, draw))
    y += 0.5 * np.sin(0.5 * ph)  # 16'
    if perc:
        y += 0.6 * np.sin(3 * ph) * np.exp(-t / 0.15)
    y *= 1 + 0.15 * np.sin(2 * np.pi * leslie * t + 1.0)
    click = dsp.filt(dsp.burst(m, r, 0.002), ("hp", 2000, 0.7)) * 0.3
    return (y / 3 + click) * adsr(m, 0.004, 1, 1, 0.03, gate) * vel * 0.4


def pad(r, f, gate, vel=1.0, shape="saw", fc=1800, detune=0.08, a=0.6, rel=1.2, voices=3):
    m = n_of(gate + rel * 2.5)
    y = np.zeros(m)
    for v in range(voices):
        cents = (v - (voices - 1) / 2) * detune * 100 / max(1, voices - 1) * 2
        y += osc(f * 2 ** (cents / 1200), m, shape, r.random())
    if fc:  # (better: fc=None and filter the whole track once with the track eq)
        y = dsp.filt(y, ("lp", fc, 0.7), ("lp", fc * 1.3, 0.7))
    return y * adsr(m, a, 1.5, 0.85, rel, gate) * vel / voices


def strings(r, f, gate, vel=1.0):
    m = n_of(gate + 1.5); t = tt(m)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t + r.uniform(0, 6)) * np.minimum(1, t / 0.6)
    y = sum(osc(f * vib * 2 ** (c / 1200), m, "saw", r.random()) for c in (-7, 0, 6))
    y = dsp.filt(y, ("lp", 2600, 0.7), ("peak", 1200, 0.8, 3), ("hp", 150, 0.7))
    return y * adsr(m, 0.35, 1, 0.9, 0.6, gate) * vel / 3


def lead(r, f, gate, vel=1.0, shape="square", vib=5.5, vib_depth=0.006, fc=3500, glide_from=None, a=0.01, rel=0.12):
    m = n_of(gate + rel * 3); t = tt(m)
    ff = np.full(m, f) if glide_from is None else f + (glide_from - f) * np.exp(-t / 0.05)
    ff = ff * (1 + vib_depth * np.sin(2 * np.pi * vib * t) * np.clip((t - 0.15) / 0.3, 0, 1))
    y = osc(ff, m, shape, r.random())
    y = dsp.filt(y, ("lp", fc, 0.7))
    return y * adsr(m, a, 0.5, 0.8, rel, gate) * vel * 0.5


def whistle(r, f, gate, vel=1.0, glide_from=None):
    m = n_of(gate + 0.3); t = tt(m)
    ff = np.full(m, f) if glide_from is None else f + (glide_from - f) * np.exp(-t / 0.06)
    ff = ff * (1 + 0.007 * np.sin(2 * np.pi * 5 * t) * np.clip((t - 0.2) / 0.3, 0, 1))
    y = np.sin(2 * np.pi * np.cumsum(ff) / SR) + 0.05 * np.sin(4 * np.pi * np.cumsum(ff) / SR)
    breath = dsp.filt(r.standard_normal(m), ("bp", f * 2, 2)) * 0.03
    return (y + breath) * adsr(m, 0.05, 0.5, 0.85, 0.12, gate) * vel * 0.5


def flute(r, f, gate, vel=1.0):
    m = n_of(gate + 0.25); t = tt(m)
    ff = f * (1 + 0.005 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.2) / 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    chiff = dsp.filt(r.standard_normal(m), ("bp", f * 3, 1.5)) * np.exp(-t / 0.04) * 0.3
    breath = dsp.filt(r.standard_normal(m), ("bp", f * 2, 1.0)) * 0.05
    return (y + chiff + breath) * adsr(m, 0.06, 0.5, 0.9, 0.1, gate) * vel * 0.45


def vibes(r, f, gate, vel=1.0, trem=5.0):
    m = n_of(gate + 1.5); t = tt(m)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.4) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.25) \
        + 0.1 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t / 0.05)
    y *= 1 + 0.35 * np.sin(2 * np.pi * trem * t)
    y[:14] *= np.linspace(0, 1, 14)
    return y * adsr(m, 0.001, 5, 1, 0.4, gate) * vel * 0.5


def marimba(r, f, gate, vel=1.0):
    m = n_of(0.8); t = tt(m)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.35) + 0.3 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.06)
    y[:14] *= np.linspace(0, 1, 14)
    return y * vel * 0.5


def harmonica(r, f, gate, vel=1.0, bend_from=None):
    m = n_of(gate + 0.15); t = tt(m)
    ff = np.full(m, f) if bend_from is None else f + (bend_from - f) * np.exp(-t / 0.08)
    ff = ff * (1 + 0.006 * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.2) / 0.2, 0, 1))
    y = osc(ff, m, "pulse25", r.random()) * 0.6 + osc(ff, m, "square", 0.3) * 0.4
    y = dsp.filt(y, ("bp", 1100, 1.2)) * 0.8 + dsp.filt(y, ("bp", 2400, 2.5)) * 0.4
    y += dsp.filt(r.standard_normal(m), ("bp", 2000, 1.0)) * 0.03
    return y * adsr(m, 0.03, 0.4, 0.85, 0.08, gate) * vel * 0.7


def steel(r, f, gate, vel=1.0, slide_from=None, slide_t=0.15):
    """pedal-steel-like: smooth sustained tone that slides into pitch, with volume swell."""
    m = n_of(gate + 0.5); t = tt(m)
    ff = np.full(m, f) if slide_from is None else f + (slide_from - f) * np.exp(-t / slide_t)
    ff = ff * (1 + 0.003 * np.sin(2 * np.pi * 5 * t))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    y = sum(np.sin(k * ph) * a for k, a in [(1, 1), (2, 0.5), (3, 0.35), (4, 0.2), (5, 0.12), (6, 0.06)])
    return y * adsr(m, 0.12, 2, 0.8, 0.3, gate) * vel * 0.3


def stab(r, f, gate, vel=1.0):
    """brassy synth stab"""
    m = n_of(gate + 0.2); t = tt(m)
    y = subtractive(f, m, 500 + 3500 * np.exp(-t / 0.08), 0.2, "saw", 50)
    return y * adsr(m, 0.01, 0.2, 0.6, 0.1, gate) * vel * 0.5


def bellpad(r, f, gate, vel=1.0):
    m = n_of(gate + 2.0); t = tt(m)
    y = np.sin(2 * np.pi * f * t + 1.5 * np.exp(-t / 0.8) * np.sin(2 * np.pi * f * 3.5 * t))
    return y * adsr(m, 0.005, 1.2, 0.3, 1.0, gate) * vel * 0.4


# ------------------------------------------------------------------ song container
def smooth_len(n):
    """nearest integer >= n whose prime factors are all <= 7 (fast circular FFTs on the whole loop)."""
    def ok(k):
        for p in (2, 3, 5, 7):
            while k % p == 0:
                k //= p
        return k == 1
    m = n
    while not ok(m):
        m += 1
    return m


class Song:
    def __init__(self, name, bpm, bars, beats_per_bar=4, seed=0, swing=0.0, swing_unit=0.5):
        self.name, self.bars, self.bpb = name, bars, beats_per_bar
        self.total_beats = bars * beats_per_bar
        self.L = smooth_len(int(round(self.total_beats * 60.0 / bpm * SR)))  # FFT-friendly length
        self.bpm = self.total_beats * 60.0 * SR / self.L  # exact bpm implied by the integer length
        self.spb = self.L / self.total_beats            # samples per beat (float, exact grid)
        self.r = dsp.rng(seed)
        self.swing, self.swing_unit = swing, swing_unit
        self.tracks = {}

    def sec(self, beats):
        return beats * self.spb / SR

    def pos(self, beat, human=0.004):
        b = beat
        if self.swing:  # an off-beat unit (odd multiple of swing_unit) is pushed late; swing=1 -> full triplet feel
            u = self.swing_unit
            q = b / u
            qi = int(round(q))
            if abs(q - qi) < 1e-6 and qi % 2 == 1:
                b = b + self.swing * u / 3.0
        s = b * self.spb
        if human:
            s += self.r.normal(0, human) * SR
        return int(round(s))

    def track(self, name, gain=1.0, verb=0.0, delay=0.0, pan_eq=None):
        if name not in self.tracks:
            self.tracks[name] = dict(buf=np.zeros(self.L), gain=gain, verb=verb, delay=delay, eq=pan_eq)
        return self.tracks[name]["buf"]

    def hit(self, name, sig, beat, gain=1.0, human=0.003):
        dsp.place(self.track(name), sig, self.pos(beat, human), gain, circular=True)

    def note(self, name, inst, midi, beat, beats, vel=1.0, human=0.004, **kw):
        f = float(mtof(midi))
        gate = self.sec(beats)
        sig = inst(self.r, f, gate, vel * self.r.uniform(0.92, 1.0), **kw)
        dsp.place(self.track(name), sig, self.pos(beat, human), 1.0, circular=True)

    def chord_notes(self, name, inst, notes, beat, beats, vel=1.0, strum=0.0, **kw):
        for i, m in enumerate(notes):
            self.note(name, inst, m, beat + i * strum, beats - i * strum, vel, **kw)

    def melody(self, name, inst, text, start_beat=0.0, transpose=0, vel=1.0, legato=0.95, **kw):
        """text: space separated 'NOTE:beats' e.g. 'A4:1 r:0.5 C5:0.5'. '~' prefix glides from the previous note."""
        b = start_beat
        prev = None
        for tok in text.split():
            nm, ln = tok.split(":")
            ln = float(ln)
            if nm != "r":
                glide = nm.startswith("~")
                nm = nm.lstrip("~")
                v = vel
                if nm.endswith("!"):
                    nm = nm[:-1]; v = vel * 1.25
                m = pitch(nm) + transpose
                extra = dict(kw)
                if glide and prev is not None and "glide_from" in inspect.signature(inst).parameters:
                    extra["glide_from"] = float(mtof(prev))
                self.note(name, inst, m, b, ln * legato, v, **extra)
                prev = m
            b += ln
        return b

    def mix(self, reverb_ir=None, delay_beats=0.75, delay_fb=0.35, drive=1.2, master_eq=None):
        L = self.L
        dry = np.zeros(L); send = np.zeros(L); dsend = np.zeros(L)
        levels = {}
        for name, tr in self.tracks.items():
            b = tr["buf"]
            if tr["eq"]:
                b = dsp.cfilt(b, *tr["eq"])
            levels[name] = np.sqrt(np.mean((tr["gain"] * b) ** 2)) + 1e-12
            dry += tr["gain"] * b
            send += tr["gain"] * tr["verb"] * b
            dsend += tr["gain"] * tr["delay"] * b
        top = max(levels.values())
        self.levels = {k: round(20 * np.log10(v / top), 1) for k, v in levels.items()}
        print("  track levels dB:", " ".join(f"{k}={v}" for k, v in sorted(self.levels.items(), key=lambda kv: -kv[1])))
        out = dry
        if np.any(dsend):
            d = int(round(delay_beats * self.spb))
            echo = np.zeros(L); x = dsend
            for k in range(1, 6):
                x = dsp.cfilt(np.roll(x, d), ("lp", 3500, 0.7)) * (delay_fb if k > 1 else 1.0)
                echo += x
            out = out + echo * 0.5
            send = send + echo * 0.2
        if reverb_ir is not None and np.any(send):
            out = out + dsp.cconv(send, reverb_ir)
        if master_eq:
            out = dsp.cfilt(out, *master_eq)
        out = out - np.mean(out)
        out = out / (np.max(np.abs(out)) + 1e-12)
        out = dsp.soft_clip(out * drive, 1.0)  # gentle glue; memoryless, so the loop stays seamless
        return out

    def meta(self, station, style, where, notes, key):
        return dict(kind="music", where_used=where, real_size_metres=None, colours=None, notes=notes, station=station,
                    style=style, key=key,
                    loop={"bars": self.bars, "beats_per_bar": self.bpb, "bpm": round(self.bpm, 4),
                          "bar_length_s": round(self.bpb * self.spb / SR, 6),
                          "loop_point_note": "loop end = loop start = bar 1 downbeat; file is exactly %d bars" % self.bars})
