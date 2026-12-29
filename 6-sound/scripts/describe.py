"""Design read-out for judging a sound without listening: envelope sketch, spectral centroid, band balance,
dominant partials, attack and decay times.  usage: python describe.py id [id ...]"""
import os, sys, json, glob
import numpy as np
import dsp

BANDS = [(20, 120), (120, 400), (400, 1200), (1200, 3500), (3500, 8000), (8000, 20000)]


def describe(meta):
    x, sr, *_ = dsp.read_wav(os.path.join(dsp.ROOT, meta["file"]))
    n = len(x)
    w = max(1, n // 60)
    m = n // w
    env = np.sqrt(np.mean(x[: m * w].reshape(m, w) ** 2, axis=1))
    db = 20 * np.log10(env / env.max() + 1e-9)
    chars = " .:-=+*#%@"
    sketch = "".join(chars[int(np.clip((d + 60) / 60 * 9, 0, 9))] for d in db)
    X = np.abs(np.fft.rfft(x * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / sr)
    cen = np.sum(f * X) / np.sum(X)
    tot = np.sum(X)
    bands = [round(10 * np.log10(np.sum(X[(f >= a) & (f < b)]) / tot + 1e-12), 1) for a, b in BANDS]
    # dominant peaks
    Xs = np.convolve(X, np.ones(5) / 5, "same")
    pk = [i for i in range(2, len(Xs) - 2) if Xs[i] == max(Xs[i - 2:i + 3]) and f[i] > 40]
    pk = sorted(pk, key=lambda i: -Xs[i])[:6]
    peaks = sorted(int(f[i]) for i in pk)
    # attack: time from 10% to 90% of max of 1ms envelope; decay to -40 dB after peak
    w1 = int(0.001 * sr); m1 = n // w1
    e1 = np.sqrt(np.mean(x[: m1 * w1].reshape(m1, w1) ** 2, axis=1))
    ip = int(np.argmax(e1))
    above = np.nonzero(e1 > 0.1 * e1[ip])[0]
    att = (ip - above[0]) if len(above) else 0
    after = np.nonzero(e1[ip:] < e1[ip] * 0.01)[0]
    dec = after[0] if len(after) else None
    print(f"{meta['id']:<26} {n/sr:6.2f}s centroid={cen:6.0f}Hz bands(dB)={bands} peaks={peaks}")
    print(f"   attack~{att}ms decay-40dB~{dec}ms  |{sketch}|")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        for mp in sorted(glob.glob(os.path.join(dsp.META_DIR, a + "*.json"))):
            if not os.path.basename(mp).startswith("_"):
                describe(json.load(open(mp)))
