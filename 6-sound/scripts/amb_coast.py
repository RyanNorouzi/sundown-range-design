"""Round 4a: coastal and weather ambiences (all seamless loops). python amb_coast.py [name ...]"""
import sys
import numpy as np
import dsp, foley as F
from dsp import n_of, tt, SR

M = lambda where, notes, **k: dict(kind="ambience", where_used=where, real_size_metres=None, colours=None, notes=notes, **k)


def events(r, L_s, rate, min_gap=0.0):
    """Poisson event times in [0, L_s)."""
    ts, t = [], r.exponential(1 / rate)
    while t < L_s:
        ts.append(t)
        t += max(min_gap, r.exponential(1 / rate))
    return ts


def distance(sig, metres, rt=1.5, seed=1):
    """crude distance: level, air absorption (lowpass), more reverb."""
    lp = max(1500, 16000 / (1 + metres / 40))
    y = dsp.filt(sig, ("lp", lp, 0.7))
    return y / (1 + metres / 10)


def slosh(r, dur, f, bright=0.3):
    m = n_of(dur)
    tm = tt(m)
    e = (1 - np.exp(-tm / (dur * 0.2))) * np.exp(-tm / (dur * 0.35))
    x = r.standard_normal(m)
    low = dsp.filt(x, ("bp", f, 1.2)) * e
    hi = dsp.filt(x, ("bp", f * 6, 1.5)) * e ** 2 * bright
    # gurgle: a few tiny bubble chirps
    for k in range(r.integers(1, 4)):
        bm = n_of(0.06); bt = tt(bm)
        bf = r.uniform(400, 1400)
        bub = np.sin(2 * np.pi * bf * (bt + 4 * bt ** 2)) * np.exp(-bt / 0.015) * np.minimum(1, bt / 0.001)
        dsp.place(low, bub * 0.15 * np.std(low) * 8, int(r.uniform(0.1, 0.6) * m))
    return low + hi


def gull_call(r, kind="kyow", f0=None):
    """one gull note: harmonic, nasal, rough. Contours are invented, not copied from recordings."""
    if kind == "kyow":
        d = r.uniform(0.35, 0.55)
        f0 = f0 or r.uniform(650, 850)
        shape = lambda u: 1 + 0.55 * np.sin(np.pi * np.minimum(u / 0.35, 1)) * (u < 0.35) + (0.55 - 0.75 * (u - 0.35)) * (u >= 0.35) * np.exp(-(u - 0.35) * 2)
    elif kind == "ha":
        d = r.uniform(0.11, 0.16)
        f0 = f0 or r.uniform(700, 900)
        shape = lambda u: 1 + 0.25 * np.sin(np.pi * u)
    else:  # long mew
        d = r.uniform(0.7, 1.0)
        f0 = f0 or r.uniform(900, 1100)
        shape = lambda u: 1 + 0.3 * np.sin(np.pi * u) - 0.35 * u
    m = n_of(d)
    u = np.linspace(0, 1, m)
    f = f0 * shape(u) * (1 + 0.012 * r.standard_normal(m).cumsum() / np.sqrt(np.arange(1, m + 1)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(m)
    for h in range(1, 10):
        y += np.sin(h * ph) / h ** 0.9
    rough = 1 + 0.5 * np.sin(2 * np.pi * r.uniform(55, 85) * tt(m))
    y *= rough
    # nasal formants
    y = 0.6 * dsp.filt(y, ("bp", 1900, 3)) + 0.5 * dsp.filt(y, ("bp", 3100, 4)) + 0.2 * dsp.filt(y, ("bp", 1100, 2))
    env = np.sin(np.pi * u) ** 0.6 * np.minimum(1, u / 0.05)
    return y * env


def gull_phrase(r):
    kind = r.choice(["kyow_series", "laugh", "mew"], p=[0.5, 0.3, 0.2])
    out = np.zeros(n_of(4.0))
    t = 0.0
    if kind == "kyow_series":
        f0 = r.uniform(650, 850)
        for i in range(r.integers(2, 5)):
            dsp.place(out, gull_call(r, "kyow", f0 * r.uniform(0.97, 1.03)), n_of(t), 0.9 ** i)
            t += r.uniform(0.5, 0.7)
    elif kind == "laugh":
        f0 = r.uniform(700, 900)
        for i in range(r.integers(4, 9)):
            dsp.place(out, gull_call(r, "ha", f0 * (1 - 0.02 * i)), n_of(t), 0.93 ** i)
            t += r.uniform(0.15, 0.2)
    else:
        dsp.place(out, gull_call(r, "mew"), 0)
    return dsp.trim_tail(out, -60, 0.05)


def bed(r, L, lp=600, hp=40, slope=-3, rate=0.15, depth=0.35):
    x = dsp.colored(L, r, slope)
    x = dsp.cfilt(x, ("lp", lp, 0.7), ("hp", hp, 0.7))
    return x * (1 + depth * dsp.lfo_noise(L, r, rate))


# ---------------------------------------------------------------------------
def harbour_loop():
    r = dsp.rng(401)
    Ls = 48.0
    L = n_of(Ls)
    y = 0.15 * bed(r, L, 900, 110, -3, 0.12, 0.4)  # sea wash out in the bay
    for ts in events(r, Ls, 1.1, 0.25):  # lapping against the quay wall and hulls
        s = slosh(r, r.uniform(0.5, 1.1), r.uniform(220, 520), r.uniform(0.6, 1.2))
        dsp.place(y, s, n_of(ts), r.uniform(0.25, 0.6), circular=True)
    # small wavelets slapping between hulls: short bright splashes
    for ts in events(r, Ls, 2.2, 0.05):
        m = n_of(r.uniform(0.08, 0.2)); tm = tt(m)
        sp = dsp.filt(r.standard_normal(m), ("bp", r.uniform(900, 2500), 1.2)) * np.exp(-tm / (len(tm) / SR * 0.3)) * np.minimum(1, tm / 0.003)
        dsp.place(y, sp, n_of(ts), r.uniform(0.04, 0.12), circular=True)
    for ts in events(r, Ls, 0.12, 4):  # mooring lines creaking
        dsp.place(y, F.creak(r.uniform(0.6, 1.2), r, "rope", 12, 30), n_of(ts), r.uniform(0.04, 0.08), circular=True)
    for ts in events(r, Ls, 0.6, 0.3):  # halyards ticking on masts across the marina
        tick = dsp.modal(n_of(0.3), [(r.uniform(2400, 3600), 1, 0.05), (r.uniform(5000, 6500), 0.4, 0.03)], r)
        dsp.place(y, distance(tick, r.uniform(20, 60)), n_of(ts), 0.25, circular=True)
    for ts in events(r, Ls, 0.08, 8):  # container port: distant spreader clanks
        c = distance(F.metal_plate(r, 2.0, r.uniform(90, 140), 10, 1, 0.6) + F.thud(r, 60, 2.0, 800, 0.5), 300)
        dsp.place(y, c, n_of(ts), 0.5, circular=True)
    # one ship horn, far away
    m = n_of(4.5); tm = tt(m)
    horn = sum(np.sin(2 * np.pi * 87 * h * tm) / h ** 0.7 for h in range(1, 12))
    horn = dsp.filt(horn, ("lp", 900, 0.7)) * np.minimum(1, tm / 0.4) * np.minimum(1, (tm[-1] - tm) / 0.8)
    dsp.place(y, horn, n_of(31.0), 0.035, circular=True)
    ir = dsp.reverb_ir(2.0, 0.05, 3500, 0.8, seed=41)
    y = dsp.add_reverb(y, ir, 0.3, circular=True)
    return y, M("Ashford Port quays, marina and seafront promenade (loop)",
                "lapping water and gurgles, sea wash, creaking mooring lines, halyards ticking, distant container clanks, one far ship horn at 31 s; 48 s")


def gulls_loop():
    r = dsp.rng(402)
    Ls = 36.0
    L = n_of(Ls)
    y = 0.02 * bed(r, L, 3000, 200, -3, 0.2, 0.3)  # a little air so it is never digital silence
    birds = [(r.uniform(15, 120)) for _ in range(5)]
    for ts in events(r, Ls, 0.45, 1.2):
        dist = r.choice(birds)
        p = gull_phrase(r)
        dsp.place(y, distance(p, dist), n_of(ts), r.uniform(0.6, 1.0), circular=True)
    y = dsp.add_reverb(y, dsp.reverb_ir(1.8, 0.03, 4000, seed=42), 0.25, circular=True)
    return y, M("seafront, port, beach, rooftops by the sea: herring-gull-like calls (layer over harbour) (loop)",
                "invented calls: kyow series, laughing runs and long mews from five birds at 15-120 m; 36 s")


def rain_loop():
    r = dsp.rng(403)
    Ls = 30.0
    L = n_of(Ls)
    hiss = dsp.cfilt(dsp.colored(L, r, -1.5), ("hp", 900, 0.7), ("lp", 11000, 0.7)) * (1 + 0.15 * dsp.lfo_noise(L, r, 0.2))
    # drops: dense tiny impacts
    p = (r.random(L) < 2500 / SR).astype(float) * r.standard_normal(L)
    drops = np.zeros(L)
    for f in (1800, 3000, 4800, 7000):
        h = np.exp(-tt(n_of(0.012)) / 0.0015) * np.sin(2 * np.pi * f * tt(n_of(0.012)))
        drops += dsp.cconv(p * (r.random(L) < 0.3), h)
    # heavier drops landing in puddles: bubble plinks (rising chirp)
    plinks = np.zeros(L)
    for ts in events(r, Ls, 7, 0.0):
        bm = n_of(0.08); bt = tt(bm)
        bf = r.uniform(700, 2600)
        b = np.sin(2 * np.pi * bf * (bt + 6 * bt ** 2)) * np.exp(-bt / 0.02) * np.minimum(1, bt / 0.0008)
        dsp.place(plinks, b, n_of(ts), r.uniform(0.2, 1.0), circular=True)
    rumble = dsp.cfilt(dsp.colored(L, r, -6), ("lp", 200, 0.7), ("hp", 30, 0.7))
    y = hiss / np.std(hiss) * 0.5 + drops / np.std(drops) * 0.35 + plinks / (np.std(plinks) + 1e-9) * 0.06 + rumble / np.std(rumble) * 0.1
    y = dsp.add_reverb(y, dsp.reverb_ir(1.2, 0.02, 5000, seed=43), 0.15, circular=True)
    return y, M("any outdoor scene in rain: steady medium rain on pavement (loop)",
                "broadband hiss, thousands of tiny drop ticks, puddle plinks, low rumble of rain on the city; 30 s")


def wind(seed, Ls, strength, where, notes, name):
    r = dsp.rng(seed)
    L = n_of(Ls)
    g = dsp.lfo_noise(L, r, 0.12 + 0.1 * strength)  # gust curve
    g2 = dsp.lfo_noise(L, r, 0.6)
    gust = np.clip(0.55 + 0.35 * g + 0.1 * g2, 0.05, 1.5) * strength
    x = dsp.colored(L, r, -3)
    times_g = lambda times: np.interp(times % Ls, np.arange(L) / SR, gust)
    def gain(f, times):
        k = times_g(times)[:, None]
        fc = 140 + 420 * k   # the roar rises in pitch as it gusts
        roar = np.exp(-0.5 * (np.log(f[None, :] / fc) / 0.9) ** 2)
        whistle = 0.5 * k ** 2 * np.exp(-0.5 * (np.log(f[None, :] / (620 + 380 * k)) / 0.04) ** 2)
        sand = 0.15 * k ** 1.5 * (f[None, :] > 3000) * np.exp(-f[None, :] / 12000)
        return (roar + whistle + sand) * k
    y = dsp.tv_filter(x, gain, 4096, 1024, circular=True)
    y = dsp.cfilt(y, ("hp", 35, 0.7))
    return y, M(where, notes)


def wind_desert_loop():
    return wind(404, 40.0, 0.7, "the desert highway, Fort Redmesa, the airport apron, rooftops (loop)",
                "steady wind with slow gusts: roar rises in pitch with each gust, a faint whistle and sand hiss at the peaks; 40 s", "wind_desert")


def wind_storm_loop():
    return wind(405, 40.0, 1.2, "storms, high rooftops of Halcyon Tower, crane cabs, the open sea (loop)",
                "strong, fast gusting wind with a louder whistle and more sand and spray hiss; 40 s", "wind_storm")


ALL = [harbour_loop, gulls_loop, rain_loop, wind_desert_loop, wind_storm_loop]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if want and fn.__name__ not in want:
            continue
        y, meta = fn()
        dsp.write_wav(fn.__name__, y, loop=True, meta=meta)
        print("wrote", fn.__name__)
