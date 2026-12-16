"""Transcribe (BM) tanpa VAD supaya semua perkataan + 'aa' ditangkap.
usage: python3 transcribe.py a.wav tr2.json      (a.wav = 16 kHz mono)"""
import sys, wave, json, numpy as np
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel('medium', device='cpu', compute_type='int8')   # 'small' tak tepat untuk BM
segs, _ = m.transcribe(x, language='ms', word_timestamps=True, vad_filter=False, condition_on_previous_text=False,
                       initial_prompt='Emm... aaa, okay baik. Eee, so ni, hmm, aaa macam tu. Erm.')
out = []
for s in segs:
    print(round(s.start, 2), round(s.end, 2), s.text, flush=True)
    out.append({'start': s.start, 'end': s.end, 'text': s.text,
                'words': [[round(v.start, 2), round(v.end, 2), v.word, round(v.probability, 2)] for v in s.words]})
json.dump(out, open(sys.argv[2], 'w'), indent=1)
