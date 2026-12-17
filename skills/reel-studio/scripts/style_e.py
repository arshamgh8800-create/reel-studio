#!/usr/bin/env python3
"""style_e.py - STYLE E episode engine (user 16 Dec: the ONLY look). All drawn in code, 0 credits (voices aside).
Cap Dee (cast5, limbs in face colour, pink phone in one hand) in dark minimal rooms, the red-glow shadow,
his REAL clips in frosted glass windows (rule 6.3), book cards, notebook pages, DAY n / 66 HUD, letterbox, grain.

  python3 style_e.py EPISODE.py WORK [still t ...]      EPISODE.py defines SHOTS, VO, SFX, TOT (see episodes/ep1_e.py)
  -> WORK/<name>_v.mp4 (1920x1080 / 1080x1920, 24 fps, crf 21 max 8 Mb/s: user 17 Dec 'all videos 1K, small file'), WORK/<name>_mix.wav, WORK/<name>.mp4 (final), WORK/<name>_words.json
Clips are read from WORK/sm/<key>.mp4 (footage engine output scaled to 1280 px), voices from WORK/vo/<line>.wav.
"""
import os, sys, json, math, subprocess, wave, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cast5
cast5.LEG_FILL = 'skin'
cast5.POSES['bedphone'] = dict(cast5.POSES['sitphone'], chair=False)
cast5.POSES['bedsit'] = dict(cast5.POSES['sit'], chair=False)

VERT = bool(os.environ.get('STYLE_E_VERT'))          # 9:16 Short canvas (user 16 Dec: startone), no letterbox, own backgrounds
W, H, FPS, LB = (1080, 1920, 24, 0) if VERT else (1920, 1080, 24, 96)
FLOOR = 1560 if VERT else 905
FONT = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
HAND = os.path.join(HERE, '..', 'assets', 'fonts', 'PatrickHand-Regular.ttf')
YY, XX = np.mgrid[0:H, 0:W]
VIG = (1 - np.clip(np.hypot((XX - W / 2) / (W * 0.62), (YY - H / 2) / (H * 0.62)) - 0.45, 0, 1)[..., None] * 0.9).astype(np.float32)
_rng = np.random.default_rng(3); GRAIN = [cv2.resize(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]


def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def P(*xy): return tuple(int(round(v)) for v in xy)
def font(w, s): return ImageFont.truetype(FONT % w, s)
def hand(s): return ImageFont.truetype(HAND, s)


# ---------------- rooms (BGR float, cached) ----------------
def _base(tint=(1.0, 1.0, 1.08), lvl=14, cx=980):
    g = np.clip(1 - np.hypot((XX - cx) / 1300, (YY - 420) / 900), 0, 1)
    bg = ((lvl + 18 * g)[..., None] * np.array(tint)).astype(np.float32)
    cv2.line(bg, (0, FLOOR), (W, FLOOR), (40, 40, 44), 3)
    return bg

def _window(bg, x, y, w, h, col, beam=True):
    cv2.rectangle(bg, (x, y), (x + w, y + h), (46, 40, 34), -1); cv2.rectangle(bg, (x + 16, y + 16), (x + w - 16, y + h - 16), col, -1)
    cv2.line(bg, (x + w // 2, y + 16), (x + w // 2, y + h - 16), (40, 36, 32), 8); cv2.line(bg, (x + 16, y + h // 2), (x + w - 16, y + h // 2), (40, 36, 32), 8)
    if beam:
        b = np.zeros((H, W), np.float32); cv2.fillPoly(b, [np.array([[x + 16, y + 16], [x + w - 16, y + 16], [x + w - 200, FLOOR], [x - 380, FLOOR]])], 1)
        bg += cv2.GaussianBlur(b, (0, 0), 40)[..., None] * (np.array(col, np.float32) * 0.45)

def room_bed(night=False):
    bg = _base((1.1, 1.0, 0.95) if night else (1.0, 1.0, 1.08), 9 if night else 14)
    _window(bg, 1270, 250, 290, 310, (60, 34, 22) if night else (70, 58, 46))
    bed = np.array([[250, 790], [1000, 790], [1000, FLOOR], [250, FLOOR]]); cv2.fillPoly(bg, [bed], (30, 30, 34))
    cv2.rectangle(bg, (250, 745), (1000, 795), (44, 44, 50), -1); cv2.line(bg, (250, 745), (1000, 745), (70, 70, 78), 3, cv2.LINE_AA)
    cv2.rectangle(bg, (210, 600), (260, FLOOR), (26, 26, 30), -1)
    cv2.ellipse(bg, (340, 728), (85, 30), -6, 0, 360, (58, 58, 64), -1, cv2.LINE_AA)
    return bg

def room_desk(evening=False):
    bg = _base((1.08, 1.0, 0.98) if evening else (1.0, 1.0, 1.06), 13)
    _window(bg, 180, 230, 260, 300, (50, 52, 80) if evening else (78, 64, 50))
    cv2.rectangle(bg, (760, 700), (1560, 726), (52, 52, 58), -1); cv2.line(bg, (760, 700), (1560, 700), (84, 84, 92), 3, cv2.LINE_AA)  # desk top
    for x in (790, 1520): cv2.rectangle(bg, (x, 726), (x + 22, FLOOR), (34, 34, 38), -1)
    cv2.rectangle(bg, (1020, 430), (1400, 650), (30, 30, 34), -1); cv2.rectangle(bg, (1032, 442), (1388, 638), (58, 52, 46), -1)      # monitor
    cv2.rectangle(bg, (1196, 650), (1224, 700), (30, 30, 34), -1)
    cv2.line(bg, (1480, 700), (1480, 560), (40, 40, 46), 6); cv2.ellipse(bg, (1500, 552), (46, 18), 20, 0, 360, (46, 46, 52), -1, cv2.LINE_AA)  # lamp
    lamp = np.zeros((H, W), np.float32); cv2.circle(lamp, (1490, 640), 160, 1, -1)
    bg += cv2.GaussianBlur(lamp, (0, 0), 70)[..., None] * np.array([40, 70, 95], np.float32) * 0.5
    return bg

def room_hall():
    bg = _base((1.0, 1.0, 1.05), 13)
    cv2.rectangle(bg, (1350, 300), (1560, FLOOR), (30, 30, 34), -1); cv2.rectangle(bg, (1366, 316), (1544, FLOOR), (22, 22, 26), -1)   # door
    cv2.circle(bg, (1520, 620), 8, (60, 60, 66), -1, cv2.LINE_AA)
    cv2.rectangle(bg, (160, 690), (520, 710), (48, 48, 54), -1); cv2.rectangle(bg, (180, 710), (500, FLOOR), (36, 36, 40), -1)      # washing machine spot
    return bg

def room_dark(lvl=10):
    return _base((1.0, 1.0, 1.06), lvl)


# ---------------- DAY / MORNING light (user 17 Dec: day = a BRIGHT room, morning = the sun visible in Dee's window) ----------------
WINDOWS = {'bed': (1270, 250, 290, 310), 'desk': (180, 230, 260, 300)}

def daylight(bg, room, morning=False):
    """relight a saved room: bright warm walls + furniture, sky in the window, the sun in it (low + orange in the morning)"""
    tint = np.array([0.86, 0.97, 1.12], np.float32) if morning else np.array([0.97, 1.0, 1.05], np.float32)
    out = (52 + bg * 2.7) * tint
    if room in WINDOWS:
        x, y, w, h = WINDOWS[room]; gx0, gy0, gx1, gy1 = x + 16, y + 16, x + w - 16, y + h - 16
        sky = np.zeros((gy1 - gy0, gx1 - gx0, 3), np.float32); t = np.linspace(0, 1, gy1 - gy0)[:, None]
        top, bot = (np.array([235, 200, 150.]), np.array([150, 205, 250.])) if morning else (np.array([245, 205, 140.]), np.array([250, 225, 190.]))
        sky[:] = (top * (1 - t) + bot * t)[:, None, :].reshape(-1, 1, 3) if False else (top * (1 - t) + bot * t)[:, None, :]
        out[gy0:gy1, gx0:gx1] = sky
        sx, sy = (gx0 + int((gx1 - gx0) * 0.62), gy0 + int((gy1 - gy0) * 0.70)) if morning else (gx0 + int((gx1 - gx0) * 0.35), gy0 + int((gy1 - gy0) * 0.28))
        glow = np.zeros((H, W), np.float32); cv2.circle(glow, (sx, sy), 70, 1, -1)
        g = cv2.GaussianBlur(glow, (0, 0), 30); g[:gy0] = 0; g[gy1:] = 0; g[:, :gx0] = 0; g[:, gx1:] = 0
        sun = np.array([120, 200, 255.]) if morning else np.array([200, 245, 255.])
        out += g[..., None] * sun * 0.9
        cv2.circle(out, (sx, sy), 38, tuple(float(v) for v in (np.array([150, 225, 255.]) if morning else np.array([225, 252, 255.]))), -1, cv2.LINE_AA)
        bars = (46 * 2.7 + 52) * 0.8
        cv2.line(out, (x + w // 2, gy0), (x + w // 2, gy1), (bars, bars * 0.95, bars * 0.9), 8); cv2.line(out, (gx0, y + h // 2), (gx1, y + h // 2), (bars, bars * 0.95, bars * 0.9), 8)
        b = np.zeros((H, W), np.float32); cv2.fillPoly(b, [np.array([[gx0, gy0], [gx1, gy0], [gx1 + 260, FLOOR], [gx0 - 260, FLOOR]])], 1)
        out += cv2.GaussianBlur(b, (0, 0), 45)[..., None] * (np.array([90, 170, 240.]) if morning else np.array([120, 160, 170.])) * 0.35
    return np.clip(out, 0, 245).astype(np.float32)

ROOMS = {}
def bg_of(name):
    if name not in ROOMS:
        ROOMS[name] = {'bed': room_bed, 'bednight': lambda: room_bed(True), 'desk': room_desk, 'deskeve': lambda: room_desk(True),
                       'hall': room_hall, 'dark': room_dark,
                       'bedday': lambda: daylight(room_bed(), 'bed'), 'bedmorning': lambda: daylight(room_bed(), 'bed', True),
                       'deskday': lambda: daylight(room_desk(), 'desk'), 'deskmorning': lambda: daylight(room_desk(), 'desk', True),
                       'hallday': lambda: daylight(room_hall(), 'hall')}[name]()
    return ROOMS[name]


# ---------------- clock (drawn per frame) ----------------
def clock(fr, cx, cy, r, hh, mm):
    cv2.circle(fr, (cx, cy), r, (50, 50, 56), 5, cv2.LINE_AA)
    for i in range(12):
        a = i / 12 * 2 * math.pi; cv2.line(fr, P(cx + math.sin(a) * r * 0.78, cy - math.cos(a) * r * 0.78), P(cx + math.sin(a) * r * 0.9, cy - math.cos(a) * r * 0.9), (70, 70, 78), 2, cv2.LINE_AA)
    am = mm / 60 * 2 * math.pi; ah = (hh % 12 + mm / 60) / 12 * 2 * math.pi
    cv2.line(fr, (cx, cy), P(cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5), (150, 150, 160), 5, cv2.LINE_AA)
    cv2.line(fr, (cx, cy), P(cx + math.sin(am) * r * 0.75, cy - math.cos(am) * r * 0.75), (190, 190, 200), 3, cv2.LINE_AA)


# ---------------- Dee ----------------
_FIG = {}
def fig(pose, mood, sc):
    k = (pose, mood, round(sc, 3))
    if k not in _FIG:
        im = cast5.figure('dee', pose, mood=mood)
        if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32)
        _FIG[k] = np.dstack([a[..., 2::-1] * a[..., 3:4] / 255, a[..., 3:4] / 255])
    return _FIG[k]

def dee(fr, t, pose='idle', mood='idle', x=960, feet=FLOOR, sc=1.0, breathe=True, light=None, flip=False):
    """x = centre of the figure, feet = y of the feet. light = (dx, dy) of the pink phone light from the figure centre."""
    f = fig(pose, mood, sc); h, w = f.shape[:2]
    if flip: f = f[:, ::-1]
    br = 1 + (0.008 * math.sin(2 * math.pi * t / 3.6) if breathe else 0)
    x0, y0 = x - w / 2, feet - 830 * sc
    M = np.float32([[1, 0, x0], [0, br, y0 + 830 * sc * (1 - br)]])
    o = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR)
    fr[:] = fr * (1 - o[..., 3:4]) + o[..., :3]
    if light:
        g = np.zeros((H, W), np.float32); cv2.circle(g, P(x + light[0] * sc, feet - 830 * sc + light[1] * sc), int(150 * sc), 1, -1)
        g = cv2.GaussianBlur(g, (0, 0), 60 * sc)[..., None]
        fr[:] = np.minimum(255, fr + g * (0.3 + 0.08 * math.sin(t * 7)) * np.array([180, 105, 255], np.float32) * (o[..., 3:4] * 0.7 + 0.3))


# ---------------- the shadow ----------------
def shadow(fr, t, cx, base, size, eyes=1.0, src=None, rise=1.0, alpha=1.0):
    """size 0..1.2 (height ~ 600 px at 1). base = y of its bottom. src = (x, y) it rises from (smoke ribbon) while rise < 1."""
    if size <= 0.02 or alpha <= 0: return
    bh = 290 * size; bw = 150 * size; hr = 82 * size
    by = base - bh; hy = by - bh * 0.62 - hr * 0.2
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, P(cx, by), P(bw, bh), 0, 0, 360, 255, -1, cv2.LINE_AA); cv2.circle(m, P(cx, hy), int(hr), 255, -1, cv2.LINE_AA)
    if src and rise < 0.99:
        for i in range(7):
            f = (t * 0.5 + i / 7) % 1
            cv2.circle(m, P(src[0] + 30 * math.sin(i * 2 + t * 2) + (cx - src[0]) * f, src[1] - (src[1] - by) * f), int(22 * (1 - f) + 8), 255, -1, cv2.LINE_AA)
    nz = cv2.resize(np.random.default_rng(int(t * 10)).normal(0, 1, (27, 48)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 30
    m = ((cv2.GaussianBlur(m, (0, 0), 5).astype(np.float32) + nz) > 128).astype(np.float32)
    glow = cv2.GaussianBlur(m, (0, 0), 26)[..., None]
    fr[:] = np.minimum(255, fr + glow * np.array([25, 25, 210], np.float32) * 0.9 * alpha)
    a = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] * alpha; fr[:] = fr * (1 - a) + np.array([5, 5, 7], np.float32) * a
    if eyes > 0:
        ey = np.zeros((H, W), np.float32)
        for sx in (-1, 1): cv2.ellipse(ey, P(cx + sx * hr * 0.38, hy + 2), (max(1, int(hr * 0.26)), max(1, int(hr * 0.07 * eyes))), -12 * sx, 0, 360, 1, -1, cv2.LINE_AA)
        ey *= alpha
        fr[:] = np.minimum(255, fr + cv2.GaussianBlur(ey, (0, 0), 9)[..., None] * np.array([40, 40, 255], np.float32) * 1.6)
        fr[:] = fr * (1 - ey[..., None]) + np.array([80, 90, 255], np.float32) * ey[..., None]


# ---------------- text / cards ----------------
_TXT = {}
def text_img(s, size=48, weight='Bold', col=(245, 245, 245), handw=False, maxw=None, spacing=10, align='center'):
    k = (s, size, weight, col, handw, maxw, align)
    if k in _TXT: return _TXT[k]
    f = hand(size) if handw else font(weight, size)
    lines = []
    for para in s.split('\n'):
        if not maxw: lines.append(para); continue
        cur = ''
        for w_ in para.split(' '):
            tr = (cur + ' ' + w_).strip()
            if f.getlength(tr) > maxw and cur: lines.append(cur); cur = w_
            else: cur = tr
        lines.append(cur)
    lh = int(size * 1.25) + spacing; tw = int(max(f.getlength(l) for l in lines)) + 8
    im = Image.new('RGBA', (tw, lh * len(lines) + 8)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (tw - f.getlength(l)) / 2 if align == 'center' else 0
        d.text((x, i * lh), l, font=f, fill=tuple(col) + (255,))
    a = np.asarray(im).astype(np.float32); _TXT[k] = np.dstack([a[..., 2::-1], a[..., 3:4] / 255]); return _TXT[k]

def paste(fr, img, cx, cy, alpha=1.0, anchor='c', reveal=1.0):
    """img = BGR + alpha(0..1) float; reveal < 1 shows only the left part (handwriting)."""
    if alpha <= 0: return
    h, w = img.shape[:2]; x = int(cx - w / 2) if anchor == 'c' else int(cx); y = int(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sub = img[y0 - y:y1 - y, x0 - x:x1 - x]; a = sub[..., 3:4] * alpha
    if reveal < 1:
        cut = int((x0 - x) + 0); xs = np.arange(x0 - x, x1 - x)[None, :, None]; a = a * (xs < w * reveal)
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - a) + sub[..., :3] * a

def text(fr, s, cx, cy, size=48, alpha=1.0, **kw):
    paste(fr, text_img(s, size, **kw), cx, cy, alpha)

def rrect(fr, x0, y0, x1, y1, col, r=26, alpha=1.0):
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    cv2.rectangle(m, (r, 0), (x1 - x0 - r, y1 - y0), 1, -1); cv2.rectangle(m, (0, r), (x1 - x0, y1 - y0 - r), 1, -1)
    for cx_, cy_ in ((r, r), (x1 - x0 - r, r), (r, y1 - y0 - r), (x1 - x0 - r, y1 - y0 - r)): cv2.circle(m, (cx_, cy_), r, 1, -1, cv2.LINE_AA)
    a = m[..., None] * alpha; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    a = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    fr[Y0:Y1, X0:X1] = fr[Y0:Y1, X0:X1] * (1 - a) + np.array(col, np.float32) * a

def page(fr, cx, cy, w, h, alpha=1.0, col=(200, 228, 240)):
    """cream paper page (BGR) with soft shadow + faint lines"""
    rrect(fr, int(cx - w / 2) + 14, int(cy - h / 2) + 18, int(cx + w / 2) + 14, int(cy + h / 2) + 18, (4, 4, 6), 18, 0.6 * alpha)
    rrect(fr, int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2), col, 18, alpha)

def chapter(fr, t, t0, title, sub=None):
    k = seg(t, t0, t0 + 0.35) * (1 - seg(t, t0 + 1.6, t0 + 1.9))
    fr *= 1 - 0.55 * k
    text(fr, title, W / 2, H / 2 - (24 if sub else 0) + 20 * (1 - k), 78, k, weight='ExtraBold')
    if sub: text(fr, sub, W / 2, H / 2 + 60, 34, k, weight='SemiBold', col=(150, 150, 160))


# ---------------- glass window with a real clip ----------------
class Clips:
    def __init__(self, d): self.d = d; self.cap = {}; self.last = {}
    def frame(self, key, ct):
        if key.endswith(('.jpeg', '.jpg', '.png')):
            if key not in self.last: self.last[key] = cv2.imread(os.path.join(self.d, key)).astype(np.float32)
            return self.last[key]
        c = self.cap.get(key)
        want = int(ct * 30)
        if c is None or c[1] > want:
            cap = cv2.VideoCapture(os.path.join(self.d, key + '.mp4')); c = [cap, 0]; self.cap[key] = c
        im = self.last.get(key)
        while c[1] <= want:
            ok, f = c[0].read()
            if not ok: break
            im = f; c[1] += 1
        if im is not None: self.last[key] = im
        return self.last[key].astype(np.float32)

def glass(fr, img, label, cx, cy, w, alpha=1.0, push=1.0):
    h0, w0 = img.shape[:2]; h = int(w * h0 / w0)
    if push != 1:
        cw, ch = int(w0 / push), int(h0 / push); x = (w0 - cw) // 2; y = (h0 - ch) // 2; img = img[y:y + ch, x:x + cw]
    im = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    rrect(fr, x0 - 22 + 16, y0 - 22 + 22, x0 + w + 22 + 16, y0 + h + 22 + 22, (3, 3, 5), 34, 0.55 * alpha)
    rrect(fr, x0 - 14, y0 - 14, x0 + w + 14, y0 + h + 14, (235, 235, 240), 30, 0.30 * alpha)    # frosted rim
    m = np.zeros((h, w), np.float32); r = 20
    cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for p_ in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, p_, r, 1, -1, cv2.LINE_AA)
    a = m[..., None] * alpha
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + w), min(H, y0 + h)
    fr[Y0:Y1, X0:X1] = fr[Y0:Y1, X0:X1] * (1 - a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]) + im[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    if label:
        lab = text_img(label, 26, 'SemiBold', (240, 240, 240)); lw = lab.shape[1] + 70
        rrect(fr, x0 + 20, y0 + 20, x0 + 20 + lw, y0 + 70, (18, 14, 14), 25, 0.85 * alpha)
        cv2.circle(fr, (x0 + 48, y0 + 45), 9, (60, 60, 235), -1, cv2.LINE_AA)
        paste(fr, lab, x0 + 66, y0 + 45, alpha, anchor='l')


# ---------------- bubbles ("what if") ----------------
def bubbles(fr, t, cx, cy, n, grow=1.0, popped=0.0, alpha=1.0):
    for i in range(n):
        if popped > (i + 1) / n - 1e-6: continue
        a = i * 2.39 + t * 0.25; r = 170 + 40 * (i % 3)          # always ABOVE / beside the head, never over the face
        x = cx + math.cos(a) * r * 1.35; y = max(LB + 70, cy - 150 - abs(math.sin(a)) * r * 0.45 - 14 * math.sin(t * 1.3 + i))
        s = int((42 + 10 * (i % 2)) * grow)
        if s < 4: continue
        cv2.circle(fr, P(x, y), s + 6, (20, 20, 70), -1, cv2.LINE_AA); cv2.circle(fr, P(x, y), s, (40, 40, 150), -1, cv2.LINE_AA)
        text(fr, 'WHAT IF?', x, y, max(12, int(s * 0.42)), alpha * min(1, grow), weight='Bold', col=(235, 235, 255))


# ---------------- HUD + finishing ----------------
def hud(fr, day, extra=None):
    text(fr, 'DAY', 70, LB + 52, 20, weight='SemiBold', col=(170, 170, 175), align='left') if False else None
    paste(fr, text_img('DAY', 20, 'SemiBold', (170, 170, 175)), 72, LB + 50, anchor='l')
    paste(fr, text_img(f'{day} / 66', 40, 'Bold', (245, 245, 245)), 70, LB + 86, anchor='l')
    if extra: paste(fr, text_img(extra, 22, 'SemiBold', (150, 150, 160)), 72, LB + 124, anchor='l')

BEAT = 3.5                                   # rule 5.6: a new framing every ~3.5 s (slow push / re-frame, never a still > 4 s)
FRAMES = [(1.0, 0, 0), (1.09, 60, 30), (1.03, -40, -10), (1.12, -70, 40)]
def reframe(t):
    i = int(t // BEAT); k = ease((t - i * BEAT) / 0.7)
    a, b = FRAMES[(i - 1) % 4], FRAMES[i % 4]
    return tuple(a[j] + (b[j] - a[j]) * k for j in range(3))

def finish(fr, t, zoom=1.0, day=None, extra=None, grain=True, beat=True):
    z, dx, dy = reframe(t) if beat else (1.0, 0, 0)
    zoom *= z
    if zoom != 1.0 or dx or dy:
        M = cv2.getRotationMatrix2D((W / 2 + dx, H / 2 + dy), 0, zoom); fr[:] = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    fr *= VIG
    if grain: fr += GRAIN[int(t * 12) % 6] * 5
    fr[:LB] = 0; fr[H - LB:] = 0
    if day: hud(fr, day, extra)
    return fr


# ---------------- run ----------------
def load_episode(path):
    spec = importlib.util.spec_from_file_location('ep', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def shot_at(EP, t):
    for s in EP.SHOTS:
        if s[0] <= t < s[1]: return s
    return EP.SHOTS[-1]

def render_range(EP, work, i0, i1, out):
    clips = Clips(os.path.join(work, 'sm'))
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        t = i / FPS; s = shot_at(EP, t)
        fr = s[2](t, t - s[0], s[1] - s[0], clips)
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

def audio(EP, work, name):
    SR = 44100; N = int(EP.TOT * SR); x = np.zeros(N, np.float32); vo = np.zeros(N, np.float32); words = []
    def rd(path):
        with wave.open(path) as w_: return np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32) / 32768
    meta = json.load(open(os.path.join(work, 'vo', 'lines.json')))
    for t0, key, txt in EP.VO:
        y = rd(os.path.join(work, 'vo', key + '.wav')); i = int(t0 * SR)
        if key.startswith('shadow'):       # the shadow: a touch of low room reverb
            rv = np.zeros(len(y) + int(0.5 * SR), np.float32)
            for d_, g in ((0.045, 0.32), (0.09, 0.2), (0.16, 0.12), (0.27, 0.07)): rv[int(d_ * SR):int(d_ * SR) + len(y)] += y * g
            rv[:len(y)] += y; y = rv
        n = min(len(y), N - i); vo[i:i + n] += y[:n]
        dur = meta[key]['dur']; ws = txt.split()
        for j, w_ in enumerate(ws): words.append([w_, round(t0 + meta[key]['shift'] + (dur - 0.4) * j / max(1, len(ws)), 2)])
    tt = np.arange(N) / SR; r = np.random.default_rng(5)
    room = 0.035 * np.convolve(r.uniform(-1, 1, N), np.ones(60) / 60, 'same').astype(np.float32)
    pad = np.zeros(N, np.float32)
    for cue in getattr(EP, 'CUES', []):          # library music cues: (start, end, name, level) with 2 s fades, looped if short
        y_ = None
        p_ = os.path.join(HERE, '..', 'assets', 'sound', 'music', cue[2] + '.mp3')
        if os.path.exists(p_):
            r_ = subprocess.run(['ffmpeg', '-v', 'error', '-i', p_, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
            y_ = np.frombuffer(r_, np.int16).astype(np.float32) / 32768
        if y_ is None: continue
        a_, b_ = int(cue[0] * SR), min(N, int(cue[1] * SR)); n_ = b_ - a_
        y_ = np.tile(y_, n_ // len(y_) + 1)[:n_]; env = np.minimum(1, np.minimum(np.arange(n_), n_ - np.arange(n_)) / (2.0 * SR))
        pad[a_:b_] += cue[3] * y_ * env
    for (a, b, lvl, f0) in ([] if getattr(EP, 'CUES', []) else EP.MUSIC):            # fallback: code synth pad (rule 3.6: replace with cues)
        m = (tt >= a) & (tt < b); env = np.clip(np.minimum((tt - a) / 2.5, (b - tt) / 2.5), 0, 1) * m
        pad += lvl * env * (np.sin(2 * np.pi * f0 * tt) + 0.6 * np.sin(2 * np.pi * f0 * 1.5 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 2 * tt + 0.3)) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * tt))
    sfx = np.zeros(N, np.float32)
    def put(t0, y, g=1.0):
        i = int(t0 * SR); n = min(len(y), N - i)
        if n > 0: sfx[i:i + n] += g * y[:n]
    LIB = os.path.join(HERE, '..', 'assets', 'sound')
    def lib(path):                               # sound library file (mp3) -> mono float at SR, or None
        if not os.path.exists(path): return None
        r_ = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
        return np.frombuffer(r_, np.int16).astype(np.float32) / 32768
    for t0, kind in EP.SFX:
        y_ = lib(os.path.join(LIB, 'sfx', kind + '.mp3'))
        if y_ is not None: put(t0, y_, getattr(EP, 'SFX_GAIN', {}).get(kind, 0.5)); continue
        if kind == 'boom':
            n = int(2 * SR); xx = np.arange(n) / SR; put(t0, np.sin(2 * np.pi * (36 + 80 * np.exp(-xx * 7)) * xx) * np.exp(-xx * 2), 0.9)
        elif kind == 'buzz':
            for k in range(2):
                n = int(0.25 * SR); xx = np.arange(n) / SR; put(t0 + 0.35 * k, np.sign(np.sin(2 * np.pi * 170 * xx)) * np.sin(np.pi * xx / 0.25), 0.25)
        elif kind == 'whoosh':
            n = int(0.7 * SR); xx = np.arange(n) / SR; nz = r.uniform(-1, 1, n); nz = np.convolve(nz, np.ones(12) / 12, 'same')
            put(t0, nz * np.sin(np.pi * xx / 0.7) ** 2, 0.5)
        elif kind == 'ding':
            n = int(1.2 * SR); xx = np.arange(n) / SR; put(t0, (np.sin(2 * np.pi * 1320 * xx) + 0.4 * np.sin(2 * np.pi * 1980 * xx)) * np.exp(-xx * 4), 0.18)
        elif kind == 'pop':
            n = int(0.09 * SR); xx = np.arange(n) / SR; put(t0, np.sin(2 * np.pi * (900 - 5000 * xx) * xx) * np.exp(-xx * 40), 0.35)
        elif kind == 'scratch':
            n = int(0.5 * SR); nz = r.uniform(-1, 1, n); nz = nz - np.convolve(nz, np.ones(6) / 6, 'same'); xx = np.arange(n) / SR
            put(t0, nz * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * xx)) * np.sin(np.pi * xx / 0.5), 0.22)
        elif kind == 'tick':
            for k in range(8):
                n = int(0.02 * SR); put(t0 + k * 0.25, r.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR * 300), 0.25)
        elif kind == 'beep':
            for k in range(3):
                n = int(0.16 * SR); xx = np.arange(n) / SR; put(t0 + k * 0.3, np.sin(2 * np.pi * 1760 * xx) * np.sin(np.pi * xx / 0.16), 0.22)
        elif kind == 'thud':
            n = int(0.5 * SR); xx = np.arange(n) / SR; put(t0, np.sin(2 * np.pi * 70 * xx) * np.exp(-xx * 12), 0.6)
        elif kind == 'cough':                    # one cough: noise burst + falling voiced thump (synth, 0 credits)
            n = int(0.3 * SR); xx = np.arange(n) / SR; nz = np.convolve(r.uniform(-1, 1, n), np.ones(5) / 5, 'same')
            put(t0, (0.8 * nz + 0.55 * np.sin(2 * np.pi * (230 - 380 * xx) * xx)) * np.exp(-xx * 13) * (1 - np.exp(-xx * 220)), 0.7)
        elif kind == 'crackle':                  # cigarette paper burning while he drags
            n = int(0.8 * SR); xx = np.arange(n) / SR; imp = (r.random(n) > 0.9985) * r.uniform(-1, 1, n)
            put(t0, np.convolve(imp, np.exp(-np.arange(300) / 40.0), 'same') * 6 * np.sin(np.pi * xx / 0.8), 0.5)
        elif kind == 'chime':
            n = int(2.5 * SR); xx = np.arange(n) / SR
            put(t0, sum(np.sin(2 * np.pi * f * xx) for f in (523, 659, 784)) / 3 * np.exp(-xx * 1.6), 0.25)
    duck = np.convolve(np.abs(vo) > 0.02, np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
    bed = (room + pad) * (1 - 0.45 * np.clip(duck * 3, 0, 1))
    mix = vo * 1.0 + bed + sfx
    for a, b in getattr(EP, 'QUIET', []):     # end hold: only the soft pad
        m = (tt >= a) & (tt < b); mix[m] = (pad[m] + room[m] * 0.5)
    mix /= max(1e-6, np.abs(mix).max()) / 0.95
    with wave.open(os.path.join(work, f'{name}_mix_raw.wav'), 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((mix * 32767).astype(np.int16).tobytes())
    json.dump(words, open(os.path.join(work, f'{name}_words.json'), 'w'))
    raw = os.path.join(work, f'{name}_mix_raw.wav')       # measured gain + limiter (single-pass loudnorm undershoots sparse dialogue)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    li = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
    for _ in range(3):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', f'volume={-13.4 - li:.2f}dB,alimiter=limit=0.89:level=false', '-ar', '44100', '-ac', '2',
                        os.path.join(work, f'{name}_mix.wav')], check=True)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(work, f'{name}_mix.wav'), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
        lo = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
        if abs(lo + 13.6) < 0.4: break
        li -= (-13.6 - lo)
    print('mix LUFS', lo)


if __name__ == '__main__':
    os.environ['STYLE_E_WORK'] = sys.argv[2]          # rig.py lip sync reads WORK/vo/<line>.wav
    EP = load_episode(sys.argv[1]); work = sys.argv[2]; name = os.path.splitext(os.path.basename(sys.argv[1]))[0]
    if len(sys.argv) > 3 and sys.argv[3] == 'still':
        clips = Clips(os.path.join(work, 'sm')); os.makedirs(os.path.join(work, 'stills'), exist_ok=True)
        for s_ in sys.argv[4:]:
            t = float(s_); s = shot_at(EP, t); fr = s[2](t, t - s[0], s[1] - s[0], clips)
            cv2.imwrite(os.path.join(work, 'stills', f'{t:06.1f}.jpg'), cv2.resize(np.clip(fr, 0, 255).astype(np.uint8), (W // 2, H // 2) if VERT else (960, 540)))
        sys.exit()
    if len(sys.argv) > 3 and sys.argv[3] == 'audio': audio(EP, work, name); sys.exit()
    n = int(EP.TOT * FPS); K = int(os.environ.get('JOBS', 4)); parts = []
    from multiprocessing import Process
    ps = []
    for k in range(K):
        a, b = n * k // K, n * (k + 1) // K; out = os.path.join(work, f'part{k}.mp4'); parts.append(out)
        pr = Process(target=render_range, args=(EP, work, a, b, out)); pr.start(); ps.append(pr)
    audio(EP, work, name)
    for pr in ps: pr.join()
    lst = os.path.join(work, 'parts.txt'); open(lst, 'w').write(''.join(f"file '{p_}'\n" for p_ in parts))
    v = os.path.join(work, f'{name}_v.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', ('scale=1080:1920:flags=lanczos' if VERT else 'scale=1920:1080:flags=lanczos'),
                    '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', v], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', v, '-i', os.path.join(work, f'{name}_mix.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
                    '-shortest', os.path.join(work, f'{name}.mp4')], check=True)
    print('done', os.path.join(work, f'{name}.mp4'))
