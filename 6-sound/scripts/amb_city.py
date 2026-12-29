"""Round 4b: city, trains, tannoy chimes. python amb_city.py [name ...]"""
import sys
import numpy as np
import dsp, foley as F
from dsp import n_of, tt, SR
from amb_coast import events, bed

M = lambda kind, where, notes, **k: dict(kind=kind, where_used=where, real_size_metres=None, colours=None, notes=notes, **k)
C = 343.0


def doppler_pass(src, t_close, d0, v, dur_out, src_rate_offset=0.0):
    """src is the emitted signal (time 0 = when the source is level with the listener at t_close).
    Returns the received signal of length dur_out with propagation delay, 1/r level and air absorption."""
    n = n_of(dur_out)
    t = tt(n)
    # solve tau: t = tau + r(tau)/c, iterate
    tau = t - d0 / C
    for _ in range(4):
        x = v * (tau - t_close)
        rr = np.sqrt(d0 ** 2 + x ** 2)
        tau = t - rr / C
    x = v * (tau - t_close)
    rr = np.sqrt(d0 ** 2 + x ** 2)
    idx = (tau - t_close + src_rate_offset) * SR
    s = np.interp(idx, np.arange(len(src)), src, left=0, right=0)
    near = np.clip(15 / rr, 0, 1)
    dull = dsp.filt(s, ("lp", 900, 0.7))
    s = near * s + (1 - near) * dull
    return s * (4.0 / np.maximum(rr, 2.0)), rr


def engine_src(r, dur, f_fire, harmonics=10, rough=0.3, noise=0.5, tyre_hz=900):
    n = n_of(dur)
    t = tt(n)
    f = f_fire * (1 + 0.02 * dsp.lfo_noise(n, r, 1.5, circular=False))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for h in range(1, harmonics + 1):
        y += np.sin(h * ph + r.uniform(0, 6)) / h ** 0.8 * (1 + rough * r.standard_normal() * 0.3)
    y *= 1 + rough * dsp.filt(r.standard_normal(n), ("lp", f_fire, 0.7)) * 2
    y = dsp.filt(y, ("lp", 1200, 0.7)) / 4
    tyres = dsp.filt(r.standard_normal(n), ("bp", tyre_hz, 0.9)) * noise
    return y + tyres


def car_pass(r, out_dur, t_close, kind="car"):
    v = r.uniform(9, 16) if kind == "car" else r.uniform(7, 10)
    d0 = r.uniform(4, 30)
    span = out_dur + 10
    if kind == "car":
        src = engine_src(r, span, r.uniform(45, 90), 8, 0.3, 0.8, r.uniform(700, 1200))
    elif kind == "bus":
        src = engine_src(r, span, r.uniform(28, 36), 14, 0.5, 1.0, 600) * 1.6
    else:  # moped
        src = engine_src(r, span, r.uniform(110, 160), 6, 0.6, 0.3, 1500) * 0.8
    # src time zero must be centred: emitted signal index 0 = t_close - span/2
    y, rr = doppler_pass(src, t_close, d0, v, out_dur, src_rate_offset=span / 2)
    return y


def babble(r, Ls, voices=8, level=1.0):
    """unintelligible crowd murmur: invented syllables from random vowel formants, no words."""
    L = n_of(Ls)
    y = np.zeros(L)
    V = [(730, 1090), (270, 2290), (530, 1840), (570, 840), (440, 1020), (300, 870), (660, 1700), (490, 1350)]
    for v in range(voices):
        f0 = r.uniform(95, 230)
        dist = r.uniform(4, 25)
        t = r.uniform(0, 2)
        while t < Ls:
            if r.random() < 0.15:
                t += r.uniform(0.3, 1.2); continue  # pauses
            d = r.uniform(0.1, 0.24)
            m = n_of(d); tm = tt(m)
            f = f0 * (1 + 0.08 * np.sin(np.pi * tm / d + r.uniform(0, 3))) * r.uniform(0.92, 1.1)
            ph = np.cumsum(f) / SR
            pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
            F1, F2 = V[r.integers(len(V))]
            s = dsp.filt(pulses, ("bp", F1, 5)) + 0.6 * dsp.filt(pulses, ("bp", F2, 8)) + 0.2 * dsp.filt(pulses, ("bp", 2600, 6))
            if r.random() < 0.4:  # consonant hiss
                s[: n_of(0.03)] += 0.05 * dsp.filt(r.standard_normal(n_of(0.03)), ("hp", 3000, 0.7))
            s *= np.sin(np.pi * tm / d) ** 1.2
            dsp.place(y, s, n_of(t), level / (1 + dist / 5), circular=True)
            t += d + r.uniform(0.0, 0.06)
    return dsp.cfilt(y, ("lp", 3500, 0.7))


def horn(r, f1=410, f2=520, d=0.35):
    m = n_of(d); tm = tt(m)
    y = np.sign(np.sin(2 * np.pi * f1 * tm)) + np.sign(np.sin(2 * np.pi * f2 * tm))
    y = dsp.filt(y, ("bp", 900, 1.0), ("lp", 3500, 0.7))
    return y * np.minimum(1, tm / 0.01) * np.minimum(1, (tm[-1] - tm) / 0.02)


def city_day_loop():
    r = dsp.rng(501)
    Ls = 45.0
    L = n_of(Ls)
    y = 0.08 * bed(r, L, 900, 60, -3, 0.15, 0.4)  # far traffic wash
    for ts in events(r, Ls, 0.6, 0.4):
        kind = r.choice(["car", "car", "car", "bus", "moped"])
        seg = car_pass(r, 12.0, 6.0, kind)
        dsp.place(y, seg, n_of(ts - 6.0), 0.6, circular=True)
    for ts in events(r, Ls, 0.05, 6):
        dsp.place(y, horn(r, r.uniform(380, 450), r.uniform(480, 560), r.uniform(0.15, 0.5)), n_of(ts), r.uniform(0.02, 0.06), circular=True)
    # bus air-brake sigh at 21 s
    m = n_of(0.7); tm = tt(m)
    psst = dsp.filt(r.standard_normal(m), ("hp", 2500, 0.7)) * np.minimum(1, tm / 0.01) * np.exp(-tm / 0.25)
    dsp.place(y, psst, n_of(21.0), 0.12, circular=True)
    # pedestrian crossing: an invented tick-tock pattern from across the road, 6 s green phase twice
    for start in (8.0, 31.0):
        for k in range(14):
            tk = dsp.modal(n_of(0.05), [(1180, 1, 0.006), (2350, 0.4, 0.004)], r)
            dsp.place(y, tk, n_of(start + k * 0.42), 0.05, circular=True)
    y += 0.35 * babble(r, Ls, 10, 0.25) / 1.0
    for ts in events(r, Ls, 0.25, 0.5):  # sparrow chirps
        m = n_of(0.06); tm = tt(m)
        ch = np.sin(2 * np.pi * (4200 * tm - 12000 * tm ** 2)) * np.sin(np.pi * tm / 0.06) ** 2
        dsp.place(y, ch, n_of(ts), 0.015, circular=True)
    y = dsp.add_reverb(y, dsp.reverb_ir(1.3, 0.02, 4000, er=[(0.045, 0.5), (0.09, 0.3)], seed=51), 0.22, circular=True)
    return y, M("ambience", "Ashford City streets by day (loop)",
                "cars, buses and mopeds passing with Doppler, a far traffic wash, occasional horns, a bus air-brake, a crossing ticker, unintelligible crowd murmur, sparrows; 45 s")


def city_night_loop():
    r = dsp.rng(502)
    Ls = 45.0
    L = n_of(Ls)
    y = 0.05 * bed(r, L, 450, 40, -4, 0.08, 0.3)
    for ts in events(r, Ls, 0.09, 5):
        seg = car_pass(r, 12.0, 6.0, "car")
        dsp.place(y, seg, n_of(ts - 6.0), 0.45, circular=True)
    # far siren: wail, once
    m = n_of(9.0); tm = tt(m)
    f = 950 + 380 * np.sin(2 * np.pi * tm / 3.0 - np.pi / 2)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    s = dsp.filt(s, ("lp", 1500, 0.7)) * np.sin(np.pi * tm / 9.0) ** 2
    dsp.place(y, s, n_of(14.0), 0.012, circular=True)
    # music through a bar wall: 120 bpm kick and bass, 90 beats in 45 s
    for b in range(90):
        km = n_of(0.3); kt = tt(km)
        kick = np.sin(2 * np.pi * (55 * kt + 60 * 0.03 * (1 - np.exp(-kt / 0.03)))) * np.exp(-kt / 0.12) * np.minimum(1, kt / 0.002)
        dsp.place(y, kick, n_of(b * 0.5), 0.03, circular=True)
        if b % 2 == 1:
            bm = n_of(0.25); bt = tt(bm)
            bass = np.sin(2 * np.pi * [73.4, 73.4, 82.4, 65.4][(b // 8) % 4] * bt) * np.sin(np.pi * bt / 0.25)
            dsp.place(y, bass, n_of(b * 0.5 + 0.25), 0.03, circular=True)
    # streetlight hum, crickets
    y += 0.004 * np.sin(2 * np.pi * 100 * tt(L)) + 0.002 * np.sin(2 * np.pi * 200 * tt(L))
    for ts in events(r, Ls, 0.7, 0.3):
        for k in range(3):
            m = n_of(0.03); tm = tt(m)
            c = np.sin(2 * np.pi * 4700 * tm) * np.sin(np.pi * tm / 0.03)
            dsp.place(y, c, n_of(ts + k * 0.05), 0.006, circular=True)
    y += 0.12 * babble(r, Ls, 3, 0.15)  # a couple of people talking down the street
    y = dsp.cfilt(y, ("hp", 30, 0.7))
    y = dsp.add_reverb(y, dsp.reverb_ir(1.8, 0.03, 3500, er=[(0.06, 0.4), (0.13, 0.25)], seed=52), 0.3, circular=True)
    return y, M("ambience", "Ashford City streets at night (loop)",
                "low traffic hum, the odd car, a far siren at 14 s, a bar's kick and bass through the wall (120 bpm), streetlight hum, crickets, two distant voices; 45 s")


# ------------------------------------------------------------------ trains
def clack(r, f=None):
    m = n_of(0.25)
    f = f or r.uniform(700, 1100)
    k = dsp.modal(m, [(f, 1, 0.03), (f * 2.3, 0.6, 0.02), (f * 4.1, 0.3, 0.01), (180, 0.8, 0.05)], r)
    return k + 0.6 * dsp.filt(dsp.burst(m, r, 0.006), ("lp", 3000, 0.7))


def train_pass():
    r = dsp.rng(503)
    dur = 18.0
    n = n_of(dur)
    y = np.zeros(n)
    v = 22.0       # m/s, about 80 km/h
    d0 = 12.0      # listener distance from the track
    t0 = 7.0       # the locomotive's front passes the listener at 7 s
    loco_len, car_len, ncars = 20.0, 16.0, 6
    # axles: positions behind the front of the train (m)
    axles = [2.5, 4.5, 6.5, 13.5, 15.5, 17.5]
    for c in range(ncars):
        base = loco_len + 1 + c * (car_len + 1)
        axles += [base + 2, base + 3.8, base + car_len - 3.8, base + car_len - 2]
    train_len = loco_len + 1 + ncars * (car_len + 1)
    joints = np.arange(-200, 220, 18.0)
    for a in axles:
        for j in joints:
            te = t0 + (j + a) / v            # when this axle crosses joint j
            dist = np.sqrt(d0 ** 2 + j ** 2)
            tr = te + dist / C
            if 0 <= tr < dur - 0.3:
                g = 3.0 / dist
                cl = clack(r)
                if abs(j) > 30:
                    cl = dsp.filt(cl, ("lp", 2500 / (1 + abs(j) / 60), 0.7))
                dsp.place(y, cl, n_of(tr), g * r.uniform(0.7, 1.0))
    # rolling noise and body rumble: level follows the nearest part of the train
    t = tt(n)
    front = v * (t - t0); back = front - train_len
    nearest = np.clip(0, back, front)
    near_d = np.sqrt(d0 ** 2 + (front.clip(None, 0) ** 2) * (front < 0) + (back.clip(0, None) ** 2) * (back > 0))
    lvl = 1.0 / near_d
    roll = dsp.filt(r.standard_normal(n), ("bp", 700, 0.7)) * lvl * 2.5 + dsp.filt(dsp.colored(n, r, -6, False), ("lp", 160, 0.7)) * lvl * 5
    y += roll
    # locomotive engine and horn with Doppler
    eng = engine_src(r, 40, 26, 16, 0.4, 0.2, 400) * 1.2
    e, rr = doppler_pass(eng, t0 + 0.4, d0, v, dur, src_rate_offset=20)
    y += 0.9 * e
    hm = n_of(40); htm = tt(hm)
    chord = sum(np.sign(np.sin(2 * np.pi * f * htm)) * 0.33 for f in (277.2, 349.2, 415.3))
    gate = (((htm > 20 - 5.0) & (htm < 20 - 3.6)) | ((htm > 20 - 3.3) & (htm < 20 - 2.9))).astype(float)
    gate = dsp.filt(gate, ("lp", 30, 0.7))
    hsrc = dsp.filt(chord * gate, ("bp", 1100, 0.9), ("lp", 4000, 0.7))
    h, _ = doppler_pass(hsrc, t0, d0, v, dur, src_rate_offset=20)
    y += 0.6 * h
    # wheel flange squeal, faint, while passing
    sq = (np.sin(2 * np.pi * 3150 * t) + 0.5 * np.sin(2 * np.pi * 4870 * t)) * np.exp(-((t - (t0 + 3)) / 1.5) ** 2) * 0.012
    y += sq
    y = dsp.add_reverb(y, dsp.reverb_ir(1.5, 0.03, 3000, seed=53), 0.15)[:n]
    return y, M("ambience", "the rail line along the desert and through the port: a diesel freight train passing",
                "approach with two horn blasts (at about 2 and 3.7 s), Doppler engine, wheel clacks over rail joints axle by axle, rolling roar, a little flange squeal; front passes at 7 s")


def train_interior_loop():
    r = dsp.rng(504)
    Ls = 20.0
    L = n_of(Ls)
    v = 22.5  # 18 m rail joints -> one joint every 0.8 s, 25 in 20 s
    y = 0.6 * dsp.cfilt(dsp.colored(L, r, -4), ("lp", 400, 0.7), ("hp", 30, 0.7)) * (1 + 0.15 * dsp.lfo_noise(L, r, 0.5))
    y += 0.12 * dsp.cfilt(r.standard_normal(L), ("bp", 1200, 1.0))
    axle_off = [0.0, 1.8 / v, 14.0 / v, 15.8 / v]
    for j in range(25):
        for k, ao in enumerate(axle_off):
            g = 0.7 if k < 2 else 0.35  # the near bogie is louder
            cl = dsp.filt(clack(r, r.uniform(500, 800)), ("lp", 1500, 0.7))
            dsp.place(y, cl, n_of(j * 0.8 + ao + 0.003 * r.standard_normal()), g * r.uniform(0.8, 1.0), circular=True)
    for ts in events(r, Ls, 0.2, 2):  # carriage creaks as it sways
        dsp.place(y, F.creak(r.uniform(0.3, 0.6), r, "wood", 30, 50), n_of(ts), 0.05, circular=True)
    y = dsp.add_reverb(y, dsp.reverb_ir(0.5, 0.005, 3000, seed=54), 0.2, circular=True)
    return y, M("ambience", "inside a moving passenger carriage (loop)",
                "muffled rumble, clickety-clack of two bogies over rail joints every 0.8 s, sway creaks; 20 s, 25 joints")


# ------------------------------------------------------------------ tannoy
def speaker(x, echo=True, seed=60):
    y = dsp.filt(x, ("hp", 380, 0.7), ("hp", 380, 0.7), ("lp", 4200, 0.7), ("peak", 2100, 1.2, 5))
    y = dsp.soft_clip(y / np.max(np.abs(y)) * 1.6, 1.0)
    if echo:  # outdoor loudspeakers on poles: slap echoes off the buildings
        out = np.concatenate([y, np.zeros(n_of(2.5))])
        for d, g in [(0.17, 0.35), (0.31, 0.22), (0.52, 0.12)]:
            dsp.place(out, dsp.filt(y, ("lp", 2500, 0.7)), n_of(d), g)
        y = dsp.add_reverb(out, dsp.reverb_ir(2.4, 0.03, 3000, seed=seed), 0.25)
    return y


def chime_tone(f, d=2.0, bright=1.0):
    m = n_of(d); tm = tt(m)
    y = (np.sin(2 * np.pi * f * tm) + 0.4 * bright * np.sin(2 * np.pi * f * 4.0 * tm) * np.exp(-tm / 0.2)
         + 0.25 * np.sin(2 * np.pi * f * 2 * tm) * np.exp(-tm / 0.6)) * np.exp(-tm / 0.9)
    return y * np.minimum(1, tm / 0.004)


def mic_click(r):
    m = n_of(0.08)
    return dsp.filt(dsp.burst(m, r, 0.01), ("bp", 900, 1.0)) + 0.4 * dsp.modal(m, [(120, 1, 0.02)], r)


def tannoy(notes, gap, seed, click=True, echo=True, tail=1.5):
    r = dsp.rng(seed)
    n = n_of(0.3 + gap * len(notes) + tail + 1.0)
    y = np.zeros(n)
    if click:
        dsp.place(y, mic_click(r), 0, 0.3)
        y += 0.004 * dsp.filt(r.standard_normal(n), ("bp", 1500, 0.5)) * (tt(n) > 0.02)  # line hiss while the mic is open
    for i, f in enumerate(notes):
        dsp.place(y, chime_tone(f), n_of(0.25 + i * gap), 1.0)
    return speaker(y, echo, seed)


def tannoy_chime_airport():
    y = tannoy([440.0, 587.33, 739.99, 880.0], 0.42, 601, echo=False)
    y = dsp.add_reverb(y, dsp.reverb_ir(2.8, 0.03, 4000, seed=61), 0.35)
    return y, M("ambience", "Sundown Regional Airport terminal: before an announcement",
                "four rising vibraphone-like notes A4 D5 F#5 A5 through a ceiling speaker, large hall reverb")


def tannoy_chime_station():
    y = tannoy([783.99, 659.25, 523.25], 0.55, 602)
    return y, M("ambience", "railway halts and the port ferry terminal: before an announcement",
                "three falling notes G5 E5 C5 through outdoor pole speakers with slap echoes")


def tannoy_chime_port():
    y = tannoy([392.0, 311.13], 0.7, 603)
    return y, M("ambience", "Ashford Port container yard: shift change or crane warning",
                "low two-tone ding-dong G4 then E-flat4, mic click and line hiss, echoes across the yard")


def tannoy_alert_prison():
    r = dsp.rng(604)
    d = 3.2
    m = n_of(d); tm = tt(m)
    f = np.where((tm * 2.5).astype(int) % 2 == 0, 830.0, 620.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sign(np.sin(ph)) * 0.6 + 0.4 * np.sin(3 * ph)
    tone = dsp.filt(tone, ("lp", 3000, 0.7)) * np.minimum(1, tm / 0.01) * np.minimum(1, (tm[-1] - tm) / 0.03)
    y = np.zeros(m + n_of(0.4))
    dsp.place(y, mic_click(r), 0, 0.3)
    dsp.place(y, tone, n_of(0.2))
    y = speaker(y, True, 64)
    return y, M("ambience", "the prison and Fort Redmesa: lockdown or alarm over the yard speakers",
                "alternating two-tone square alarm (830/620 Hz, 2.5 changes a second) for 3.2 s through pole speakers, echoing off walls")


ALL = [city_day_loop, city_night_loop, train_pass, train_interior_loop, tannoy_chime_airport, tannoy_chime_station,
       tannoy_chime_port, tannoy_alert_prison]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if want and fn.__name__ not in want:
            continue
        y, meta = fn()
        if fn.__name__.startswith("tannoy"):
            y = dsp.trim_tail(y, -65, 0.1)
        dsp.write_wav(fn.__name__, y, loop=fn.__name__.endswith("_loop"), meta=meta)
        print("wrote", fn.__name__)
