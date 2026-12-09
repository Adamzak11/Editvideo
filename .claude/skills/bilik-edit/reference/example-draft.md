# DRAFT — Edit IMG_4746 (HyperFrames)

**Status:** draft untuk semakan. Belum render apa-apa.
**Durasi asal:** 17.8 s → **sasaran ~15.5 s** (buang dead air depan dan jeda panjang)
**Format:** 1080×1920, 30 fps, MP4

![keyframes](keyframes.jpg)

---

## 1. Transkrip (auto, sila semak ⚠️)

| Masa | Dialog |
|---|---|
| 0.7 – 5.2 | Sekarang ada satu AI ni yang boleh edit video, contohnya macam sekarang ni. |
| 5.7 – 6.1 | *Tengok.* |
| 7.2 – 11.0 | So sekarang ni dah mudah dah kerja, tak perlu dah nak hire editor. |
| 11.5 – 12.9 | Pakai AI je, pakai Claude. |
| 13.9 – 17.2 | So kalau kau nak belajar boleh, **⚠️ "dah pakai ebook"** saya dekat bio. |

⚠️ Bahagian akhir tak jelas. Aku dengar "…dapatkan ebook saya dekat bio". Betul ke? Caption akan guna ayat yang kau sahkan.

---

## 2. Konsep: "Video ni sedang di-edit depan mata"

Video ni cakap pasal AI yang edit video, jadi idea utamanya **meta**: penonton nampak video ni sendiri sedang dibina. Bila kau sebut *"contohnya macam sekarang ni… tengok"*, frame mengecil masuk ke dalam UI timeline editor. Klip, caption dan SFX nampak "jatuh" ke tempatnya. Lepas tu frame zoom balik ke full screen dan siap ter-edit.

Ini satu-satunya "gimik" besar. Yang lain ditahan supaya tak jadi AI slop.

### Rujukan style (carian web + pengalaman editing biasa)
- **Editorial / Vox-style annotate:** tanda marker lukisan tangan pada kata kunci, bukan sticker emoji.
- **Creator "clean talking head"** (gaya Ali Abdaal / MKBHD Shorts): caption satu font tebal, satu warna aksen, punch-in zoom 10–15% pada penekanan.
- **Trend 2026, cut on motion:** jump cut disorok dalam gerakan kepala, punch-in ganti-ganti dengan hard cut.
- **Film-grain + vignette ringan:** bagi rasa "dirakam" dan bukan "dijana".
- Blok HyperFrames yang berkaitan: `caption-highlight`, `vox-annotate`, `hw-underline`, `hw-callout-circle`, `claude-exchange`, `whip-pan-cut`, `camera-shake`, `beat-accent`, `grain-overlay`, `vignette`, `cta-lockup`.

### Peraturan "anti AI-slop"
- ❌ Tiada hujan emoji, tiada gradient pelangi, tiada teks "🚀🔥✨"
- ❌ Tiada effect yang tak bersebab. Setiap effect ikut perkataan atau beat.
- ✅ 1 font (Inter Display Black + mono untuk UI), 1 warna aksen (oren-Claude `#D97757`) + putih/hitam
- ✅ Caption di 1/3 bawah, tak tutup muka
- ✅ Color grade: naikkan sedikit kontras, kurangkan highlight langit yang terlalu terang (muka agak gelap sebab backlight)

---

## 3. Storyboard

| # | Masa (selepas trim) | Dialog | Visual / Effect | Sound |
|---|---|---|---|---|
| 1 | 0.0 – 1.2 | "Sekarang ada satu AI ni…" | **Cold open** terus pada suara (buang 0.7 s senyap). Punch-in 112% → 100% perlahan. Caption kata-demi-kata, perkataan **AI** dalam pill oren. | BGM masuk: beat lo-fi/tech minimal, low-pass dibuka perlahan |
| 2 | 1.2 – 2.8 | "…yang boleh **edit video**," | "EDIT VIDEO" dapat garis bawah marker lukisan tangan (`hw-underline`). | *scribble* pen halus |
| 3 | 2.8 – 4.5 | "contohnya macam sekarang ni." | Kamera *push-in* ringan. Penanda REC kecil + timecode di bucu (`camcorder-hud`, versi minimal). | tick-tick jam |
| 4 | 4.5 – 6.3 | **"Tengok."** | ⭐ **REVEAL:** frame mengecil (scale 100 → 62%) masuk ke dalam UI editor gelap. Timeline di bawah: track video, caption, SFX dan muzik. Playhead bergerak, klip SFX "pop" masuk satu-satu. | BGM *duck* dan tape-stop. Bunyi klik tetikus, *pop* setiap klip masuk |
| 5 | 6.3 – 9.8 | "So sekarang ni dah mudah dah kerja," | Frame zoom balik ke full screen (`zoom-through`). Badge mono kecil "✓ AUTO-EDITED" di atas kiri. | whoosh + BGM drop masuk penuh |
| 6 | 9.8 – 11.0 | "tak perlu dah nak **hire editor**." | "HIRE EDITOR" muncul besar, kemudian dipangkah dua kali dengan marker merah (strikethrough lukisan tangan) dan sedikit `camera-shake`. | *record scratch* pendek, kemudian *thud* |
| 7 | 11.0 – 12.6 | "Pakai AI je, pakai **Claude**." | Kad chat gaya Claude timbul dari bawah (`claude-exchange`, ringkas): prompt *"edit video ni, letak effect + sound"* ditaip, kemudian tanda ✓. Perkataan **Claude** dalam warna aksen. | bunyi menaip papan kekunci + *ding* lembut |
| 8 | 12.6 – 15.5 | "So kalau kau nak belajar boleh, … ebook saya dekat bio." | **CTA:** kad ebook ringkas (mockup buku warna aksen, tajuk ikut nama ebook kau) slide masuk. Anak panah lukisan tangan ke atas: "LINK DI BIO". Akhir: frame freeze 0.3 s + grain. | riser pendek, *pop* pada "bio", BGM tutup dengan satu hit |

**Sepanjang video:** caption kata-demi-kata (putih, perkataan aktif oren), film grain 4%, vignette ringan, punch-in 10–15% pada setiap jump cut supaya cut tak terasa melompat.

---

## 4. Audio

- **BGM:** dijana sendiri (bebas hak cipta). Lo-fi/tech beat ~100 BPM, bass lembut, hi-hat rapat. *Duck* bawah suara (-18 dB), naik di jeda.
- **SFX:** dijana sendiri. Scribble, tick, mouse click, pop, whoosh, tape-stop, record scratch, keyboard typing, ding, riser.
- **Suara:** normalize ke -14 LUFS, high-pass 80 Hz, de-noise ringan (angin luar rumah).

---

## 5. Perlu kau jawab sebelum aku render

1. **Ayat akhir** betul ke "dapatkan ebook saya dekat bio"? Nama ebook apa (untuk kad CTA)?
2. **Warna aksen:** oren-Claude `#D97757` (default) atau warna brand kau sendiri?
3. **Reveal timeline editor** (shot #4) OK, atau kau nak lebih simple (tanpa UI editor)?
4. **BGM vibe:** lo-fi chill (default) / hype trap / cinematic?
5. Ada username TikTok/IG untuk diletak pada CTA?
