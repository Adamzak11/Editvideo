"""Ambil frame dari video asal dengan grid koordinat (setiap 100px) untuk tentukan kotak zoom/highlight.
usage: python3 grid.py source.webm out.jpg 21 80 116 270      (masa dalam saat, sampai 4)"""
import sys, subprocess
from PIL import Image, ImageDraw
src, out, ts = sys.argv[1], sys.argv[2], sys.argv[3:7]
ims = []
for t in ts:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', src, '-frames:v', '1', f'/tmp/g_{t}.png'], check=True)
    im = Image.open(f'/tmp/g_{t}.png').convert('RGB'); d = ImageDraw.Draw(im); W, H = im.size
    for x in range(0, W, 100): d.line([(x, 0), (x, H)], fill=(255, 0, 0)); d.text((x + 2, 2), str(x), fill=(255, 80, 80))
    for y in range(0, H, 100): d.line([(0, y), (W, y)], fill=(0, 255, 0)); d.text((2, y + 2), str(y), fill=(80, 255, 80))
    d.text((W // 2, 30), t, fill=(255, 255, 0)); ims.append(im)
W, H = ims[0].size; b = Image.new('RGB', (W * 2, H * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims): b.paste(im, ((i % 2) * W, (i // 2) * H))
b.save(out, quality=80)
