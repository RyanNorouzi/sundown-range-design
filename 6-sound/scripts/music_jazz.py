"""Music loops for the lounge / jazz station. python music_jazz.py [a|b]"""
import sys
import numpy as np
import dsp, music as mu
from music import Song, voicing, bass_note, chord

# ---------------------------------------------------------------- A: medium swing blues in F, 132 bpm
BLUES = ["F7", "Bb7", "F7", "Cm7 F7", "Bb7", "Bdim7", "F7", "D7", "Gm7", "C7", "F7 D7", "Gm7 C7"]
HEAD = ("r:0.5 C5:0.5 D5:0.5 F5:0.5 A5:1 G5:1  Ab5:1.5 F5:0.5 D5:1 r:1  r:0.5 C5:0.5 D5:0.5 F5:0.5 A5:1 C6:1 "
        "Bb5:1 G5:0.5 Eb5:0.5 A5:2  Ab5:1 F5:0.5 D5:0.5 Bb4:1 D5:1  F5:1.5 D5:0.5 Ab5:2 "
        "A5:1 F5:0.5 C5:0.5 Eb5:1 D5:1  F#5:1.5 A5:0.5 C6:2  Bb5:1 A5:0.5 G5:0.5 F5:1 D5:1 "
        "E5:1 G5:0.5 Bb5:0.5 D6:1 C6:1  A5:1 F5:1 F#5:1 A5:1  G5:1 Bb5:0.5 A5:0.5 G5:1 E5:1")
SOLO = ("F5:0.5 G5:0.5 A5:0.5 C6:0.5 Eb6:0.5 D6:0.5 C6:0.5 A5:0.5  Ab5:0.5 F5:0.5 D5:0.5 B4:0.5 C5:1 r:1 "
        "r:0.5 A4:0.5 C5:0.5 Eb5:0.5 G5:0.5 F5:0.5 Eb5:0.5 C5:0.5  Bb4:0.5 C5:0.5 Eb5:0.5 G5:0.5 A5:0.5 C6:0.5 Eb6:1 "
        "D6:1.5 Bb5:0.5 Ab5:1 F5:1  D5:0.5 F5:0.5 Ab5:0.5 B5:0.5 D6:2 "
        "C6:0.5 A5:0.5 F5:0.5 C5:0.5 Eb5:0.5 E5:0.5 F5:1  F#5:0.5 A5:0.5 C6:0.5 Eb6:0.5 D6:1 r:1 "
        "Bb5:0.5 A5:0.5 G5:0.5 F5:0.5 D5:0.5 Bb4:0.5 G4:1  C5:0.5 E5:0.5 G5:0.5 Bb5:0.5 Db6:1 C6:1 "
        "A5:1 F5:0.5 C5:0.5 F#5:1 D5:1  G5:0.5 Bb5:0.5 D6:0.5 C6:0.5 Bb5:0.5 G5:0.5 E5:0.5 C5:0.5")


def bar_chords(cell):
    parts = cell.split()
    return [(c, 0 if i == 0 else 2, 4 if len(parts) == 1 else 2) for i, c in enumerate(parts)]


def walking(s, track, prog_cells, r, low=28):
    """walking bass: chord tones on 1-3, a chromatic approach to the next root on 4."""
    flat = []
    for cell in prog_cells:
        flat.append(bar_chords(cell))
    for bar, cells in enumerate(flat):
        b0 = bar * 4
        nxt_cell = flat[(bar + 1) % len(flat)][0][0]
        nxt_root = bass_note(nxt_cell, low)
        line = []
        for ci, (c, off, ln) in enumerate(cells):
            root, iv, _ = chord(c)
            rt = bass_note(c, low)
            tones = [rt + x for x in iv if x < 12]
            if ln == 4:
                line += [rt, r.choice(tones[1:3]), tones[2] if len(tones) > 2 else rt + 7]
            else:
                line += [rt, r.choice(tones[1:])]
        approach = nxt_root + (1 if r.random() < 0.5 else -1)
        line = line[:3] + [approach]
        prev = None
        for k, m in enumerate(line):
            while prev is not None and abs(m - prev) > 7:  # keep the line stepwise-ish
                m += -12 if m > prev else 12
            m = int(np.clip(m, 28, 50))
            s.note(track, mu.bass_upright, m, b0 + k, 0.92, 1.0 if k % 2 == 0 else 0.85)
            prev = m


def build_a():
    prog = BLUES * 3
    s = Song("radio_jazz_a", 132, 36, 4, seed=931, swing=0.85)
    r = s.r
    s.track("bass", 0.6, 0.08, 0, [("hp", 40, 0.7)]); s.track("ride", 0.55, 0.15); s.track("hat", 0.35, 0.1)
    s.track("snare", 0.25, 0.2); s.track("kick", 0.25, 0.05); s.track("ep", 0.42, 0.25); s.track("vib", 0.6, 0.35)
    walking(s, "bass", prog, r)
    for bar, cell in enumerate(prog):
        b0 = bar * 4
        for k in (0, 1, 1.5, 2, 3, 3.5):  # ride: ding, ding-da ding, ding-da
            s.hit("ride", mu.ride(r, 0.8 if k in (1, 3) else (0.5 if k % 1 else 0.65)), b0 + k, human=0.003)
        s.hit("hat", mu.hat(r, "pedal", 0.8), b0 + 1); s.hit("hat", mu.hat(r, "pedal", 0.8), b0 + 3)
        for k in range(4):
            s.hit("kick", mu.kick(r, "soft", 0.35), b0 + k)
        for k in np.arange(0, 4, 0.5):  # ghosted snare comping
            if r.random() < 0.18:
                s.hit("snare", mu.snare(r, "acoustic", r.uniform(0.2, 0.45)), b0 + k)
        if bar % 12 == 11:
            s.hit("snare", mu.snare(r, "acoustic", 0.8), b0 + 3.5)
        chorus = bar // 12
        for c, off, ln in bar_chords(cell):  # e-piano comping (sparser under the solo)
            v = voicing(c, 53, 70, 4)
            if chorus == 1:
                if r.random() < 0.6:
                    s.chord_notes("ep", mu.epiano, v, b0 + off + r.choice([0.5, 1.5]), 0.45, 0.5)
            else:
                s.chord_notes("ep", mu.epiano, v, b0 + off, 0.9 if ln == 2 else 1.4, 0.55)
                if ln == 4:
                    s.chord_notes("ep", mu.epiano, v, b0 + 1.5, 0.45, 0.45)
    s.melody("vib", mu.vibes, HEAD, 0, vel=0.95)
    s.melody("vib", mu.vibes, SOLO, 12 * 4, vel=0.9)
    s.melody("vib", mu.vibes, HEAD, 24 * 4, vel=1.0)
    ir = dsp.reverb_ir(1.6, 0.02, 5000, seed=96)
    y = s.mix(ir, drive=1.2, master_eq=[("hp", 35, 0.7)])
    return s, y


# ---------------------------------------------------------------- B: bossa nova in D minor, 140 bpm
BOSSA = (["Dm9", "Dm9", "Em7b5", "A7b9", "Dm9", "Dm9", "Gm9", "C9", "Fmaj7", "Fmaj7", "Bbmaj7", "Bbmaj7", "Em7b5", "A7b9", "Dm9", "A7b9"] +
         ["Gm9", "C9", "Fmaj7", "Bbmaj7", "Em7b5", "A7b9", "Dm9", "Dm9", "Gm9", "C9", "Am7", "Dm9", "Bbmaj7", "Em7b5", "A7b9", "A7b9"] +
         ["Dm9", "Dm9", "Bbmaj7", "A7b9", "Dm9", "Gm9", "Em7b5", "A7b9"])
BO_A = ("A5:1.5 G5:0.5 E5:2  F5:3 r:1  G5:1.5 F5:0.5 D5:1 Bb4:1  C#5:2 Bb4:2  E5:1.5 F5:0.5 A5:2  C6:3 r:1 "
        "Bb5:1.5 A5:0.5 F5:2  E5:1 G5:1 D5:2  E5:1.5 F5:0.5 A5:1 C6:1  E5:3 r:1  D5:1.5 F5:0.5 A5:2  G5:2 F5:2 "
        "Bb4:1 D5:1 G5:1.5 F5:0.5  E5:1.5 C#5:0.5 Bb4:2  D5:4  r:2 C#5:1 E5:1")
BO_B = ("D5:1 F5:1 A5:1.5 G5:0.5  E5:2 D5:2  C5:1 E5:1 A5:2  A5:1.5 G5:0.5 F5:2  G5:1 Bb5:1 D6:1.5 C6:0.5  Bb5:2 G5:1 E5:1 "
        "F5:4  r:2 A4:1 D5:1  F5:1.5 E5:0.5 D5:1 Bb4:1  D5:1.5 E5:0.5 G5:2  E5:1.5 G5:0.5 C6:2  A5:2 F5:2 "
        "D6:1.5 C6:0.5 A5:2  G5:1.5 F5:0.5 D5:2  C#5:2 E5:1 G5:1  Bb5:3 r:1")
BO_C = "A5:1 F5:1 E5:1 D5:1  E5:3 r:1  F5:1 D5:1 A5:2  G5:1.5 E5:0.5 C#5:2  D5:1 F5:1 A5:1 C6:1  Bb5:3 A5:1  G5:1.5 F5:0.5 E5:1 D5:1  C#5:2 E5:1 r:1"


def build_b():
    s = Song("radio_jazz_b", 140, 40, 4, seed=932)
    r = s.r
    s.track("gtr", 0.5, 0.25); s.track("bass", 0.55, 0.05, 0, [("hp", 40, 0.7)]); s.track("rim", 0.45, 0.2)
    s.track("shk", 0.4, 0.1); s.track("kick", 0.4, 0.05); s.track("hat", 0.25, 0.1)
    s.track("flute", 0.7, 0.4, 0.15); s.track("vib", 0.6, 0.4); s.track("pad", 0.15, 0.5, 0, [("lp", 1500, 0.7)])
    pat = [[0, 1.5, 3], [1, 2.5]]  # two-bar bossa comping
    clave = [[0, 1.5, 3], [1, 2.5]]
    for bar, ch in enumerate(BOSSA):
        b0 = bar * 4
        root = bass_note(ch, 33)
        fifth = root + 7 - (12 if root + 7 > 47 else 0)
        # nylon thumb on 1 and 3, chord plucks syncopated
        s.note("gtr", mu.nylon, root + 12 if root < 40 else root, b0, 1.4, 0.7)
        s.note("gtr", mu.nylon, fifth + 12 if fifth < 40 else fifth, b0 + 2, 1.4, 0.6)
        v = voicing(ch, 55, 72, 4)
        for k in pat[bar % 2]:
            s.chord_notes("gtr", mu.nylon, v, b0 + k, 0.9, 0.5, strum=0.008)
        s.note("bass", mu.bass_upright, root, b0, 1.4, 1.0); s.note("bass", mu.bass_upright, fifth, b0 + 1.5, 0.45, 0.7)
        s.note("bass", mu.bass_upright, fifth, b0 + 2, 1.4, 0.9); s.note("bass", mu.bass_upright, root, b0 + 3.5, 0.45, 0.7)
        for k in clave[bar % 2]:
            s.hit("rim", mu.snare(r, "rim", 0.8), b0 + k)
        for i in range(16):
            s.hit("shk", mu.shaker(r, 0.9 if i % 4 == 2 else 0.5), b0 + i * 0.25, human=0.002)
        s.hit("kick", mu.kick(r, "soft", 0.7), b0); s.hit("kick", mu.kick(r, "soft", 0.5), b0 + 1.5)
        s.hit("kick", mu.kick(r, "soft", 0.7), b0 + 2); s.hit("kick", mu.kick(r, "soft", 0.5), b0 + 3.5)
        s.hit("hat", mu.hat(r, "pedal", 0.6), b0 + 1); s.hit("hat", mu.hat(r, "pedal", 0.6), b0 + 3)
        if 16 <= bar < 32:
            s.chord_notes("pad", mu.strings, voicing(ch, 62, 79, 3), b0, 4, 0.5)
    s.melody("flute", mu.flute, BO_A, 0, vel=0.9)
    s.melody("vib", mu.vibes, BO_B, 16 * 4, vel=0.9)
    s.melody("flute", mu.flute, BO_C, 32 * 4, vel=0.95)
    s.melody("vib", mu.vibes, BO_C, 32 * 4, transpose=-12, vel=0.45)
    ir = dsp.reverb_ir(1.8, 0.02, 5000, seed=97)
    y = s.mix(ir, drive=1.2, master_eq=[("hp", 35, 0.7)])
    return s, y


if __name__ == "__main__":
    which = sys.argv[1:] or ["a", "b"]
    if "a" in which:
        s, y = build_a()
        meta = s.meta("lounge", "medium swing jazz blues: walking upright bass, ride and hi-hat, e-piano comping, vibraphone head and solo",
                      "radio, lounge / jazz station; also usable as bar background in the Velvet Mirage",
                      "36 bars = three 12-bar blues choruses in F: head, vibraphone solo, head; the Gm7-C7 turnaround leads back to bar 1", "F major (blues)")
        dsp.write_wav("radio_jazz_a_loop", y, loop=True, meta=meta)
        print("wrote radio_jazz_a_loop", round(s.L / dsp.SR, 2), "s")
    if "b" in which:
        s, y = build_b()
        meta = s.meta("lounge", "bossa nova: nylon guitar comping, rim clave, shaker, upright bass, flute and vibraphone",
                      "radio, lounge / jazz station; hotel lobbies, airport lounge, the penthouse",
                      "40 bars in D minor: flute theme (16), vibraphone theme over strings (16), flute and vibes together (8), A7b9 leads back to Dm9", "D minor")
        dsp.write_wav("radio_jazz_b_loop", y, loop=True, meta=meta)
        print("wrote radio_jazz_b_loop", round(s.L / dsp.SR, 2), "s")
