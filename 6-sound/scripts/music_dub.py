"""Music loop for the dub / reggae station. python music_dub.py"""
import numpy as np
import dsp, music as mu
from music import Song, voicing, bass_note, chord

PROG = (["Gm", "Gm", "F", "F", "Gm", "Gm", "F", "F"] + ["Cm", "Cm", "Gm", "Gm", "Eb", "F", "Gm", "D7"] +
        ["Gm", "Gm", "F", "F", "Gm", "Gm", "F", "D7"])
MEL_A = ("D5:1.5 Bb4:0.5 G4:1 A4:1  Bb4:1 C5:1 D5:2  C5:1.5 A4:0.5 F4:1 G4:1  A4:1 C5:1 F5:2 "
         "G5:1.5 F5:0.5 D5:1 Bb4:1  C5:1 D5:1 G4:2  F5:1 E5:0.5 C5:0.5 A4:2  C5:1 A4:1 F4:1 r:1")
MEL_B = ("Eb5:2 G5:2  F5:1 Eb5:1 C5:2  D5:2 Bb4:2  G4:3 r:1  G5:1.5 F5:0.5 Eb5:1 Bb4:1  A4:1 C5:1 F5:2 "
         "D5:1 Bb4:1 G4:2  F#4:2 A4:1 C5:1")


def melodica(r, f, gate, vel=1.0):
    return mu.harmonica(r, f, gate, vel)


def skank(r, f, gate, vel=1.0):
    return mu.guitar(r, f, gate, vel, bright=0.9, mute=True)


def siren(r, dur):
    m = dsp.n_of(dur); t = dsp.tt(m)
    f = 600 + 500 * (0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * t)) * (1 + t / dur)
    y = np.sin(2 * np.pi * np.cumsum(f) / dsp.SR)
    return dsp.fade(y * np.sin(np.pi * t / dur) ** 0.5, 0.01, 0.05)


def build():
    s = Song("radio_dub", 75, 24, 4, seed=951, swing=0.3)
    r = s.r
    s.track("kick", 0.8, 0.0); s.track("rim", 2.4, 0.25, 0.5); s.track("hat", 1.0, 0.05)
    s.track("bass", 0.42, 0.0, 0, [("lp", 700, 0.7), ("hp", 35, 0.7)]); s.track("organ", 1.2, 0.2, 0.15)
    s.track("skank", 1.6, 0.3, 0.55, [("hp", 300, 0.7)]); s.track("lead", 1.8, 0.4, 0.35); s.track("fx", 0.6, 0.5, 0.6)
    for bar, ch in enumerate(PROG):
        b0 = bar * 4
        dub = bar >= 16
        # one drop: kick and rim together on beat 3
        s.hit("kick", mu.kick(r, "boom", 1.0), b0 + 2)
        s.hit("rim", mu.snare(r, "rim", 1.0), b0 + 2)
        if bar % 4 == 3:
            s.hit("rim", mu.snare(r, "rim", 0.6), b0 + 3.5)
        for i in range(8):
            s.hit("hat", mu.hat(r, "closed", 0.6 if i % 2 else 0.35), b0 + i * 0.5)
        # bass riff from the chord: rest on 1, then root - fifth - seventh - root - third
        root, iv, _ = chord(ch)
        rt = bass_note(ch, 31)
        third = 3 if 3 in iv else 4
        riff = [(0.5, 0, 0.9), (1.5, 7, 0.45), (2.0, 10, 0.45), (2.5, 12, 0.7), (3.5, third + 12, 0.45)]
        for k, semi, ln in riff:
            m = rt + semi
            while m > 50:
                m -= 12
            s.note("bass", mu.bass_finger, m, b0 + k, ln, 1.0)
        v = voicing(ch, 55, 70, 3)
        if not (dub and bar % 2 == 0):
            for k in (1, 3):  # skank on 2 and 4
                s.chord_notes("skank", skank, voicing(ch, 60, 76, 3), b0 + k, 0.25, 0.8, strum=0.004)
        if not dub:
            for k in (0.5, 1.5, 2.5, 3.5):  # organ bubble
                s.chord_notes("organ", mu.organ, v, b0 + k, 0.22, 0.7, perc=False)
                s.chord_notes("organ", mu.organ, v, b0 + k + 0.25, 0.15, 0.4, perc=False)
    s.melody("lead", melodica, MEL_A, 0, vel=0.9)
    s.melody("lead", melodica, MEL_B, 8 * 4, vel=0.95)
    for bar in (16, 20):  # dub section: fragments thrown into the echo
        s.melody("lead", melodica, "D5:1.5 Bb4:0.5", bar * 4 + 0.5, vel=0.8)
    s.hit("fx", siren(r, s.sec(4)), 15 * 4, human=0)
    s.hit("fx", siren(r, s.sec(3)), 23 * 4 + 1, human=0)
    ir = dsp.reverb_ir(2.0, 0.02, 3000, er=[(0.023, 0.6), (0.041, 0.5), (0.067, 0.4)], seed=100)  # springy
    y = s.mix(ir, delay_beats=0.75, delay_fb=0.55, drive=2.3, master_eq=[("hp", 30, 0.7)])
    return s, y


if __name__ == "__main__":
    s, y = build()
    meta = s.meta("dub", "dub reggae, one drop: kick and rim on 3, melodic finger bass, organ bubble, skank guitar, melodica, delay throws, siren",
                  "radio, dub / reggae station: the beach, the seafront, the harbour",
                  "24 bars in G minor: melodica theme (8), second theme (8), stripped dub section with echo throws and siren (8), D7 back to Gm", "G minor")
    dsp.write_wav("radio_dub_loop", y, loop=True, meta=meta)
    print("wrote radio_dub_loop", round(s.L / dsp.SR, 2), "s")
