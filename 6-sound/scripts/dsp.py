"""Shared DSP helpers for the Sundown Range sound set. numpy only.

Conventions
- SR = 44100, mono float64 arrays in roughly -1..1.
- Causal filters: RBJ biquads whose impulse response is computed once with a short Python loop and then applied
  by FFT convolution (fast, causal, no pre-ringing).
- Loops (ambiences, music) are built *circularly*: every event is added modulo the loop length and every filter /
  reverb is a circular convolution, so the last sample flows into the first exactly as any other pair of samples.
"""
import os, json, wave
import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")
SR = 44100
PEAK_DB = -3.0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META_DIR = os.path.join(ROOT, "meta")


def rng(seed):
    return np.random.default_rng(seed)


def secs(n):
    return n / SR


def n_of(s):
    return int(round(s * SR))


def tt(n):
    return np.arange(n) / SR


# ---------------------------------------------------------------- envelopes
def env_ad(n, a, d, curve=4.0):
    """attack seconds, decay is an exponential time constant in seconds."""
    t = tt(n)
    e = np.exp(-np.maximum(t - a, 0) / max(d, 1e-5))
    if a > 0:
        e = np.where(t < a, (t / a) ** 1.5, e)
    return e


def env_adsr(n, a, d, s, r, gate):
    """gate = note length in seconds, release r seconds. Total n samples."""
    t = tt(n)
    e = np.zeros(n)
    a = max(a, 1e-4)
    att = t < a
    e[att] = t[att] / a
    dec = (t >= a) & (t < gate)
    e[dec] = s + (1 - s) * np.exp(-(t[dec] - a) / max(d, 1e-4))
    lvl = s + (1 - s) * np.exp(-(max(gate - a, 0)) / max(d, 1e-4)) if gate > a else min(gate / a, 1)
    rel = t >= gate
    e[rel] = lvl * np.exp(-(t[rel] - gate) / max(r, 1e-4))
    return e


def fade(x, fin=0.002, fout=0.02):
    x = x.copy()
    a, b = n_of(fin), n_of(fout)
    if a > 0:
        x[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    if b > 0:
        x[-b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return x


def trim_tail(x, thresh_db=-70, pad=0.05):
    a = np.abs(x)
    th = a.max() * 10 ** (thresh_db / 20)
    idx = np.nonzero(a > th)[0]
    end = min(len(x), (idx[-1] if len(idx) else 0) + n_of(pad))
    return x[:end]


# ---------------------------------------------------------------- noise
def white(n, r):
    return r.standard_normal(n)


def colored(n, r, slope_db_oct=-3.0, circular=True):
    """noise with a spectral tilt (dB/octave). -3 pink, -6 brown."""
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    X *= (f / 1000.0) ** (slope_db_oct / 6.0206)
    X[0] = 0
    y = np.fft.irfft(X, n)
    return y / (np.std(y) + 1e-12)


# ---------------------------------------------------------------- biquads (RBJ)
def bq(kind, f0, q=0.707, gain_db=0.0):
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * min(f0, SR * 0.49) / SR
    cw, sw = np.cos(w), np.sin(w)
    al = sw / (2 * q)
    if kind == "lp":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]; a = [1 + al, -2 * cw, 1 - al]
    elif kind == "hp":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]; a = [1 + al, -2 * cw, 1 - al]
    elif kind == "bp":  # constant 0 dB peak
        b = [al, 0, -al]; a = [1 + al, -2 * cw, 1 - al]
    elif kind == "notch":
        b = [1, -2 * cw, 1]; a = [1 + al, -2 * cw, 1 - al]
    elif kind == "peak":
        b = [1 + al * A, -2 * cw, 1 - al * A]; a = [1 + al / A, -2 * cw, 1 - al / A]
    elif kind == "ls":
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) - (A - 1) * cw + sq), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sq)]
        a = [(A + 1) + (A - 1) * cw + sq, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sq]
    elif kind == "hs":
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * cw + sq), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sq)]
        a = [(A + 1) - (A - 1) * cw + sq, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sq]
    else:
        raise ValueError(kind)
    b = np.array(b) / a[0]; a = np.array(a) / a[0]
    return b, a


_IR_CACHE = {}


def bq_ir(kind, f0, q=0.707, gain_db=0.0, maxlen=None):
    key = (kind, round(f0, 3), round(q, 4), round(gain_db, 3))
    if key in _IR_CACHE:
        return _IR_CACHE[key]
    b, a = bq(kind, f0, q, gain_db)
    # ring length ~ decay of the poles
    if maxlen is None:
        maxlen = int(min(SR * 2, max(256, 12 * q * SR / max(f0, 20))))
    h = np.zeros(maxlen)
    x1 = x2 = y1 = y2 = 0.0
    b0, b1, b2 = b; a1, a2 = a[1], a[2]
    for i in range(maxlen):
        x0 = 1.0 if i == 0 else 0.0
        y0 = b0 * x0 + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        h[i] = y0
        x2, x1, y2, y1 = x1, x0, y1, y0
    _IR_CACHE[key] = h
    return h


def chain_ir(*specs):
    """specs: tuples (kind, f0, q[, gain_db]). Returns the combined impulse response."""
    h = np.array([1.0])
    for s in specs:
        h = conv(h, bq_ir(*s))
    return trim_tail(h, -100, 0.0) if len(h) > 64 else h


def conv(x, h):
    """linear convolution via FFT, output len(x)+len(h)-1"""
    n = len(x) + len(h) - 1
    N = 1 << int(np.ceil(np.log2(max(n, 2))))
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[:n]
    return y


def filt(x, *specs, keep_len=True):
    h = chain_ir(*specs)
    y = conv(x, h)
    return y[: len(x)] if keep_len else y


def cconv(x, h):
    """circular convolution, len(x) out (h shorter than x)."""
    n = len(x)
    if len(h) > n:
        hh = np.zeros(n)
        for i in range(0, len(h), n):
            seg = h[i:i + n]
            hh[: len(seg)] += seg
        h = hh
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h, n), n)


def cfilt(x, *specs):
    return cconv(x, chain_ir(*specs))


def spec_shape(x, fn, circular=True):
    """zero-phase magnitude shaping, fn(freqs) -> gain. Use for steady noise beds only."""
    n = len(x)
    if not circular:
        N = 1 << int(np.ceil(np.log2(n * 2)))
        X = np.fft.rfft(x, N)
        f = np.fft.rfftfreq(N, 1 / SR)
        return np.fft.irfft(X * fn(np.maximum(f, 1e-3)), N)[:n]
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X * fn(np.maximum(f, 1e-3)), n)


def tv_filter(x, gain_fn, nfft=2048, hop=512, circular=True):
    """Time-varying zero-phase filter via STFT. gain_fn(freqs[F], times[T]) -> array [T, F].
    Circular: frames wrap around so a loop stays seamless."""
    n = len(x)
    win = np.hanning(nfft + 1)[:-1]
    if circular:
        T = int(np.ceil(n / hop))
        xp = np.concatenate([x, x[: nfft]])
        starts = np.arange(T) * hop
    else:
        xp = np.concatenate([np.zeros(nfft), x, np.zeros(nfft)])
        T = int(np.ceil((n + nfft) / hop))
        starts = np.arange(T) * hop
        xp = np.concatenate([xp, np.zeros(nfft)])
    f = np.fft.rfftfreq(nfft, 1 / SR)
    times = (starts + nfft / 2) / SR - (0 if circular else nfft / SR)
    G = gain_fn(np.maximum(f, 1e-3), times)
    out = np.zeros(len(xp) + nfft)
    wsum = np.zeros(len(xp) + nfft)
    for i, s in enumerate(starts):
        fr = xp[s:s + nfft] * win
        y = np.fft.irfft(np.fft.rfft(fr) * G[i], nfft) * win
        out[s:s + nfft] += y
        wsum[s:s + nfft] += win ** 2
    if circular:
        y = out[:n].copy(); ws = wsum[:n].copy()
        y[:nfft] += out[n:n + nfft]; ws[:nfft] += wsum[n:n + nfft]
        return y / np.maximum(ws, 1e-6)
    out /= np.maximum(wsum, 1e-3)
    return out[nfft:nfft + n]


# ---------------------------------------------------------------- reverb
def reverb_ir(rt60=1.2, pre=0.01, damp_hz=4000, low_rt_mul=1.2, er=None, seed=7, length=None, density=1.0):
    r = rng(seed)
    L = n_of(length or rt60 * 1.3)
    t = tt(L)
    nz = r.standard_normal(L)
    # 3 bands decaying at different rates
    lo = spec_shape(nz, lambda f: 1 / np.sqrt(1 + (f / 400) ** 4), circular=False)
    hi = spec_shape(nz, lambda f: 1 / np.sqrt(1 + (damp_hz / f) ** 4), circular=False)
    mid = nz - lo - hi
    k = 6.9078
    h = lo * np.exp(-k * t / (rt60 * low_rt_mul)) + mid * np.exp(-k * t / rt60) + hi * np.exp(-k * t / (rt60 * 0.45))
    h *= np.minimum(1, t / 0.008)  # soft onset
    h = np.concatenate([np.zeros(n_of(pre)), h])
    if er:
        for d, g in er:
            i = n_of(d)
            if i < len(h):
                h[i] += g * (np.sqrt(np.sum(h ** 2)) * 0.3)
    h /= np.sqrt(np.sum(h ** 2))
    return h


def add_reverb(x, ir, wet=0.25, circular=False):
    if circular:
        w = cconv(x, ir)
        return x + wet * w
    w = conv(x, ir)
    y = np.concatenate([x, np.zeros(len(w) - len(x))])
    return y + wet * w


# ---------------------------------------------------------------- synthesis atoms
def modal(n, modes, phase_r=None):
    """modes: list of (freq, amp, decay_seconds). Sum of damped sines."""
    t = tt(n)
    y = np.zeros(n)
    for i, (f, a, d) in enumerate(modes):
        if f >= SR / 2:
            continue
        ph = 0 if phase_r is None else phase_r.uniform(0, 2 * np.pi)
        y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + ph)
    r = min(n, 14)  # 0.3 ms onset ramp: no step from a random start phase
    y[:r] *= np.linspace(0, 1, r)
    return y


def burst(n, r, dur, colour=0.0):
    """short noise burst with fast decay, coloured by slope colour (dB/oct)."""
    m = n_of(dur)
    b = colored(max(m, 64), r, colour, circular=False)[:m] if colour else r.standard_normal(m)
    b *= np.exp(-np.linspace(0, 5, m))
    k = min(m, 14)
    b[:k] *= np.linspace(0, 1, k)
    out = np.zeros(n)
    out[:m] = b[:n]
    return out


def place(buf, sig, pos, gain=1.0, circular=False):
    """add sig into buf at sample pos (circular wraps around)."""
    L = len(buf)
    sig = sig * gain
    if circular:
        pos %= L
        m = len(sig)
        i = 0
        while i < m:
            s = (pos + i) % L
            take = min(m - i, L - s)
            buf[s:s + take] += sig[i:i + take]
            i += take
    else:
        if pos >= L:
            return
        if pos < 0:
            sig = sig[-pos:]; pos = 0
        e = min(L, pos + len(sig))
        buf[pos:e] += sig[: e - pos]


def lfo_noise(n, r, rate_hz, circular=True, smooth=True):
    """slow random control signal, ~N(0,1), periodic if circular."""
    k = max(2, int(round(n / SR * rate_hz)))
    pts = r.standard_normal(k)
    if circular:
        xp = np.arange(k + 1) * n / k
        fp = np.concatenate([pts, pts[:1]])
    else:
        xp = np.linspace(0, n, k)
        fp = pts
    x = np.interp(np.arange(n), xp, fp)
    if smooth:  # cosine-ish smoothing via spectral lowpass
        x = spec_shape(x, lambda f: np.exp(-(f / (rate_hz * 1.5)) ** 2), circular=circular)
        x /= np.std(x) + 1e-9
    return x


def soft_clip(x, drive=1.0):
    return np.tanh(drive * x) / np.tanh(drive)


# ---------------------------------------------------------------- output
def normalize(x, peak_db=PEAK_DB):
    p = np.max(np.abs(x))
    return x * (10 ** (peak_db / 20) / p) if p > 0 else x


def remove_dc(x, loop=False):
    if loop:
        return x - np.mean(x)
    # gentle DC block: subtract a long moving average? one-shots: highpass 20 Hz
    return filt(x, ("hp", 20, 0.6))


def write_wav(name, x, loop=False, meta=None, fin=0.002, fout=0.03):
    """Normalise to -3 dBFS, fade one-shots to exact zero, write 16-bit mono WAV, store metadata sidecar."""
    x = np.asarray(x, dtype=np.float64)
    if loop:
        x = x - np.mean(x)
    else:
        x = remove_dc(x)
        x = fade(x, fin, fout)
        x = np.concatenate([np.zeros(n_of(0.005)), x, np.zeros(n_of(0.01))])
    x = normalize(x)
    q = np.round(x * 32767).astype(np.int16)
    sub = "music" if (meta and meta.get("kind") == "music") else ("ambience" if (meta and meta.get("kind") == "ambience") else "sfx")
    os.makedirs(os.path.join(ROOT, sub), exist_ok=True)
    rel = f"{sub}/{name}.wav"
    with wave.open(os.path.join(ROOT, rel), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(q.tobytes())
    if meta is not None:
        os.makedirs(META_DIR, exist_ok=True)
        m = dict(meta)
        m.setdefault("id", name)
        m["file"] = rel
        m["is_loop"] = bool(loop)
        if loop:
            m.setdefault("loop", {})
            m["loop"].update({"start_sample": 0, "end_sample": len(q), "start_s": 0.0, "end_s": round(len(q) / SR, 6)})
        if not loop and "markers" in m:  # shift markers by leading pad
            m["markers"] = [round(v + 0.005, 4) for v in m["markers"]]
        with open(os.path.join(META_DIR, name + ".json"), "w") as f:
            json.dump(m, f, indent=1)
    return rel


def read_wav(path):
    with wave.open(path, "rb") as w:
        n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
        d = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    return d, sr, ch, sw
