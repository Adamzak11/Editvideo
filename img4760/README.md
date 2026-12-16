# IMG_4760: edit HyperFrames (Bilik Edit+, green screen)

- `index.html`: composition (latar interior, framing paras dada, reveal UI editor + prompt, zoom muka, toggle EDITOR/AI, kad 3D "HASIL AKHIR", cop PADU, kotak komen)
- `audio.py`: BGM lo-fi + SFX (numpy). `python3 -I audio.py assets/audio/voice.wav assets/audio`
- `assets/bg_interior.jpg`: latar (dijana ElevenLabs seedream-5-pro, crop 9:16 + blur)
- `transcript.json`: whisper medium (BM), masa sumber

Media yang tak di-commit (besar): `cut.mp4` (5 potongan sumber), `assets/person.webm` (cutout VP9 alpha dari `hyperframes remove-background` + `despill`), `assets/audio/*.wav`.
Potongan sumber: 2.95–10.20, 12.10–14.40, 15.45–23.35, 23.80–25.80, 26.15–31.80.
