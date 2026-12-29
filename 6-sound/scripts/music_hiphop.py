"""Music loops for the hip-hop station. python music_hiphop.py [a|b]
No samples: the dusty 'sampled' chords are synthesised e-piano run through lowpass, tape wow and vinyl noise."""
import sys
import numpy as np
import dsp, music as mu
from music import Song, voicing, bass_note


def wow(x, L, depth_s=0.0012, cycles=None, spb=None):
    """circular tape wow: read position wobbles by a slow periodic offset (integer cycles in the loop)."""
    n = len(x)
    cyc = cycles or max(1, int(round(n / dsp.SR / 1.9)))
    t = np.arange(n)
    d = depth_s * dsp.SR * (np.sin(2 * np.pi * cyc * t / n) + 0.3 * np.sin(2 * np.pi * cyc * 3 * t / n + 1))
    pos = (t + d) % n
    return np.interp(pos, np.arange(n + 1), np.concatenate([x, x[:1]]))


# ---------------------------------------------------------------- A: boom bap, C minor, 88 bpm
HA_PROG = ["Cm9", "Abmaj9", "Fm9", "G7#9"] * 7
HA_MEL = ("Eb5:0.75 G5:0.75 Bb5:0.5 D6:2  C6:1.5 Bb5:0.5 G5:2  Ab5:0.75 G5:0.75 F5:0.5 Eb5:2  D5:1 F5:1 Bb5:1 B5:1 "
          "Eb5:0.75 G5:0.75 Bb5:0.5 D6:2  Eb6:1.5 D6:0.5 C6:2  Ab5:0.75 C6:0.75 Bb5:0.5 G5:2  F5:1 D5:1 B4:2")


def build_a():
    s = Song("radio_hiphop_a", 88, 28, 4, seed=941, swing=0.55, swing_unit=0.25)
    r = s.r
    s.track("kick", 0.8, 0.0); s.track("snare", 1.7, 0.15); s.track("hat", 0.6, 0.02)
    s.track("keys", 0.5, 0.2, 0, [("lp", 2600, 0.7), ("hp", 150, 0.7)]); s.track("bass", 0.6, 0.0, 0, [("hp", 32, 0.7)])
    s.track("vib", 0.7, 0.3, 0.3); s.track("horn", 0.6, 0.3); s.track("dust", 0.2, 0.0)
    kick_pat = [[0, 0.75, 2.5], [0, 1.75, 2.25, 2.75]]
    for bar, ch in enumerate(HA_PROG):
        b0 = bar * 4
        intro = bar < 4
        v = voicing(ch, 55, 74, 4)
        # the 'sample': two hits per bar, held
        s.chord_notes("keys", mu.epiano, v, b0, 2.4, 0.7, strum=0.01)
        s.chord_notes("keys", mu.epiano, v, b0 + 2.5, 1.4, 0.55, strum=0.01)
        if not intro:
            for k in kick_pat[bar % 2]:
                s.hit("kick", mu.kick(r, "boom", 1.0 if k == 0 else 0.8), b0 + k)
            s.hit("snare", mu.snare(r, "lofi", 1.0), b0 + 1); s.hit("snare", mu.snare(r, "lofi", 1.0), b0 + 3)
            if bar % 4 == 3:
                s.hit("snare", mu.snare(r, "lofi", 0.4), b0 + 3.75)
            root = bass_note(ch, 28)
            for k, ln in ((0, 1.4), (1.75, 0.6), (2.5, 1.2)):
                s.note("bass", mu.bass_sub, root + (12 if k == 1.75 else 0), b0 + k, ln, 0.9)
        for i in range(8):
            s.hit("hat", mu.hat(r, "closed", 0.75 if i % 2 == 0 else 0.45), b0 + i * 0.5)
            if r.random() < 0.15:
                s.hit("hat", mu.hat(r, "tight", 0.3), b0 + i * 0.5 + 0.25)
        if 12 <= bar < 20 and bar % 2 == 0:  # horn-like stabs in the B section
            for k in (0, 0.75):
                s.chord_notes("horn", mu.stab, voicing(ch, 60, 76, 3), b0 + k, 0.4, 0.8)
    s.melody("vib", mu.vibes, HA_MEL, 12 * 4, vel=0.9)
    s.melody("vib", mu.vibes, HA_MEL, 20 * 4, vel=0.7, transpose=12, legato=0.5)
    s.tracks["keys"]["buf"] = wow(s.tracks["keys"]["buf"], s.L)
    s.tracks["dust"]["buf"] = mu.vinyl(r, s.L, 1.0)
    ir = dsp.reverb_ir(1.1, 0.015, 3500, seed=98)
    y = s.mix(ir, delay_beats=0.75, delay_fb=0.3, drive=2.4, master_eq=[("hp", 30, 0.7)])
    return s, y


# ---------------------------------------------------------------- B: lo-fi trap, E minor, 70 bpm half-time
HB_PROG = ["Em9", "Cmaj7", "Am9", "B7"] * 5
HB_A = "B5:1 G5:0.5 F#5:0.5 E5:2  G5:1.5 E5:0.5 B4:2  C6:1 B5:0.5 A5:0.5 E5:2  D#5:2 F#5:1 A5:1 " \
       "B5:0.5 B5:0.5 G5:0.5 F#5:0.5 E5:1 F#5:1  G5:1 B5:1 E6:2  C6:1.5 B5:0.5 A5:1 G5:1  F#5:2 D#5:2"
HB_B = "E5:2 ~G5:2  E5:1 D5:1 B4:2  C5:1 E5:1 ~A5:2  F#5:3 r:1  E5:2 ~B5:2  G5:1 E5:1 D5:2  E5:1 A5:1 C6:2  B5:2 A5:1 F#5:1"


def soft_lead(r, f, gate, vel=1.0, glide_from=None):
    return mu.lead(r, f, gate, vel, "tri", 5.0, 0.008, 2500, glide_from, a=0.03, rel=0.25)


def build_b():
    s = Song("radio_hiphop_b", 70, 20, 4, seed=942)
    r = s.r
    s.track("kick", 0.8, 0.0); s.track("clap", 3.2, 0.35); s.track("hat", 0.9, 0.05)
    s.track("bass", 0.6, 0.0, 0, [("hp", 30, 0.7)]); s.track("bell", 1.0, 0.4, 0.35)
    s.track("pad", 0.3, 0.5, 0, [("lp", 1400, 0.7), ("hp", 180, 0.7)]); s.track("lead", 1.1, 0.45, 0.3); s.track("dust", 0.15, 0.0)
    for bar, ch in enumerate(HB_PROG):
        b0 = bar * 4
        edge = bar < 2 or bar >= 18
        s.chord_notes("pad", mu.pad, voicing(ch, 55, 74, 4), b0, 4, 0.7, fc=None, a=0.8, rel=1.0, shape="tri", voices=2)
        root = bass_note(ch, 28)
        nxt = bass_note(HB_PROG[(bar + 1) % len(HB_PROG)], 28)
        if not edge:
            s.note("bass", mu.bass_808, root, b0, 1.4, 1.0)
            s.note("bass", mu.bass_808, root, b0 + 1.75, 0.5, 0.8)
            s.note("bass", mu.bass_808, nxt, b0 + 3.0, 0.9, 0.9, glide_from=float(mu.mtof(root)), glide_t=0.08)
            for k in (0, 1.75, 3.0):
                s.hit("kick", mu.kick(r, "acoustic", 0.9), b0 + k)
            s.hit("clap", mu.snare(r, "clap", 1.0), b0 + 2)
            if bar % 2 == 1:
                s.hit("clap", mu.snare(r, "clap", 0.5), b0 + 3.75)
        # hats: 8ths, with 16th and 16th-triplet rolls
        k = 0.0
        while k < 4 - 1e-9:
            roll = (not edge) and r.random() < 0.18 and k >= 2
            if roll:
                step = 1 / 6 if r.random() < 0.5 else 0.25
                for j in range(int(round(1 / step / 2))):
                    s.hit("hat", mu.hat(r, "tight", 0.45 + 0.1 * j), b0 + k + j * step, human=0.001)
                k += 0.5
            else:
                s.hit("hat", mu.hat(r, "closed", 0.7 if k % 1 == 0 else 0.45), b0 + k, human=0.002)
                k += 0.5
    s.melody("bell", mu.bellpad, HB_A, 2 * 4, vel=0.9)
    s.melody("lead", soft_lead, HB_B, 10 * 4, vel=0.9)
    s.melody("bell", mu.bellpad, HB_B, 10 * 4, transpose=12, vel=0.35, legato=0.4)
    s.tracks["dust"]["buf"] = mu.vinyl(r, s.L, 1.0)
    ir = dsp.reverb_ir(2.2, 0.03, 4000, seed=99)
    y = s.mix(ir, delay_beats=0.75, delay_fb=0.4, drive=1.5, master_eq=[("hp", 28, 0.7)])
    return s, y


if __name__ == "__main__":
    which = sys.argv[1:] or ["a", "b"]
    if "a" in which:
        s, y = build_a()
        meta = s.meta("hiphop", "boom bap: dusty e-piano 'sample' with tape wow, hard swung drums, sub bass, horn stabs, vibraphone",
                      "radio, hip-hop station: city driving, the port at night",
                      "28 bars in C minor, 4-bar chord cycle: keys alone (4), beat (8), stabs and vibes (8), beat with high vibes (8); 16th swing", "C minor")
        dsp.write_wav("radio_hiphop_a_loop", y, loop=True, meta=meta)
        print("wrote radio_hiphop_a_loop", round(s.L / dsp.SR, 2), "s")
    if "b" in which:
        s, y = build_b()
        meta = s.meta("hiphop", "lo-fi trap in half time: gliding 808 bass, clap on 3, rolling hats, bell melody, soft gliding lead",
                      "radio, hip-hop station: late night, waiting, the penthouse",
                      "20 bars in E minor: pads (2), bell theme (8), gliding lead theme (8), pads (2)", "E minor")
        dsp.write_wav("radio_hiphop_b_loop", y, loop=True, meta=meta)
        print("wrote radio_hiphop_b_loop", round(s.L / dsp.SR, 2), "s")
