"""Music bed + sound effects for the MamatKilat brand promo (26.2 s).

Reuses the instruments in scripts/audio.py (all synthesised from scratch, no samples).
Usage: python3 scripts/mamatkilat_audio.py <out_dir>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import audio as A  # noqa: E402

DUR = 26.2
SR = A.SR
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
add, midi = A.add, A.midi


def buf():
    return np.zeros((int(DUR * SR), 2))


def make_bgm():
    b = buf()
    bpm = 128
    beat = 60 / bpm
    bar = beat * 4
    # Am F C G: driving, a little edgy
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    hook = [76, None, 76, 79, None, 76, 74, None, 72, None, 72, 74, None, 76, None, None]
    nbars = int(DUR / bar) + 1
    for k in range(nbars):
        t0 = k * bar
        root, chord = prog[k % 4]
        add(b, A.pad([midi(n) for n in chord], bar + 0.2), t0, 0.9)
        for s in range(8):
            ts = t0 + s * beat / 2
            if ts >= DUR:
                break
            intro = ts < 3.0            # hook: only pad + hats, builds to the strike
            brk = 21.25 <= ts < 21.7    # gap before the end-card hit
            outro = ts >= 24.1          # end card holds on the pad
            if brk:
                continue
            if not intro and not outro:
                if s % 2 == 0:
                    add(b, A.kick(), ts, 0.95)
                if s in (2, 6):
                    add(b, A.clap(), ts, 0.75, 0.1)
                add(b, A.bass(midi(root)), ts, 0.9)
                m = hook[(k % 2) * 8 + s]
                if m is not None and ts >= 6.0:
                    add(b, A.pluck(midi(m), 0.5), ts, 0.6, -0.2)
            if not outro:
                add(b, A.hat(open_=(s % 2 == 1)), ts, 0.7 if s % 2 else 0.45, -0.3)
            if s in (1, 3, 5, 7) and not intro:
                for j, n in enumerate(chord):
                    add(b, A.pluck(midi(n + 12)), ts + j * 0.006, 0.35, 0.35)
    t = np.arange(len(b)) / SR
    fade = np.minimum(t / 0.05, 1) * np.clip((DUR - t) / 1.0, 0, 1)
    return b * fade[:, None]


def make_sfx():
    b = buf()
    # hook: DM questions pop, charge, strike
    for t in (0.15, 0.6, 1.05):
        add(b, A.pop(880), t + 0.03, 0.7)
    add(b, A.riser(0.9), 2.05, 0.8)
    add(b, A.boom(), 2.95, 1.0)
    # zero: slam, arrow, JADI PRO
    add(b, A.boom(), 3.1, 0.7)
    add(b, A.whoosh(0.4, up=False), 3.85, 0.5)
    add(b, A.boom(), 4.32, 0.8)
    # slash wipe + person rise + tagline
    add(b, A.whoosh(0.45), 5.72, 0.9, -0.4)
    add(b, A.whoosh(0.5, up=False), 6.05, 0.6, 0.3)
    add(b, A.pop(700), 6.66, 0.6)
    add(b, A.pop(1000), 7.13, 0.5)
    # whip into pillars, one whoosh per card (alternating takes)
    add(b, A.whoosh(0.3), 9.82, 0.8, 0.4)
    for i in range(5):
        t = 10.12 + i * 1.05
        add(b, A.whoosh(0.28 if i % 2 else 0.34, up=(i % 2 == 0)), t - 0.08, 0.55, 0.5 - i * 0.25)
    for i in range(5):
        add(b, A.pop(700 + i * 90), 15.37 + i * 0.08 + 0.03, 0.45)
    add(b, A.whoosh(0.3, up=False), 16.4, 0.6)
    # tools chips
    for i, t in enumerate((17.05, 17.3, 17.55)):
        add(b, A.whoosh(0.3, up=(i % 2 == 0)), t - 0.1, 0.5, (-0.5, 0.5, -0.5)[i])
    add(b, A.whoosh(0.3), 19.42, 0.6)
    # kinetic words: a hit on each
    for i in range(4):
        add(b, A.clap(), 19.7 + i * 0.5 + 0.02, 0.6)
    add(b, A.riser(0.9), 20.75, 0.7)
    add(b, A.boom(), 21.67, 1.0)
    # end card: URL typing, click, bar pulse
    for i in range(13):
        add(b, A.click(), 22.95 + i * 0.05, 0.25)
    add(b, A.click(), 24.03, 0.9)
    add(b, A.pop(1200), 24.08, 0.5)
    return b


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    A.write(f"{OUT}/bgm.wav", make_bgm())
    A.write(f"{OUT}/sfx.wav", make_sfx())
    print("ok")
