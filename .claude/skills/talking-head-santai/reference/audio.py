"""Generate original lo-fi BGM + SFX for the IMG_4746 edit (numpy only, no samples).

usage: python3 audio.py <voice_clean_48k_mono.wav> <outdir>
Writes bgm.wav and sfx.wav (48 kHz stereo, output-timeline length).
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 15.28
VOICE, OUT = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(11)
SEG = [(0.60, 5.25, 0.0), (5.62, 9.30, 4.65), (9.70, 11.05, 8.33), (11.40, 12.95, 9.68), (13.75, 17.80, 11.23)]


def T(s):
    for a, b, o in SEG:
        if a - 0.05 <= s < b:
            return o + max(0.0, s - a)
    raise ValueError(s)


def ta(d):
    return np.arange(int(d * SR)) / SR


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


def lp_fft(x, fc, order=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** (2 * order)) ** 0.5, len(x))


def hp_fft(x, fc, order=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 - 1 / (1 + (f / fc) ** (2 * order)) ** 0.5
    return np.fft.irfft(X * g, len(x))


def bp(x, lo, hi):
    return hp_fft(lp_fft(x, hi), lo)


def add(buf, sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf) or i < 0:
        return
    sig = sig[: len(buf) - i]
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    buf[i:i + len(sig), 0] += sig * g * l
    buf[i:i + len(sig), 1] += sig * g * r


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


N = int(DUR * SR)

# ============================================================ BGM (lo-fi, 82 BPM)
BPM = 82; B = 60 / BPM
bgm = np.zeros((N, 2))


def epiano(freq, d):
    t = ta(d)
    wow = 1 + 0.0025 * np.sin(2 * np.pi * 0.6 * t)
    ph = 2 * np.pi * freq * np.cumsum(wow) / SR
    s = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 3) + 0.12 * np.sin(3 * ph + 0.4) * np.exp(-t * 6)
    s += 0.5 * np.sin(ph * 1.003)  # chorus
    env = np.minimum(t / 0.012, 1) * np.exp(-t * 1.1)
    return s * env * 0.11


def kick():
    t = ta(0.45); f = 48 + 80 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5) * 0.85


def snare():
    t = ta(0.3); n = bp(rng.standard_normal(len(t)), 900, 5000)
    body = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 25) * 0.4
    return (n * 0.5 * np.exp(-t * 16) + body) * 0.55


def hat(open_=False):
    t = ta(0.2 if open_ else 0.06); n = hp_fft(rng.standard_normal(len(t)), 7000)
    return n * np.exp(-t * (12 if open_ else 60)) * 0.12


def sub(freq, d):
    t = ta(d)
    return np.sin(2 * np.pi * freq * t) * np.minimum(t / 0.02, 1) * np.exp(-t * 0.9) * 0.32


# Fmaj9 - Em7 - Dm9 - Cmaj7 (two beats each would be fast; one bar each)
chords = [[53, 57, 60, 64, 67], [52, 55, 59, 62], [50, 53, 57, 60, 64], [48, 52, 55, 59, 62]]
bass = [41, 40, 38, 36]
bar = 4 * B
t0 = 0.0
k = 0
while t0 < DUR + bar:
    ch = chords[k % 4]
    for j, n in enumerate(ch):  # slight strum
        add(bgm, epiano(midi(n), bar * 1.1), t0 + j * 0.018, 1.0, -0.3 + 0.15 * j)
    add(bgm, epiano(midi(ch[-1] + 12), 0.8), t0 + 2.5 * B, 0.55, 0.4)  # little melodic answer
    add(bgm, sub(midi(bass[k % 4]), bar), t0, 1.0)
    for beat in range(4):
        tb = t0 + beat * B
        if beat in (0,) or (beat == 2 and k % 2 == 1):
            add(bgm, kick(), tb, 1.0)
        if beat == 2 and k % 2 == 0:
            add(bgm, kick(), tb + B * 0.5, 0.8)
        if beat in (1, 3):
            add(bgm, snare(), tb + 0.012, 0.9, 0.05)
        for h in range(2):  # swung 8ths
            add(bgm, hat(beat == 3 and h == 1), tb + h * B * 0.58, 0.9 if h == 0 else 0.6, 0.25)
    t0 += bar; k += 1

# vinyl crackle + hiss
crk = np.zeros(N)
idx = rng.integers(0, N, 900); crk[idx] = rng.standard_normal(900) * 0.5
crk = hp_fft(crk, 2000) + hp_fft(rng.standard_normal(N), 4000) * 0.004
bgm += crk[:, None] * 0.35

# warm it: lowpass the whole bed
for c in range(2):
    bgm[:, c] = lp_fft(bgm[:, c], 3200)

# editor reveal (4.72 -> 6.0): tape-stop, then muffled bed, then back in
t = np.arange(N) / SR
R, Z = 4.72, 5.98
ts_len = 0.35
# tape stop: resample a chunk with decreasing speed
i0, i1 = int(R * SR), int((R + ts_len) * SR)
seg = bgm[i0:i0 + int(ts_len * SR * 1.2)].copy()
spd = np.linspace(1, 0.05, i1 - i0)
pos = np.cumsum(spd); pos = pos / pos[-1] * (len(seg) * 0.55)
for c in range(2):
    bgm[i0:i1, c] = np.interp(pos, np.arange(len(seg)), seg[:, c]) * np.linspace(1, 0.2, i1 - i0)
muff = (t > R + ts_len) & (t < Z + 0.05)
for c in range(2):
    m = lp_fft(bgm[:, c], 500)
    bgm[muff, c] = m[muff] * 0.55

# duck under the voice (envelope from cleaned voice placed on output timeline)
w = wave.open(VOICE); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
vo = np.zeros(N)
for a, b, o in SEG:
    s = v[int(a * SR):int(b * SR)]; j = int(o * SR); vo[j:j + len(s)] = s[: N - j]
env = np.sqrt(onepole_lp(vo ** 2, 6))  # ~slow RMS
env = env / (env.max() + 1e-9)
duck = 1 - 0.55 * np.clip(env * 3, 0, 1)
bgm *= duck[:, None]

# fades
bgm *= np.clip(t / 0.25, 0, 1)[:, None]
bgm *= np.clip((DUR - t) / 0.6, 0, 1)[:, None]

# ============================================================ SFX
sfx = np.zeros((N, 2))


def whoosh(d=0.45, up=True):
    tt = ta(d); n = rng.standard_normal(len(tt))
    fc = np.linspace(300, 4000, len(tt)) if up else np.linspace(4000, 300, len(tt))
    # time-varying lowpass by chunks
    y = np.zeros_like(n); ch = 480
    for i in range(0, len(n), ch):
        y[i:i + ch] = lp_fft(n[i:i + ch + 0], fc[min(i, len(fc) - 1)], 1)[:len(n[i:i + ch])]
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    return y * e * 0.5


def pop(f=900):
    tt = ta(0.09); ff = f * (1 + 1.2 * np.exp(-tt * 60))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-tt * 45) * 0.4


def click():
    tt = ta(0.03); n = hp_fft(rng.standard_normal(len(tt)), 2500)
    return n * np.exp(-tt * 300) * 0.5 + np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 200) * 0.2


def tick():
    tt = ta(0.04)
    return np.sin(2 * np.pi * 3100 * tt) * np.exp(-tt * 160) * 0.18


def scribble(d=0.35):
    tt = ta(d); n = bp(rng.standard_normal(len(tt)), 1800, 7000)
    am = 0.55 + 0.45 * np.sin(2 * np.pi * 13 * tt + 3 * np.sin(2 * np.pi * 3 * tt))
    e = np.minimum(tt / 0.02, 1) * np.clip((d - tt) / 0.05, 0, 1)
    return n * am * e * 0.35


def thud():
    tt = ta(0.5); f = 42 + 90 * np.exp(-tt * 22)
    b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6)
    n = lp_fft(rng.standard_normal(len(tt)), 1200) * np.exp(-tt * 30) * 0.6
    return (b + n) * 0.8


def scratch():
    tt = ta(0.22); n = bp(rng.standard_normal(len(tt)), 600, 4000)
    am = np.abs(np.sin(2 * np.pi * 9 * tt)) ** 0.5
    return n * am * np.exp(-tt * 6) * 0.6


def key(i):
    tt = ta(0.05); n = bp(rng.standard_normal(len(tt)), 1500, 6000)
    f = 1400 + (i * 137) % 500
    return (n * 0.6 + np.sin(2 * np.pi * f * tt) * 0.25) * np.exp(-tt * 110) * 0.28


def ding():
    tt = ta(1.0)
    s = sum(a * np.sin(2 * np.pi * midi(n) * tt) for n, a in ((88, 1), (95, 0.4), (100, 0.15)))
    return s * np.exp(-tt * 4) * np.minimum(tt / 0.004, 1) * 0.12


def blip():
    tt = ta(0.12)
    return (np.sin(2 * np.pi * 1320 * tt) * (tt < 0.05) + np.sin(2 * np.pi * 1760 * tt) * (tt >= 0.05)) * np.exp(-tt * 25) * 0.12


def riser(d):
    tt = ta(d); n = bp(rng.standard_normal(len(tt)), 800, 6000)
    return n * (tt / d) ** 2.2 * 0.35


# underline scribble on "edit video"
add(sfx, scribble(0.35), T(3.3), 0.9, 0.1)
# REC ticks
for i in range(4):
    add(sfx, tick(), 3.7 + i * 0.25, 1.0, -0.4)
# reveal: shrink whoosh, UI pops, mouse click, zoom-back whoosh
add(sfx, whoosh(0.4, False), R - 0.05, 0.9)
for i in range(7):
    add(sfx, pop(700 + i * 90), R + 0.35 + i * 0.11, 0.55, -0.5 + i * 0.16)
add(sfx, click(), R + 0.85, 1.0, 0.3)
add(sfx, riser(0.4), Z - 0.38, 0.8)
add(sfx, whoosh(0.4, True), Z, 1.0)
add(sfx, thud(), Z + 0.33, 0.45)
add(sfx, blip(), 6.45, 1.0, -0.5)
# HIRE EDITOR: slam, two marker strikes, scratch
H = T(10.34)
add(sfx, thud(), H, 0.9)
add(sfx, scribble(0.13), H + 0.36, 1.2, -0.2)
add(sfx, scribble(0.13), H + 0.48, 1.2, 0.2)
add(sfx, scratch(), H + 0.4, 0.8)
# Claude card: swoosh, typing, ding, out
C = 9.72
add(sfx, whoosh(0.35, True), C - 0.05, 0.6)
for i in range(13):
    add(sfx, key(i), C + 0.22 + i * 0.065 + (0.012 if i % 3 == 0 else 0), 1.0, ((i * 7) % 5 - 2) * 0.1)
add(sfx, ding(), C + 1.15, 1.0)
add(sfx, whoosh(0.25, False), 11.0, 0.45)
# end card
E = T(15.55)
add(sfx, whoosh(0.45, False), E - 0.05, 0.8)
add(sfx, thud(), E + 0.45, 0.4)
add(sfx, pop(1000), T(16.9), 0.9)
add(sfx, scribble(0.35), T(16.95), 0.8, 0.4)
add(sfx, ding(), T(16.9) + 0.05, 0.5)


def write(name, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * peak
    w = wave.open(f"{OUT}/{name}", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


write("bgm.wav", bgm, 0.55)
write("sfx.wav", sfx, 0.7)
print("ok")
