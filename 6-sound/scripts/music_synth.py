"""Music loops for the synth / night-drive station. python music_synth.py [a|b]"""
import sys
import numpy as np
import dsp, music as mu
from music import Song, voicing, bass_note


def arp_synth(r, f, gate, vel=1.0):
    return mu.bass_pluck(r, f, gate, vel, fc0=4200, fc1=500, dec=0.09, res=0.35, shape="square")


def saw_lead(r, f, gate, vel=1.0, glide_from=None):
    return mu.lead(r, f, gate, vel, "saw", 5.2, 0.007, 3200, glide_from, a=0.015, rel=0.2)


def sq_lead(r, f, gate, vel=1.0, glide_from=None):
    return mu.lead(r, f, gate, vel, "square", 5.8, 0.005, 2600, glide_from, a=0.008, rel=0.1)


def octave_bass(s, track, ch, b0, beats=4, low=33, fc0=1400, vel=0.9):
    root = bass_note(ch, low)
    for i in range(beats * 2):
        m = root + (12 if i % 2 else 0)
        s.note(track, mu.bass_pluck, m, b0 + i * 0.5, 0.42, vel * (1.0 if i % 2 == 0 else 0.8), fc0=fc0, fc1=180, dec=0.08, res=0.25)


# ---------------------------------------------------------------- A: night drive, A minor, 100 bpm
SA_PROG = (["Am", "F", "C", "G"] + ["Am", "F", "C", "G", "Am", "F", "G", "G"] +
           ["F", "G", "Am", "Am", "F", "G", "E", "E"] + ["Dm", "Em", "F", "G"] +
           ["F", "G", "Am", "Am", "F", "G", "E", "E"])
SA_VERSE = ("E5:1.5 A4:0.5 C5:1 E5:1  F5:1.5 E5:0.5 C5:2  G5:1.5 E5:0.5 C5:1 D5:1  B4:3 r:1 "
            "E5:1 A5:1 G5:0.5 E5:0.5 C5:1  A5:1.5 G5:0.5 F5:1 E5:1  D5:1 E5:1 G5:1 B5:1  A5:2 G5:1 r:1")
SA_CH1 = "A5:2 C6:2  B5:1.5 A5:0.5 G5:2  A5:1 E5:1 C6:2  B5:1 A5:1 E5:2  F5:1 A5:1 C6:1.5 D6:0.5  B5:2 D6:1 B5:1  G#5:2 B5:2  E6:3 r:1"
SA_CH2 = "A5:2 C6:2  B5:1.5 A5:0.5 G5:2  A5:1 E5:1 C6:2  B5:1 A5:1 E5:2  F5:1 A5:1 C6:1.5 D6:0.5  B5:2 D6:1 B5:1  G#5:1 A5:1 B5:1 D6:1  E6:2 D6:1 B5:1"


def build_a():
    s = Song("radio_synth_a", 100, 32, 4, seed=921)
    r = s.r
    s.track("kick", 0.7, 0.0); s.track("snare", 0.45, 0.55); s.track("hat", 0.22, 0.05)
    s.track("bass", 0.45, 0.0, 0, [("hp", 35, 0.7)]); s.track("arp", 0.22, 0.3, 0.45)
    s.track("pad", 0.3, 0.5, 0, [("lp", 2200, 0.7), ("hp", 200, 0.7)]); s.track("lead", 0.62, 0.4, 0.35)
    s.track("str", 0.25, 0.5); s.track("tom", 0.4, 0.4); s.track("crash", 0.25, 0.3)
    for bar, ch in enumerate(SA_PROG):
        b0 = bar * 4
        intro, bridge = bar < 4, 24 <= bar < 28
        s.chord_notes("pad", mu.pad, voicing(ch, 57, 76, 4), b0, 4, 0.7, fc=None, a=0.4, rel=0.8, detune=0.12)
        notes = voicing(ch, 57, 81, 4)
        seq = [0, 1, 2, 3, 2, 1, 2, 3] * 2
        for i in range(16):  # 16th arpeggio
            m = notes[seq[i] % len(notes)] + (12 if (i // 4) % 2 and seq[i] == 3 else 0)
            s.note("arp", arp_synth, m, b0 + i * 0.25, 0.2, 0.8 if i % 4 == 0 else 0.6)
        if not intro and not bridge:
            octave_bass(s, "bass", ch, b0)
            for k in (0, 1.5, 2):
                s.hit("kick", mu.kick(r, "house", 1.0 if k != 1.5 else 0.7), b0 + k)
            s.hit("snare", mu.snare(r, "gated", 1.0), b0 + 1); s.hit("snare", mu.snare(r, "gated", 1.0), b0 + 3)
            for i in range(16):
                s.hit("hat", mu.hat(r, "closed", 0.9 if i % 2 else 0.5), b0 + i * 0.25)
        if bridge:
            s.note("bass", mu.bass_sub, bass_note(ch, 33), b0, 3.8, 0.8)
            if bar == 27:  # tom fill into the last chorus
                for i, f in enumerate([196, 196, 165, 165, 131, 131, 110, 110]):
                    s.hit("tom", mu.conga(r, f, 0.9), b0 + 2 + i * 0.25)
        if 12 <= bar < 20 or bar >= 28:  # strings in the choruses
            s.chord_notes("str", mu.strings, voicing(ch, 64, 84, 3), b0, 4, 0.7)
        if bar in (4, 12, 28):
            s.hit("crash", mu.crash(r, 1.0), b0)
    s.melody("lead", saw_lead, SA_VERSE, 4 * 4, vel=0.9)
    s.melody("lead", saw_lead, SA_CH1, 12 * 4, vel=1.0)
    s.melody("lead", saw_lead, SA_CH2, 28 * 4, vel=1.0)
    ir = dsp.reverb_ir(2.4, 0.03, 6000, seed=94)
    y = s.mix(ir, delay_beats=0.75, delay_fb=0.4, drive=1.5, master_eq=[("hp", 30, 0.7)])
    return s, y


# ---------------------------------------------------------------- B: italo disco, F# minor, 118 bpm
SB_PROG = (["F#m", "D", "A", "E"] + ["F#m", "D", "A", "E"] * 2 + ["D", "E", "C#m", "F#m", "D", "E", "C#7", "C#7"] +
           ["F#m", "D", "A", "E"] * 2 + ["F#m", "D", "A", "E"] * 2)
SB_A = ("C#5:0.5 F#5:0.5 A5:0.5 F#5:0.5 C#6:1 B5:1  A5:1.5 F#5:0.5 D5:2  E5:0.5 A5:0.5 C#6:0.5 A5:0.5 E6:1 C#6:1  B5:3 r:1 "
        "C#6:1 B5:0.5 A5:0.5 F#5:1 A5:1  F#5:1.5 E5:0.5 D5:1 F#5:1  E5:1 A5:1 C#6:1 E6:1  D6:1 C#6:1 B5:1 G#5:1")
SB_A_HALF = " ".join(SB_A.split()[:17])
SB_B = "F#5:2 A5:2  G#5:2 B5:2  E5:1 G#5:1 C#6:2  A5:2 F#5:2  D6:1.5 C#6:0.5 A5:2  B5:1.5 A5:0.5 G#5:2  F5:1 G#5:1 B5:1 C#6:1  G#5:2 F5:2"


def build_b():
    s = Song("radio_synth_b", 118, 36, 4, seed=922)
    r = s.r
    s.track("kick", 0.7, 0.0); s.track("clap", 1.6, 0.35); s.track("hat", 0.6, 0.05); s.track("ohat", 0.25, 0.1)
    s.track("bass", 0.5, 0.0, 0, [("hp", 35, 0.7)]); s.track("stab", 0.3, 0.35, 0.2); s.track("arp", 0.3, 0.3, 0.4)
    s.track("lead", 0.45, 0.35, 0.3); s.track("str", 0.3, 0.5); s.track("perc", 0.6, 0.2)
    for bar, ch in enumerate(SB_PROG):
        b0 = bar * 4
        intro, brk = bar < 4, 28 <= bar < 32
        for k in range(4):
            if not brk:
                s.hit("kick", mu.kick(r, "house", 1.0), b0 + k)
            s.hit("hat", mu.hat(r, "closed", 0.35), b0 + k + 0.25)
            s.hit("hat", mu.hat(r, "closed", 0.5), b0 + k + 0.75)
            if not intro:
                s.hit("ohat", mu.hat(r, "open", 0.7), b0 + k + 0.5)
        if not intro and not brk:
            s.hit("clap", mu.snare(r, "clap", 1.0), b0 + 1); s.hit("clap", mu.snare(r, "clap", 1.0), b0 + 3)
        octave_bass(s, "bass", ch, b0, 4, 30, fc0=1800, vel=0.95 if not brk else 0.6)
        if not intro:
            v = voicing(ch, 60, 76, 4)
            for k in (0.5, 1.75, 2.5, 3.5):  # syncopated stabs
                s.chord_notes("stab", mu.stab, v, b0 + k, 0.3, 0.6)
        notes = voicing(ch, 64, 84, 3)
        for i in range(8):
            s.note("arp", arp_synth, notes[i % len(notes)] + (12 if i >= 4 else 0), b0 + i * 0.5, 0.3, 0.6)
        if 12 <= bar < 20 or brk:
            s.chord_notes("str", mu.strings, voicing(ch, 66, 85, 3), b0, 4, 0.7)
        if bar % 2 == 1 and not intro:
            s.hit("perc", mu.conga(r, 330, 0.6), b0 + 3.75); s.hit("perc", mu.conga(r, 250, 0.7), b0 + 3.5)
    s.melody("lead", sq_lead, SB_A, 4 * 4, vel=0.9)
    s.melody("lead", sq_lead, SB_B, 12 * 4, vel=1.0)
    s.melody("lead", sq_lead, SB_A, 20 * 4, transpose=0, vel=1.0)
    s.melody("lead", sq_lead, SB_A, 20 * 4, transpose=-12, vel=0.5)   # octave double on the return
    s.melody("lead", sq_lead, SB_A_HALF, 32 * 4, transpose=0, vel=0.9, legato=0.6)
    ir = dsp.reverb_ir(1.8, 0.025, 6000, seed=95)
    y = s.mix(ir, delay_beats=0.75, delay_fb=0.35, drive=1.5, master_eq=[("hp", 30, 0.7)])
    return s, y


if __name__ == "__main__":
    which = sys.argv[1:] or ["a", "b"]
    if "a" in which:
        s, y = build_a()
        meta = s.meta("synth", "night-drive synthwave: gated snare, octave saw bass, 16th arpeggio, lush pads, saw lead",
                      "radio, synth / night-drive station: Ashford City at night, the coast road",
                      "32 bars in A minor: intro (4), verse (8), chorus with strings (8), tom-fill bridge (4), last chorus ending on E back to Am (8)", "A minor")
        dsp.write_wav("radio_synth_a_loop", y, loop=True, meta=meta)
        print("wrote radio_synth_a_loop", round(s.L / dsp.SR, 2), "s")
    if "b" in which:
        s, y = build_b()
        meta = s.meta("synth", "italo disco: four-on-the-floor, octave bass, syncopated brass-synth stabs, square lead",
                      "radio, synth / night-drive station: clubs, the Velvet Mirage, fast driving",
                      "36 bars in F# minor: intro (4), theme A (8), theme B with strings (8), theme A doubled (8), break without kick (4), theme A again (4)", "F# minor")
        dsp.write_wav("radio_synth_b_loop", y, loop=True, meta=meta)
        print("wrote radio_synth_b_loop", round(s.L / dsp.SR, 2), "s")
