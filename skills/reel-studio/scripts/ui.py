"""UI-explainer engine (style card: skills/rules-animation/references/style-ui-explainer.md).
Smooth 1080x1920 renderer: grid backgrounds, rounded UI cards with shadows, top sentence captions with the key word
in italic serif inside a blue selection box, pixel-hero mascot, 3D bars, counters, cursor."""
import math, json, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import pixel

W, H, FPS = 1080, 1920, 30
DARK_BG, LIGHT_BG = (13, 13, 16), (233, 230, 220)
INK, MUTED_D, MUTED_L = (24, 24, 26), (128, 128, 136), (138, 134, 124)
WHITE = (250, 250, 250); BLUE = (80, 130, 255); RED = (232, 72, 60); GREEN = (52, 199, 89)
ORANGE = (255, 149, 0); YELLOW = (255, 214, 10); CARD_D = (24, 25, 30); CARD_L = (252, 251, 247)
EDGE_D = (44, 45, 52); EDGE_L = (221, 216, 204)

FONTS = {'r': 'Inter-Regular', 'm': 'Inter-Medium', 's': 'Inter-SemiBold', 'b': 'Inter-Bold', 'x': 'InterDisplay-ExtraBold'}
FA_FONTS = {'r': 'Vazirmatn-FD-SemiBold', 'm': 'Vazirmatn-FD-SemiBold', 's': 'Vazirmatn-FD-SemiBold', 'b': 'Vazirmatn-FD-Bold',
            'x': 'Vazirmatn-FD-ExtraBold', 'i': 'Vazirmatn-FD-Bold'}   # Persian versions (user 10 Dec), OFL font in assets/fonts
def is_fa(s): return any('\u0600' <= c <= '\u06ff' for c in str(s))
@functools.lru_cache(None)
def fa_font(kind, size):
    import os
    return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts', f'{FA_FONTS.get(kind, FA_FONTS["b"])}.ttf'), size)
def font_for(kind, size, s): return fa_font(kind, size) if is_fa(s) else font(kind, size)
RTL = dict(direction='rtl', language='fa')

@functools.lru_cache(None)
def font(kind, size):
    if kind == 'i':
        return ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf', size)
    return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/{FONTS[kind]}.otf', size)

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def k_in(t, t0, d=0.3):
    return ease((t - t0) / d)

def lerp(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))

# ---------- backgrounds ----------
@functools.lru_cache(None)
def background(kind):
    base, line = (DARK_BG, (24, 24, 29)) if kind == 'dark' else (LIGHT_BG, (222, 218, 207))
    im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im)
    for x in range(0, W, 36): d.line([(x, 0), (x, H)], fill=line, width=1)
    for y in range(0, H, 36): d.line([(0, y), (W, y)], fill=line, width=1)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2)
    v = np.clip(1 - 0.55 * np.clip(r - 0.35, 0, 1), 0, 1)[..., None]
    arr = np.array(im).astype(np.float32) * (v if kind == 'dark' else (0.85 + 0.15 * v))
    return Image.fromarray(arr.astype(np.uint8)).convert('RGBA')

# ---------- cards ----------
@functools.lru_cache(64)
def card_base(w, h, dark, radius=36, shadow=True):
    m = 60
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([m, m + 18, m + w, m + h + 18], radius, fill=(0, 0, 0, 150 if dark else 60))
        im = sh.filter(ImageFilter.GaussianBlur(24))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([m, m, m + w, m + h], radius, fill=CARD_D if dark else CARD_L, outline=EDGE_D if dark else EDGE_L, width=2)
    return im

class Card:
    """Draw content with .d at card coordinates (0,0 = card top-left); place() pastes it animated."""
    M = 60
    def __init__(self, w, h, dark=True, radius=36):
        self.w, self.h, self.dark = w, h, dark
        self.im = card_base(w, h, dark, radius).copy()
        self.d = ImageDraw.Draw(self.im)
    def text(self, x, y, s, kind='m', size=40, fill=None, anchor='la'):
        fill = fill or (WHITE if self.dark else INK)
        if is_fa(s): self.d.text((x + self.M, y + self.M), s, font=fa_font(kind, size), fill=fill, anchor=anchor, **RTL); return
        self.d.text((x + self.M, y + self.M), s, font=font(kind, size), fill=fill, anchor=anchor)
    def rect(self, x0, y0, x1, y1, fill, r=0, outline=None, width=1):
        self.d.rounded_rectangle([x0 + self.M, y0 + self.M, x1 + self.M, y1 + self.M], r, fill=fill, outline=outline, width=width)
    def ellipse(self, x0, y0, x1, y1, fill, outline=None, width=1):
        self.d.ellipse([x0 + self.M, y0 + self.M, x1 + self.M, y1 + self.M], fill=fill, outline=outline, width=width)
    def line(self, pts, fill, width=4):
        self.d.line([(x + self.M, y + self.M) for x, y in pts], fill=fill, width=width, joint='curve')
    def paste(self, img, x, y):
        self.im.alpha_composite(img, (int(x + self.M), int(y + self.M)))

def place(frame, layer, cx, cy, k, out=0.0):
    """Paste an RGBA layer centred at (cx, cy) with a scale/fade/slide entry (k: 0->1) and blur-out (out: 0->1)."""
    if k <= 0 or out >= 1:
        return
    s = 0.92 + 0.08 * k
    a = k * (1 - out)
    lw, lh = layer.size
    im = layer
    if s != 1:
        im = im.resize((max(1, int(lw * s)), max(1, int(lh * s))), Image.BILINEAR)
    if out > 0:
        im = im.filter(ImageFilter.GaussianBlur(14 * out))
    if a < 1:
        al = im.getchannel('A').point(lambda v: int(v * a)); im = im.copy(); im.putalpha(al)
    frame.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2 + 40 * (1 - k))))

def pill(text, dark=False, dot=RED, size=40, fill=None):
    f = font_for('s', size, text); tw = f.getlength(text, **(RTL if is_fa(text) else {}))
    w, h = int(tw + size * 2.6), int(size * 2.1)
    c = Card(w, h, dark, radius=h // 2)
    c.ellipse(size * 0.55, h / 2 - size * 0.55, size * 1.65, h / 2 + size * 0.55, fill=lerp(dot, (255, 255, 255), 0.75))
    c.ellipse(size * 0.85, h / 2 - size * 0.25, size * 1.35, h / 2 + size * 0.25, fill=dot)
    c.text(size * 2.0, h / 2, text, 's', size, fill=fill, anchor='lm')
    return c.im

def big_number(frame, s, cx, cy, size=170, fill=WHITE, k=1.0):
    if k <= 0: return
    lay = Image.new('RGBA', (W, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W / 2 + 6, size + 8), s, font=font('x', size), fill=(0, 0, 0, 120), anchor='mm')
    d.text((W / 2, size), s, font=font('x', size), fill=fill, anchor='mm')
    place(frame, lay, cx, cy, k)

def bar3d(d, x, y_base, w, h, col, depth=None):
    """Isometric bar: front face from (x, y_base-h) to (x+w, y_base)."""
    depth = depth or w * 0.45; dy = depth * 0.55
    top = lerp(col, (255, 255, 255), 0.35); side = lerp(col, (0, 0, 0), 0.35)
    d.polygon([(x + w, y_base - h), (x + w + depth, y_base - h - dy), (x + w + depth, y_base - dy), (x + w, y_base)], fill=side)
    d.polygon([(x, y_base - h), (x + depth, y_base - h - dy), (x + w + depth, y_base - h - dy), (x + w, y_base - h)], fill=top)
    d.rectangle([x, y_base - h, x + w, y_base], fill=col)

def cursor(frame, x, y, click=0.0):
    d = ImageDraw.Draw(frame)
    if click > 0:
        r = 20 + 50 * click
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, int(200 * (1 - click))), width=4)
    pts = [(0, 0), (0, 52), (13, 40), (22, 62), (32, 58), (23, 37), (40, 37)]
    d.polygon([(x + px, y + py) for px, py in pts], fill=(255, 255, 255), outline=(0, 0, 0))

# ---------- mascot (pixel hero, smooth-upscaled) ----------
@functools.lru_cache(None)
def mascot_img(shirt=(255, 149, 0), frame='idle', scale=11):
    rows = pixel.HEAD[:] + pixel.BODY + pixel.LEGS[frame]
    pal = dict(pixel.SPR); pal['o'] = shirt
    h, w = len(rows), len(rows[0])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load()
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != '.': px[c, r] = pal[ch] + (255,)
    return im.resize((w * scale, h * scale), Image.NEAREST)

def mascot(frame, x, y, t, shirt=(255, 149, 0), scale=11, walk=False, k=1.0, shadow=True):
    """x, y = feet centre."""
    if k <= 0: return
    fr = ['w1', 'idle', 'w2', 'idle'][int(t * 10) % 4] if walk else 'idle'
    im = mascot_img(shirt, fr, scale)
    bob = 0 if walk else int(3 * math.sin(t * 4))
    if shadow:
        d = ImageDraw.Draw(frame); sw = im.size[0] * 0.6
        d.ellipse([x - sw, y - 6, x + sw, y + 8], fill=(0, 0, 0, 70))
    a = im if k >= 1 else im.copy()
    if k < 1: a.putalpha(a.getchannel('A').point(lambda v: int(v * k)))
    frame.alpha_composite(a, (int(x - im.size[0] / 2), int(y - im.size[1] + bob + 30 * (1 - k))))

# ---------- captions ----------
NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
       "nine": "9", "ten": "10", "twelve": "12", "twenty": "20", "thirty": "30", "forty": "40",
       "fifty": "50", "sixty": "60", "ninety": "90", "hundred": "100", "first": "1ST"}
NUM_KEEP = {"zero"}

def disp(w, prev=None):
    core = w.rstrip('.,:?!;'); tail = w[len(core):].replace('.', '')  # no full stops in captions (user's rule)
    lw = core.lower()
    if lw in NUM and not (lw == 'one' and prev and prev.lower().startswith('the')):
        return NUM[lw] + tail
    return core + tail

def sentences(words):
    out, cur = [], []
    for w, t in words:
        cur.append((w, t))
        if w.endswith(('.', '?', '!')):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def layout_line(items, size):
    """items: list of (text, is_key). Returns total width and per-item (x, width, font)."""
    res, x = [], 0
    for s, key in items:
        f = font('i', int(size * 1.12)) if key else font('m', size)
        wdt = f.getlength(s)
        pad = size * 0.22 if key else 0
        x += pad; res.append((x, wdt, f)); x += wdt + pad + size * 0.28
    return x - size * 0.28, res

CAPTION_MODE = 'karaoke'  # user 10 Dec (ref IG reel DfnkYAoBJgR): short phrase stays still, spoken word lights up
# ('sentence' = older calm mode: whole sentence fades in once; 'grow' = oldest, sentence grows word by word)

def phrases(words, maxw=5):
    """Split into short phrases (2-6 words): break at . ? ! , : ; or after maxw words; never leave 1 word alone."""
    out, cur = [], []
    for w, t in words:
        cur.append((w, t))
        if w.endswith(('.', '?', '!', ',', ':', ';')) and len(cur) >= 2 or len(cur) >= maxw:
            out.append(cur); cur = []
    if cur:
        if len(cur) == 1 and out and len(out[-1]) < 6: out[-1] += cur
        else: out.append(cur)
    return out

def lit_words(s, size, lit, maxw=960, fill=(255, 255, 255)):
    """Silent-story line in the karaoke look: full-width RGBA strip, words 0..lit at 100% (Bold), rest at ~38% (SemiBold).
    lit may be fractional (the next word fades up)."""
    fs, fb = font('s', size), font('b', size); sp = size * 0.28
    toks = s.split(); lines, ln, lw = [], [], 0
    for w in toks:
        wd = fb.getlength(w)
        if ln and lw + sp + wd > maxw: lines.append(ln); ln, lw = [], 0
        lw += (sp if ln else 0) + wd; ln.append(w)
    if ln: lines.append(ln)
    lh = size * 1.3; im = Image.new('RGBA', (W, int(size * 1.4 + lh * (len(lines) - 1)) + 20), (0, 0, 0, 0))
    sh = im.copy(); d, sd = ImageDraw.Draw(im), ImageDraw.Draw(sh); i = 0
    for li, ln in enumerate(lines):
        tw = sum(fb.getlength(w) for w in ln) + sp * (len(ln) - 1); x = (W - tw) / 2; yy = size * 0.7 + li * lh
        for w in ln:
            k = max(0.0, min(1.0, lit - i)); f = fb if k > 0.5 else fs
            a = int(97 + 158 * k); wd = fb.getlength(w); cx = x + (wd - f.getlength(w)) / 2
            d.text((cx, yy), w, font=f, fill=fill + (a,), anchor='lm')
            sd.text((cx, yy + 3), w, font=f, fill=(0, 0, 0, int(a * 0.6)), anchor='lm')
            x += wd + sp; i += 1
    sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(im); return sh

def karaoke(frame, t, words, dark, y=300, size=54, maxw=5):
    """Reference style: clean Inter sans, sentence case, NO box / NO outline, soft shadow only, top ~15% of frame,
    1-2 lines of 2-6 words. Whole phrase sits still at ~40% opacity, the word being spoken snaps to 100% + bold."""
    TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
    UNITS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9}
    mw = []
    for w, wt in words:   # "forty eight" -> "48" (one token)
        c = w.rstrip('.,:?!;').lower()
        if mw and c in UNITS and mw[-1][0].lower() in TENS:
            mw[-1] = [str(TENS[mw[-1][0].lower()] + UNITS[c]) + w[len(c):], mw[-1][1]]
        else: mw.append([w, wt])
    ph = phrases(mw, maxw); cur = None
    for p_ in ph:
        if t >= p_[0][1] - 0.02: cur = p_
    if cur is None: return
    nxt = ph.index(cur) + 1
    end = ph[nxt][0][1] if nxt < len(ph) else cur[-1][1] + 1.2
    if t > end + 0.05 and nxt >= len(ph): return
    toks = []; prev = None
    for w, wt in cur: toks.append((disp(w, prev), wt)); prev = w
    fs, fb = font('s', size), font('b', size)
    sp = size * 0.28; lines, ln, lw = [], [], 0
    for tok in toks:
        wd = fb.getlength(tok[0])
        if ln and lw + sp + wd > 880: lines.append(ln); ln, lw = [], 0
        lw += (sp if ln else 0) + wd; ln.append(tok)
    if ln: lines.append(ln)
    active = max((i for i, (_, wt) in enumerate(toks) if t >= wt - 0.02), default=0)
    base = (255, 255, 255) if dark else INK
    k_in = ease((t - cur[0][1] + 0.02) / 0.12)
    ov = Image.new('RGBA', frame.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    sh = Image.new('RGBA', frame.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    i = 0
    for li, ln in enumerate(lines):
        tw = sum(fb.getlength(s_) for s_, _ in ln) + sp * (len(ln) - 1)
        x = (W - tw) / 2; yy = y + li * size * 1.3
        for s_, wt in ln:
            on = i == active; f = fb if on else fs
            a = int(255 * k_in) if on else int((110 if i < active else 95) * k_in)
            wd = fb.getlength(s_); cx = x + (wd - f.getlength(s_)) / 2
            od.text((cx, yy), s_, font=f, fill=base + (a,), anchor='lm')
            if dark: sd.text((cx, yy + 3), s_, font=f, fill=(0, 0, 0, int(a * 0.55)), anchor='lm')
            x += wd + sp; i += 1
    if dark: frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    frame.alpha_composite(ov)

def caption(frame, t, words, keys, dark, y=300, size=62, mode=None):
    """mode 'sentence' (default since 10 Dec): the whole sentence fades in once when it starts, no word-by-word
    movement; key words italic serif in a static blue box. mode 'grow': old style, sentence grows word by word."""
    mode = mode or CAPTION_MODE
    if mode == 'karaoke': return karaoke(frame, t, words, dark, y, int(size * 0.87))
    sents = sentences(words)
    cur = None
    for s in sents:
        if t >= s[0][1] - 0.02: cur = s
    if cur is None: return
    if mode == 'sentence':
        t0 = cur[0][1]; fade = ease((t - t0 + 0.02) / 0.25)
        cur = [(w, t0) for w, _ in cur]
        if fade < 1:
            ov = Image.new('RGBA', frame.size, (0, 0, 0, 0))
            caption(ov, t0 + 1.0, [[w, t0] for w, _ in cur], keys, dark, y, size, mode='grow')
            a = ov.split()[3].point(lambda v: int(v * fade)); ov.putalpha(a)
            frame.alpha_composite(ov); return
        return caption(frame, t0 + 1.0, [[w, t0] for w, _ in cur], keys, dark, y, size, mode='grow')
    shown = [(w, wt) for w, wt in cur if t >= wt - 0.02]
    toks = []; prev = None
    for w, wt in cur:
        toks.append((disp(w, prev), w.rstrip('.,:?!;').lower() in keys, wt)); prev = w
    # wrap into lines of max width 900
    lines, line_ = [], []
    for tok in toks:
        test = line_ + [tok]
        if line_ and layout_line([(a, b) for a, b, _ in test], size)[0] > 900:
            lines.append(line_); line_ = [tok]
        else:
            line_ = test
    if line_: lines.append(line_)
    d = ImageDraw.Draw(frame)
    cur_fill = WHITE if dark else INK; old = MUTED_D if dark else MUTED_L
    last_t = max(wt for _, _, wt in toks if t >= wt - 0.02)
    for li, ln in enumerate(lines):
        sz = size if li == 0 else int(size * 0.86)
        tw, lay = layout_line([(a, b) for a, b, _ in ln], sz)
        x0 = (W - tw) / 2; yy = y + li * sz * 1.35
        for (s, key, wt), (x, wdt, f) in zip(ln, lay):
            if t < wt - 0.02: continue
            age = t - wt
            dy = 10 * (1 - ease(age / 0.15))
            fill = cur_fill if (wt == last_t or key) else old
            if key:
                kk = ease(age / 0.2)
                bx0, by0, bx1, by1 = x0 + x - 12, yy - sz * 0.62, x0 + x + wdt + 12, yy + sz * 0.52
                ov = Image.new('RGBA', frame.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                od.rectangle([bx0, by0, bx0 + (bx1 - bx0) * kk, by1], fill=(80, 130, 255, 70), outline=BLUE + (255,), width=3)
                if kk >= 1:
                    for hx, hy in [(bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)]:
                        od.rectangle([hx - 7, hy - 7, hx + 7, hy + 7], fill=(255, 255, 255, 255), outline=BLUE + (255,), width=3)
                frame.alpha_composite(ov)
                d = ImageDraw.Draw(frame)
                fill = cur_fill
            d.text((x0 + x, yy + dy), s, font=f, fill=fill, anchor='lm')

def section_flash(frame, t, d=0.28):
    if t >= d: return frame
    k = 1 - t / d
    fr = frame.filter(ImageFilter.GaussianBlur(18 * k))
    white = Image.new('RGBA', frame.size, (255, 255, 255, int(70 * k)))
    fr.alpha_composite(white)
    return fr

# ---------- editing FX (user, 8 Dec: use zooms, cuts, shakes... matched with SFX) ----------
# All take a full RGBA frame and return a new frame. Pair each with the SFX named in brackets.
def _scale_about(frame, z, cx=None, cy=None, dx=0, dy=0):
    W, H = frame.size; cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    if abs(z - 1) < 1e-3 and not dx and not dy: return frame
    nw, nh = int(W * z), int(H * z)
    big = frame.resize((nw, nh), Image.BICUBIC)
    x0 = int(cx * z - cx - dx); y0 = int(cy * z - cy - dy)
    x0 = max(0, min(nw - W, x0)) if z >= 1 else x0; y0 = max(0, min(nh - H, y0)) if z >= 1 else y0
    out = Image.new('RGBA', (W, H), frame.getpixel((2, 2)))
    out.alpha_composite(big.crop((x0, y0, x0 + W, y0 + H)) if z >= 1 else big, (0, 0) if z >= 1 else (-x0, -y0))
    return out

def punch_zoom(frame, t, t0, amt=0.12, d=0.35, cx=None, cy=None):
    """Snap in on a key word / reveal at t0, settle back [snap / impact]."""
    if t < t0 or t > t0 + d + 0.25: return frame
    a = t - t0; z = 1 + amt * (ease(a / 0.08) if a < 0.08 else max(0, 1 - ease((a - 0.08) / d)) )
    return _scale_about(frame, z, cx, cy)

def hold_zoom(frame, t, t0, amt=0.15, d=0.25, cx=None, cy=None):
    """Push in and STAY zoomed (cut-in to a detail) [whoosh]."""
    if t < t0: return frame
    return _scale_about(frame, 1 + amt * ease(min(1, (t - t0) / d)), cx, cy)

def ken_burns(frame, t, dur, z0=1.0, z1=1.08, cx=None, cy=None):
    """Slow push for calm / long shots so no frame is ever static."""
    return _scale_about(frame, z0 + (z1 - z0) * min(1, max(0, t / max(dur, 0.01))), cx, cy)

def shake(frame, t, t0, amp=14, d=0.3, seed=1):
    """Camera shake on an impact / fail [thud / impact]."""
    if t < t0 or t > t0 + d: return frame
    k = 1 - (t - t0) / d; r = np.random.default_rng(int(t * 1000) + seed)
    return _scale_about(frame, 1.03, dx=r.uniform(-amp, amp) * k, dy=r.uniform(-amp, amp) * k)

def whip(frame, t, d=0.22, direction=1):
    """Whip-pan into a new scene: motion blur + slide, use at t=0 of a scene [whip]."""
    if t >= d: return frame
    k = 1 - ease(t / d); W, H = frame.size
    fr = frame.filter(ImageFilter.BoxBlur(int(30 * k) + 1)) if k > 0.05 else frame
    out = Image.new('RGBA', (W, H), frame.getpixel((2, 2))); out.alpha_composite(fr, (int(direction * W * 0.25 * k), 0))
    return out

def glitch(frame, t, t0, d=0.25, seed=3):
    """RGB split + slice jitter for 'wrong' moments, temptation, phone [glitch]."""
    if t < t0 or t > t0 + d: return frame
    r = np.random.default_rng(int(t * 997) + seed); a = np.array(frame.convert('RGB'))
    o = int(r.integers(8, 22)); a[:, :, 0] = np.roll(a[:, :, 0], o, 1); a[:, :, 2] = np.roll(a[:, :, 2], -o, 1)
    for _ in range(5):
        y = int(r.integers(0, a.shape[0] - 40)); h = int(r.integers(10, 60))
        a[y:y + h] = np.roll(a[y:y + h], int(r.integers(-60, 60)), 1)
    return Image.fromarray(a).convert('RGBA')

def flash(frame, t, t0, d=0.18, color=(255, 255, 255)):
    """White flash cut on a reveal / payoff [impact / ding]."""
    if t < t0 or t > t0 + d: return frame
    fr = frame.copy(); fr.alpha_composite(Image.new('RGBA', frame.size, color + (int(200 * (1 - (t - t0) / d)),))); return fr

def vignette(frame, k=0.55):
    """Dark edges for tense / serious beats."""
    W, H = frame.size
    m = Image.new('L', (W // 8, H // 8), 0); ImageDraw.Draw(m).ellipse([-W // 40, -H // 60, W // 8 + W // 40, H // 8 + H // 60], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(W // 50)).resize((W, H))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * k))); dark.putalpha(Image.eval(m, lambda v: int((255 - v) * k)))
    fr = frame.copy(); fr.alpha_composite(dark); return fr

# ---------- audio ----------
def build_audio(total, starts, sections, sfx, out, bright_from, seed=4, music=1.0, cut_fx=True, sfx_gain=2.0, acts=None, fx_out=None):
    """sfx: {scene_i: [(t_in_scene, kind)]}. kinds: pop click ding thud tick whoosh whip snap impact riser
    glitch swipe type cash heartbeat. Put one on EVERY motion (pop-in, zoom, shake, slide, counter...)."""
    SR = 44100; N = int(total * SR); mus = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(seed)
    mf = lambda m: 440 * 2 ** ((m - 69) / 12)
    def env(n, rel):
        e = np.exp(-np.arange(n) / (SR * rel)); a = min(n, 120); e[:a] *= np.linspace(0, 1, a); return e
    def add(buf, t0, sig, g):
        i = int(t0 * SR)
        if i < 0 or i >= len(buf): return
        j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
    def sine(f, d): tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * tt)
    def noise(d, rel): n = int(d * SR); return rng.uniform(-1, 1, n) * env(n, rel)
    def kick():
        n = int(0.35 * SR); tt = np.arange(n) / SR
        return np.sin(2 * np.pi * (45 + 110 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 7)
    def clap():
        s = noise(0.18, 0.05); return np.convolve(s, [1, -0.6], 'same')
    def hat(): s = noise(0.05, 0.012); return np.diff(np.concatenate([[0], s]))
    dark_prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]   # Am F G Em
    bright_prog = [[53, 57, 60], [55, 59, 62], [57, 60, 64], [60, 64, 67]]  # F G Am C
    bpm = 96; beat = 60 / bpm; bar = beat * 4; t = 0.0; b = 0; end = total - 1.0
    if acts:   # SILENT STORY score (user 10 Dec): drone -> piano -> beat -> swell -> silence, one act at a time
        score_acts(mus, acts, total, SR, rng, mf, env, add, sine, kick, clap, hat)
        end = -1
    while t < end:
        br = t >= bright_from
        ch = (bright_prog if br else dark_prog)[b % 4]
        # pad chord (soft sines with slow attack)
        n = int(bar * SR); tt = np.arange(n) / SR; a = np.minimum(1, tt / 0.4) * np.exp(-tt * 0.4)
        pad = sum(np.sin(2 * np.pi * mf(m) * tt) + 0.3 * np.sin(2 * np.pi * mf(m + 12) * tt) for m in ch)
        add(mus, t, pad * a, 0.05)
        # sub bass on root
        for k, off in enumerate([0, 1.5, 2.5]):
            add(mus, t + off * beat, sine(mf(ch[0] - 24), beat * 0.9) * env(int(beat * 0.9 * SR), 0.35), 0.32)
        for s in range(8):
            tb = t + s * beat / 2
            if s in (0, 3, 4) : add(mus, tb, kick(), 0.55)
            if s in (2, 6): add(mus, tb, clap(), 0.22)
            add(mus, tb, hat(), 0.09 if s % 2 else 0.05)
            if br and s % 2: add(mus, tb + beat / 4, hat(), 0.05)
        t += bar; b += 1
    if end > 0: add(mus, end, sum(sine(mf(m), 1.0) for m in [60, 64, 67]) * env(int(SR), 0.4), 0.05)
    for i, s in enumerate(starts):
        if i and i not in sections and cut_fx:   # soft swish on every plain cut
            n = int(0.18 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 2
            add(fx, s - 0.08, np.convolve(w, np.ones(8) / 8, 'same'), 0.10)
        if i and i in sections:
            n = int(0.3 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 2
            add(fx, s - 0.12, np.convolve(w, np.ones(12) / 12, 'same'), 0.12)
        for t0, kind in sfx.get(i, []):
            a = s + t0
            if kind == 'pop':
                add(fx, a, sine(1400, 0.05) * env(int(0.05 * SR), 0.012), 0.16); add(fx, a, noise(0.01, 0.003), 0.06)
            elif kind == 'click':
                add(fx, a, noise(0.02, 0.004), 0.25)
            elif kind == 'ding':
                add(fx, a, (sine(mf(84), 0.5) + 0.5 * sine(mf(91), 0.5)) * env(int(0.5 * SR), 0.15), 0.1)
            elif kind == 'thud':
                n = int(0.4 * SR); tt = np.arange(n) / SR
                add(fx, a, np.sin(2 * np.pi * (60 * np.exp(-tt * 8) + 30) * tt) * np.exp(-tt * 8), 0.5)
            elif kind == 'tick':
                for k in range(12): add(fx, a + k * 0.07, sine(2200, 0.015) * env(int(0.015 * SR), 0.004), 0.05)
            elif kind == 'whoosh':
                n = int(0.35 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 2
                add(fx, a, np.convolve(w, np.ones(10) / 10, 'same'), 0.16)
            elif kind == 'whip':
                n = int(0.2 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 3
                add(fx, a - 0.05, np.convolve(w, np.ones(5) / 5, 'same'), 0.2)
            elif kind == 'snap':
                add(fx, a, noise(0.03, 0.006), 0.35); add(fx, a, sine(180, 0.08) * env(int(0.08 * SR), 0.02), 0.3)
            elif kind == 'impact':
                add(fx, a, kick(), 0.9); add(fx, a, noise(0.6, 0.18), 0.12)
            elif kind == 'riser':   # put it ~1 s BEFORE a reveal
                n = int(1.0 * SR); tt = np.arange(n) / SR
                r_ = rng.uniform(-1, 1, n) * (tt / 1.0) ** 2; r_ = np.convolve(r_, np.ones(6) / 6, 'same')
                add(fx, a, r_ + 0.3 * np.sin(2 * np.pi * (200 + 900 * tt ** 2) * tt) * (tt / 1.0) ** 2, 0.12)
            elif kind == 'glitch':
                for k in range(6): add(fx, a + k * 0.035, sine(rng.uniform(300, 2500), 0.03) * env(int(0.03 * SR), 0.01), 0.12)
                add(fx, a, noise(0.2, 0.05), 0.08)
            elif kind == 'swipe':
                n = int(0.12 * SR); w = rng.uniform(-1, 1, n) * np.linspace(1, 0, n); add(fx, a, np.diff(np.concatenate([[0], w])), 0.15)
            elif kind == 'type':
                for k in range(10): add(fx, a + k * 0.06 + rng.uniform(0, 0.02), noise(0.015, 0.003), 0.15)
            elif kind == 'cash':
                add(fx, a, (sine(mf(88), 0.4) + sine(mf(93), 0.4)) * env(int(0.4 * SR), 0.12), 0.08); add(fx, a, noise(0.05, 0.01), 0.1)
            elif kind == 'door':      # latch click + low thud (door closing)
                add(fx, a, noise(0.02, 0.004), 0.3); add(fx, a + 0.03, kick(), 0.45); add(fx, a + 0.03, noise(0.25, 0.06), 0.05)
            elif kind == 'steps':     # 4 soft footsteps
                for k in range(4):
                    n = int(0.12 * SR); tt = np.arange(n) / SR
                    add(fx, a + k * 0.42, np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 40) + 0.3 * rng.uniform(-1, 1, n) * np.exp(-tt * 60), 0.22)
            elif kind == 'clink':     # glass
                add(fx, a, (sine(2900, 0.6) + 0.6 * sine(4100, 0.6) + 0.3 * sine(5300, 0.6)) * env(int(0.6 * SR), 0.12), 0.05)
            elif kind == 'notif':     # soft phone chime
                add(fx, a, sine(mf(88), 0.25) * env(int(0.25 * SR), 0.08), 0.09); add(fx, a + 0.13, sine(mf(93), 0.35) * env(int(0.35 * SR), 0.1), 0.09)
            elif kind == 'clock':     # wall clock, 4 slow ticks
                for k in range(4): add(fx, a + k * 1.0, (noise(0.012, 0.003) + sine(3200, 0.012) * 0.5), 0.12 if k % 2 == 0 else 0.08)
            elif kind == 'heartbeat':
                for k in (0, 0.22): add(fx, a + k, kick(), 0.5 if not k else 0.35)
            elif kind == 'alarm':     # digital phone alarm: 3 bursts of 4 fast beeps (~2.2 s)
                for g_ in range(3):
                    for k in range(4):
                        bb = sine(2000, 0.07) + 0.4 * sine(4000, 0.07)
                        add(fx, a + g_ * 0.75 + k * 0.11, bb * env(len(bb), 0.05), 0.16)
            elif kind == 'alarm_m':   # the same alarm, muffled under a pillow
                for g_ in range(3):
                    for k in range(4):
                        bb = sine(700, 0.07) + 0.3 * sine(1400, 0.07)
                        add(fx, a + g_ * 0.75 + k * 0.11, bb * env(len(bb), 0.05), 0.1)
            elif kind == 'rustle':    # blanket / sheets
                n_ = noise(0.6, 0.25); add(fx, a, np.convolve(n_, np.ones(25) / 25, 'same'), 0.5)
    mus *= music; fx *= sfx_gain   # sfx_gain 2.0 = +6 dB (user, 8 Dec: SFX still too quiet)
    import wave
    if fx_out:   # user 14 Dec: SFX on their own track, never ducked under the voice (mix.sh 6th arg)
        f = int(0.5 * SR); mus[-f:] *= np.linspace(1, 0, f)
        for buf, path in ((mus, out), (fx, fx_out)):
            m = np.tanh(buf * 1.2) * 0.8
            with wave.open(path, 'w') as wf:
                wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((m * 32767).astype(np.int16).tobytes())
        return
    mix = mus + fx
    f = int(0.5 * SR); mix[-f:] *= np.linspace(1, 0, f)
    mix = np.tanh(mix * 1.2) * 0.8
    import wave
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())

def score_acts(mus, acts, total, SR, rng, mf, env, add, sine, kick, clap, hat):
    """acts: [(time, kind)] kinds drone | piano | beat | swell | silence. Each act lasts until the next one."""
    acts = sorted(acts) + [(total - 0.3, 'end')]
    def piano(m, d=1.6):
        n = int(d * SR); tt = np.arange(n) / SR; f = mf(m)
        return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 2.2) * np.minimum(1, tt / 0.004)
    def fade_seg(t0, t1, sig_fn):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        x = sig_fn(n); f = min(n // 2, int(0.25 * SR))
        if f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        add(mus, t0, x, 1.0)
    for (t0, kind), (t1, _) in zip(acts, acts[1:]):
        if kind == 'drone':   # low A + E, slow swell, air
            def sig(n):
                tt = np.arange(n) / SR; lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.15 * tt)
                x = (np.sin(2 * np.pi * mf(33) * tt) + 0.6 * np.sin(2 * np.pi * mf(40) * tt) + 0.25 * np.sin(2 * np.pi * mf(45) * tt * 1.002)) * lfo
                air = np.convolve(rng.uniform(-1, 1, n), np.ones(40) / 40, 'same') * 0.6
                return (x * 0.11 + air * 0.05)
            fade_seg(t0, t1, sig)
        elif kind in ('piano', 'swell'):
            bright = kind == 'swell'
            prog = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]] if bright else [[57, 60, 64], [53, 57, 60], [52, 55, 59], [57, 60, 64]]
            beat = 60 / (66 if not bright else 72); t = t0; i = 0
            def pad(n, ch=None):
                tt = np.arange(n) / SR; g = np.minimum(1, tt / 1.5) * (0.5 + 0.5 * np.minimum(1, tt / max(1, (t1 - t0))) if bright else 1)
                return sum(np.sin(2 * np.pi * mf(m) * tt) for m in [45, 52, 57, 60, 64]) * g * (0.06 if bright else 0.04)
            fade_seg(t0, t1, pad)
            while t < t1 - 0.4:
                ch = prog[(i // 4) % 4]; m = ch[[0, 1, 2, 1][i % 4]] + 12
                add(mus, t, piano(m), 0.13 if not bright else 0.11)
                if i % 4 == 0: add(mus, t, piano(ch[0] - 12, 2.5), 0.13)
                if bright and i % 2 == 0: add(mus, t + beat / 2, piano(ch[2] + 12, 1.0), 0.06)
                t += beat; i += 1
        elif kind == 'playful':   # light comedy: pizzicato bass + plucks, C major, 112 bpm
            bpm = 112; beat = 60 / bpm; t = t0; i = 0
            prog = [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]
            def pluck(m, d=0.3):
                n = int(d * SR); tt = np.arange(n) / SR; f = mf(m)
                return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 14)
            while t < t1 - 0.1:
                ch = prog[(i // 8) % 4]
                if i % 2 == 0: add(mus, t, pluck(ch[0] - 12, 0.4), 0.3)
                if i % 8 in (1, 3, 4, 6): add(mus, t, pluck(ch[[1, 2, 1, 2][(i % 8) // 2]] + 24), 0.11)
                if i % 8 == 7: add(mus, t, pluck(ch[2] + 26), 0.08)
                t += beat / 2; i += 1
        elif kind == 'beat':
            bpm = 92; beat = 60 / bpm; bar = beat * 4; t = t0; b = 0
            prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
            while t < t1 - 0.05:
                ch = prog[b % 4]; n = int(bar * SR); tt = np.arange(n) / SR; a = np.minimum(1, tt / 0.3) * np.exp(-tt * 0.4)
                add(mus, t, sum(np.sin(2 * np.pi * mf(m) * tt) for m in ch) * a, 0.04)
                for k, off in enumerate([0, 1.5, 2.5]):
                    add(mus, t + off * beat, sine(mf(ch[0] - 24), beat * 0.9) * env(int(beat * 0.9 * SR), 0.35), 0.3)
                for s8 in range(8):
                    tb = t + s8 * beat / 2
                    if tb >= t1: break
                    if s8 in (0, 3, 4): add(mus, tb, kick(), 0.5)
                    if s8 in (2, 6): add(mus, tb, clap(), 0.2)
                    add(mus, tb, hat(), 0.08 if s8 % 2 else 0.045)
                t += bar; b += 1
        # 'silence' / 'end': nothing

# ---------- the user's own channel (assets/profile.png, same on Instagram and YouTube) ----------
CHANNEL_NAME, CHANNEL_HANDLE = "Voidmind_SRD", "@voidmind_srd"

@functools.lru_cache(None)
def avatar(size=160):
    import os
    im = Image.open(os.path.join(os.path.dirname(__file__), '..', 'assets', 'profile.png')).convert('RGBA')
    im = im.resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS))
    ring = Image.new('RGBA', (size + 8, size + 8), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([0, 0, size + 7, size + 7], fill=(70, 71, 80, 255))
    ring.alpha_composite(im, (4, 4))
    return ring

def channel_card(sub, following=False, dark=True):
    """Follow card with the real channel: avatar, name, handle line, Follow/Following button."""
    c = Card(820, 330, dark)
    c.paste(avatar(160), 36, 36)
    c.text(240, 62, CHANNEL_NAME, 'b', 48); c.text(240, 126, f"{CHANNEL_HANDLE}  ·  {sub}", 'r', 30, fill=MUTED_D)
    c.rect(40, 230, 780, 300, (40, 41, 48) if following else BLUE, r=35)
    c.text(410, 265, "Following" if following else "Follow", 'b', 36, fill=WHITE, anchor='mm')
    return c.im
