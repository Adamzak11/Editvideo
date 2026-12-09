# IMG_4746: edit HyperFrames

- `index.html`: composition HyperFrames (5 jump cut, caption, reveal UI editor, kad Claude, end card CTA)
- `audio.py`: jana BGM lo-fi (82 BPM) + SFX dengan numpy (tiada sampel berhak cipta)
- `transcript.json`: transkrip whisper (medium, BM)

Render semula: letak `73361f41-IMG_4746.mp4` (H.264), `gsap.min.js`, `assets/fonts/*` dan `assets/audio/{voice,bgm,sfx}.wav` dalam folder ini, kemudian `npx hyperframes render -q delivery`.
Voice: `ffmpeg -i <mp4> -af "highpass=f=85,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=3,loudnorm=I=-15:TP=-1.5" -ar 48000 -ac 1 assets/audio/voice.wav`
