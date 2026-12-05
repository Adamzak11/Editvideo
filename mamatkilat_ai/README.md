# MamatKilat — 3 AI (Gemini, ChatGPT, Claude)

Final: `mamatkilat_ai_final.mp4` — 1080×1920, 30 fps, ~32.7 s (asal 34 s; ~2.6 s dead air dipotong + 1.4 s outro).

## Gaya (dirujuk dari awesomeclaude.ai/claude-motion-graphics)
- Palet: hitam #121216, kuning brand #FFDE00, putih. **Satu warna signal setiap babak**: Gemini #4285F4, ChatGPT #10A37F, Claude #D97757.
- Easing: semua pergerakan `cubic-bezier(.7,0,.2,1)` (snap); entrance out-expo; overshoot hanya untuk 1 elemen "hero" setiap babak.
- Stagger 3 frame (chip, kad undian, logo). Huruf tajuk wipe stagger ≤3 frame.
- Peralihan: **wipe** panel warna serong + tajuk kinetic + logo platform — tiada fade/flash.
- Avoid list: kurangkan letupan emoji/hiasan → diganti cincin + garisan aksi geometri.
- Caption kata-demi-kata, perkataan aktif dapat kotak highlight (wipe kiri→kanan) dalam warna babak.

## Storyboard (masa selepas potong)
| Masa | Dialog | Visual |
|---|---|---|
| 0:00 | Sekarang ni, banyak sangat AI yang menarik | Hook "BANYAK SANGAT AI MENARIK!", 🤖, cincin kuning |
| 0:02.5 | Antaranya, Gemini | Wipe biru: #1 + logo Gemini + "GEMINI"; pill tajuk dengan logo |
| 0:04 | analisis gambar, video, maklumat | Chip 🔍 ANALISIS / 🖼️ GAMBAR / 🎬 VIDEO / 🌐 MAKLUMAT |
| 0:07.7 | Gemini memang boleh membantu kita | "MEMBANTU KITA!" + 🤝 |
| 0:09.6 | Lepas tu, ChatGPT | Wipe hijau: #2 + logo OpenAI + "ChatGPT" |
| 0:11.9 | serba boleh | "SERBA BOLEH!" + 💪, zoom punch |
| 0:13 | ayat iklan, idea konten, gambar, belajar | Chip ✍️ 💡 🎨 📚 |
| 0:18 | Kemudian ada Claude | Wipe oren: #3 + logo Claude + "CLAUDE" |
| 0:19.3 | Saya suka… penulisan, dokumen, aplikasi, coding | "SAYA SUKA!" ❤️, chip 📝 📄 📱 💻 |
| 0:25.9 | Kalau boleh pilih satu je | Wipe kuning: ? + 3 logo + "PILIH SATU" |
| 0:27.3 | korang pilih Gemini, ChatGPT atau Claude? | "KORANG PILIH YANG MANA?" + 3 kad VS (logo), menyala ikut sebutan |
| 0:30.3 | Comment dekat bawah | Butang "COMMENT DI BAWAH" 👇 berdenyut |
| 0:31.3 | — | Outro "⚡ FOLLOW MAMATKILAT", hold 1.4 s |

Audio: muzik asal (dijana dengan kod, 112 bpm, ceria) auto-duck bila bercakap, break sebelum setiap babak; SFX whoosh/riser/boom/pop/ding/chime dijana dengan kod. Suara di-loudnorm ke −15 LUFS.

Logo: SVG dari pakej `simple-icons` (Gemini, Claude) & `simple-icons@13` (OpenAI), dirender ke `assets/*.png`.

## Bina semula
```
python3 scripts/cut.py src.mp4 scripts/transcript_raw.json WORK   # potong senyap + 9:16
python3 scripts/audio.py WORK WORK/words.json                      # BGM + SFX
python3 scripts/render.py WORK/base.mov WORK/words.json WORK/video.mp4
# lalu mix ffmpeg (suara + BGM sidechain + SFX) — lihat sejarah commit
```
