"""Music loop: main menu theme. python music_menu.py"""
import numpy as np
import dsp, music as mu
from music import Song, voicing, bass_note, pitch

PROG = ["Dm9", "Dm9", "Bbmaj7", "Bbmaj7", "Gm9", "Gm9", "A7sus4", "A7",
        "Bbmaj7", "C6", "Am7", "Dm9", "Gm9", "C9", "Fmaj7", "A7",
        "Dm9", "Bbmaj7", "Fmaj7", "C6", "Gm9", "Bbmaj7", "A7sus4", "A7"]

MEL_B = ("A4:1.5 D5:0.5 F5:2  E5:1.5 D5:0.5 C5:1 A4:1  G4:1.5 A4:0.5 C5:2  E5:3 r:1 "
         "F5:1.5 E5:0.5 D5:1 Bb4:1  D5:1.5 C5:0.5 Bb4:1 G4:1  A4:1 C5:1 E5:2  C#5:1.5 D5:0.5 E5:2")
MEL_C = ("F5:1 E5:0.5 D5:0.5 A5:2  G5:1 F5:1 D5:2  E5:1 F5:0.5 G5:0.5 A5:2  G5:1.5 E5:0.5 C5:2 "
         "Bb4:1 D5:1 F5:1 A5:1  G5:1.5 F5:0.5 D5:2  E5:2 D5:2  C#5:3 r:1")


def build():
    s = Song("menu_sundown", 76, 24, 4, seed=901)
    r = s.r
    s.track("pad", 0.32, 0.5, 0, [("lp", 1300, 0.7), ("lp", 1700, 0.7)]); s.track("gtr", 0.5, 0.35, 0.45); s.track("bass", 0.42, 0.05, 0, [("hp", 38, 0.7)])
    s.track("ep", 0.6, 0.4); s.track("lead", 0.5, 0.45, 0.3); s.track("kick", 0.5, 0.05)
    s.track("rim", 0.5, 0.3); s.track("shk", 0.45, 0.2); s.track("swell", 0.3, 0.6)
    arp = [0, 2, 1, 3, 2, 1, 3, 2]
    for bar, ch in enumerate(PROG):
        b0 = bar * 4
        notes = voicing(ch, 50, 70, 4)
        s.chord_notes("pad", mu.pad, voicing(ch, 55, 74, 4), b0, 4, 0.8, fc=None, a=0.9, rel=1.5)
        for i in range(8):  # clean guitar arpeggio, 8ths
            m = notes[arp[i] % len(notes)] + (12 if i in (3, 6) else 0)
            s.note("gtr", mu.guitar, m, b0 + i * 0.5, 0.9, 0.55 + 0.1 * (i == 0), bright=0.45, ring=0.996)
        bn = bass_note(ch, 33)
        s.note("bass", mu.bass_sub, bn, b0, 2.6, 0.9)
        s.note("bass", mu.bass_sub, bn + (7 if bar % 2 else 12), b0 + 2.5, 1.4, 0.6)
        if bar >= 16 or (8 <= bar < 16 and bar % 2 == 0):
            s.chord_notes("ep", mu.epiano, voicing(ch, 57, 76, 4), b0 + (0 if bar >= 16 else 0.5), 3.4, 0.45, strum=0.02)
        if bar >= 8:  # soft drums enter
            s.hit("kick", mu.kick(r, "soft", 0.9), b0)
            s.hit("kick", mu.kick(r, "soft", 0.6), b0 + 2.5)
            s.hit("rim", mu.snare(r, "rim"), b0 + 1)
            s.hit("rim", mu.snare(r, "rim", 0.8), b0 + 3)
            for i in range(8):
                s.hit("shk", mu.shaker(r, 0.9 if i % 2 else 0.5), b0 + i * 0.5)
    s.melody("lead", mu.whistle, MEL_B, 8 * 4, vel=0.9)
    s.melody("lead", mu.whistle, MEL_C, 16 * 4, vel=1.0)
    # reverse-cymbal-like swells into each section start (bars 8, 16, and 0 via wrap)
    for bar in (8, 16, 24):
        m = dsp.n_of(s.sec(2)); t = dsp.tt(m)
        sw = dsp.fade(dsp.filt(r.standard_normal(m), ("hp", 3000, 0.7)) * (t / t[-1]) ** 3, 0.0, 0.06)
        s.hit("swell", sw, bar * 4 - 2, human=0)
    ir = dsp.reverb_ir(2.6, 0.03, 5000, seed=91)
    y = s.mix(ir, delay_beats=0.75, delay_fb=0.4, drive=1.3, master_eq=[("hp", 30, 0.7)])
    return s, y


if __name__ == "__main__":
    s, y = build()
    meta = s.meta("menu", "cinematic desert dusk: pads, clean arpeggio guitar, whistled melody",
                  "title screen and pause menu",
                  "24 bars in D minor: A (pads and guitar), B (soft drums and whistled melody), C (melody rises, e-piano), A7 turnaround back to bar 1",
                  "D minor")
    dsp.write_wav("menu_sundown_loop", y, loop=True, meta=meta)
    print("wrote menu_sundown_loop", round(s.L / dsp.SR, 2), "s", round(s.bpm, 3), "bpm")
