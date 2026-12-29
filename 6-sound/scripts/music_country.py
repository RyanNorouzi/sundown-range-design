"""Music loops for the country / highway station. python music_country.py [a|b]"""
import sys
import numpy as np
import dsp, music as mu
from music import Song, voicing, bass_note, pitch


def slapback(s, track, beat, inst, midi, beats, vel, **kw):
    s.note(track, inst, midi, beat, beats, vel, **kw)


# ---------------------------------------------------------------- A: train-beat shuffle, G major
A_PROG = (["G", "G", "D7", "D7"] +
          ["G", "G", "C", "C", "G", "G", "D", "D", "G", "G", "C", "C", "D", "D", "G", "G"] +
          ["C", "C", "G", "G", "A7", "A7", "D7", "D7"] +
          ["G", "G", "C", "C", "D", "D7", "G", "D7"])
A_INTRO = "G4:0.5 A4:0.5 B4:0.5 D5:0.5 E5:1 D5:1  B4:0.5 D5:0.5 B4:0.5 A4:0.5 G4:2  A4:0.5 C5:0.5 D5:0.5 F#5:0.5 A5:1 F#5:1  E5:0.5 D5:0.5 C5:0.5 A4:0.5 B4:1 r:1"
A_VERSE = ("r:1 D5:0.5 E5:0.5 G5:1 G5:1  A5:0.5 G5:0.5 E5:1 D5:2  E5:1 G5:1 E5:0.5 D5:0.5 C5:1  E5:3 r:1 "
           "D5:0.5 D5:0.5 B4:1 D5:1 G5:1  E5:1 D5:1 B4:2  A4:1 B4:0.5 D5:0.5 F#5:1 E5:1  D5:3 r:1 "
           "r:1 D5:0.5 E5:0.5 G5:1 B5:1  A5:0.5 G5:0.5 E5:1 G5:2  E5:1 G5:1 A5:1 G5:1  E5:2 C5:1 E5:1 "
           "F#5:1.5 E5:0.5 D5:1 A4:1  B4:0.5 C5:0.5 D5:1 E5:0.5 F#5:1.5  G5:3 D5:1  B4:1 A4:1 G4:2")
A_CHORUS = ("G4:1 C5:1 E5:1.5 D5:0.5  C5:1 E5:1 G5:2  G5:1 F#5:0.5 E5:0.5 D5:1 B4:1  D5:4 "
            "C#5:1 E5:1 A5:1.5 G5:0.5  E5:1 C#5:1 A4:2  F#4:1 A4:1 C5:1 D5:1  F#5:1 E5:0.5 D5:0.5 C5:1 A4:1")
A_SOLO = ("B4:0.5 D5:0.5 E5:0.5 G5:0.5 A5:0.5 G5:0.5 E5:0.5 D5:0.5  E5:0.5 D5:0.5 B4:0.5 A4:0.5 G4:1 A#4:0.5 B4:0.5 "
          "C5:0.5 E5:0.5 G5:0.5 E5:0.5 A5:1 G5:1  E5:0.5 G5:0.5 E5:0.5 D5:0.5 C5:2 "
          "D5:0.5 F#5:0.5 A5:0.5 F#5:0.5 D5:0.5 C5:0.5 A4:1  C5:1 A4:0.5 F#4:0.5 D4:2 "
          "G4:0.5 B4:0.5 D5:0.5 G5:0.5 B5:1 A5:0.5 G5:0.5  F#5:0.5 E5:0.5 D5:0.5 C5:0.5 A4:0.5 B4:0.5 C5:0.5 C#5:0.5")


def twang(r, f, gate, vel=1.0):
    return mu.guitar(r, f, gate, vel, bright=0.95, ring=0.996, drive=0.15)


def build_a():
    s = Song("radio_country_a", 112, 36, 4, seed=911, swing=0.35)
    r = s.r
    s.track("kick", 0.5, 0.05); s.track("brush", 0.55, 0.15); s.track("bass", 0.5, 0.05, 0, [("hp", 40, 0.7)])
    s.track("rhy", 0.38, 0.15); s.track("lead", 0.5, 0.18); s.track("slap", 0.22, 0.1, 0, [("lp", 3000, 0.7)])
    s.track("harp", 0.42, 0.2); s.track("steel", 0.3, 0.4)
    for bar, ch in enumerate(A_PROG):
        b0 = bar * 4
        nxt = A_PROG[(bar + 1) % len(A_PROG)]
        # train beat: brushed 16ths with accents on 2 and 4, kick on 1 and 3
        for i in range(16):
            acc = 1.0 if i in (4, 12) else (0.55 if i % 2 == 0 else 0.35)
            s.hit("brush", mu.snare(r, "brush", acc), b0 + i * 0.25, human=0.002)
        s.hit("kick", mu.kick(r, "soft", 0.9), b0); s.hit("kick", mu.kick(r, "soft", 0.75), b0 + 2)
        # boom-chicka bass: root on 1, fifth on 3, walk up into a chord change
        root = bass_note(ch, 31)
        s.note("bass", mu.bass_upright, root, b0, 0.9, 1.0)
        if nxt != ch and bar % 2 == 1:
            tgt = bass_note(nxt, 31)
            step = 1 if tgt > root else -1
            s.note("bass", mu.bass_upright, root + 7 - 12 * (root + 7 > 45), b0 + 2, 0.9, 0.9)
            s.note("bass", mu.bass_upright, tgt - 2 * step, b0 + 3, 0.45, 0.8)
            s.note("bass", mu.bass_upright, tgt - step, b0 + 3.5, 0.45, 0.8)
        else:
            s.note("bass", mu.bass_upright, root + 7 - 12 * (root + 7 > 45), b0 + 2, 0.9, 0.9)
        # rhythm guitar: chicka on 2 and 4 (muted strum)
        v = voicing(ch, 52, 67, 4)
        for bb in (1, 3):
            s.chord_notes("rhy", mu.guitar, v, b0 + bb, 0.4, 0.6, strum=0.012, bright=0.5, mute=True)
        if 20 <= bar < 28:  # chorus: steel guitar swells
            if bar % 2 == 0:
                for m in voicing(ch, 62, 76, 3):
                    s.note("steel", mu.steel, m, b0, 7.6, 0.8, slide_from=float(mu.mtof(m - 2)))
    def lead_line(text, start, inst, track, slap=True, **kw):
        s.melody(track, inst, text, start, **kw)
        if slap:  # slapback echo 120 ms later
            saved = s.r
            s.melody("slap", inst, text, start + 0.12 / (s.spb / dsp.SR), **kw)
    lead_line(A_INTRO, 0, twang, "lead")
    s.melody("harp", mu.harmonica, A_VERSE, 4 * 4, vel=0.95)
    lead_line(A_CHORUS, 20 * 4, twang, "lead", vel=0.95)
    lead_line(A_SOLO, 28 * 4, twang, "lead", vel=1.0)
    ir = dsp.reverb_ir(1.2, 0.015, 4500, seed=92)
    y = s.mix(ir, drive=1.4, master_eq=[("hp", 35, 0.7)])
    return s, y


# ---------------------------------------------------------------- B: western waltz, A minor, 3/4
B_PROG = (["Am", "Am", "G", "G", "F", "F", "E", "E", "Am", "Am", "G", "G", "F", "E", "Am", "Am"] +
          ["Dm", "Dm", "Am", "Am", "G", "G", "C", "C", "F", "F", "Dm", "E", "Am", "Am", "E7", "E7"] +
          ["Am", "F", "G", "E", "Am", "F", "E", "E7"])
B_A = ("A4:2 C5:1  E5:3  D5:2 B4:1  G4:3  F4:1 A4:1 C5:1  D5:2 C5:1  B4:1.5 C5:0.5 B4:1  G#4:3 "
       "A4:2 C5:1  E5:2 A5:1  G5:1.5 F5:0.5 E5:1  D5:3  C5:1 D5:1 F5:1  E5:2 D5:1  C5:1.5 B4:0.5 A4:1  A4:3")
B_B = ("F5:2 E5:1  D5:2 A4:1  C5:2 B4:1  A4:3  B4:1 D5:1 G5:1  F5:2 D5:1  E5:2 G5:1  E5:3 "
       "A5:2 G5:1  F5:2 C5:1  D5:1.5 E5:0.5 F5:1  E5:2 G#4:1  A4:1 C5:1 E5:1  A5:3  G#5:1.5 F5:0.5 E5:1  D5:1 B4:1 G#4:1")
B_C = "E4:3  F4:3  G4:2 B4:1  G#4:3  A4:2 E5:1  F5:2 E5:1  D5:1 C5:1 B4:1  B4:2 G#4:1"


def trem_guitar(r, f, gate, vel=1.0):
    y = mu.guitar(r, f, gate, vel, bright=0.7, ring=0.998)
    t = dsp.tt(len(y))
    return y * (1 - 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * 6.2 * t)))


def build_b():
    s = Song("radio_country_b", 96, 40, 3, seed=912)
    r = s.r
    s.track("bass", 0.5, 0.08, 0, [("hp", 40, 0.7)]); s.track("strum", 0.3, 0.25); s.track("brush", 0.4, 0.2)
    s.track("lead", 1.0, 0.45, 0.25); s.track("harp", 0.75, 0.4, 0.2); s.track("steel", 0.28, 0.5); s.track("bell", 0.5, 0.6)
    for bar, ch in enumerate(B_PROG):
        b0 = bar * 3
        root = bass_note(ch, 33)
        s.note("bass", mu.bass_upright, root, b0, 1.4, 1.0)
        if bar % 2 == 1:
            s.note("bass", mu.bass_upright, root + 7 - 12 * (root + 7 > 47), b0 + 2, 0.9, 0.7)
        v = voicing(ch, 52, 69, 4)
        for bb in (1, 2):
            s.chord_notes("strum", mu.nylon, v, b0 + bb, 0.8, 0.55, strum=0.015)
        s.hit("brush", mu.brush_swish(r, s.sec(1.0), 0.8), b0, human=0)
        s.hit("brush", mu.snare(r, "brush", 0.5), b0 + 1); s.hit("brush", mu.snare(r, "brush", 0.4), b0 + 2)
        if 16 <= bar < 40 and bar % 2 == 0:  # steel pad from the B section on
            for m in voicing(ch, 60, 74, 3):
                s.note("steel", mu.steel, m, b0, 5.5, 0.6, slide_from=float(mu.mtof(m + 1)))
        if bar in (7, 15, 31, 39):  # a lonely bell on the turnarounds
            s.note("bell", mu.vibes, 76 if ch.startswith("E") else 81, b0, 2.5, 0.6, trem=0.01)
    s.melody("lead", trem_guitar, B_A, 0, vel=0.95)
    s.melody("harp", mu.harmonica, B_B, 16 * 3, vel=0.9)
    s.melody("lead", trem_guitar, B_C, 32 * 3, vel=1.0)
    ir = dsp.reverb_ir(2.8, 0.04, 3500, seed=93)
    y = s.mix(ir, delay_beats=1.0, delay_fb=0.35, drive=1.3, master_eq=[("hp", 35, 0.7)])
    return s, y


if __name__ == "__main__":
    which = sys.argv[1:] or ["a", "b"]
    if "a" in which:
        s, y = build_a()
        meta = s.meta("country", "train-beat country shuffle: brushes, upright boom-chicka bass, twangy slapback lead, harmonica, pedal steel",
                      "radio, country / highway station: driving the desert highway",
                      "36 bars in G: twang intro (4), harmonica verse (16), chorus with pedal steel (8), guitar solo ending on a D7 turnaround (8)", "G major")
        dsp.write_wav("radio_country_a_loop", y, loop=True, meta=meta)
        print("wrote radio_country_a_loop", round(s.L / dsp.SR, 2), "s")
    if "b" in which:
        s, y = build_b()
        meta = s.meta("country", "western waltz in 3/4: tremolo guitar, nylon strum, brushes, harmonica, steel swells",
                      "radio, country / highway station: night driving, the desert, Fort Redmesa",
                      "40 bars of 3/4 in A minor: tremolo-guitar theme (16), harmonica theme (16), low duet ending on E7 back to Am (8)", "A minor")
        dsp.write_wav("radio_country_b_loop", y, loop=True, meta=meta)
        print("wrote radio_country_b_loop", round(s.L / dsp.SR, 2), "s")
