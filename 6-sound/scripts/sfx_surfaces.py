"""Round 3: signs being hit, bushes brushed, footsteps on 8 surfaces. python sfx_surfaces.py [name ...]"""
import sys
import numpy as np
import dsp, foley as F
from dsp import n_of, tt, SR

M = lambda where, notes, **k: dict(kind="sfx", where_used=where, real_size_metres=None, colours=None, notes=notes, **k)


def grains(r, dur, rate, f_lo, f_hi, g_decay=(0.001, 0.004), env=None, nbands=6):
    """granular texture: many tiny decaying bursts (stones, leaves, sand). env(t)->0..1 scales rate and level."""
    n = n_of(dur)
    t = tt(n)
    e = np.ones(n) if env is None else env(t)
    p = (r.random(n) < rate / SR * e).astype(float) * r.uniform(0.3, 1.0, n) * np.sqrt(e)
    p *= np.where(r.random(n) < 0.5, 1, -1)
    y = np.zeros(n)
    for f in np.geomspace(f_lo, f_hi, nbands):  # grains of different sizes ring at different pitches
        sel = p * (r.random(n) < 1.0 / nbands * 2)
        d = r.uniform(*g_decay)
        h = np.exp(-tt(n_of(d * 6)) / d) * np.sin(2 * np.pi * f * r.uniform(0.85, 1.15) * tt(n_of(d * 6)))
        y += dsp.conv(sel, h)[:n]
    return y


# ------------------------------------------------------------------ signs
def sign_hit_metal():
    r = dsp.rng(301)
    n = n_of(3.0)
    plate = F.metal_plate(r, 1.4, 340, 12, 2.0, 0.35, 1.5)  # thin aluminium plate: short, bright
    pole = dsp.modal(n_of(2.8), [(412, 1, 1.2), (1133, 0.7, 0.9), (2218, 0.45, 0.6), (3666, 0.3, 0.4), (5470, 0.15, 0.25)], r)
    hit = dsp.filt(dsp.burst(n_of(0.05), r, 0.006), ("hp", 800, 0.7))
    m = n_of(0.9)  # loose bracket buzzing against the pole
    buzz = dsp.filt(r.standard_normal(m), ("bp", 1800, 2)) * (np.sin(2 * np.pi * 31 * tt(m)) > 0.6) * np.exp(-tt(m) / 0.25)
    y = F.mixdown(n, [(0.0, hit, 0.8), (0.0, plate, 0.8), (0.0, pole, 0.5), (0.01, buzz, 0.25)])
    y = dsp.add_reverb(y, F.room(1.4, 5000), 0.12)[:n]
    return y, M("street and road signs on steel poles: hit by a car, a bullet or a thrown object",
                "bright aluminium plate clang over a long tubular pole ring, loose bracket buzz")


def sign_hit_wood():
    r = dsp.rng(302)
    n = n_of(3.2)
    knock = dsp.modal(n_of(0.6), [(210, 1, 0.09), (530, 0.8, 0.06), (980, 0.5, 0.04), (1620, 0.3, 0.025)], r)
    knock += 0.6 * dsp.filt(dsp.burst(n_of(0.6), r, 0.008), ("bp", 1400, 1.0))
    chains = F.rattle_train(1.2, r, 18, 0.6, (2500, 5200), 0.04, env=lambda s: np.exp(-s / 0.4))
    # swinging on its hooks: two creaks per swing, fading
    parts = [(0.0, knock, 1.0), (0.02, chains, 0.25)]
    for i, ts in enumerate([0.35, 0.95, 1.5, 2.0]):
        parts.append((ts, F.creak(0.35, r, "rope", 30, 45), 0.3 * 0.6 ** i))
    y = F.mixdown(n, parts)
    y = dsp.add_reverb(y, F.room(0.6, 4000), 0.12)[:n]
    return y, M("hanging wooden bar and shop signs (Velvet Mirage alley, diners, the desert highway): hit and set swinging",
                "hollow board knock, short chain rattle, fading creaks as it swings")


def sign_hit_lightbox():
    r = dsp.rng(303)
    n = n_of(2.6)
    shell = dsp.modal(n_of(0.3), [(620, 1, 0.03), (1450, 0.8, 0.02), (2900, 0.5, 0.012)], r)
    shell += 0.8 * dsp.filt(dsp.burst(n_of(0.3), r, 0.01), ("bp", 2200, 0.8))
    tube = sum(dsp.modal(n_of(0.6), [(f, 1, 0.12), (f * 2.7, 0.4, 0.06)], r) for f in (3800, 5100))
    # electrical fizz: crackling arcs, then the ballast hum fading
    m = n_of(1.6)
    tm = tt(m)
    arcs = (r.random(m) < 0.004 * np.exp(-tm / 0.3)).astype(float) * r.standard_normal(m)
    arcs = dsp.filt(arcs, ("hp", 2000, 0.7)) * 3
    hum = (np.sin(2 * np.pi * 100 * tm) + 0.5 * np.sin(2 * np.pi * 200 * tm) + 0.3 * np.sin(2 * np.pi * 300 * tm))
    flick = (dsp.lfo_noise(m, r, 25, circular=False) > -0.2).astype(float)
    hum *= flick * np.exp(-tm / 0.5) * np.minimum(1, tm / 0.02)
    y = F.mixdown(n, [(0.0, shell, 1.0), (0.003, tube, 0.25), (0.02, arcs, 0.35), (0.02, dsp.filt(hum, ("lp", 2000, 0.7)), 0.06)])
    y = dsp.add_reverb(y, F.room(0.7, 5000), 0.12)[:n]
    return y, M("illuminated shopfront and neon signs: hit or shot",
                "plastic shell crack, glass tube tink, electrical fizz and a dying 100 Hz ballast hum")


# ------------------------------------------------------------------ bushes
def rustle(r, dur, intensity=1.0, twigs=3):
    n = n_of(dur)
    env = lambda t: np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * (0.6 + 0.4 * (1 + dsp.lfo_noise(len(t), r, 7, circular=False) * 0.5).clip(0, 2))
    leaves = grains(r, dur, 4000 * intensity, 1800, 7500, (0.0008, 0.003), env)
    swish = dsp.filt(r.standard_normal(n), ("bp", 3200, 0.8)) * env(tt(n)) * 0.25
    body = dsp.filt(r.standard_normal(n), ("lp", 500, 0.7)) * env(tt(n)) * 0.15
    y = leaves / (np.max(np.abs(leaves)) + 1e-9) + swish / 3 + body / 3
    for i in range(twigs):  # small twig snaps
        ts = r.uniform(0.15, 0.85) * dur
        tw = dsp.modal(n_of(0.05), [(r.uniform(1800, 3200), 1, 0.006), (r.uniform(4000, 6000), 0.6, 0.004)], r)
        dsp.place(y, tw, n_of(ts), 0.5 * r.uniform(0.5, 1))
    return y


def bush_brush_light():
    r = dsp.rng(304)
    y = rustle(r, 0.9, 0.7, 1)
    return y, M("hedges, desert scrub, park bushes: walking past and brushing leaves", "short leafy rustle with one twig tick")


def bush_brush_heavy():
    r = dsp.rng(305)
    y = rustle(r, 2.2, 1.5, 6)
    y = np.concatenate([y, np.zeros(n_of(0.2))])
    return y, M("hedges and scrub: pushing through or a car clipping a bush", "longer, denser rustle with branch swish and several twig snaps")


# ------------------------------------------------------------------ footsteps
def step(r, surf):
    """one footstep: heel strike then the toe/roll, coloured by the surface."""
    n = n_of(0.45)
    heel_t, toe_t = 0.0, r.uniform(0.045, 0.075)
    def thump(f, d, g=1.0):
        return dsp.filt(dsp.burst(n, r, d, -3), ("lp", f, 0.8), ("hp", 75, 0.7), ("peak", 160, 1.0, 4)) * g
    y = np.zeros(n)
    if surf == "concrete":
        y += thump(450, 0.03)
        y += 0.7 * dsp.filt(dsp.burst(n, r, 0.008), ("bp", r.uniform(1800, 2600), 1.5))
        y += 0.3 * grains(r, 0.45, 3000, 2000, 6000, (0.0004, 0.001), lambda t: np.exp(-t / 0.02))
        dsp.place(y, 0.4 * thump(600, 0.02) + 0.25 * dsp.filt(dsp.burst(n, r, 0.03), ("bp", 3500, 1.2)), n_of(toe_t))
    elif surf == "asphalt":
        y += thump(650, 0.04)
        y += 0.2 * grains(r, 0.45, 2500, 1500, 5000, (0.0005, 0.0015), lambda t: np.exp(-t / 0.03))
        dsp.place(y, 0.35 * thump(700, 0.03), n_of(toe_t))
    elif surf == "tile":
        y += thump(500, 0.02)
        y += 0.6 * dsp.modal(n, [(r.uniform(2600, 3400), 1, 0.012), (r.uniform(4800, 5600), 0.5, 0.008)], r)
        dsp.place(y, 0.3 * thump(700, 0.015) + 0.3 * dsp.modal(n, [(r.uniform(3000, 3800), 1, 0.01)], r), n_of(toe_t))
    elif surf == "wood":
        board = dsp.modal(n, [(r.uniform(115, 135), 1, 0.07), (r.uniform(240, 280), 0.7, 0.05), (r.uniform(430, 520), 0.4, 0.03), (1100, 0.15, 0.02)], r)
        y += thump(400, 0.03, 0.7) + 0.4 * board + 2.0 * dsp.filt(dsp.burst(n, r, 0.006), ("bp", 1500, 1.0)) + 0.6 * dsp.filt(dsp.burst(n, r, 0.003), ("bp", 3200, 1.5))
        dsp.place(y, 0.35 * board, n_of(toe_t))
        if r.random() < 0.5:  # a board creaks
            dsp.place(y, 0.12 * F.creak(0.18, r, "wood", 40, 70), n_of(0.05))
    elif surf == "metal":
        clang = F.metal_plate(r, 0.45, r.uniform(240, 300), 12, 3.0, 0.12, 1.4)
        y += thump(500, 0.02, 0.8) + 0.45 * clang
        rat = F.rattle_train(0.12, r, 60, 0.5, (2000, 4500), 0.015)
        dsp.place(y, 0.2 * rat, n_of(0.01))
        dsp.place(y, 0.25 * F.metal_plate(r, 0.3, r.uniform(250, 320), 10, 3.0, 0.08, 1.4), n_of(toe_t))
    elif surf == "gravel":
        y += thump(350, 0.04, 0.7)
        crunch = grains(r, 0.25, 9000, 1200, 6500, (0.0008, 0.003), lambda t: np.exp(-t / 0.05) * (t < 0.2))
        y[: len(crunch)] += 0.9 * crunch / (np.max(np.abs(crunch)) + 1e-9)
        c2 = grains(r, 0.15, 6000, 1500, 6000, (0.0008, 0.002), lambda t: np.exp(-t / 0.04))
        dsp.place(y, 0.5 * c2 / (np.max(np.abs(c2)) + 1e-9), n_of(toe_t))
    elif surf == "sand":
        y += thump(260, 0.06, 0.8)
        sq = grains(r, 0.3, 16000, 700, 3200, (0.0005, 0.0015), lambda t: np.sin(np.pi * np.clip(t / 0.2, 0, 1)))
        sq = dsp.filt(sq, ("lp", 3000, 0.7))
        y[: len(sq)] += 0.5 * sq / (np.max(np.abs(sq)) + 1e-9)
    elif surf == "grass":
        y += thump(300, 0.05, 0.6)
        sw = grains(r, 0.25, 5000, 2000, 7000, (0.0006, 0.002), lambda t: np.sin(np.pi * np.clip(t / 0.18, 0, 1)) ** 2)
        y[: len(sw)] += 0.35 * sw / (np.max(np.abs(sw)) + 1e-9)
        y += 0.12 * dsp.filt(dsp.burst(n, r, 0.15), ("bp", 4000, 0.8))
    return y


SURF = {
    "concrete": ("pavements, car parks, the port quay, Fort Redmesa yard", 0.35, 0.10),
    "asphalt": ("roads and the desert highway", 0.2, 0.06),
    "tile": ("Halcyon Tower penthouse marble, airport terminal, bank hall", 1.3, 0.22),
    "wood": ("bars, the pier boardwalk, old houses, the prison chapel", 0.45, 0.12),
    "metal": ("ship decks, crane walkways, port gangways, fire escapes, steel stairs", 0.6, 0.15),
    "gravel": ("desert lay-bys, the fort parade ground, rail ballast", 0.0, 0.0),
    "sand": ("the beach and desert dunes", 0.0, 0.0),
    "grass": ("parks, verges, the airport infield", 0.0, 0.0),
}


def footsteps(surf, seed):
    r = dsp.rng(seed)
    spacing = 0.55
    n = n_of(spacing * 4 + 0.5)
    y = np.zeros(n)
    marks = []
    for i in range(4):
        s = step(r, surf) * r.uniform(0.85, 1.0)
        dsp.place(y, s, n_of(i * spacing))
        marks.append(round(i * spacing, 3))
    where, rt, wet = SURF[surf]
    if rt > 0:
        y = dsp.add_reverb(y, F.room(rt, 5000, seed=seed), wet)[:n]
    return y, M(f"player and passers-by walking on {surf}: {where}",
                f"4 different steps (heel then toe) 0.55 s apart; slice at the markers for random variation",
                markers=marks)


def make_fs(surf, seed):
    f = lambda: footsteps(surf, seed)
    f.__name__ = f"footsteps_{surf}"
    return f


ALL = [sign_hit_metal, sign_hit_wood, sign_hit_lightbox, bush_brush_light, bush_brush_heavy] + \
      [make_fs(s, 310 + i) for i, s in enumerate(SURF)]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if want and fn.__name__ not in want:
            continue
        y, meta = fn()
        dsp.write_wav(fn.__name__, y, loop=False, meta=meta)
        print("wrote", fn.__name__)
