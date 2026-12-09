"""Generate BGM + SFX for the Ibu Sambal edit (all synthesized with numpy, no samples).

usage: python3 -I audio/make_audio.py assets/video/chef.mp4 assets/audio
Writes bgm.wav (ducked under the chef's voice) and sfx.wav, 48 kHz stereo, 11 s.
"""
import sys, wave, subprocess
import numpy as np

SR = 48000
DUR = 11.0
SRC, OUT = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(11)
N = int(DUR * SR)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * np.asarray(cutoff, dtype=float) / SR) * np.ones_like(x)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += sig * gain * l * 1.414
    buf[i:i + len(sig), 1] += sig * gain * r * 1.414


# ------------------------------------------------------------ instruments
def epiano(freq, d):
    """Warm electric-piano tone: sine + soft bell partial, slow tremolo."""
    t = t_arr(d)
    s = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 3) \
        + 0.12 * np.sin(2 * np.pi * freq * 7.02 * t) * np.exp(-t * 18)
    e = np.minimum(t / 0.006, 1) * np.exp(-t * 1.6) * np.clip((d - t) / 0.15, 0, 1)
    trem = 1 - 0.12 * (1 + np.sin(2 * np.pi * 4.2 * t)) / 2
    return s * e * trem * 0.11


def bass(freq, d):
    t = t_arr(d)
    s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    e = np.minimum(t / 0.012, 1) * np.exp(-t * 2.6) * np.clip((d - t) / 0.05, 0, 1)
    return np.tanh(s * 1.3) * e * 0.3


def kick():
    t = t_arr(0.3)
    f = 48 + 80 * np.exp(-t * 32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * 0.75


def rim():
    t = t_arr(0.06)
    s = np.sin(2 * np.pi * 1750 * t) * 0.6 + rng.standard_normal(len(t)) * 0.4
    return highpass(s, 900) * np.exp(-t * 90) * 0.28


def shaker():
    t = t_arr(0.07)
    n = highpass(rng.standard_normal(len(t)), 5000)
    return n * np.sin(np.pi * t / 0.07) ** 2 * 0.09


def marimba(freq, d=0.5):
    t = t_arr(d)
    s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 3.9 * t) * np.exp(-t * 30)
    return s * np.minimum(t / 0.002, 1) * np.exp(-t * 7) * 0.2


# ------------------------------------------------------------ music
def make_bgm():
    buf = np.zeros((N, 2))
    bpm = 92
    beat = 60 / bpm
    bar = beat * 4
    # Dmaj9 - Bm9 - Gmaj9 - A13sus : warm, "home kitchen" feel
    prog = [(38, [62, 66, 69, 73, 76]), (35, [59, 62, 66, 69, 73]),
            (31, [59, 62, 66, 67, 71]), (33, [62, 64, 67, 69, 71])]
    mel = [78, None, 76, None, 73, None, None, 71, 74, None, 73, None, 69, None, None, None]
    drums_off = (7.84, 9.54)            # breakdown under the question
    nbars = int(DUR / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        root, chord = prog[b % 4]
        if t0 >= 9.54:
            break
        for k, n in enumerate(chord):     # soft strum
            add(buf, epiano(midi(n), bar + 0.1), t0 + k * 0.012, 0.9, (k - 2) * 0.15)
        for s in range(8):
            ts = t0 + s * beat / 2 + (0.04 if s % 2 else 0)   # light swing
            if ts >= 9.54:
                break
            groove = not (drums_off[0] <= ts < drums_off[1]) and ts > 0.25
            if groove:
                if s in (0, 5):
                    add(buf, kick(), ts, 0.8)
                if s in (2, 6):
                    add(buf, rim(), ts, 0.8, 0.15)
                add(buf, shaker(), ts, 1.0 if s % 2 else 0.6, -0.35)
            if s in (0, 3) and ts < 7.84:
                add(buf, bass(midi(root), beat * 1.4), ts, 1.0)
            m = mel[(b % 2) * 8 + s]
            if m is not None and 1.4 < ts < 7.8:
                add(buf, marimba(midi(m)), ts, 0.7, 0.25)
    # resolve on "apa?" and ring through the freeze frame
    for k, n in enumerate([50, 62, 66, 69, 73, 76]):
        add(buf, epiano(midi(n), 1.47), 9.54 + k * 0.02, 1.0, (k - 3) * 0.12)
    add(buf, bass(midi(38), 1.4), 9.54, 1.0)
    add(buf, marimba(midi(81), 1.2), 9.62, 0.6, 0.3)
    t = np.arange(N) / SR
    fade = np.minimum(t / 0.2, 1) * np.clip((DUR - t) / 0.9, 0, 1)
    return buf * fade[:, None]


def voice_duck():
    """Gain curve: music dips ~6 dB while the chef talks, recovers in gaps."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(float)
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    hop = 480
    rms = np.sqrt(np.convolve(v ** 2, np.ones(hop) / hop, mode="same"))
    act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1)     # -42 dB..-28 dB -> 0..1
    # attack 40 ms / release 300 ms smoothing
    g = np.empty(N)
    acc = 0.0
    a_att, a_rel = np.exp(-1 / (0.04 * SR)), np.exp(-1 / (0.3 * SR))
    for i in range(N):
        a = a_att if act[i] > acc else a_rel
        acc = a * acc + (1 - a) * act[i]
        g[i] = acc
    return 1 - 0.5 * g


# ------------------------------------------------------------ sfx
def whoosh(d=0.4, up=True, lo=300, hi=4500):
    t = t_arr(d)
    x = t / d
    cut = lo + hi * (x if up else 1 - x) ** 2
    s = highpass(lowpass(rng.standard_normal(len(t)), cut), 150)
    return s * np.sin(np.pi * x) ** 2 * 0.7


def brush(d=0.45):
    """Marker stroke: band-limited noise with a slight scratch texture."""
    t = t_arr(d)
    n = highpass(lowpass(rng.standard_normal(len(t)), 3800), 1200)
    tex = 1 + 0.5 * np.sin(2 * np.pi * 37 * t + 3 * np.sin(2 * np.pi * 5 * t))
    e = np.minimum(t / 0.03, 1) * np.clip((d - t) / 0.12, 0, 1)
    return n * tex * e * 0.5


def tick(f=3200):
    t = t_arr(0.035)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 160) * 0.45


def tok(freq):
    """Wooden block knock for the menu cards."""
    t = t_arr(0.25)
    s = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 40)
    click = rng.standard_normal(len(t)) * np.exp(-t * 600) * 0.3
    return (s * np.exp(-t * 22) + click) * 0.5


def slide(d=0.3):
    t = t_arr(d)
    n = highpass(lowpass(rng.standard_normal(len(t)), 2500), 600)
    return n * np.sin(np.pi * t / d) ** 1.5 * 0.35


def ting(f=1760, d=1.4):
    t = t_arr(d)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k)
            for a, m, k in [(1, 1, 3.2), (0.35, 2.0, 6), (0.15, 3.0, 10)])
    return s * np.minimum(t / 0.003, 1) * 0.22


def push(d=1.3):
    t = t_arr(d)
    x = t / d
    n = lowpass(rng.standard_normal(len(t)), 200 + 2200 * x ** 2)
    tone = np.sin(2 * np.pi * np.cumsum(70 + 40 * x) / SR) * 0.5
    return (n * 0.8 + tone) * np.sin(np.pi * np.minimum(x * 1.15, 1)) ** 2 * 0.45


def sizzle(d, swell_at=None):
    """Wok sizzle bed: hiss + random oil crackles (seeded)."""
    t = t_arr(d)
    hiss = highpass(lowpass(rng.standard_normal(len(t)), 7000), 2500) * 0.05
    imp = np.zeros(len(t))
    idx = rng.choice(len(t), size=int(d * 55), replace=False)
    imp[idx] = rng.uniform(0.3, 1.0, len(idx)) * rng.choice([-1, 1], len(idx))
    crack = highpass(np.convolve(imp, np.exp(-np.arange(200) / 25.0), mode="same"), 1800) * 0.25
    s = hiss + crack
    if swell_at is not None:
        s *= 1 + 1.4 * np.clip((t - swell_at) / 1.0, 0, 1)
    return s


def make_sfx():
    buf = np.zeros((N, 2))
    ev = [
        (0.02, whoosh(0.38), 0.55, -0.2),      # title reveal
        (0.22, brush(0.5), 0.5, -0.3),          # red line draws
        (1.42, tick(3000), 0.6, 0.35),          # corners lock
        (1.70, tick(2400), 0.45, 0.2),          # dot
        (1.76, brush(0.3), 0.3, 0.0),           # leader line
        (2.00, slide(0.32), 0.55, -0.3),        # card slides out
        (4.42, slide(0.3), 0.35, 0.3),          # card exits
        (4.62, tok(midi(67)), 0.7, -0.25),      # nasi goreng
        (5.96, tok(midi(71)), 0.7, -0.25),      # mee goreng
        (6.78, tok(midi(74)), 0.75, -0.25),     # nasi lemak
        (7.50, whoosh(0.32, up=False), 0.4, -0.3),
        (7.80, push(1.3), 0.6, 0.0),            # camera pushes to wok
        (8.34, brush(0.72), 0.55, 0.1),         # hand-drawn circle
        (8.44, tick(2600), 0.35, -0.3),         # comment line
        (9.54, ting(1760), 0.6, 0.15),          # "apa?"
    ]
    for at, s, g, p in ev:
        add(buf, s, at, g, p)
    # sizzle bed, quiet, swelling as the camera reaches the wok
    sz = sizzle(DUR, swell_at=7.9)
    sz *= np.minimum(t_arr(DUR) / 0.6, 1) * np.clip((DUR - t_arr(DUR)) / 0.8, 0, 1)
    add(buf, sz, 0.0, 0.35, 0.4)
    return buf


def write(path, buf, peak_to=0.9):
    peak = np.max(np.abs(buf))
    if peak > peak_to:
        buf = buf * peak_to / peak
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    bgm = make_bgm() * voice_duck()[:, None]
    write(f"{OUT}/bgm.wav", bgm)
    write(f"{OUT}/sfx.wav", make_sfx())
    print("ok")
