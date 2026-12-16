---
name: edit-video-youtube
description: Edit video YouTube 16:9 (rakaman skrin / tutorial / penerangan) guna HyperFrames dalam style "Dark Studio". Potong bahagian senyap dan "aaa/eee" tanpa potong perkataan, tambah zoom in/out ke bahagian UI, highlight kotak oren + spotlight, bar bab, caption kata-demi-kata, kad grafik info, blur maklumat peribadi, BGM lo-fi + SFX halus yang dijana sendiri, kemudian hasilkan tajuk, description dan prompt thumbnail. Guna bila user minta "edit video YouTube", "skill YouTube", "style macam video Google Flow", atau edit rakaman skrin dengan zoom dan highlight.
---

# Skill YouTube: "Dark Studio"

Untuk video YouTube 16:9 yang panjang (2–15 minit), terutamanya rakaman skrin tutorial dengan suara.
Contoh siap: `googleflow_update_final.mp4` (5:57). Source: `screenrec/` dan `reference/` dalam folder ini.

## Peraturan user (WAJIB)
1. **Storyboard dulu, render kemudian.** Hantar satu gambar storyboard (14 frame dari composition sebenar, ada masa + label) dan draft `.md`. Jangan render sebelum user setuju.
2. **Beri 2 versi** bila user minta pilihan: A "Dark Studio" (`tpl.html`) dan B "Editorial Kuning" (`tplB.html`). User pilih A untuk video Google Flow.
3. **Potong hanya senyap dan "aaa/eee".** Jangan sekali-kali potong perkataan. Potong ikut bunyi sebenar, BUKAN ikut cop masa perkataan Whisper (cop masa Whisper pendek dan memotong hujung ayat; ini kesilapan versi pertama).
4. **Blur email / maklumat peribadi** yang nampak di skrin (contoh popup akaun Google).
5. **Nombor dalam grafik mesti tepat setiap frame.** Jangan animasi kira (100→72→50); orang pause video dan nampak nombor salah. Pangkah nombor lama, kemudian pop nombor baru tepat masa disebut.
6. Bahasa: Melayu santai. Caption betulkan ejaan Whisper (Veo, ChatGPT, tuan-tuan, percuma, kredit).

## Rupa versi A "Dark Studio"
- Kanvas 1920×1080, latar `#0b0b0d` + cahaya oren lembut di penjuru, film grain .07.
- Skrin dalam tetingkap bucu bulat: `left 120, top 66, 1680×867` (bar alamat browser dipotong: `crop=W:H-40:0:40`).
- Atas: nama bab (`01 Apa yang baru`, nombor mono oren) + bar progress oren dengan tanda setiap bab. Kanan atas: jenama kecil mono.
- Bawah: caption kata-demi-kata 44px, perkataan belum disebut opacity .32, kata kunci oren `#D97757`.
- **Zoom:** kamera dalam tetingkap (`#cam` scale + translate, `power3.inOut` 0.9 s), had 2.6×, tag `ZOOM 2.0×` di penjuru. Zoom keluar bila topik habis.
- **Highlight:** kotak oren 4px + `box-shadow: 0 0 0 3000px rgba(0,0,0,.42)` (spotlight) + pil label oren. Muncul selepas kamera berhenti (≥ zoom+0.9 s).
- **Kad grafik** (kaca gelap `rgba(18,18,22,.86)`, label mono oren): hook tajuk 3.6 s di awal, kad nombor (pangkah + nombor baru), kad perbandingan 2 lajur di kiri/kanan panel (lebar 470, jangan tutup UI), end card "Terima kasih."
- Satu font (Inter Display) + DejaVu Sans Mono, satu aksen oren. Tiada emoji, tiada gradient pelangi.

Versi B "Editorial Kuning": skrin penuh 1920×990 + jalur krim bawah, bulatan marker kuning `#FFD60A` dilukis (SVG stroke) + nota kuning condong, kad bab krim wipe setiap tukar topik, kad gaya kertas, zoom `expo.inOut`.

## Alat
Environment `editvideo` ada setup script yang pasang `faster-whisper`, `hyperframes` + `gsap` + `three` + `remotion` + `@remotion/cli` (npm global, di `$(npm root -g)`) dan model Whisper medium. Semak: `hyperframes --version`. Kalau tiada: `pip install faster-whisper && npm install -g hyperframes gsap`. GSAP untuk project: `cp "$(npm root -g)/gsap/dist/gsap.min.js" hf/`.

## Aliran kerja
Semua kerja di scratchpad; simpan source akhir ke `<nama>/` dalam repo dan commit.

1. **Muat turun / sedia.** Drive: `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`. Probe: `ffprobe`. Rakaman skrin selalunya VFR, jadi **selalu `fps=30` sebelum `select`**.
2. **Audio 16 kHz:** `ffmpeg -i src -ac 1 -ar 16000 a.wav`.
3. **Transcribe:** `reference/transcribe.py a.wav tr2.json` (`pip install faster-whisper`, model `medium`, `vad_filter=False`, prompt dengan filler). ~5–8 min untuk 7 min audio.
4. **Cari filler tersembunyi:** `reference/fillers.py a.wav tr2.json cand.json` (transcribe setiap bunyi tanpa perkataan; potong hanya yang keluar "Aaa/Eee/Ooo").
5. **Senarai potongan:** `reference/cut2.py` → `seg2.json` `[[src_in, src_out, out_start], ...]`.
   - Suara = tenaga frame 10 ms > -55 dB; buang klik < 80 ms; tutup lubang < 0.30 s.
   - Pad 0.12 s sebelum, 0.20 s selepas; gabung jurang < 0.25 s (jadi hanya senyap ≳ 0.57 s dipotong).
   - Lindungi semua bunyi bersuara di dalam perkataan sebenar; buang segmen tanpa perkataan langsung.
   - Semakan wajib: `voiced frames removed (non-filler)` ≈ 0 dan `words with voiced audio cut: []`.
6. **Sasaran zoom:** `reference/grid.py src.webm grid.jpg <t1> <t2> ...` → baca koordinat piksel sumber setiap panel/butang. Masukkan ke `Z` dalam `build.py`: `(src_mula, src_akhir, kotak_fokus, [(src_t, kotak_highlight, 'label'), ...])`. Kemas kini juga `CH` (bab, masa sumber), `CARDS`, peta pembetulan ejaan `rep`/`PAIR`, dan teks kad dalam `tpl.html`.
7. **Potong video + blur:** satu ffmpeg: `fps=30,select='between(t,a,b)+...',setpts=N/30/TB,crop=W:H-40:0:40`, kemudian `split → crop kawasan email → boxblur=luma_radius=6:luma_power=5:chroma_radius=6:chroma_power=3 → overlay enable='between(t,..)'`. Masa blur = T(masa popup sumber). Semak frame selepasnya.
8. **Suara:** potong dengan numpy pada 48 kHz ikut sampel tepat (fade 5 ms setiap hujung), BUKAN `aselect` (ia hanyut ~1 s). Kemudian `highpass=f=85,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=3:attack=8:release=120,loudnorm=I=-15:TP=-1.5:LRA=9`.
9. **Composition:** `python3 build.py tpl.html hf/index.html` (project HyperFrames: `cut.mp4`, `gsap.min.js` salinan tempatan kerana CDN disekat, `assets/fonts/` dengan `@font-face`, `assets/audio/`). `npx hyperframes lint` mesti 0 error.
10. **Storyboard:** `npx hyperframes snapshot --at t1,t2,... --no-end -o sb`, kemudian `reference/board.py sb out.jpg "TAJUK" "subtajuk" "#0e0e10" "#f3f1ee" "#D97757" "label1|label2|..."` → SATU gambar. Hantar + draft, tunggu kelulusan.
11. **Audio:** `reference/audio.py voice.wav assets/audio index.html '<CARDS json>'` (set `DUR` dahulu). BGM lo-fi 82 BPM (dram berhenti setiap 16 bar), duck 60% bawah suara; SFX: whoosh zoom masuk/keluar, pop highlight, tick bab, pangkah + pop + ding kad nombor, pop kad, ding end card. Volume dalam composition: suara 1, BGM 0.45, SFX 0.6.
12. **Render:** `npx hyperframes render -q delivery -f 30 -o final.mp4` di background (~20 min untuk 6 min video).
13. **Semak sebelum hantar:** contact sheet frame dari MP4 akhir; LUFS (`ebur128`, sasaran -12 hingga -15); least-squares campuran vs stem suara/BGM/SFX untuk bukti BGM + SFX ada. Kemudian commit + push + hantar.
14. **Pakej YouTube** (bila diminta): 3 tajuk, description dengan senarai ✅ isi, isi kandungan ikut masa bab sebenar (`const CH` dalam index.html), hashtag, tags, dan 2 prompt thumbnail (dengan muka user sebagai rujukan / tanpa muka) dalam warna gelap + oren yang sama. Contoh: `reference/example-youtube-pack.md`.

## Perangkap yang dah dijumpai
- Cop masa perkataan Whisper → potong ayat. Guna tenaga audio (langkah 5).
- `aselect` hanyut; potong audio dengan numpy.
- Rakaman skrin VFR: `select` tanpa `fps=30` dahulu memberi video 75 s untuk 348 s.
- `boxblur` chroma radius mesti ≤ separuh saiz kawasan kecil (guna 6 untuk tinggi 26 px).
- Lint HyperFrames: animasi `x` bukan `left`; `immediateRender:false` untuk fromTo berulang; `isolation:isolate` dengan z-index negatif.
- Kad di tepi boleh tertutup popup yang muncul di belakang; semak frame pada masa kad.
- Render > 10 min: jalankan di background.
