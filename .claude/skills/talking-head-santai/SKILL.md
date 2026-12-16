---
name: talking-head-santai
description: Edit video talking-head (TikTok/Reels 9:16) dalam style "Talking Head Santai" (dulu dipanggil "Bilik Edit") guna HyperFrames, dengan caption kata-demi-kata, marker lukisan tangan, reveal UI editor, kad chat AI, end card CTA, serta BGM lo-fi dan SFX yang dijana sendiri. Guna bila user minta "talking head santai", "edit style Bilik Edit", "style macam video IMG_4746", atau edit video pendek dengan effect + sound tanpa nampak AI slop.
---

# Style "Talking Head Santai"

Video talking-head yang "di-edit depan mata". Gimik utamanya meta: di satu saat, frame mengecil masuk ke UI timeline editor, kemudian zoom balik dan video nampak siap ter-edit. Gimik besar cuma satu; effect lain kecil dan ikut perkataan.

Contoh siap: `img4746_edit_final.mp4`. Source composition ada dalam `reference/example-index.html`.

## Rupa (wajib ikut)

- **1 font:** Inter Display (900 untuk caption, 700–800 untuk UI). Mono: DejaVu Sans Mono.
- **1 warna aksen:** `#D97757` (oren). Tukar kalau user beri warna brand. Selain itu hanya putih, hitam dan `#0E0E10`.
- **Caption:** kata demi kata, 92px, `top: 1450px`, 2–4 perkataan setiap frasa. Perkataan yang belum disebut ditunjuk pada opacity .38. Kata kunci jadi oren.
- **Treatment:** film grain (overlay, opacity .10, jitter 15 fps), vignette ringan, punch-in 8–14% pada setiap jump cut.
- **Anti AI-slop:** tiada hujan emoji, tiada gradient pelangi, tiada effect tanpa sebab. Setiap effect diikat pada perkataan atau beat.

## Blok effect (pilih ikut skrip)

| Blok | Bila guna | Dalam example |
|---|---|---|
| Garis marker lukisan tangan (SVG stroke-dash) | kata kunci utama | `#ul` bawah "edit video" |
| HUD REC + timecode berjalan | "contohnya / tengok ni" | `#hud` |
| **Reveal UI editor** (cam scale .6 + timeline V1/TXT/SFX/BGM, playhead, cursor) | momen "tengok", "macam ni" | `#editor` + bahagian REVEAL |
| Badge mono "✓ AUTO-EDITED" | lepas reveal | `#badge` |
| Teks besar + pangkah marker merah + camera shake | benda yang ditolak ("hire editor", "mahal") | `#hire` |
| Kad chat AI menaip prompt + ✓ | sebut tool/AI | `#card` |
| End card: cam mengecil ke atas, produk + "LINK DI BIO ↑" + anak panah | CTA | `#end` |

Jangan letak overlay atas muka. Talking-head selfie biasanya isi frame dari y≈500 hingga 1650. Untuk CTA, guna end card dan bukan kad yang terapung atas muka.

## Aliran kerja

1. **Transcribe** (BM): `pip install faster-whisper`. Load audio sebagai array numpy (versi `av` dalam container tak serasi dengan path). Guna model `medium`, `language='ms'`, `word_timestamps=True`, dan `initial_prompt` tentang topik video.
   Model `small` selalu salah dengar BM, jadi guna `medium`. Tanda ayat yang tak pasti dengan ⚠️ dan tanya user.
2. **Cari dead air:** `ffmpeg -i a.wav -af silencedetect=n=-35dB:d=0.3 -f null -`. Bina senarai `SEG = [(src_in, src_out, out_start), ...]`. Buang senyap di depan dan jeda lebih 0.4 s.
3. **Draft dulu.** Tulis storyboard (masa, dialog, visual, sound) dan soalan untuk user (ayat tak jelas, warna, vibe BGM, nama produk). Format: `reference/example-draft.md`. **Jangan render sebelum user setuju.**
4. **Bina composition:**
   - `npx hyperframes init proj --example blank --video <file> --skip-transcribe --non-interactive --skip-skills`. Init akan tukar HEVC/MOV ke H.264.
   - Salin `reference/example-index.html` sebagai `index.html`. Ubah `SEG`, `P` (frasa caption + masa sumber), `ENDS`, masa setiap blok, dan teks UI/produk.
   - CDN jsdelivr disekat. Salin `node_modules/gsap/dist/gsap.min.js` ke dalam projek.
   - Font mesti ada `@font-face` ke `assets/fonts/` (salin dari `/usr/share/fonts/opentype/inter/`). Kalau tiada, lint akan error.
   - Video `muted`. Suara diletak sebagai `<audio>` berasingan dengan potongan yang sama.
   - `npx hyperframes lint` mesti 0 error.
5. **Preview gambar:** `npx hyperframes snapshot --at t1,t2,... --no-end -o snaps`. Lihat sendiri setiap frame (overlay atas muka? teks terpotong?). Hantar board berlabel kepada user.
6. **Audio** (selepas user setuju dengan visual):
   - Suara: `ffmpeg ... -af "highpass=f=85,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=3:attack=8:release=120,loudnorm=I=-15:TP=-1.5:LRA=9" -ar 48000 -ac 1 assets/audio/voice.wav`. Rakaman telefon luar rumah biasanya sekitar -30 LUFS.
   - `python3 -I reference/audio.py assets/audio/voice.wav assets/audio`. Ubah dahulu `SEG`, `DUR` dan bahagian cue SFX supaya ikut masa blok. Skrip ini menjana BGM lo-fi 82 BPM dengan duck automatik bawah suara, tape-stop masa reveal, dan SFX (whoosh, pop, click, tick, scribble, thud, scratch, key, ding, riser, blip). Semua dijana dengan numpy, tiada sampel berhak cipta.
   - Untuk vibe lain (hype/cinematic), tukar tempo, chord dan dram dalam bahagian BGM.
   - Dalam HTML: `bgm.wav` volume .55, `sfx.wav` volume .8.
7. **Render:** `npx hyperframes render -q delivery -f 30 -o <out>.mp4` (~2 min untuk 15 s). Semak `ebur128`: sasaran sekitar -14 LUFS, puncak ≤ -1 dB. Buat contact sheet untuk semak.
8. **Simpan:** commit MP4 dan source (`index.html`, `audio.py`, transkrip) ke branch kerja. Fail `.wav`/`.mov` sudah di-gitignore.

## Variasi "Talking Head Santai+" (video green screen), contoh `img4760/`

- **Buang latar:** potong segmen dulu (ffmpeg concat ke `cut.mp4`), kemudian `npx hyperframes remove-background cut.mp4 -o cut_alpha.mov`. Kelajuan lebih kurang 1.7 fps di CPU, dan fail ProRes sangat besar (~1.4 GB untuk 25 s). Lepas tu tukar ke webm: `ffmpeg -i cut_alpha.mov -vf "despill=type=green:mix=0.6:expand=0.1,format=yuva420p" -c:v libvpx-vp9 -pix_fmt yuva420p -crf 22 -b:v 0 person.webm`. Model AI ni buang dinding dan kerusi juga, bukan hijau saja.
- **Latar baru:** jana guna ElevenLabs `creative_generate_image` (`bytedance-seedream-5-pro`). Ini guna kredit user, dan output keluar 16:9 2048×1152. Crop 768×1152, scale ke 1280×1920, kemudian `gblur=sigma=3` untuk depth. Host `elevenlabsusercontent.com` mesti dibenarkan dalam environment.
- **Framing paras dada** (pilihan user): bungkus bg + orang dalam `#base` dengan `transform: translate(0,-430px) scale(1.55)` dan origin `44% 0`. Overlay mesti duduk di bawah dagu (y ≥ 1200).
- **Arahan dalam video** (contoh "Claude, zoom pada muka saya"): taip ayat dia dalam prompt bar UI editor perkataan demi perkataan, kemudian buat zoom sebenar + bracket fokus.
- **Blok tambahan:** toggle EDITOR↔AI (knob guna `x`, bukan `left`), kad 3D "HASIL AKHIR" dengan 2 kad highlight dari snapshot, cop "PADU.", kotak komen menaip (penutup engagement, tiada link bio).
- **Jangan** tunjuk green screen asal (user tolak wipe sebelum/selepas).
- **Render:** ~15 min untuk 25 s dengan video alpha + 3D. Jalankan di background.
