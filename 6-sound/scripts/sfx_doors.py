"""Round 1: doors and the lift. python sfx_doors.py [name ...]"""
import sys
import numpy as np
import dsp, foley as F
from dsp import n_of, tt, SR

M = lambda where, notes, **k: dict(kind="sfx", where_used=where, real_size_metres=None, colours=None, notes=notes, **k)


def door_wood_open():
    r = dsp.rng(101)
    n = n_of(2.2)
    handle = F.click(r, 2400, 5, body=700) * 0.5
    latch = F.click(r, 3600, 7, body=1100)
    creak = F.creak(1.1, r, "wood", 18, 50)
    hinge = F.creak(0.9, r, "hinge", 30, 70) * 0.35
    air = F.whoosh(1.0, r, 200, 600, 0.8) * 0.12
    y = F.mixdown(n, [(0.0, handle, 0.6), (0.09, latch, 0.8), (0.18, creak, 0.55), (0.3, hinge, 1.0), (0.25, air, 1)])
    y = dsp.add_reverb(y, F.room(0.45, 4500), 0.18)[:n]
    return y, M("apartment, bar and office doors: opening", "handle turns, latch clicks, the wooden leaf creaks on a dry hinge")


def door_wood_close():
    r = dsp.rng(102)
    n = n_of(1.6)
    air = F.whoosh(0.35, r, 250, 900, 1.0) * 0.25
    body = F.thud(r, 95, 0.45, 1800, 0.8)
    panel = dsp.modal(n_of(0.5), [(180, 0.5, 0.08), (310, 0.8, 0.06), (470, 0.7, 0.05), (720, 0.5, 0.04), (1150, 0.35, 0.03), (1730, 0.2, 0.02)], r)
    panel += 0.5 * dsp.filt(dsp.burst(n_of(0.5), r, 0.01), ("bp", 1200, 1.0))
    latch = F.click(r, 3000, 6, body=900)
    rattle = F.click(r, 4100, 8, body=1500) * 0.3
    y = F.mixdown(n, [(0.0, air, 1), (0.30, body, 0.7), (0.30, panel, 0.9), (0.302, latch, 0.9), (0.335, rattle, 1)])
    y = dsp.add_reverb(y, F.room(0.5, 4000), 0.22)[:n]
    return y, M("apartment, bar and office doors: closing", "air push, the leaf hits the frame, the latch snaps home")


def door_metal_slam():
    r = dsp.rng(103)
    n = n_of(3.6)
    air = F.whoosh(0.3, r, 150, 700, 0.8) * 0.2
    hit = F.thud(r, 70, 0.6, 2500, 1.0)
    plate = F.metal_plate(r, 2.4, 155, 14, 1.0, 1.1, 1.2)
    plate = dsp.filt(plate, ("lp", 5000, 0.7))
    bolt1 = F.click(r, 2100, 4, 0.05, 600)
    scrape = dsp.filt(r.standard_normal(n_of(0.22)), ("bp", 2800, 3)) * np.hanning(n_of(0.22)) * 0.4
    bolt2 = F.thud(r, 160, 0.2, 3000, 1.2)
    y = F.mixdown(n, [(0.0, air, 1), (0.25, hit, 1.0), (0.25, plate, 0.45), (0.95, bolt1, 0.5), (1.0, scrape, 1), (1.22, bolt2, 0.6),
                      (1.22, F.click(r, 3300, 6), 0.6)])
    ir = dsp.reverb_ir(2.2, 0.02, 3500, 1.1, er=[(0.031, 0.5), (0.057, 0.35), (0.083, 0.25)], seed=11)
    y = dsp.add_reverb(y, ir, 0.35)[:n]
    return y, M("Fort Redmesa and prison: steel cell or security door slamming, bolt thrown", "steel leaf, ringing plate modes, sliding bolt, long concrete-corridor reverb")


def door_sliding_auto():
    r = dsp.rng(104)
    dur = 2.4
    n = n_of(dur)
    t = tt(n)
    k = lambda tt_: np.clip(np.sin(np.pi * np.clip(tt_ / 1.7, 0, 1)), 0, 1)
    mot = F.motor(dur, r, 210, 330, 10, 0.3, curve=k)
    mot = dsp.filt(mot, ("bp", 900, 0.8)) * k(t)
    belt = dsp.filt(r.standard_normal(n), ("bp", 400, 1.2), ("lp", 1500, 0.7)) * k(t) * 0.5
    roll = F.rattle_train(1.7, r, 40, 0.6, (600, 1500), 0.01) * 0.15
    stop = F.thud(r, 130, 0.25, 1200, 0.5)
    sensor = dsp.modal(n_of(0.15), [(2730, 1, 0.03)], r) * 0.08
    y = F.mixdown(n, [(0.0, mot, 0.45), (0.0, belt, 1), (0.05, roll, 1), (1.7, stop, 0.35), (0.0, sensor, 1)])
    y = dsp.add_reverb(y, F.room(0.9, 6000), 0.15)[:n]
    return y, M("Sundown Regional Airport terminal, shops and hotel lobbies: automatic sliding glass door opening",
                "motor whine rising and falling, belt rumble, roller ticks, soft end stop; play reversed or again for closing")


def roller_shutter():
    r = dsp.rng(105)
    dur = 4.6
    n = n_of(dur)
    t = tt(n)
    env = lambda s: float(np.clip(s / 0.3, 0, 1) * np.clip((3.9 - s) / 0.3, 0, 1))
    slats = F.rattle_train(3.9, r, 26, 0.5, (900, 3800), 0.025, env)
    slats = dsp.filt(slats, ("hp", 300, 0.7))
    mot = F.motor(3.9, r, 48, 52, 12, 0.7) * np.array([env(s) for s in tt(n_of(3.9))])
    gear = dsp.filt(r.standard_normal(n_of(3.9)), ("bp", 1700, 4)) * np.array([env(s) for s in tt(n_of(3.9))])
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * 13 * tt(n_of(3.9)))
    clunk = F.thud(r, 85, 0.5, 2000, 0.9)
    clunk_ring = F.metal_plate(r, 0.8, 260, 8, 1.0, 0.25)
    y = F.mixdown(n, [(0.0, slats, 0.9), (0.0, mot, 0.18), (0.0, gear * flutter, 0.06), (3.85, clunk, 0.9), (3.85, clunk_ring, 0.25)])
    y = dsp.add_reverb(y, F.room(0.8, 4000), 0.2)[:n]
    return y, M("Ashford Port warehouses, garages and shops: corrugated roller shutter rolling down and hitting the ground",
                "slat rattle with a geared motor underneath, final clunk; reverse for going up")


def shop_door_bell():
    r = dsp.rng(106)
    n = n_of(2.6)
    parts = [(0.0, F.click(r, 2600, 5, body=800), 0.4)]
    # spring-mounted bell: a cluster of strikes as it swings
    tpos, g = 0.12, 1.0
    while g > 0.05:
        b = F.bell(r, 2350, 1.5, decay=0.5)
        parts.append((tpos, b, g * r.uniform(0.7, 1.0)))
        tpos += r.uniform(0.07, 0.16)
        g *= 0.62
    parts.append((0.15, F.creak(0.6, r, "hinge", 40, 80), 0.08))
    y = F.mixdown(n, parts)
    y = dsp.add_reverb(y, F.room(0.6, 6000), 0.2)[:n]
    return y, M("Bay Supply Co., pawn shop, bakery and corner shops: door opening with a brass bell on a spring", "a latch, then 5-6 jangles of a small bell as it swings")


def lift_chime():
    r = dsp.rng(107)
    n = n_of(2.4)
    def tone(f, d):
        m = n_of(d)
        tt_ = tt(m)
        mod = np.sin(2 * np.pi * f * 3.5 * tt_) * 1.2 * np.exp(-tt_ / 0.15)
        y = np.sin(2 * np.pi * f * tt_ + mod) * np.exp(-tt_ / 0.7)
        y += 0.25 * np.sin(2 * np.pi * 2 * f * tt_) * np.exp(-tt_ / 0.35)
        return y * np.minimum(1, tt_ / 0.003)
    y = F.mixdown(n, [(0.0, tone(1318.5, 1.6), 1.0), (0.32, tone(1046.5, 2.0), 0.9)])
    y = dsp.add_reverb(y, F.room(0.7, 7000), 0.25)[:n]
    return y, M("Halcyon Tower penthouse lift and hotel lifts: arrival chime", "two soft FM bell tones, E6 then C6 (arrival, going down feel)")


def lift_doors():
    r = dsp.rng(108)
    n = n_of(5.0)
    def move(d):
        m = n_of(d)
        k = lambda tt_: np.sin(np.pi * np.clip(tt_ / d, 0, 1))
        mot = dsp.filt(F.motor(d, r, 160, 240, 8, 0.2, curve=k), ("bp", 700, 0.9)) * k(tt(m))
        rum = dsp.filt(r.standard_normal(m), ("lp", 500, 0.8)) * k(tt(m)) * 0.6
        return mot * 0.4 + rum
    def stop():
        a = F.thud(r, 140, 0.25, 1500, 0.6); c = F.click(r, 1800, 3, body=500); a[:len(c)] += 0.3 * c
        return a
    y = F.mixdown(n, [(0.0, move(1.3), 0.8), (1.3, stop(), 0.4), (3.0, move(1.3), 0.8), (4.3, stop(), 0.6)])
    y = dsp.add_reverb(y, F.room(0.4, 5000), 0.15)[:n]
    return y, M("lifts: steel doors sliding open, a pause, sliding shut", "two motor sweeps with end bumps; open at 0 s, close at 3.0 s",
                markers=[0.0, 3.0])


def lift_ride_loop():
    r = dsp.rng(109)
    L = n_of(12.0)
    t = tt(L)
    hum = sum(np.sin(2 * np.pi * 50 * h * t + r.uniform(0, 6)) / h ** 1.3 for h in range(1, 9))  # 50 Hz exact -> periodic in 12 s
    hum = dsp.cfilt(hum, ("lp", 600, 0.7)) * 0.25
    rumble = dsp.cfilt(r.standard_normal(L), ("lp", 180, 0.9)) * 1.0
    wob = 1 + 0.3 * dsp.lfo_noise(L, r, 0.8)
    rail = dsp.cfilt(r.standard_normal(L), ("bp", 900, 2)) * 0.12 * (1 + 0.6 * dsp.lfo_noise(L, r, 1.5))
    y = rumble * wob + hum + rail
    for k in range(5):  # small cabin rattles, circular
        ts = r.uniform(0, 12)
        tick = F.click(r, r.uniform(1500, 3000), 4, 0.03, 600)
        dsp.place(y, tick, n_of(ts), 0.08 * np.std(y) * 6, circular=True)
    return y, M("lifts: interior while moving (loop)", "50 Hz motor hum, cable and rail rumble, occasional panel tick; 12 s seamless loop")


ALL = [door_wood_open, door_wood_close, door_metal_slam, door_sliding_auto, roller_shutter, shop_door_bell,
       lift_chime, lift_doors, lift_ride_loop]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if want and fn.__name__ not in want:
            continue
        y, meta = fn()
        loop = fn.__name__.endswith("_loop")
        dsp.write_wav(fn.__name__, y, loop=loop, meta=meta)
        print("wrote", fn.__name__)
