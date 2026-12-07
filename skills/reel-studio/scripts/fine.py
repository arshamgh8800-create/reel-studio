"""Finer-pixel renderer: keeps the 180x320 layout but draws on a 360x640 canvas,
with smoothed (EPX) glyphs and sprites so the visible pixels are half the size."""
import numpy as np
from PIL import Image, ImageDraw
import pixel, habits, story

K = 2
FW, FH = 180 * K, 320 * K

class FCanvas:
    def __init__(self, bg=(0, 0, 0)):
        self.im = Image.new('RGB', (FW, FH), bg)
        self.d = ImageDraw.Draw(self.im)
        self.px = self.im.load()
    def p(self, x, y, c):
        X, Y = int(round(x)) * K, int(round(y)) * K
        if 0 <= X < FW - 1 and 0 <= Y < FH - 1:
            self.px[X, Y] = c; self.px[X + 1, Y] = c; self.px[X, Y + 1] = c; self.px[X + 1, Y + 1] = c
    def fp(self, X, Y, c):
        if 0 <= X < FW and 0 <= Y < FH:
            self.px[int(X), int(Y)] = c
    def rect(self, x0, y0, x1, y1, c):
        if x1 < x0 or y1 < y0 or c is None:
            return
        self.d.rectangle([int(x0) * K, int(y0) * K, int(x1) * K + K - 1, int(y1) * K + K - 1], fill=c)

def epx(a):
    """Scale2x on a 2D integer array."""
    P = a
    A = np.pad(a, 1, mode='edge')
    up, down = A[:-2, 1:-1], A[2:, 1:-1]
    left, right = A[1:-1, :-2], A[1:-1, 2:]
    o = np.repeat(np.repeat(P, 2, 0), 2, 1)
    c1 = (left == up) & (left != down) & (up != right)
    c2 = (up == right) & (up != left) & (right != down)
    c3 = (down == left) & (down != right) & (left != up)
    c4 = (right == down) & (right != up) & (down != left)
    o[0::2, 0::2] = np.where(c1, up, P)
    o[0::2, 1::2] = np.where(c2, right, P)
    o[1::2, 0::2] = np.where(c3, left, P)
    o[1::2, 1::2] = np.where(c4, down, P)
    return o

def smooth_to(arr, w, h):
    a = arr
    while a.shape[1] < w or a.shape[0] < h:
        a = epx(a)
    img = Image.fromarray(a.astype(np.uint8))
    return np.array(img.resize((w, h), Image.NEAREST))

_glyph = {}
from PIL import ImageFont
_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def glyph_mask(ch, sc):
    k = (ch, sc)
    if k not in _glyph:
        cw, chh = 6 * sc * K, 7 * sc * K
        size = int(round(chh / 0.73))
        f = ImageFont.truetype(_MONO, size)
        m = Image.new('L', (cw + 4, chh + 8), 0)
        d = ImageDraw.Draw(m); d.fontmode = '1'
        bb = d.textbbox((0, 0), 'H', font=f)
        gb = d.textbbox((0, 0), ch, font=f)
        gw = gb[2] - gb[0]
        d.text(((cw - gw) // 2 - gb[0] - sc, -bb[1]), ch, font=f, fill=255)
        _glyph[k] = m
    return _glyph[k]

def ftext(cv, s, y, sc, c, x=None, shadow=True):
    if x is None:
        x = (pixel.CW - pixel.text_w(s, sc)) // 2
    off = max(2, sc + 1)
    for i, ch in enumerate(s):
        if ch == ' ':
            continue
        m = glyph_mask(ch, sc)
        X, Y = int((x + i * 6 * sc) * K), int(y * K)
        if shadow:
            cv.im.paste((0, 0, 0), (X + off, Y + off), m)
        cv.im.paste(c, (X, Y), m)

_spr = {}
def fhero(target, x, y, frame='idle', blink=False):
    if isinstance(target, pixel.View):
        cv, s = target.cv, target.sc
    else:
        cv, s = target, 1
    key = (frame, blink, s)
    if key not in _spr:
        rows = pixel.HEAD[:] + pixel.BODY + pixel.LEGS[frame]
        if blink:
            rows[2] = ".sssss."
        cols = {'.': 0}
        pal = [(0, 0, 0)]
        for r in rows:
            for ch in r:
                if ch not in cols:
                    cols[ch] = len(pal); pal.append(pixel.SPR[ch])
        a = np.array([[cols[ch] for ch in r] for r in rows])
        n = len(rows)
        m = smooth_to(a, 7 * s * K, n * s * K)
        rgb = np.zeros(m.shape + (3,), np.uint8)
        for i, col in enumerate(pal):
            rgb[m == i] = col
        _spr[key] = (Image.fromarray(rgb, 'RGB'), Image.fromarray(((m > 0) * 255).astype(np.uint8), 'L'), n)
    img, mask, n = _spr[key]
    X = int((x - 3 * s) * K); Y = int((y - (n - 1) * s) * K)
    cv.im.paste(img, (X, Y), mask)

def install(*mods):
    for m in (pixel, habits, story) + mods:
        if hasattr(m, 'Canvas'): m.Canvas = FCanvas
        if hasattr(m, 'text'): m.text = ftext
        if hasattr(m, 'hero'): m.hero = fhero
