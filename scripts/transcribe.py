"""Transcribe a video/audio file with Whisper (faster-whisper) into word-level JSON.

Usage: python3 scripts/transcribe.py input.mp4 [output.json] [--model small] [--lang ms]
"""
import argparse, json
from faster_whisper import WhisperModel

p = argparse.ArgumentParser()
p.add_argument("input")
p.add_argument("output", nargs="?", default=None)
p.add_argument("--model", default="small")
p.add_argument("--lang", default="ms")
a = p.parse_args()

model = WhisperModel(a.model, device="cpu", compute_type="int8")
segments, info = model.transcribe(a.input, language=a.lang, word_timestamps=True)
out = []
for s in segments:
    out.append({
        "start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
        "words": [{"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word.strip()} for w in s.words],
    })
    print(f"{s.start:6.2f}  {s.text.strip()}")
dest = a.output or a.input.rsplit(".", 1)[0] + ".transcript.json"
json.dump(out, open(dest, "w"), ensure_ascii=False, indent=2)
print("->", dest)
