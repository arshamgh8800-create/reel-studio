#!/usr/bin/env python3
"""style_e_test.py - STYLE E test (user 16 Dec, ref film 3 'Your Phone Is Killing You.' by Day One Films: copy only the STYLE).
Everything drawn in CODE (0 credits): dark minimal rooms, a soft white rounded figure (Dee: his dark quiff + short beard),
phone glow on the face, the black shadow with a red glow + red slit eyes rising out of him, small HUD top-left.
usage: python3 style_e_test.py OUT_DIR [still t ..]  -> OUT_DIR/e_v.mp4 + e_bg.wav
"""
import os, sys, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]; W, H, FPS, TOT = 1920, 1080, 30, 10.0; LB = 96
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))
def P(*xy): return tuple(int(round(v)) for v in xy)

SKIN, SHADE, LINE = (222, 228, 234), (180, 188, 196), (120, 126, 134)       # BGR: soft white figure
HAIR, BEARD = (28, 38, 58), (34, 46, 66)
rng = np.random.default_rng(3); GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
YY, XX = np.mgrid[0:H, 0:W]


def room():
    bg = np.zeros((H, W, 3), np.float32)
    g = np.clip(1 - np.hypot((XX - 980) / 1300, (YY - 420) / 900), 0, 1)
    bg[:] = (14 + 18 * g)[..., None] * np.array([1.0, 1.0, 1.08])
    cv2.rectangle(bg, (1270, 250), (1560, 560), (46, 40, 34), -1)           # window: cold dawn
    cv2.rectangle(bg, (1286, 266), (1544, 544), (70, 58, 46), -1)
    cv2.line(bg, (1415, 266), (1415, 544), (40, 36, 32), 8); cv2.line(bg, (1286, 405), (1544, 405), (40, 36, 32), 8)
    beam = np.zeros((H, W), np.float32); cv2.fillPoly(beam, [np.array([[1286, 266], [1544, 266], [1300, 905], [900, 905]])], 1)
    bg += cv2.GaussianBlur(beam, (0, 0), 40)[..., None] * np.array([40, 30, 22]) * 0.5
    cv2.line(bg, (0, 905), (W, 905), (40, 40, 44), 3)                        # floor line
    bed = np.array([[250, 790], [1000, 790], [1000, 905], [250, 905]]); cv2.fillPoly(bg, [bed], (30, 30, 34))
    cv2.rectangle(bg, (250, 745), (1000, 795), (44, 44, 50), -1); cv2.line(bg, (250, 745), (1000, 745), (70, 70, 78), 3, cv2.LINE_AA)
    cv2.rectangle(bg, (210, 600), (260, 905), (26, 26, 30), -1)              # headboard
    cv2.ellipse(bg, (340, 728), (85, 30), -6, 0, 360, (58, 58, 64), -1, cv2.LINE_AA)
    cv2.circle(bg, (1650, 230), 44, (50, 50, 56), 5, cv2.LINE_AA)            # clock
    return bg
ROOM = room()


def limb(img, pts, w, col):
    for a, b in zip(pts, pts[1:]): cv2.line(img, P(*a), P(*b), col, w, cv2.LINE_AA)
    for p in pts: cv2.circle(img, P(*p), w // 2, col, -1, cv2.LINE_AA)


import cast5
cast5.LEG_FILL = 'skin'                          # arms + legs in his face colour with an outline (user 16 Dec)
cast5.POSES['bedphone'] = dict(cast5.POSES['sitphone'], chair=False)
_FIG = {}
def fig(mood):
    if mood not in _FIG:
        im = np.asarray(cast5.figure('dee', 'bedphone', mood=mood)).astype(np.float32)
        _FIG[mood] = np.dstack([im[..., 2::-1] * im[..., 3:4] / 255, im[..., 3:4] / 255])     # BGR premultiplied + alpha
    return _FIG[mood]


def dee(fr, t, s):
    """the cap Dee (cast5, the user's pick 16 Dec) sitting on the bed edge with his phone"""
    f = fig(s['mood']); br = 1 + 0.008 * np.sin(2 * np.pi * t / 3.6); x0, y0 = 500, 905 - 830
    M = np.float32([[1, 0, x0], [0, br, y0 + 830 * (1 - br) + s.get('dy', 0)]])
    o = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR)
    fr[:] = fr * (1 - o[..., 3:4]) + o[..., :3]
    g = np.zeros((H, W), np.float32); cv2.circle(g, (845, 520), 150, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 60)[..., None]
    fr[:] = np.minimum(255, fr + g * (0.3 + 0.08 * np.sin(t * 7)) * np.array([180, 105, 255])   # pink phone light (BGR) * (o[..., 3:4] * 0.7 + 0.3))


def shadow(fr, t):
    k = seg(t, 3.0, 7.0)
    if k <= 0: return
    def L(a_, b_): return a_ + (b_ - a_) * k
    bx, by, bw, bh = L(840, 600), L(600, 520), L(40, 150), L(60, 290); hx, hy, hr = L(840, 600), L(560, 235), L(20, 82)
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, P(bx, by), P(bw, bh), 0, 0, 360, 255, -1, cv2.LINE_AA); cv2.circle(m, P(hx, hy), int(hr), 255, -1, cv2.LINE_AA)
    for i in range(6):                                                       # smoke ribbon still leaving his shoulders
        f = (t * 0.5 + i / 6) % 1
        if k < 0.98: cv2.circle(m, P(840 + 30 * np.sin(i * 2 + t * 2) + (bx - 840) * f, 520 - (520 - by) * f), int(22 * (1 - f) + 8), 255, -1, cv2.LINE_AA)
    nz = cv2.resize(np.random.default_rng(int(t * 10)).normal(0, 1, (27, 48)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 30
    m = ((cv2.GaussianBlur(m, (0, 0), 5).astype(np.float32) + nz) > 128).astype(np.float32)
    glow = cv2.GaussianBlur(m, (0, 0), 26)[..., None]
    fr[:] = np.minimum(255, fr + glow * np.array([25, 25, 210]) * 0.9 * k)
    a = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - a) + np.array([5, 5, 7]) * a
    e = seg(t, 6.2, 6.6)
    if e > 0:
        ey = np.zeros((H, W), np.float32)
        for sx in (-1, 1): cv2.ellipse(ey, P(hx + sx * hr * 0.38, hy + 2), (int(hr * 0.26), max(1, int(hr * 0.07 * e))), -12 * sx, 0, 360, 1, -1, cv2.LINE_AA)
        fr[:] = np.minimum(255, fr + cv2.GaussianBlur(ey, (0, 0), 9)[..., None] * np.array([40, 40, 255]) * 1.6)
        fr[:] = fr * (1 - ey[..., None]) + np.array([80, 90, 255]) * ey[..., None]


def hud(fr, t):
    im = Image.new('RGBA', (420, 110)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 20); f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 40)
    d.text((0, 0), 'DAY', font=f1, fill=(170, 170, 175, 255)); d.text((0, 26), '3 / 66', font=f2, fill=(245, 245, 245, 255))
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255; y = LB + 40
    fr[y:y + 110, 70:490] = fr[y:y + 110, 70:490] * (1 - al) + a[..., 2::-1] * al


def frame(t):
    fr = ROOM.copy(); shadow(fr, t)
    blink = any(abs(t - b_) < 0.08 for b_ in (2.4, 5.1, 9.3))
    mood = 'sleep' if blink else ('scared:l' if t > 7.5 else 'sad:d')
    dee(fr, t, dict(mood=mood, dy=-6 * seg(t, 7.4, 7.6)))
    fr *= 1 - np.clip(np.hypot((XX - W / 2) / (W * 0.62), (YY - H / 2) / (H * 0.62)) - 0.45, 0, 1)[..., None] * 0.9
    fr += cv2.resize(GRAIN[int(t * 12) % 6], (W, H))[..., None] * 5
    fr[:LB] = 0; fr[H - LB:] = 0; hud(fr, t)
    fr *= 1 - seg(t, TOT - 0.6, TOT)          # no fade-in: first frame must show the scene (rule 5.6)
    return np.clip(fr, 0, 255).astype(np.uint8)


def audio():
    SR = 44100; N = int(TOT * SR); tt = np.arange(N) / SR; r = np.random.default_rng(5)
    x = 0.05 * np.convolve(r.uniform(-1, 1, N), np.ones(40) / 40, 'same')
    dark = seg_arr = np.clip((tt - 3.2) / 3, 0, 1)
    x += 0.16 * dark * (np.sin(2 * np.pi * 46 * tt) + 0.5 * np.sin(2 * np.pi * 69 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * tt))
    for k in range(2):
        n = int(0.25 * SR); xx = np.arange(n) / SR; i = int((1.0 + 0.35 * k) * SR); x[i:i + n] += 0.35 * np.sign(np.sin(2 * np.pi * 170 * xx)) * np.sin(np.pi * xx / 0.25)
    n = int(2 * SR); xx = np.arange(n) / SR; i = int(6.2 * SR); x[i:i + n] += np.sin(2 * np.pi * (36 + 80 * np.exp(-xx * 7)) * xx) * np.exp(-xx * 2)
    x *= np.minimum(1, (TOT - tt) / 0.6)
    with wave.open(os.path.join(OUT, 'e_bg.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        for s in sys.argv[3:]: cv2.imwrite(os.path.join(OUT, f'e_{s}.jpg'), cv2.resize(frame(float(s)), (960, 540)))
        sys.exit()
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(OUT, 'e_v.mp4')], stdin=subprocess.PIPE)
    for i in range(int(TOT * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
