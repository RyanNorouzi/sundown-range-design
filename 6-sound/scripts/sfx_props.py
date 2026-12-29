"""Round 2: phones, cash register, crates and glass. python sfx_props.py [name ...]"""
import sys
import numpy as np
import dsp, foley as F
from dsp import n_of, tt, SR

M = lambda where, notes, **k: dict(kind="sfx", where_used=where, real_size_metres=None, colours=None, notes=notes, **k)


# ------------------------------------------------------------------ phones
def phone_ring_landline_loop():
    """electromechanical bell: clapper between two gongs at 20 Hz, 2 s on, 4 s off."""
    r = dsp.rng(201)
    L = n_of(6.0)
    y = np.zeros(L)
    g1 = F.bell(r, 1720, 1.2, ratios=(1, 2.61, 4.77, 6.9), decay=0.45, amps=[1, 0.5, 0.3, 0.15])
    g2 = F.bell(r, 2080, 1.2, ratios=(1, 2.58, 4.70, 6.8), decay=0.42, amps=[1, 0.5, 0.3, 0.15])
    for burst_t in (0.0, 0.4):  # ring-ring: 0.4 s, 0.2 gap, 0.4 s (two bursts) then silence
        pass
    tpos = 0.05
    k = 0
    while tpos < 2.0:
        gain = 0.8 + 0.2 * r.random()
        dsp.place(y, (g1 if k % 2 == 0 else g2) * gain, n_of(tpos), circular=True)
        tpos += 1 / 40 * (1 + 0.05 * r.standard_normal())
        k += 1
    # the clapper's own rattle and the body resonance
    y += 0.08 * dsp.cfilt(r.standard_normal(L), ("bp", 900, 3)) * (tt(L) < 2.05)
    y = dsp.add_reverb(y, F.room(0.5, 5000), 0.18, circular=True)
    return y, M("Halcyon Tower penthouse, bar back rooms, payphones: old bell telephone ringing (loop)",
                "two gongs, clapper at 20 strikes/s, 2 s ring then 4 s silence; 6 s seamless cycle")


def phone_ring_mobile_loop():
    """original ringtone: soft marimba arpeggio, 120 bpm, 2 bars."""
    r = dsp.rng(202)
    bpm = 120
    beat = 60 / bpm
    L = n_of(8 * beat)
    y = np.zeros(L)
    # original pattern in E major pentatonic, notes (semitones from E5, start beat, length)
    pat = [(0, 0, .5), (4, .5, .5), (7, 1, .5), (9, 1.5, .5), (7, 2, .5), (4, 2.5, .25), (7, 2.75, .25), (12, 3, 1),
           (0, 4, .5), (4, 4.5, .5), (9, 5, .5), (7, 5.5, .5), (4, 6, .5), (2, 6.5, .5), (0, 7, .5), (4, 7.5, .25), (7, 7.75, .25)]
    for st, b, ln in pat:
        f = 659.25 * 2 ** (st / 12)
        m = n_of(1.0)
        tm = tt(m)
        note = (np.sin(2 * np.pi * f * tm) + 0.35 * np.sin(2 * np.pi * f * 3.93 * tm) * np.exp(-tm / 0.04)
                + 0.12 * np.sin(2 * np.pi * f * 9.2 * tm) * np.exp(-tm / 0.01)) * np.exp(-tm / 0.25)
        note *= np.minimum(1, tm / 0.0015)
        dsp.place(y, note, n_of(b * beat), 0.9 + 0.1 * r.random(), circular=True)
    y = dsp.cfilt(y, ("hp", 400, 0.7), ("lp", 7000, 0.7))  # small phone speaker
    y = dsp.add_reverb(y, F.room(0.3, 6000), 0.1, circular=True)
    return y, M("the player's phone: incoming call ringtone (loop)", "original two-bar marimba figure in E major, 120 bpm, band-limited like a phone speaker")


def phone_vibrate_loop():
    r = dsp.rng(203)
    L = n_of(2.5)
    t = tt(L)
    gate = ((t % 1.25) < 0.4).astype(float)
    gate = dsp.cfilt(gate, ("lp", 60, 0.7))
    f = 172 * (1 + 0.01 * dsp.lfo_noise(L, r, 5))
    ph = 2 * np.pi * np.cumsum(f) / SR
    motor = np.sin(ph) + 0.5 * np.sign(np.sin(ph)) * 0.3
    rattle = dsp.cfilt(r.standard_normal(L) * (np.sin(ph) > 0.9), ("bp", 2400, 2), ("bp", 1100, 1.5)) * 0.6  # buzzing on a table
    y = (dsp.cfilt(motor, ("bp", 350, 0.8)) + rattle) * gate
    return y, M("the player's phone: vibrating on a hard table (loop)", "172 Hz motor, table buzz, two 0.4 s pulses per 2.5 s cycle")


def phone_message():
    r = dsp.rng(204)
    n = n_of(1.0)
    def ping(f):
        m = n_of(0.6); tm = tt(m)
        p = (np.sin(2 * np.pi * f * tm) + 0.3 * np.sin(2 * np.pi * f * 2.01 * tm) * np.exp(-tm / 0.08)) * np.exp(-tm / 0.18)
        return p * np.minimum(1, tm / 0.002)
    y = F.mixdown(n, [(0.0, ping(1567.98), 0.8), (0.09, ping(2349.3), 1.0)])
    y = dsp.filt(y, ("hp", 500, 0.7))
    y = dsp.add_reverb(y, F.room(0.25, 7000), 0.12)[:n]
    return y, M("the player's phone: new message or job alert", "two glassy pings a fifth apart (G6, D7)")


# ------------------------------------------------------------------ cash register
def till_open():
    r = dsp.rng(205)
    n = n_of(2.2)
    parts = []
    for i, ts in enumerate([0.0, 0.16, 0.30]):  # key presses: plastic clack and a lever clunk
        parts.append((ts, F.click(r, 1800 + 300 * i, 3, 0.04, 500), 0.4))
        parts.append((ts + 0.012, F.thud(r, 210, 0.08, 2500, 1.0), 0.25))
    parts.append((0.48, F.thud(r, 150, 0.15, 2000, 1.0), 0.6))  # crank
    ching = F.bell(r, 2960, 1.6, ratios=(1, 2.22, 3.86, 5.9), decay=0.7, amps=[1, 0.6, 0.4, 0.2])
    parts.append((0.52, ching, 0.9))
    m = n_of(0.35)  # drawer runs out on rollers
    roll = dsp.filt(r.standard_normal(m), ("bp", 600, 1.5)) * np.sin(np.pi * np.arange(m) / m) * 0.35
    parts.append((0.55, roll, 1))
    parts.append((0.88, F.thud(r, 120, 0.3, 1600, 0.8), 0.8))
    coins = F.rattle_train(0.35, r, 45, 0.7, (3500, 7500), 0.05, env=lambda s: np.exp(-s / 0.12)) * 0.25
    parts.append((0.88, coins, 1))
    y = F.mixdown(n, parts)
    y = dsp.add_reverb(y, F.room(0.6, 5000), 0.18)[:n]
    return y, M("diners, bars, Bay Supply Co., pawn shop: mechanical cash register sale",
                "three key clacks, the crank, the bell, the drawer rolling out and hitting its stop, coins settling")


def till_scan_beep():
    r = dsp.rng(206)
    n = n_of(0.5)
    m = n_of(0.11); tm = tt(m)
    beep = np.sign(np.sin(2 * np.pi * 2793 * tm)) * 0.6 + np.sin(2 * np.pi * 2793 * tm) * 0.4
    beep = dsp.filt(beep, ("lp", 6000, 0.7), ("hp", 900, 0.7)) * np.minimum(1, tm / 0.003) * np.minimum(1, (tm[-1] - tm) / 0.004)
    y = F.mixdown(n, [(0.0, beep, 1)])
    y = dsp.add_reverb(y, F.room(0.4, 6000), 0.1)[:n]
    return y, M("fuel stations, airport shops, supermarkets: barcode scanner beep", "110 ms square-ish tone at 2.8 kHz")


# ------------------------------------------------------------------ crates
def wood_knock(r, f0, decay=0.05, bright=1.0):
    m = n_of(decay * 6)
    modes = [(f0, 1, decay), (f0 * 2.76, 0.6 * bright, decay * 0.6), (f0 * 5.4, 0.35 * bright, decay * 0.35), (f0 * 8.9, 0.15 * bright, decay * 0.2)]
    k = dsp.modal(m, modes, r)
    k += 0.5 * dsp.filt(dsp.burst(m, r, 0.004), ("bp", f0 * 3, 1.0))
    return k


def crackle(r, dur, density=900, f_lo=500, f_hi=4000):
    """dense micro-fractures: impulse cloud through wood resonances."""
    n = n_of(dur)
    p = np.zeros(n)
    k = int(density * dur)
    idx = np.sort(r.integers(0, n, k))
    env = np.exp(-tt(n) / (dur * 0.4))
    p[idx] = r.standard_normal(k) * env[idx]
    y = F.resonate(p, [(f, 4, 1 / (1 + i * 0.3)) for i, f in enumerate(np.geomspace(f_lo, f_hi, 7))])
    return y + 0.5 * dsp.filt(p, ("hp", 1500, 0.7)) / (np.max(np.abs(p)) + 1e-9)


def debris(r, n, start, count, f_range, spread=0.5, bounces=3, gain=0.4, knock=wood_knock, decay=0.04):
    parts = []
    for i in range(count):
        ts = start + r.uniform(0.05, spread) * (1 + i / count)
        g = gain * r.uniform(0.4, 1.0)
        f0 = r.uniform(*f_range)
        dt = r.uniform(0.08, 0.2)
        for b in range(r.integers(1, bounces + 1)):
            parts.append((ts, knock(r, f0 * r.uniform(0.97, 1.03), decay), g))
            ts += dt; dt *= 0.55; g *= 0.45
    return parts


def crate_break(seed, big):
    r = dsp.rng(seed)
    n = n_of(2.6 if big else 1.8)
    parts = [(0.0, F.thud(r, 75 if big else 110, 0.4, 2500, 1.2), 1.0)]
    parts.append((0.004, crackle(r, 0.25 if big else 0.15, 1400 if big else 900, 300 if big else 450), 0.9))
    parts.append((0.03, crackle(r, 0.1, 500, 800, 5000), 0.45))  # second split
    parts.append((0.0, wood_knock(r, 160 if big else 240, 0.09), 0.6))
    parts += debris(r, n, 0.08, 9 if big else 6, (280, 900) if big else (380, 1200), 0.9 if big else 0.6, 3, 0.5)
    # nails: a few tiny metal ticks
    for i in range(3):
        parts.append((r.uniform(0.2, 0.9), dsp.modal(n_of(0.08), [(r.uniform(4000, 6500), 1, 0.02)], r), 0.06))
    y = F.mixdown(n, parts)
    y = dsp.add_reverb(y, F.room(0.7, 4500), 0.15)[:n]
    return y


def crate_break_large():
    return crate_break(207, True), M("Ashford Port, warehouses, Bay Supply Co. yard: large wooden crate smashed (shot, rammed)",
                                     "low impact, splitting planks, boards clattering down with bounces, a nail tick or two")


def crate_break_small():
    return crate_break(208, False), M("bars, alleys, market stalls: small fruit crate or box smashed",
                                      "lighter, higher pitched version: snap, crackle, a handful of slats")


# ------------------------------------------------------------------ glass
def shard(r, f, decay):
    m = n_of(decay * 6)
    modes = [(f, 1, decay), (f * 1.73, 0.6, decay * 0.7), (f * 2.41, 0.4, decay * 0.5), (f * 3.3, 0.2, decay * 0.35)]
    s = dsp.modal(m, modes, r)
    s += 0.4 * dsp.filt(dsp.burst(m, r, 0.0015), ("hp", 4000, 0.7))
    return s


def glass_break(seed, big):
    r = dsp.rng(seed)
    n = n_of(3.0 if big else 1.8)
    parts = []
    # impact: a dull pane thump plus the crack itself
    parts.append((0.0, F.thud(r, 140 if big else 420, 0.25 if big else 0.15, 6000, 1.0), 1.2 if big else 0.4))
    crack = dsp.filt(dsp.burst(n_of(0.08), r, 0.03), ("hp", 1500, 0.7))
    parts.append((0.0, crack, 1.0))
    # shatter: a cloud of ringing shards, densest at the start
    count = 70 if big else 30
    for i in range(count):
        ts = abs(r.exponential(0.06 if big else 0.04))
        parts.append((ts, shard(r, r.uniform(2500, 9000), r.uniform(0.03, 0.18)), r.uniform(0.05, 0.25)))
    # crunch: bright noise
    m = n_of(0.4)
    cr = dsp.filt(r.standard_normal(m), ("hp", 3000, 0.7)) * np.exp(-tt(m) / 0.08) * 0.5
    parts.append((0.005, cr, 1))
    # falling pieces landing on the floor
    fall = 0.35 if big else 0.2
    parts += debris(r, n, fall, 22 if big else 9, (2200, 7000), 1.2 if big else 0.6, 3, 0.18,
                    knock=lambda rr, f, d: shard(rr, f, rr.uniform(0.02, 0.08)), decay=0.05)
    if not big:  # bottle neck: a hollow pop
        tm = tt(n_of(0.2))
        parts.append((0.0, np.sin(2 * np.pi * 740 * tm) * np.exp(-tm / 0.04) * np.minimum(1, tm / 0.001), 0.4))
    y = F.mixdown(n, parts)
    y = dsp.add_reverb(y, F.room(0.8, 7000), 0.18)[:n]
    return y


def glass_break_window():
    return glass_break(209, True), M("shop windows, car windows, bar mirrors: large pane shattering",
                                     "thump and crack, a burst of ringing shards, pieces raining onto the pavement for about a second")


def glass_break_bottle():
    return glass_break(210, False), M("bars (Velvet Mirage and others): bottle smashed on the floor or shot off a shelf",
                                      "hollow pop, short bright shatter, a few pieces skittering")


ALL = [phone_ring_landline_loop, phone_ring_mobile_loop, phone_vibrate_loop, phone_message, till_open, till_scan_beep,
       crate_break_large, crate_break_small, glass_break_window, glass_break_bottle]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if want and fn.__name__ not in want:
            continue
        y, meta = fn()
        dsp.write_wav(fn.__name__, y, loop=fn.__name__.endswith("_loop"), meta=meta)
        print("wrote", fn.__name__)
