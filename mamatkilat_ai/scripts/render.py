"""Step 3: motion graphics, captions and camera moves over base.mov.

usage: python3 render.py base.mov words.json out.mp4 [t1,t2,... for preview stills]
Decodes frames with ffmpeg, composites with Pillow, pipes back to ffmpeg (video only).
"""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE, TRANS, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
D = json.load(open(TRANS))
TOTAL, SPEECH_END, CUTS = D["total"], D["speech_end"], D["cuts"]

F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_XB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

YEL = (255, 222, 0)
RED = (255, 59, 48)
GRN = (52, 199, 89)
PINK = (255, 45, 120)
CYAN = (0, 214, 255)
WHITE = (255, 255, 255)
DARK = (18, 18, 22)
GEM = (66, 133, 244)      # Gemini blue
GEM2 = (155, 114, 203)    # Gemini violet
GPT = (16, 163, 127)      # ChatGPT green
CLA = (217, 119, 87)      # Claude orange
PURP = (124, 58, 237)

_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def out_back(x, s=2.2):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def bezier(x, x1, y1, x2, y2):
    """CSS cubic-bezier evaluated at progress x (bisection on the x curve)."""
    x = clamp(x)
    lo, hi = 0.0, 1.0
    for _ in range(22):
        m = (lo + hi) / 2
        bx = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
        lo, hi = (m, hi) if bx < x else (lo, m)
    m = (lo + hi) / 2
    return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3


def snap(x):  # style rule: all moves use cubic-bezier(.7,0,.2,1)
    return bezier(x, 0.7, 0.0, 0.2, 1.0)


def out_expo(x):  # entrances
    x = clamp(x)
    return 1 - 2 ** (-10 * x) if x < 1 else 1.0


def in_cubic(x):
    x = clamp(x)
    return x ** 3


# ------------------------------------------------------------------ sprite builders
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def emoji(ch, size):
    if ch.startswith("logo:"):  # AI platform logos (assets/*.png)
        im = Image.open(os.path.join(ASSETS, ch[5:] + ".png")).convert("RGBA")
        im = im.crop(im.getbbox())
        r = size / max(im.size)
        return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    f = font(F_EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    r = size / max(im.size)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)


def shadowed(im, off=(0, 10), blur=14, alpha=150):
    pad = blur * 3
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255))
    sh.putalpha(a)
    out.paste(sh, (pad + off[0], pad + off[1]), sh)
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


def text_img(txt, size, fill=WHITE, stroke=8, stroke_fill=(0, 0, 0), fpath=F_BLACK):
    f = font(fpath, size)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-l + 2, -t + 2), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def pill(txt, size, bg, fg=WHITE, padx=34, pady=18, icon=None, radius=None, outline=None):
    f = font(F_BLACK, size)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=f)
    tw, th = r - l, b - t
    ic = emoji(icon, int(size * 1.15)) if icon else None
    iw = ic.width + 16 if ic else 0
    w, h = tw + iw + padx * 2, th + pady * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius or h // 2, fill=bg,
                         outline=outline, width=6 if outline else 0)
    x = padx
    if ic:
        im.alpha_composite(ic, (x, (h - ic.height) // 2))
        x += iw
    dr.text((x - l, pady - t), txt, font=f, fill=fg)
    return shadowed(im)


def stack(*ims, gap=10, align="center"):
    w = max(i.width for i in ims)
    h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for i in ims:
        x = (w - i.width) // 2 if align == "center" else 0
        out.alpha_composite(i, (x, y))
        y += i.height + gap
    return out


def hstack(*ims, gap=14):
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for i in ims:
        out.alpha_composite(i, (x, (h - i.height) // 2))
        x += i.width + gap
    return out


# ------------------------------------------------------------------ compositing helpers
def place(frame, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if x >= frame.width or y >= frame.height or x + im.width <= 0 or y + im.height <= 0:
        return
    frame.alpha_composite(im, (max(x, 0), max(y, 0)),
                          (max(-x, 0), max(-y, 0)))


class El:
    """Sprite with an entrance/exit animation between t0 and t1."""

    def __init__(self, im, t0, t1, cx, cy, anim="pop", dur_in=0.32, dur_out=0.22, wobble=0.0, rot=0.0):
        self.__dict__.update(locals())
        del self.__dict__["self"]

    def draw(self, fr, t):
        if t < self.t0 or t > self.t1:
            return
        a = (t - self.t0) / self.dur_in
        o = (self.t1 - t) / self.dur_out
        cx, cy, s, al = self.cx, self.cy, 1.0, 1.0
        if self.anim == "pop":
            s = 0.6 + 0.4 * out_expo(a)
            al = clamp(a * 3)
        elif self.anim == "hero":  # the one element per shot allowed to overshoot
            s = out_back(a, 1.6)
            al = clamp(a * 3)
        elif self.anim == "rise":
            cy = self.cy + (1 - out_expo(a)) * 140
            al = clamp(a * 2.5)
        elif self.anim == "left":
            cx = self.cx - (1 - snap(a)) * (W * 0.9)
        elif self.anim == "right":
            cx = self.cx + (1 - snap(a)) * (W * 0.9)
        elif self.anim == "drop":
            cy = self.cy - (1 - out_back(a, 1.6)) * 300
            al = clamp(a * 3)
        elif self.anim == "stamp":
            s = 1 + 0.9 * (1 - snap(a))
            al = clamp(a * 2.5)
        if o < 1:
            s *= 0.6 + 0.4 * out_cubic(o)
            al *= clamp(o)
        if self.wobble:
            s *= 1 + self.wobble * math.sin((t - self.t0) * 7)
        place(fr, self.im, cx, cy, s, al, self.rot)



def grad_pill(txt, size, c1, c2, fg=WHITE, icon=None, badge=None, padx=40, pady=22):
    """Pill with horizontal gradient, optional emoji icon and number badge."""
    f = font(F_BLACK, size)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=f)
    tw, th = r - l, b - t
    ic = emoji(icon, int(size * 1.2)) if icon else None
    iw = ic.width + 18 if ic else 0
    w, h = tw + iw + padx * 2, th + pady * 2
    g = np.linspace(0, 1, w)[None, :, None]
    arr = (np.array(c1)[None, None, :] * (1 - g) + np.array(c2)[None, None, :] * g)
    arr = np.repeat(arr, h, axis=0).astype(np.uint8)
    body = Image.fromarray(arr, "RGB").convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste(body, (0, 0), mask)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, outline=WHITE, width=5)
    # glossy highlight
    gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle((14, 8, w - 15, h // 2 - 2), radius=h // 4, fill=(255, 255, 255, 45))
    im.alpha_composite(gl)
    x = padx
    if ic:
        im.alpha_composite(ic, (x, (h - ic.height) // 2))
        x += iw
    dr.text((x - l, pady - t), txt, font=f, fill=fg, stroke_width=3, stroke_fill=(0, 0, 0, 90))
    if badge:
        bs = int(h * 0.82)
        bi = Image.new("RGBA", (bs, bs), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bi)
        bd.ellipse((0, 0, bs - 1, bs - 1), fill=YEL, outline=DARK, width=5)
        bd.text((bs / 2, bs / 2 + 2), badge, font=font(F_BLACK, int(bs * 0.5)), fill=DARK, anchor="mm")
        full = Image.new("RGBA", (w + bs // 2, h + bs // 3), (0, 0, 0, 0))
        full.alpha_composite(im, (bs // 2, bs // 3))
        full.alpha_composite(bi, (0, 0))
        im = full
    return shadowed(im)


def chip(txt, icon, col):
    """Feature chip: rounded dark card, colored border, emoji + label."""
    f = font(F_BLACK, 46)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=f)
    ic = emoji(icon, 64)
    w = max(400, r - l + ic.width + 80)
    h = 104
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=(20, 20, 26, 235), outline=col, width=6)
    tw = r - l + ic.width + 18
    x = (w - tw) // 2
    im.alpha_composite(ic, (x, (h - ic.height) // 2))
    dr.text((x + ic.width + 18 - l, h / 2), txt, font=f, fill=WHITE, anchor="lm")
    return shadowed(im, blur=10)


# ------------------------------------------------------------------ captions
STRESS = {"ai", "menarik", "gemini", "chatgpt", "claude", "analisis", "gambar", "video", "maklumat",
          "membantu", "serba", "boleh", "iklan", "idea", "konten", "belajar", "suka", "penulisan",
          "dokumen", "aplikasi", "coding", "satu", "comment", "bawah", "banyak"}
BRAND_COL = {"gemini": (120, 170, 255), "chatgpt": (60, 220, 170), "claude": (255, 150, 110)}


def build_chunks():
    words = D["words"]
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        cut_between = nxt is not None and any(w[1] - 0.02 <= c <= nxt[0] + 0.02 for c in CUTS)
        if len(cur) >= 3 or w[2][-1] in ",.?!" or nxt is None or cut_between:
            chunks.append(cur)
            cur = []
    out = []
    for i, c in enumerate(chunks):
        st = c[0][0]
        en = c[-1][1] + 0.3
        if i + 1 < len(chunks):
            en = min(en, chunks[i + 1][0][0])
        out.append((st, en, c))
    return out


CHUNKS = build_chunks()
CAP_Y = 1650
_txt_cache = {}


def cap_word(txt, col):
    k = (txt, col)
    if k not in _txt_cache:
        _txt_cache[k] = text_img(txt, 92, fill=col, stroke=11)
    return _txt_cache[k]


def sig_col(t):
    """One signal colour per shot."""
    if t < 2.53:
        return YEL
    if t < 9.57:
        return GEM
    if t < 17.96:
        return GPT
    if t < 25.93:
        return CLA
    return YEL


def boxed_word(txt, col, reveal):
    """Active word: dark text on a marker box that wipes in left->right (4 frames)."""
    k = ("box", txt, col)
    if k not in _txt_cache:
        f = font(F_BLACK, 92)
        d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        l, t_, r, b = d.textbbox((0, 0), txt, font=f)
        w, h = r - l + 44, b - t_ + 34
        box = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=col)
        tx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dark = DARK if sum(col) > 380 else WHITE
        ImageDraw.Draw(tx).text((22 - l, 17 - t_), txt, font=f, fill=dark)
        _txt_cache[k] = (box, tx)
    box, tx = _txt_cache[k]
    out = Image.new("RGBA", box.size, (0, 0, 0, 0))
    bw = int(box.width * snap(reveal))
    if bw > 2:
        out.alpha_composite(box.crop((0, 0, bw, box.height)), (0, 0))
    out.alpha_composite(tx)
    if reveal < 1:  # before the box lands keep a white outlined word for legibility
        wt = cap_word(txt, WHITE)
        if bw < box.width:
            o2 = Image.new("RGBA", box.size, (0, 0, 0, 0))
            o2.alpha_composite(wt.crop((0, 0, min(wt.width, box.width), min(wt.height, box.height))),
                               (max(0, (box.width - wt.width) // 2), max(0, (box.height - wt.height) // 2)))
            o2.alpha_composite(out)
            out = o2
    return out


def draw_caption(fr, t):
    for st, en, c in CHUNKS:
        if not (st <= t < en):
            continue
        a = (t - st) / 0.16
        imgs = []
        for (ws, we, w) in c:
            txt = w.upper().rstrip(",.")
            key = w.lower().strip(",.?!")
            active = ws <= t < max(we, ws + 0.18)
            spoken = t >= ws
            col = WHITE
            if spoken and key in STRESS:
                col = BRAND_COL.get(key, YEL)
            if active:
                col = BRAND_COL.get(key, YEL)
            im = cap_word(txt, col)
            if active:
                im = boxed_word(txt, sig_col(t), (t - ws) / 0.13)
                p = (t - ws) / 0.14
                k = 1.0 + 0.08 * (1 - out_expo(p))
                im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
            elif not spoken:
                im = im.copy()
                im.putalpha(im.split()[3].point(lambda v: int(v * 0.5)))
            imgs.append(im)
        line = hstack(*imgs, gap=24)
        if line.width > W - 70 and len(imgs) > 1:
            line = stack(hstack(*imgs[:-1], gap=24), imgs[-1], gap=0)
        line = shadowed(line, off=(0, 6), blur=10, alpha=170)
        place(fr, line, W / 2, CAP_Y + (1 - out_expo(a)) * 40, 1.0, clamp(a * 2.5))
        break


# ------------------------------------------------------------------ section data
SECTIONS = [  # name, color1, color2, icon, badge, t0, t1, accent
    ("GEMINI", GEM, GEM2, "logo:gemini_white", "1", 3.21, 9.5, (120, 170, 255)),
    ("ChatGPT", GPT, (10, 120, 95), "logo:openai_white", "2", 10.21, 17.9, (60, 220, 170)),
    ("CLAUDE", CLA, (190, 85, 60), "logo:claude_white", "3", 18.58, 25.88, (255, 150, 110)),
]
GRIDS = [  # (t_end, accent, [(label, icon, t_on)])
    (7.25, (120, 170, 255), [("ANALISIS", "🔍", 4.45), ("GAMBAR", "🖼️", 4.87),
                             ("VIDEO", "🎬", 5.55), ("MAKLUMAT", "🌐", 6.75)]),
    (17.9, (60, 220, 170), [("AYAT IKLAN", "✍️", 13.18), ("IDEA KONTEN", "💡", 14.42),
                            ("GAMBAR", "🎨", 15.62), ("BELAJAR", "📚", 16.42)]),
    (25.88, (255, 150, 110), [("PENULISAN", "📝", 21.39), ("DOKUMEN", "📄", 22.49),
                              ("APLIKASI", "📱", 24.43), ("CODING", "💻", 25.31)]),
]
_section_img = {s[0]: grad_pill(s[0], 76, s[1], s[2], icon=s[3], badge="#" + s[4]) for s in SECTIONS}
_chips = {(lbl, ic): chip(lbl, ic, acc) for (_, acc, items) in GRIDS for (lbl, ic, _) in items}


def draw_sections(fr, t):
    for name, c1, c2, ic, b, t0, t1, acc in SECTIONS:
        if not (t0 - 0.05 <= t <= t1):
            continue
        a = (t - t0) / 0.4
        o = clamp((t1 - t) / 0.22)
        im = _section_img[name]
        rw = int(im.width * snap(a))
        if rw < 4:
            continue
        x0 = (im.width - rw) // 2
        cl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        cl.alpha_composite(im.crop((x0, 0, x0 + rw, im.height)), (x0, 0))
        y = 205 - (1 - snap(o)) * 260
        place(fr, cl, W / 2, y, 1.0, o)


def draw_grids(fr, t):
    pos = [(285, 1250), (795, 1250), (285, 1385), (795, 1385)]
    for t_end, acc, items in GRIDS:
        if not (items[0][2] - 0.05 <= t <= t_end):
            continue
        o = clamp((t_end - t) / 0.22)
        for i, (lbl, ic, ton) in enumerate(items):
            if t < ton:
                continue
            a = (t - ton) / 0.3
            x, y = pos[i]
            dx = (-1 if i % 2 == 0 else 1) * (1 - snap(a)) * 560
            s = 0.6 + 0.4 * o
            place(fr, _chips[(lbl, ic)], x + dx, y, s * 0.92, clamp(a * 3) * o)


class Ring:
    """Clean geometric hit: two stroke rings + 10 action lines, signal colour."""

    def __init__(self, t0, cx, cy, col, r1=300, dur=0.55):
        self.__dict__.update(locals())
        del self.__dict__["self"]

    def draw(self, fr, t):
        k = (t - self.t0) / self.dur
        if not (0 <= k < 1):
            return
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        e = out_expo(k)
        al = int(255 * (1 - k) ** 1.5)
        for j, (rr, ww) in enumerate(((self.r1, 14), (self.r1 * 0.62, 9))):
            r = 30 + rr * clamp(e * (1.0 if j == 0 else 1.15))
            w = max(2, int(ww * (1 - k)))
            d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=self.col + (al,), width=w)
        for i in range(10):
            a = i / 10 * 2 * math.pi + 0.31
            r0 = 60 + self.r1 * 0.9 * e
            r1 = r0 + 70 * (1 - k)
            d.line((self.cx + math.cos(a) * r0, self.cy + math.sin(a) * r0,
                    self.cx + math.cos(a) * r1, self.cy + math.sin(a) * r1), fill=WHITE + (al,), width=8)
        fr.alpha_composite(lay)


class Burst:
    """Ring of emoji particles flying out from a point."""

    def __init__(self, ch, t0, cx, cy, n=9, r0=80, r1=420, size=80, dur=1.0, rise=160):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        self.im = emoji(ch, size)
        rnd = random.Random(int(t0 * 100))
        self.ang = [i / n * 2 * math.pi + rnd.uniform(-0.25, 0.25) for i in range(n)]
        self.sp = [rnd.uniform(0.75, 1.15) for _ in range(n)]

    def draw(self, fr, t):
        k = (t - self.t0) / self.dur
        if not (0 <= k < 1):
            return
        for a, sp in zip(self.ang, self.sp):
            r = self.r0 + (self.r1 - self.r0) * out_cubic(k) * sp
            place(fr, self.im, self.cx + math.cos(a) * r, self.cy + math.sin(a) * r - self.rise * k,
                  0.5 + 0.6 * (1 - k), 1 - k ** 2, rot=(a * 30) % 40 - 20)


def build():
    E = []
    # --- hook
    hook = stack(text_img("BANYAK SANGAT", 64, fill=WHITE, stroke=9),
                 text_img("AI MENARIK!", 128, fill=YEL, stroke=13), gap=0)
    E.append(El(hook, 0.0, 2.6, W / 2, 230, "hero", dur_in=0.3))
    E.append(El(emoji("🤖", 150), 1.48, 2.5, 870, 520, "pop", wobble=0.06, rot=-12))
    # --- gemini
    help_ = stack(text_img("MEMBANTU", 96, fill=WHITE, stroke=11),
                  text_img("KITA!", 120, fill=(120, 170, 255), stroke=12), gap=0)
    E.append(El(help_, 7.75, 9.5, W / 2, 1310, "hero", rot=-3))
    E.append(El(emoji("🤝", 140), 8.64, 9.5, 870, 1120, "pop", rot=12, wobble=0.06))
    # --- chatgpt
    serba = text_img("SERBA BOLEH!", 118, fill=YEL, stroke=13)
    E.append(El(serba, 11.88, 12.82, W / 2, 1320, "hero", rot=-4))
    E.append(El(emoji("💪", 150), 11.95, 12.82, 170, 1060, "pop", rot=-15, wobble=0.07))
    # --- claude
    E.append(El(pill("SAYA SUKA!", 62, PINK, icon="😍"), 19.29, 21.2, W / 2, 1300, "pop", wobble=0.03))
    # --- choose one
    return E


BURSTS = [
    Ring(1.48, W / 2, 230, YEL),
    Ring(7.8, W / 2, 1310, GEM),
    Ring(11.9, W / 2, 1320, GPT, r1=380),
    Burst("❤️", 19.3, W / 2, 1300, n=8, size=64, dur=1.1),  # the one emoji moment: "saya suka"
    Ring(30.35, W / 2, 1490, PINK),
]


# ------------------------------------------------------------------ poll / outro
POLL = [("GEMINI", GEM, GEM2, "logo:gemini_white", 28.07), ("ChatGPT", GPT, (10, 120, 95), "logo:openai_white", 28.63),
        ("CLAUDE", CLA, (190, 85, 60), "logo:claude_white", 29.89)]


def poll_card(name, c1, c2, ic, lit):
    w, h = 300, 330
    g = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(c1)[None, None, :] * (1 - g) + np.array(c2)[None, None, :] * g)
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    body = Image.fromarray(arr, "RGB").convert("RGBA")
    if not lit:
        body = Image.blend(body, Image.new("RGBA", (w, h), (40, 40, 46, 255)), 0.7)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=40, fill=255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste(body, (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=40, outline=WHITE if lit else (110, 110, 115), width=7)
    e = emoji(ic, 130)
    im.alpha_composite(e, ((w - e.width) // 2, 145 - e.height // 2))
    fs = 50 if len(name) > 6 else 56
    d.text((w / 2, 255), name, font=font(F_BLACK, fs), fill=WHITE, anchor="mm", stroke_width=4,
           stroke_fill=(0, 0, 0, 120))
    return shadowed(im)


_poll = {(n, lit): poll_card(n, c1, c2, ic, lit) for (n, c1, c2, ic, _) in POLL for lit in (0, 1)}
_vs = text_img("VS", 70, fill=YEL, stroke=9)
_cta = grad_pill("COMMENT DI BAWAH", 64, PINK, PURP, icon="💬")
_follow = grad_pill("FOLLOW MAMATKILAT", 62, (40, 40, 46), (20, 20, 24), fg=YEL, icon="⚡")


def draw_poll(fr, t):
    t0 = 27.25
    if t < t0:
        return
    title_a = (t - t0) / 0.35
    ttl = _poll_title
    place(fr, ttl, W / 2, 215 + (1 - out_expo(title_a)) * 120, 1.0, clamp(title_a * 3))
    xs = [190, 540, 890]
    for i, (n, c1, c2, ic, ton) in enumerate(POLL):
        a = (t - (t0 + 3 * i / FPS)) / 0.35
        lit = t >= ton
        s = 0.95
        dy = (1 - snap(a)) * 700
        if lit:
            p = (t - ton) / 0.35
            s *= 1 + 0.15 * math.sin(clamp(p) * math.pi)
        if t > 30.35:  # all bob together while the CTA plays
            s *= 1 + 0.03 * math.sin((t - 30.35) * 6 + i * 1.3)
        place(fr, _poll[(n, 1 if lit else 0)], xs[i], 1270 + dy, s, clamp(a * 3))
    for i, x in enumerate((365, 715)):
        a = (t - (t0 + 0.25 + 0.1 * i)) / 0.3
        place(fr, _vs, x, 1270, out_back(a) * (1 + 0.06 * math.sin(t * 8 + i)), clamp(a * 3), rot=-8)
    if t >= 30.3:
        a = (t - 30.3) / 0.35
        pulse = 1 + 0.05 * math.sin((t - 30.3) * 9)
        place(fr, _cta, W / 2, 1490 if t < SPEECH_END else 1480, out_back(a) * pulse, clamp(a * 3))
        bob = math.sin((t - 30.3) * 10) * 16
        place(fr, emoji("👇", 100), W / 2 + 445, 1480 + bob, out_back(a), clamp(a * 3), rot=15)
    if t >= SPEECH_END:
        a = (t - SPEECH_END) / 0.35
        place(fr, _follow, W / 2, 1700, out_back(a), clamp(a * 3))


_poll_title = shadowed(stack(text_img("KORANG PILIH", 64, fill=WHITE, stroke=9),
                             text_img("YANG MANA?", 110, fill=YEL, stroke=12), gap=0))


# ------------------------------------------------------------------ wipe transitions
WIPES = [  # time, panel colour, number, title, logos
    (2.53, GEM, "#1", "GEMINI", ["gemini_white"]),
    (9.57, GPT, "#2", "ChatGPT", ["openai_white"]),
    (17.96, CLA, "#3", "CLAUDE", ["claude_white"]),
    (25.93, YEL, "?", "PILIH SATU", ["gemini", "openai_black", "claude"]),
]
_wlogo = {}
WIPE_IN, WIPE_HOLD, WIPE_OUT = 0.2, 0.45, 0.25  # seconds


def letters(txt, size, fill):
    """One image per letter, all sharing a baseline so lowercase sits right."""
    f = font(F_BLACK, size)
    asc, desc = f.getmetrics()
    out = []
    for ch in txt:
        w = max(int(f.getlength(ch)), size // 3)
        im = Image.new("RGBA", (w + 4, asc + desc), (0, 0, 0, 0))
        if ch != " ":
            ImageDraw.Draw(im).text((2, asc), ch, font=f, fill=fill, anchor="ls")
        out.append(im)
    return out


def draw_wipes(fr, t):
    for c, col, num, title, logos in WIPES:
        k = t - c
        if not (0 <= k < WIPE_IN + WIPE_HOLD + WIPE_OUT):
            continue
        e_in = snap(k / WIPE_IN)
        e_out = snap((k - WIPE_IN - WIPE_HOLD) / WIPE_OUT)
        span = H + 700
        lead = H + 350 - span * e_in
        trail = H + 350 - span * e_out
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        md.polygon([(0, lead + 175), (W, lead - 175), (W, trail - 175), (0, trail + 175)], fill=255)
        lay = Image.new("RGBA", (W, H), col + (255,))
        d = ImageDraw.Draw(lay)
        # brand stripe at the leading edge
        stripe = YEL if col != YEL else DARK
        d.polygon([(0, lead + 175), (W, lead - 175), (W, lead - 135), (0, lead + 215)], fill=stripe)
        d.polygon([(0, trail + 135), (W, trail - 215), (W, trail - 175), (0, trail + 175)], fill=stripe)
        txt_col = DARK if col == YEL else WHITE
        # kinetic title: letters rise in, staggered by 3 frames
        kb = (k - 0.03) / 0.25
        big = text_img(num, 150 if len(logos) == 1 else 200, fill=txt_col)
        ny = 400 if len(logos) == 1 else 430
        lay.alpha_composite(big, (int(W / 2 - big.width / 2), int(ny - big.height / 2 + (1 - out_expo(kb)) * 100)))
        # logo(s): scale in with snap, 3-frame stagger, slow rotation for life
        n = len(logos)
        for j, lg in enumerate(logos):
            sz = 300 if n == 1 else 190
            key = (lg, sz)
            if key not in _wlogo:
                _wlogo[key] = emoji("logo:" + lg, sz)
            kl = (k - 0.05 - j * 3 / FPS) / 0.3
            if kl <= 0:
                continue
            im = _wlogo[key]
            sc = 0.4 + 0.6 * snap(kl)
            im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
            im = im.rotate(-25 * (1 - snap(kl)) - 6 * k, resample=Image.BICUBIC, expand=True)
            cx = W / 2 + (j - (n - 1) / 2) * 290
            lay.alpha_composite(im, (int(cx - im.width / 2), int(710 - im.height / 2)))
        ls = letters(title.upper() if title != "ChatGPT" else title, 140, txt_col)
        tw = sum(i.width for i in ls) + 2 * (len(ls) - 1)
        x = W / 2 - tw / 2
        for i, li in enumerate(ls):
            ki = (k - 0.06 - i * min(3 / FPS, 0.3 / len(ls))) / 0.2
            if ki > 0:
                yy = 1060 - li.height / 2 + (1 - out_expo(ki)) * 120
                a_ = li.copy()
                a_.putalpha(a_.split()[3].point(lambda v, q=clamp(ki * 3): int(v * q)))
                lay.alpha_composite(a_, (int(x), int(yy)))
            x += li.width + 2
        # underline draws in
        ku = snap((k - 0.3) / 0.25)
        if ku > 0:
            d.rounded_rectangle((W / 2 - tw / 2, 1160, W / 2 - tw / 2 + tw * ku, 1182), radius=11,
                                fill=(YEL if col != YEL else DARK))
        lay.putalpha(Image.fromarray(np.minimum(np.array(lay.split()[3]), np.array(mask))))
        fr.alpha_composite(lay)


# ------------------------------------------------------------------ global layers
SECTION_CHANGES = [2.53, 9.57, 17.96, 25.93]
_sparks = None


def draw_global(fr, t):
    # top watch-progress bar (yellow, brand)
    p = t / TOTAL
    d = ImageDraw.Draw(fr)
    d.rectangle((0, 0, W, 14), fill=(0, 0, 0, 110))
    d.rectangle((0, 0, int(W * p), 14), fill=YEL + (255,))
    d.ellipse((int(W * p) - 12, -5, int(W * p) + 12, 19), fill=WHITE)
    # (section changes use colour wipes, see draw_wipes - wipes, never fades/flashes)


def vignette():
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.42) / (H * 0.7)) ** 2)
    a = np.clip((r - 0.55) * 1.2, 0, 1) ** 1.6 * 150
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


_vig = vignette()
ELEMENTS = build()


# ------------------------------------------------------------------ camera
PUNCH = [  # (time, strength, attack, hold)
    (1.48, 0.10, 0.10, 0.9), (3.21, 0.08, 0.1, 0.6), (8.64, 0.06, 0.1, 0.5),
    (10.21, 0.08, 0.1, 0.6), (11.88, 0.14, 0.08, 0.8), (18.58, 0.08, 0.1, 0.6),
    (19.29, 0.07, 0.1, 0.8), (26.31, 0.10, 0.1, 0.8), (30.35, 0.06, 0.12, 1.0),
]
SEG_ZOOM = [1.0, 1.09, 1.0, 1.12, 1.0, 1.08, 1.0, 1.1, 1.0, 1.06, 1.0, 1.08]  # jump-cut reframes


def zoom_at(t):
    seg = sum(1 for c in CUTS if t >= c)
    z = SEG_ZOOM[seg % len(SEG_ZOOM)]
    z += 0.025 * math.sin(t * 0.7)  # gentle breathing
    for (pt, s, att, hold) in PUNCH:
        if pt <= t < pt + att + hold + 0.35:
            if t < pt + att:
                k = out_cubic((t - pt) / att)
            elif t < pt + att + hold:
                k = 1
            else:
                k = 1 - out_cubic((t - pt - att - hold) / 0.35)
            z += s * k
    for c in SECTION_CHANGES:  # reveal: zoom settles from 1.25 as the wipe leaves
        r0 = c + WIPE_IN + WIPE_HOLD
        if c <= t < r0 + 0.5:
            z += 0.25 * (1 - snap((t - r0) / 0.5))
    shake = False
    if t >= SPEECH_END:  # outro slow push
        z += 0.06 * out_cubic((t - SPEECH_END) / 1.2)
    return max(z, 1.0), shake


def camera(img, t):
    z, shake = zoom_at(t)
    if z <= 1.0005 and not shake:
        return img
    cx, cy = W / 2, 720
    nw, nh = W / z, H / z
    x0 = clamp(cx - nw / 2, 0, W - nw)
    y0 = clamp(cy - nh / 2, 0, H - nh)
    if shake:
        img = img.filter(ImageFilter.BoxBlur(12))
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + nw, y0 + nh))


def compose(img, t):
    img = camera(img, t)
    fr = img.convert("RGBA")
    fr.alpha_composite(_vig)
    if t >= SPEECH_END:  # dim for outro
        k = clamp((t - SPEECH_END) / 0.4)
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(90 * k))))
    draw_sections(fr, t)
    draw_grids(fr, t)
    for e in ELEMENTS:
        e.draw(fr, t)
    for b in BURSTS:
        b.draw(fr, t)
    draw_poll(fr, t)
    if t < SPEECH_END + 0.1:
        draw_caption(fr, t)
    draw_wipes(fr, t)
    draw_global(fr, t)
    return fr.convert("RGB")


def main():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-vf", "eq=contrast=1.07:saturation=1.15:brightness=0.01,unsharp=5:5:0.4",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n, fsz = 0, W * H * 3
    while True:
        raw = dec.stdout.read(fsz)
        if len(raw) < fsz:
            break
        enc.stdin.write(compose(Image.frombuffer("RGB", (W, H), raw).copy(), n / FPS).tobytes())
        n += 1
        if n % 150 == 0:
            print("frame", n, flush=True)
    enc.stdin.close()
    enc.wait()
    print("done", n)


if __name__ == "__main__":
    if len(sys.argv) > 4:
        ts = [float(x) for x in sys.argv[4].split(",")]
        for t in ts:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", BASE, "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            compose(Image.frombuffer("RGB", (W, H), raw).copy(), t).resize((360, 640)).save(
                f"{OUT}_{t:05.2f}.png")
    else:
        main()
