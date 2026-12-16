"""Cari bunyi bersuara yang TIADA perkataan dalam transkrip, transcribe setiap satu
secara berasingan, dan simpan ke cand.json. cut2.py potong yang keluar 'Aaa/Eee/Ooo' sahaja.
usage: python3 fillers.py a.wav tr2.json cand.json"""
import sys, wave, json, numpy as np
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
sr = 16000; h = 160; n = len(x) // h; FR = 100
e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
act = e > -55
tr = json.load(open(sys.argv[2])); cov = np.zeros(n, bool)
for s in tr:
    for a, b, *_ in s['words']: cov[int(a * FR):int(b * FR)] = True
m_ = act & ~cov; R = []; i = 0
while i < n:
    if m_[i]:
        j = i
        while j < n and m_[j]: j += 1
        if j - i >= 28: R.append((i / FR, (j - i) / FR))
        i = j
    else: i += 1
m = WhisperModel('medium', device='cpu', compute_type='int8'); res = []
for s, d in R:
    clip = np.concatenate([np.zeros(sr // 2, np.float32), x[int((s - .04) * sr):int((s + d + .04) * sr)], np.zeros(sr // 2, np.float32)])
    segs, _ = m.transcribe(clip, language='ms', vad_filter=False, condition_on_previous_text=False, initial_prompt='Aaa. Eee. Emm. Hmm. Okay.')
    t = ' '.join(z.text.strip() for z in segs); res.append([s, d, t]); print(s, d, repr(t), flush=True)
json.dump(res, open(sys.argv[3], 'w'))
