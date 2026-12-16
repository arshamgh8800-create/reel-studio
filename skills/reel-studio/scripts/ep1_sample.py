#!/usr/bin/env python3
"""ep1_sample.py - 1-min EP1 sample (DAY THREE): AI 2D Dee (dee_2d_A) + the smoke villain, NO captions (user 16 Dec).
usage: python3 ep1_sample.py WORK_DIR   (WORK_DIR has voice.mp3, s1..s5.jpg, clips/*.mp4)
The villain = his own dark thoughts: no arms, no legs, black smoke pouring out of his body, yellow eyes.
Here it is drawn by the image model; this script adds living smoke particles, eye glow and the camera moves.
"""
import os, sys, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui

WK = sys.argv[1]; W, H, FPS = 1920, 1080, 30
VOICE_END = 64.44; TOTAL = 67.6
BW, BH = 2304, 1296; SC = BW / 1344          # base images upscaled once, coords from the 1344x756 originals


def load(n):
    im = cv2.imread(os.path.join(WK, f's{n}.jpg'))
    return cv2.resize(im, (BW, BH), interpolation=cv2.INTER_CUBIC).astype(np.float32)


IMG = {n: load(n) for n in range(1, 6)}
EYES = {2: (620, 160), 3: (587, 248), 4: (958, 182)}
BODY = {2: (690, 330), 3: (560, 400), 4: (930, 300)}   # where the smoke leaves him / the shrinking villain


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


# ---------- smoke ----------
rng = np.random.default_rng(3)
def blob(s=160):
    n = rng.normal(size=(s // 8, s // 8)); n = cv2.resize(n, (s, s), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:s, 0:s] / (s - 1) * 2 - 1; r = np.sqrt(xx ** 2 + yy ** 2)
    a = np.clip(1 - r, 0, 1) ** 1.6 * np.clip(0.65 + 0.35 * n, 0, 1)
    return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s / 18)
SPR = [blob() for _ in range(6)]
SMOKE = np.array([22, 8, 14], np.float32)    # BGR near-black with a purple cast


def particles(seed, src, t, t0, t1, rate=14, up=140, spread=60, size=(90, 260), life=3.2, alpha=0.55, drift=40):
    """deterministic emitter in base-image px (original coords * SC). returns list of (x,y,size,alpha,sprite)."""
    r = np.random.default_rng(seed); out = []
    n = int((t1 - t0) * rate) + 1
    births = t0 + np.sort(r.uniform(0, t1 - t0, n)); vals = r.uniform(size=(n, 6))
    for b, v in zip(births, vals):
        age = t - b
        if age < 0 or age > life: continue
        k = age / life
        x = src[0] * SC + (v[0] - 0.5) * spread * SC + np.sin(b * 3 + age * 1.3) * drift * SC * k
        y = src[1] * SC + (v[1] - 0.5) * spread * 0.5 * SC - up * SC * age
        s = (size[0] + (size[1] - size[0]) * k) * SC * (0.7 + 0.6 * v[2])
        a = alpha * min(1, age / 0.4) * (1 - k) ** 1.3
        out.append((x, y, s, a, SPR[int(v[3] * 6)]))
    return out


def draw_particles(img, plist, color=SMOKE):
    for x, y, s, a, spr in plist:
        s = int(s)
        if s < 8 or a <= 0.01: continue
        m = cv2.resize(spr, (s, s)) * a
        x0, y0 = int(x - s / 2), int(y - s / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(BW, x0 + s), min(BH, y0 + s)
        if xa >= xb or ya >= yb: continue
        mm = m[ya - y0:yb - y0, xa - x0:xb - x0, None]
        img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - mm) + color * mm


def glow(img, c, t, base=1.0, r=26):
    """additive yellow eye glow, pulsing."""
    p = base * (0.75 + 0.25 * np.sin(t * 5.0))
    if p <= 0.01: return
    x, y = c[0] * SC, c[1] * SC; R = int(r * SC * 3)
    x0, y0 = int(x - R), int(y - R)
    yy, xx = np.mgrid[0:2 * R, 0:2 * R]; d = np.sqrt((xx - R) ** 2 + (yy - R) ** 2) / (r * SC)
    g = np.exp(-d ** 2) * p
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(BW, x0 + 2 * R), min(BH, y0 + 2 * R)
    gg = g[ya - y0:yb - y0, xa - x0:xb - x0, None]
    img[ya:yb, xa:xb] = np.minimum(255, img[ya:yb, xa:xb] + gg * np.array([40, 200, 255], np.float32))


def cam(img, t, t0, t1, a, b):
    """Ken Burns: a, b = (cx, cy, zoom) in original coords; zoom 1 = full frame."""
    k = ease((t - t0) / max(0.01, t1 - t0)) * 0.85 + 0.15 * (t - t0) / max(0.01, t1 - t0)
    cx, cy, z = [a[i] + (b[i] - a[i]) * k for i in range(3)]
    cw, ch = BW / z, BH / z
    x0 = min(max(0, cx * SC - cw / 2), BW - cw); y0 = min(max(0, cy * SC - ch / 2), BH - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shake(fr, t, t0, amp=10, d=0.5):
    if not 0 <= t - t0 < d: return fr
    k = 1 - (t - t0) / d; dx, dy = amp * k * np.sin(t * 90), amp * k * np.cos(t * 70)
    return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)


def purple(img, k):
    """grade toward the villain's dark purple."""
    if k <= 0: return img
    g = img * np.array([0.75, 0.42, 0.55], np.float32) * 0.55 + np.array([38, 8, 22], np.float32)
    return img * (1 - k) + g * k


# ---------- real clips ----------
class Clip:
    def __init__(self, name):
        self.cap = cv2.VideoCapture(os.path.join(WK, 'clips', name + '.mp4')); self.last = None
    def next(self):
        ok, f = self.cap.read()
        if ok: self.last = f.astype(np.float32)
        return self.last
CLIPS = {n: Clip(n) for n in ['phone', 'hand', 'desk', 'timer', 'end', 'tally']}


# ---------- overlays (PIL, RGBA) ----------
def pil_over(fr, im, x, y, a=1.0):
    arr = np.asarray(im).astype(np.float32); h, w = arr.shape[:2]
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if xa >= xb or ya >= yb: return fr
    sub = arr[ya - y:yb - y, xa - x:xb - x]; al = sub[..., 3:4] / 255 * a
    fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - al) + sub[..., 2::-1] * al
    return fr


def day_pill():
    f = ui.font('b', 30); t = 'DAY 3 / 66'
    w = int(f.getlength(t)) + 56
    im = Image.new('RGBA', (w + 20, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, 66), 28, fill=(18, 16, 24, 200))
    d.ellipse((30, 30, 46, 46), fill=(255, 196, 40, 255)); d.text((58, 38), t, font=f, fill=(250, 250, 250, 255), anchor='lm')
    return im
PILL = day_pill()


def study_card(k_dots, k_grey):
    cw, ch = 1240, 640
    im = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 44, cw + 30, ch + 44), 40, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, cw + 30, ch + 30), 40, fill=(252, 251, 247, 255))
    d.rounded_rectangle((80, 78, 270, 126), 24, fill=(30, 31, 38, 255))
    d.text((175, 102), 'STUDY', font=ui.font('b', 28), fill=(255, 255, 255), anchor='mm')
    d.text((295, 102), 'LaFreniere & Newman, 2020', font=ui.font('s', 34), fill=(90, 90, 100), anchor='lm')
    d.text((80, 190), 'People wrote down their worries,', font=ui.font('x', 54), fill=(24, 24, 30), anchor='lm')
    d.text((80, 256), 'then checked which ones came true.', font=ui.font('x', 54), fill=(24, 24, 30), anchor='lm')
    for i in range(10):
        ki = ease((k_dots - i * 0.07) / 0.3)
        if ki <= 0: continue
        cx, cy, r = 140 + i * 112, 420, int(40 * (0.6 + 0.4 * ki))
        grey = i < 9 and ease((k_grey - i * 0.06) / 0.3)
        col = (205, 205, 210) if grey else (232, 84, 70) if i == 9 else (60, 62, 72)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
        if grey and grey > 0.5:
            d.line((cx - 16, cy - 16, cx + 16, cy + 16), fill=(130, 130, 140), width=7)
            d.line((cx - 16, cy + 16, cx + 16, cy - 16), fill=(130, 130, 140), width=7)
    if k_grey > 0.6:
        a = int(255 * ease((k_grey - 0.6) / 0.3))
        d.text((80, 560), '~91% never happened', font=ui.font('x', 58), fill=(24, 24, 30, a), anchor='lm')
    return im


def focus_card(k):
    cw, ch = 900, 330
    im = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, cw + 30, ch + 30), 40, fill=(22, 22, 30, 235))
    d.text((80, 100), 'FOCUS', font=ui.font('b', 40), fill=(200, 200, 210), anchor='lm')
    n = 3 * ease(k)
    d.text((cw - 20, 100), f'{max(0, round(n))} / 10', font=ui.font('x', 56), fill=(255, 255, 255), anchor='rm')
    for i in range(10):
        x0 = 80 + i * 80; fill = (255, 196, 40) if i < n - 0.01 else (60, 60, 72)
        d.rounded_rectangle((x0, 190, x0 + 64, 300), 14, fill=fill)
    return im


# ---------- timeline (sentence starts measured from the voice) ----------
def frame(t):
    if t < 5.07:                                   # Tuesday. Day three. Then the morning went wrong.
        fr = cam(IMG[1], t, 0, 5.07, (672, 378, 1.0), (560, 300, 1.25))
    elif t < 8.49:                                 # within minutes, an argument
        fr = shake(cam(IMG[1], t, 5.07, 8.49, (520, 250, 1.6), (500, 230, 1.9)), t, 6.6, 14)
    elif t < 12.31:                                # who or what stays mine
        im = purple(IMG[1].copy(), 0.15 * (t - 8.49) / 3.8)
        fr = cam(im, t, 8.49, 12.31, (150, 600, 2.0), (260, 520, 1.5))
    elif t < 18.34:                                # my head was gone -> it comes OUT of him
        k1, k2 = ease((t - 12.31) / 0.45), ease((t - 12.76) / 1.1)    # dip to dark, then the smoke room (no double image)
        im = purple(IMG[1].copy(), 1.0) * (1 - 0.85 * k1) if t < 12.76 else IMG[2] * (0.15 + 0.85 * k2)
        draw_particles(im, particles(11, BODY[2], t, 12.2, 18.4, rate=18, up=95, alpha=0.6))
        glow(im, EYES[2], t, base=ease((t - 13.3) / 0.8))
        fr = cam(im, t, 12.31, 18.34, (690, 380, 1.15), (650, 260, 1.45))
    elif t < 20.81:                                # where my rule has a hole: it is HUGE now
        im = IMG[3].copy(); draw_particles(im, particles(21, BODY[3], t, 17.0, 21.0, rate=16, up=110, alpha=0.5))
        glow(im, EYES[3], t, 1.0, 30); fr = cam(im, t, 18.34, 20.81, (600, 330, 1.35), (672, 378, 1.0))
    elif t < 23.11:                                # phone in another room (real)
        fr = CLIPS['phone'].next()
    elif t < 29.29:                                # can't put my head in another room / inside you
        im = IMG[3].copy(); draw_particles(im, particles(31, BODY[3], t, 21.5, 29.4, rate=22, up=120, alpha=0.55))
        glow(im, EYES[3], t, 1.2, 30)
        fr = cam(im, t, 23.11, 29.29, (560, 330, 1.2), (590, 260, 2.1))
        fr = purple(fr, 0.25 * ease((t - 25.9) / 3))
    elif t < 30.55:                                # here's what I did (real hand)
        fr = CLIPS['hand'].next()
    elif t < 32.41:                                # I asked one question (he writes)
        im = IMG[4].copy(); fr = cam(im, t, 30.55, 32.41, (720, 420, 1.9), (700, 400, 2.2))
    elif t < 36.18:                                # did this actually happen... or only in my head? -> ghosts dissolve
        im = IMG[3].copy(); k = ease((t - 34.3) / 1.8)
        draw_particles(im, particles(41, BODY[3], t, 31.0, 34.4, rate=14, up=110, alpha=0.5))
        glow(im, EYES[3], t, 1.0 - 0.8 * k, 30)
        fr = cam(im, t, 32.41, 36.18, (1000, 250, 1.8), (700, 330, 1.2))
        if k > 0:
            bl = cv2.GaussianBlur(fr, (0, 0), 18 * k); fr = fr * (1 - k) + (bl * 0.6 + np.array([60, 40, 50], np.float32) * 0.4) * k
    elif t < 40.68:                                # most of it hadn't happened: it shrinks and breaks apart
        im = IMG[4].copy(); k = ease((t - 36.18) / 4)
        draw_particles(im, particles(51, BODY[4], t, 35.5, 40.7, rate=16, up=40, spread=140, alpha=0.45 * (1 - k), drift=120))
        glow(im, EYES[4], t, 0.9 * (1 - k), 18)
        fr = cam(im, t, 36.18, 40.68, (880, 260, 1.9), (672, 378, 1.0))
    elif t < 49.03:                                # the study card over a soft background
        bg = cv2.GaussianBlur(cam(IMG[4], t, 40.68, 49.03, (672, 378, 1.05), (672, 378, 1.15)), (0, 0), 14) * 0.55
        k = ease((t - 40.68) / 0.45)
        card = study_card((t - 41.2) / 2.2, (t - 46.3) / 1.6)
        fr = pil_over(bg, card, (W - card.width) // 2, int((H - card.height) // 2 + 40 * (1 - k)), k)
    elif t < 52.87:                                # dropped what hadn't happened, kept what had: light comes in
        k = ease((t - 50.9) / 1.6)
        a = cam(IMG[4], t, 49.03, 52.87, (672, 378, 1.0), (760, 380, 1.3))
        b = cam(IMG[5], t, 49.03, 52.87, (672, 378, 1.25), (760, 400, 1.1))
        fr = a * (1 - k) + np.minimum(255, b * (1 + 0.25 * (1 - k))) * k
    elif t < 53.77: fr = CLIPS['desk'].next()      # A desk.
    elif t < 54.73: fr = CLIPS['timer'].next()     # A timer.
    elif t < 55.68:                                # Noon.
        fr = cam(IMG[5], t, 54.73, 55.68, (700, 330, 1.4), (700, 330, 1.25))
    elif t < 58.16: fr = CLIPS['end'].next()       # two full hours -> 00:00
    elif t < 59.82: fr = CLIPS['tally'].next()     # two lines on the paper
    else:                                          # and my focus? still three out of ten. + end hold
        bg = cam(IMG[5], t, 59.82, TOTAL, (672, 378, 1.0), (640, 360, 1.12)) * 0.5
        k = ease((t - 59.9) / 0.4); card = focus_card((t - 61.1) / 1.0)
        fr = pil_over(bg, card, (W - card.width) // 2, int((H - card.height) // 2 + 30 * (1 - k)), k)
    fr = pil_over(fr.copy(), PILL, 30, 24, 1.0)
    return np.clip(fr, 0, 255).astype(np.uint8)


CUTS = [5.07, 12.31, 18.34, 20.81, 23.11, 29.29, 30.55, 32.41, 36.18, 40.68, 49.03, 52.87, 53.77, 54.73, 55.68, 58.16, 59.82]


def audio():
    SR = 44100; N = int(TOTAL * SR); tt = np.arange(N) / SR; r = np.random.default_rng(5)
    def sine(f, d): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x)
    def env(n, rel): e = np.exp(-np.arange(n) / (SR * rel)); e[:100] *= np.linspace(0, 1, 100); return e
    # music: soft pads; dark drone under the villain, warmer and brighter after 49 s
    mf = lambda m: 440 * 2 ** ((m - 69) / 12); mus = np.zeros(N)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    for b in range(int(TOTAL / 4) + 1):
        i0, i1 = int(b * 4 * SR), min(N, int((b + 1) * 4 * SR) + SR // 2)
        if i0 >= N: break
        seg = tt[i0:i1] - b * 4; e = np.minimum(1, seg / 1.2) * np.exp(-np.maximum(0, seg - 3.6) * 3)
        bright = 1.35 if b * 4 >= 49 else 1.0
        for m in prog[b % 4]:
            f = mf(m - 12); mus[i0:i1] += 0.05 * e * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2.003 * f * seg))
        f = mf(prog[b % 4][0] + 12); mus[i0:i1] += 0.06 * bright * np.exp(-seg * 2.5) * np.sin(2 * np.pi * f * seg)
    dark = np.clip((tt - 12.0) / 1.5, 0, 1) * np.clip((37.5 - tt) / 2.5, 0, 1)
    mus += 0.07 * dark * (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.6 * tt)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * tt))
    mus *= np.minimum(1, tt / 1.5) * np.minimum(1, np.maximum(0, TOTAL - tt) / 2.0)
    mus = np.convolve(mus, np.ones(6) / 6, 'same')
    # sfx
    fx = np.zeros(N)
    def add(t0, sig, g):
        i = int(t0 * SR)
        if 0 <= i < N: j = min(N, i + len(sig)); fx[i:j] += sig[:j - i] * g
    def whoosh(d=0.4):
        n = int(d * SR); w = r.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 2
        return np.convolve(w, np.ones(14) / 14, 'same') + 0.25 * sine(140, d) * np.sin(np.linspace(0, np.pi, n)) ** 2
    def boom():
        n = int(1.6 * SR); x = np.arange(n) / SR
        return np.sin(2 * np.pi * (38 + 70 * np.exp(-x * 8)) * x) * np.exp(-x * 2.2) + np.convolve(r.uniform(-1, 1, n), np.ones(40) / 40, 'same') * np.exp(-x * 3) * 2
    for c in CUTS: add(c - 0.2, whoosh(), 0.5)
    add(6.6, boom(), 0.5)                                       # the argument
    add(12.3, boom(), 0.9)                                      # it comes out of him
    n = int(2.2 * SR); x = np.arange(n) / SR                    # smoke hiss rising
    add(12.4, np.convolve(r.uniform(-1, 1, n), np.ones(30) / 30, 'same') * np.sin(np.linspace(0, np.pi, n)), 0.9)
    n = int(1.8 * SR); x = np.arange(n) / SR                    # dissolve shimmer at "only in my head?"
    add(34.3, sum(np.sin(2 * np.pi * f * x) for f in (880, 1320, 1760)) / 3 * np.sin(np.linspace(0, np.pi, n)) * 0.6, 0.35)
    for i in range(10): add(41.2 + i * 0.154, sine(1300, 0.06) * env(int(0.06 * SR), 0.015), 0.45)   # dots pop in
    for i in range(3): add(61.1 + i * 0.33, sine(990, 0.08) * env(int(0.08 * SR), 0.02), 0.45)       # focus segments
    for i in range(3): add(53.8 + i * 0.3, r.uniform(-1, 1, 300) * env(300, 0.002), 0.5)           # timer ticks
    add(64.6, (sine(1047, 1.4) + 0.5 * sine(1568, 1.4)) * env(int(1.4 * SR), 0.4), 0.18)
    for name, sig in (('bg.wav', mus), ('sfx.wav', np.tanh(fx * 1.1) * 0.9)):
        a = (np.clip(sig, -1, 1) * 32767).astype(np.int16)
        with wave.open(os.path.join(WK, name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':      # quick look: python3 ep1_sample.py WK still 14.5 26 ...
        for s in sys.argv[3:]:
            cv2.imwrite(os.path.join(WK, f'still_{s}.jpg'), frame(float(s)))
        sys.exit()
    audio()
    out = os.path.join(WK, 'v.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('video', out)
