"""Step 1: remove dead air, reframe to 9:16, and remap word timings.

usage: python3 cut.py src.mp4 transcript_raw.json workdir
Writes workdir/base.mp4 (1080x1920 30fps, voice only) and workdir/words.json
"""
import sys, json, subprocess

SRC, TR, WD = sys.argv[1:4]
SRC_END = 33.96
TAIL = 1.4          # freeze-frame outro length
# silences found with silencedetect (-32 dB, >=0.18 s); keep ~0.08 s of air each side
SIL = [(2.45, 2.74), (4.09, 4.51), (7.67, 7.94), (9.99, 10.52), (11.96, 12.33), (13.87, 14.27),
       (19.20, 19.68), (20.68, 21.09), (27.75, 28.21), (29.58, 29.90), (32.69, 33.13)]
PADK = 0.08

keep, cur = [], 0.0
for a, b in SIL:
    keep.append((cur, a + PADK))
    cur = b - PADK
keep.append((cur, SRC_END))


def remap(t):
    acc = 0.0
    for a, b in keep:
        if t < a:
            return acc
        if t <= b:
            return acc + t - a
        acc += b - a
    return acc


cuts, acc = [], 0.0
for a, b in keep[:-1]:
    acc += b - a
    cuts.append(round(acc, 3))
total = remap(SRC_END)

FIX = {"cloud.": "Claude.", "cloud?": "Claude?", "cloud": "Claude"}
words = []
for s in json.load(open(TR)):
    for a, b, w in s["words"]:
        w = w.strip()
        w = FIX.get(w.lower(), w)
        if words and words[-1][2].lower() == "chat" and w.upper().startswith("GPT"):
            words[-1][2] = "ChatGPT" + w[3:]
            words[-1][1] = remap(b)
            continue
        words.append([remap(a), remap(b), w])

json.dump({"words": words, "cuts": cuts, "total": total + TAIL, "speech_end": total,
           "keep": keep}, open(f"{WD}/words.json", "w"), indent=1, ensure_ascii=False)
print("kept", len(keep), "segments, new length", round(total, 2), "+ tail", TAIL)

# ---- ffmpeg: trim + concat, reframe to 1080x1920
fc, vl, al = [], "", ""
for i, (a, b) in enumerate(keep):
    fc.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.012,afade=t=out:st={b - a - 0.012:.3f}:d=0.012[a{i}]")
    vl += f"[v{i}]"
    al += f"[a{i}]"
n = len(keep)
fc.append(f"{vl}concat=n={n}:v=1:a=0[vc]")
fc.append(f"{al}concat=n={n}:v=0:a=1[ac]")
# source 1088x1448 -> cover 1443x1920, crop with face (≈60% across) centred
fc.append(f"[vc]fps=30,scale=1443:1920:flags=lanczos,crop=1080:1920:300:0,"
          f"tpad=stop_mode=clone:stop_duration={TAIL},setsar=1[vo]")
fc.append(f"[ac]apad=pad_dur={TAIL}[ao]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", ";".join(fc),
                "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
                "-c:a", "pcm_s16le", "-ar", "48000", f"{WD}/base.mov"], check=True)
