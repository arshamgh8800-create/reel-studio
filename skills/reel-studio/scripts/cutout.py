#!/usr/bin/env python3
"""cutout.py - CUT-OUT ANIMATION in code on the approved 2D look B (user 16 Dec: "character must MOVE, not a statue").
One AI scene (character in place) + the same room EMPTY (plate) -> the character is cut into layers
(body / head / forearm+phone) by the difference, then animated: breathing, head turns, blinks + eyes drawn in code,
arm + phone motion, buzz, line boil on twos, clock hands, and the villain = black smoke that leaves HIS OWN BACK and
becomes the shadow (no arms, no legs, yellow eyes). Zero credits per scene after the 2 images.
usage: python3 cutout.py WORK [still t1 t2 ..]   (WORK has scene.jpg, plate.jpg)  -> WORK/v.mp4 bg.wav sfx.wav
"""
import os, sys, subprocess, wave
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui
from PIL import Image, ImageDraw

WK = sys.argv[1]; W, H, FPS, TOTAL = 1920, 1080, 30, 20.5
S = W / 1344                                       # original 1344x756 coords -> 1920x1080
def P(x, y): return (x * S, y * S)
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))

scene = cv2.imread(os.path.join(WK, 'scene.jpg')); plate = cv2.imread(os.path.join(WK, 'plate.jpg'))
d = np.abs(scene.astype(int) - plate.astype(int)).sum(2)
m = ((d > 45) * 255).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
CH = np.zeros_like(m); cv2.drawContours(CH, [c for c in cs if cv2.contourArea(c) > 3000], -1, 255, -1)
CH = cv2.morphologyEx(CH, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

# ---- face: erase the drawn eyes (we draw them per frame) ----
SKIN = scene[198, 355].astype(int).tolist(); EYE = (84, 128, 115)
EYES = [(326, 208.5, 5.5, 7.5), (389, 208, 4.8, 6.8)]
face = scene.copy()
for x, y, rx, ry in EYES: cv2.ellipse(face, (int(x), int(y)), (int(rx + 4), int(ry + 4)), 0, 0, 360, SKIN, -1)

ARM = np.array([(250, 478), (300, 500), (410, 410), (445, 375), (445, 280), (365, 278), (345, 335), (255, 440)], np.int32)
armm = np.zeros_like(CH); cv2.fillPoly(armm, [ARM], 255); armm &= CH
headm = CH.copy(); headm[258:] = 0; headm[:, :245] = 0; headm[:, 450:] = 0
bodym = CH & ~headm
body_src = cv2.inpaint(face, cv2.dilate(armm, np.ones((5, 5), np.uint8)), 6, cv2.INPAINT_TELEA)   # torso under the arm
screen = np.zeros_like(CH); screen[288:380, 362:440] = 255
screen &= ((scene[..., 2] < 90) & (scene[..., 1] < 75)).astype(np.uint8) * 255 & armm


def up(img, inter=cv2.INTER_CUBIC): return cv2.resize(img, (W, H), interpolation=inter)
def layer(src, mask):
    a = cv2.GaussianBlur(up(mask, cv2.INTER_LINEAR).astype(np.float32) / 255, (0, 0), 0.8)
    return np.dstack([up(src).astype(np.float32), a])
BG = up(plate).astype(np.float32)
L_BODY, L_HEAD, L_ARM = layer(body_src, bodym), layer(face, headm), layer(scene, armm)
SCR = cv2.GaussianBlur(up(screen, cv2.INTER_LINEAR).astype(np.float32) / 255, (0, 0), 1)


def warp(L, M):
    return cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def over(fr, L):
    a = L[..., 3:4]; fr[:] = fr * (1 - a) + L[..., :3] * a
def rot(cx, cy, deg, dx=0, dy=0, base=None):
    M = cv2.getRotationMatrix2D((cx, cy), deg, 1.0); M[0, 2] += dx; M[1, 2] += dy
    if base is not None: M = (np.vstack([base, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2]
    return M
def apply(M, x, y): return (M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2])


# ---------------- villain: metaball smoke ----------------
GW, GH = 480, 270; gy, gx = np.mgrid[0:GH, 0:GW].astype(np.float32); GS = W / GW
BACK = (300, 320)                               # where the smoke leaves his back (orig coords)
def villain_mask(t):
    """returns float mask (H, W) of the shadow body, and its head centre + scale (orig coords)."""
    grow = seg(t, 8.2, 14.0); lean = seg(t, 15.5, 18.5)
    hx = 300 + 250 * grow - 120 * lean; hy = 300 - 190 * grow + 40 * lean            # head path: up-right, then leans over him
    hr = 18 + 52 * grow + 8 * lean
    f = np.zeros((GH, GW), np.float32)
    def ball(x, y, r):
        X, Y = x * S / GS, y * S / GS; R = r * S / GS
        f[:] += np.exp(-((gx - X) ** 2 + (gy - Y) ** 2) / (R * R))
    if t > 8.0:
        n = 9
        for i in range(n):                          # the smoke column from his back to the head (body, no limbs)
            k = i / (n - 1); wob = np.sin(t * 2.2 + i * 0.9) * 10 * k
            x = BACK[0] + (hx - BACK[0]) * k ** 0.8 + wob; y = BACK[1] + (hy - BACK[1]) * k
            r = (10 + (hr * 0.9 - 10) * k ** 1.4) * min(1, (t - 8.0) / 1.2 + 0.2)
            if k <= grow + 0.15: ball(x, y, r)
        if grow > 0.3: ball(hx, hy, hr)
        rise = seg(t, 8.0, 10.5); fade = 1 - 0.6 * seg(t, 13.0, 15.0)
        for j, (sx, sy, dirx) in enumerate(((255, 300, -0.4), (420, 300, 0.6), (300, 360, 0.2))):   # smoke ribbons out of his shoulders / back
            for i in range(32):
                k = i / 31
                if k > rise: break
                x = sx + dirx * 90 * k + np.sin(t * 2.4 - k * 6 + j) * 26 * k
                y = sy - 210 * k
                ball(x, y, (17 - 10 * k + 2 * np.sin(t * 3 + i * 0.4)) * fade)
    return f, (hx, hy, hr, grow, lean)


def draw_villain(fr, t, boil_seed):
    f, (hx, hy, hr, grow, lean) = villain_mask(t)
    if f.max() < 0.6: return None
    big = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(boil_seed); nz = cv2.resize(rng.normal(0, 1, (34, 60)).astype(np.float32), (W, H)) * 0.06
    body = ((big + nz) > 0.62).astype(np.uint8)
    if grow > 0.25:                                  # spiky head: three horn tips
        poly = []
        for ang, ln in ((-120, 1.55), (-90, 1.8), (-60, 1.5)):
            a = np.radians(ang + 8 * np.sin(t * 1.7)); bx, by = hx * S, hy * S; r = hr * S
            poly.append(np.array([(bx + np.cos(a - .28) * r * .8, by + np.sin(a - .28) * r * .8), (bx + np.cos(a) * r * ln, by + np.sin(a) * r * ln),
                                  (bx + np.cos(a + .28) * r * .8, by + np.sin(a + .28) * r * .8)], np.int32))
        cv2.fillPoly(body, poly, 1)
    edge = cv2.dilate(body, np.ones((7, 7), np.uint8)) - body
    a = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1)[..., None]; e = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 0.8)[..., None]
    fr[:] = fr * (1 - a) + np.array([28, 18, 22], np.float32) * a
    fr[:] = fr * (1 - e) + np.array([22, 30, 46], np.float32) * e
    return hx, hy, hr, grow, lean


def villain_eyes(fr, t, v):
    hx, hy, hr, grow, lean = v
    k = seg(t, 12.4, 12.9)
    if k <= 0: return
    blink = 0.12 if (14.6 < t < 14.75 or 18.9 < t < 19.05) else 1.0
    narrow = 1 - 0.45 * seg(t, 16.5, 17.5)
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); cut = Image.new('L', (W, H)); dc = ImageDraw.Draw(cut)
    for sx in (-1, 1):
        cx, cy = (hx + sx * hr * 0.42) * S, (hy + hr * 0.05) * S; rx, ry = hr * 0.26 * S, hr * 0.2 * S * k * blink * narrow
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
        # angry slant: cut the inner-top corner of each eye (only inside the eye)
        dc.polygon([(cx - sx * rx * 1.1, cy - ry * 1.2), (cx + sx * rx * 1.1, cy - ry * 1.2), (cx - sx * rx * 1.1, cy + ry * 0.15)], fill=255)
    a = (np.asarray(im).astype(np.float32) / 255) * (1 - np.asarray(cut).astype(np.float32) / 255)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    glow = cv2.GaussianBlur(a, (0, 0), 14)[..., None] * 0.6 * k
    fr[:] = np.minimum(255, fr + glow * np.array([30, 170, 255], np.float32))
    a = a[..., None]
    fr[:] = fr * (1 - a) + np.array([40, 205, 255], np.float32) * a


# ---------------- Dee's face in code ----------------
def draw_eyes(fr, M, t):
    blink = any(abs(t - b) < 0.07 for b in (1.6, 4.3, 9.4, 13.2, 18.1))
    wide = seg(t, 6.15, 6.3) * (1 - seg(t, 7.6, 8.4)) + 0.8 * seg(t, 16.8, 17.2)
    look = (0.0, 2.0 * (1 - seg(t, 6.1, 6.3)) + 2.0 * seg(t, 8.5, 9.5) * (1 - seg(t, 16.7, 17.0)))   # looks down at the phone
    lx = 3.0 * seg(t, 16.7, 17.0); ly = -2.5 * seg(t, 16.7, 17.0)                                     # ... then up-right at the villain
    for x, y, rx, ry in EYES:
        cx, cy = apply(M, (x + lx) * S, (y + look[1] + ly) * S)
        if blink:
            cv2.ellipse(fr, (int(cx), int(cy)), (int(rx * S * 1.2), int(3 * S)), 0, 0, 180, (30, 36, 52), int(2.2 * S), cv2.LINE_AA)
        else:
            sc = 1 + 0.35 * wide
            cv2.ellipse(fr, (int(cx), int(cy)), (int(rx * S * sc), int(ry * S * sc)), 0, 0, 360, EYE, -1, cv2.LINE_AA)


def clock(fr, t):
    cx, cy = P(399.5, 125.5)
    for ang, ln, wd in ((np.radians(-90 + 240 + t * 0.008), 55, 7), (np.radians(-90 + 30 + t * 0.1), 78, 5), (np.radians(-90 + 6 * int(t + 12)), 88, 2.5)):
        cv2.line(fr, (int(cx), int(cy)), (int(cx + np.cos(ang) * ln * S), int(cy + np.sin(ang) * ln * S)), (30, 36, 52), int(wd * S), cv2.LINE_AA)
    cv2.circle(fr, (int(cx), int(cy)), int(6 * S), (30, 36, 52), -1, cv2.LINE_AA)


def boil(fr, t):
    k = int(t * 8)                                   # line boil "on twos-ish": new wobble 8x per second
    rng = np.random.default_rng(1000 + k)
    nx = cv2.resize(rng.normal(0, 1, (12, 21)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 1.3
    ny = cv2.resize(rng.normal(0, 1, (12, 21)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 1.3
    xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return cv2.remap(fr, xx + nx, yy + ny, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def pill():
    f = ui.font('b', 30); txt = 'DAY 3 / 66'; w = int(f.getlength(txt)) + 56
    im = Image.new('RGBA', (w + 20, 80)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, 66), 28, fill=(40, 30, 28, 200)); d.ellipse((30, 30, 46, 46), fill=(255, 196, 40, 255))
    d.text((58, 38), txt, font=f, fill=(255, 245, 230, 255), anchor='lm'); return np.asarray(im).astype(np.float32)
PILL = pill()


def frame(t):
    fr = BG.copy()
    dusk = seg(t, 8.5, 14.0) * 0.55                 # the warm room goes cold when it comes out
    clock(fr, t)
    v = draw_villain(fr, t, int(t * 8))
    # body: breathing + sinking
    br = 1 + 0.005 * np.sin(2 * np.pi * t / 3.2); sink = 7 * seg(t, 10.0, 15.5)
    footy = 756 * S
    Mb = np.float32([[1, 0, 0], [0, br, footy * (1 - br) + sink * S]])
    over(fr, warp(L_BODY, Mb))
    # arm + phone: scroll flicks, buzz, then droops
    el = apply(Mb, *P(262, 462))
    ang = 0.9 * np.sin(2 * np.pi * t / 1.4) * (1 - seg(t, 5.8, 6.0)) - 2.5 * seg(t, 15.8, 17.0)
    bz = (3.0 * np.sin(t * 95)) if 6.0 < t < 6.8 and (t % 0.4) < 0.28 else 0
    Ma = rot(el[0], el[1], ang, bz, 0, base=Mb)
    A = warp(L_ARM, Ma)
    lit = seg(t, 6.0, 6.1) * (1 - seg(t, 7.6, 8.2))
    if lit > 0:
        sc = warp(np.dstack([SCR] * 4), Ma)[..., 0] * A[..., 3]
        A[..., :3] = A[..., :3] * (1 - sc[..., None] * lit) + np.array([250, 235, 200], np.float32) * sc[..., None] * lit
    over(fr, A)
    # head: idle sway, flinch at the buzz, sinks, then turns up to the villain
    nk = apply(Mb, *P(345, 262))
    hd = (1.2 * np.sin(2 * np.pi * t / 4.1) - 5 * seg(t, 6.1, 6.3) * (1 - seg(t, 7.4, 8.4)) + 4 * seg(t, 10, 15.5) * (1 - seg(t, 16.6, 17.1))
          - 5 * seg(t, 16.6, 17.1))
    dy = -6 * S * seg(t, 6.1, 6.3) * (1 - seg(t, 7.4, 8.4))
    Mh = rot(nk[0], nk[1], hd, 0, dy, base=Mb)
    over(fr, warp(L_HEAD, Mh)); draw_eyes(fr, Mh, t)
    if lit > 0:                                      # phone light on his face
        g = np.zeros((H, W), np.float32); px, py = apply(Ma, *P(400, 330)); cv2.circle(g, (int(px), int(py - 120 * S)), int(160 * S), 1, -1)
        g = cv2.GaussianBlur(g, (0, 0), 60 * S)[..., None] * 0.22 * lit; fr[:] = np.minimum(255, fr + g * np.array([255, 230, 190], np.float32))
    if v is not None: villain_eyes(fr, t, v)
    if dusk > 0:
        fr[:] = fr * (1 - dusk) + (fr * np.array([0.75, 0.42, 0.48], np.float32) + np.array([30, 6, 10], np.float32)) * dusk
    yy, xx = np.mgrid[0:H, 0:W]; vig = ((xx - W / 2) ** 2 / (W * 0.7) ** 2 + (yy - H / 2) ** 2 / (H * 0.7) ** 2)
    fr *= (1 - np.clip(vig - 0.35, 0, 1)[..., None] * (0.25 + 0.6 * dusk))
    # camera: push in, pull back for the reveal, push to his face + its eyes
    z = 1 + 0.07 * seg(t, 0, 8) - 0.07 * seg(t, 8.5, 12) + 0.38 * seg(t, 14.5, 20.3)
    cx = 600 - 80 * seg(t, 8.5, 12) + 40 * seg(t, 14.5, 20.3); cy = 380 - 40 * seg(t, 8.5, 12) - 150 * seg(t, 14.5, 20.3)
    cw, chh = W / z, H / z; x0 = min(max(0, cx * S - cw / 2), W - cw); y0 = min(max(0, cy * S - chh / 2), H - chh)
    fr = cv2.warpAffine(fr, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fr = boil(fr, t)
    a = PILL[..., 3:4] / 255; h_, w_ = PILL.shape[:2]; fr[24:24 + h_, 30:30 + w_] = fr[24:24 + h_, 30:30 + w_] * (1 - a) + PILL[..., 2::-1] * a
    if t > 19.6: fr *= 1 - seg(t, 19.6, 20.5)
    return np.clip(fr, 0, 255).astype(np.uint8)


def audio():
    SR = 44100; N = int(TOTAL * SR); tt = np.arange(N) / SR; r = np.random.default_rng(4)
    def sine(f, d): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x)
    def env(n, rel): e = np.exp(-np.arange(n) / (SR * rel)); e[:60] *= np.linspace(0, 1, 60); return e
    mf = lambda m: 440 * 2 ** ((m - 69) / 12); mus = np.zeros(N)
    for b, ch in enumerate([[57, 60, 64], [53, 57, 60], [57, 60, 64], [53, 57, 60]]):     # warm, calm (0-8 s)
        i0, i1 = int(b * 2 * SR), int((b * 2 + 2.6) * SR); seg_ = tt[i0:i1] - b * 2; e = np.minimum(1, seg_ / 0.6) * np.exp(-np.maximum(0, seg_ - 2) * 3)
        for m_ in ch: mus[i0:i1] += 0.05 * e * np.sin(2 * np.pi * mf(m_ - 12) * seg_)
    warm = np.clip((9 - tt) / 1.5, 0, 1); mus *= warm
    dark = np.clip((tt - 8.3) / 2, 0, 1) * np.clip((20.4 - tt) / 0.8, 0, 1)
    mus += 0.11 * dark * (np.sin(2 * np.pi * 49 * tt) + 0.6 * np.sin(2 * np.pi * 73.4 * tt + 0.3 * np.sin(tt))) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * tt))
    mus += 0.03 * dark * np.sin(2 * np.pi * 466 * tt) * np.sin(2 * np.pi * 0.5 * tt) ** 2          # thin high tension
    fx = np.zeros(N)
    def add(t0, sig, g):
        i = int(t0 * SR)
        if 0 <= i < N: j = min(N, i + len(sig)); fx[i:j] += sig[:j - i] * g
    for s in range(0, 20):                                                               # clock ticks, fading under the drone
        add(s + 0.02, (r.uniform(-1, 1, 500) * env(500, 0.003) + sine(2200, 500 / SR) * env(500, 0.004)), 0.5 * (1 - 0.7 * min(1, max(0, (s - 8) / 4))))
    for k in range(2):                                                                   # phone buzz
        n = int(0.28 * SR); x = np.arange(n) / SR; add(6.0 + k * 0.4, np.sign(np.sin(2 * np.pi * 170 * x)) * 0.5 * np.sin(np.pi * x / 0.28), 0.5)
    n = int(4.5 * SR); x = np.arange(n) / SR                                              # smoke hiss rising out of him
    add(8.2, np.convolve(r.uniform(-1, 1, n), np.ones(25) / 25, 'same') * (x / 4.5) ** 1.5 * 3.0, 0.5)
    n = int(2.0 * SR); x = np.arange(n) / SR                                              # boom when the eyes open
    add(12.4, np.sin(2 * np.pi * (36 + 80 * np.exp(-x * 7)) * x) * np.exp(-x * 2.0), 1.0)
    for i, tb in enumerate(np.cumsum([0.9, 0.85, 0.8, 0.74, 0.68, 0.62, 0.56])):         # heartbeat speeding up
        for dd, g in ((0, 1.0), (0.16, 0.6)):
            n = int(0.25 * SR); x = np.arange(n) / SR; add(14.6 + tb + dd, np.sin(2 * np.pi * 52 * x) * np.exp(-x * 18), 0.9 * g)
    for name, sig in (('bg.wav', mus), ('sfx.wav', np.tanh(fx * 1.2) * 0.9)):
        a = (np.clip(sig, -1, 1) * 32767).astype(np.int16)
        with wave.open(os.path.join(WK, name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        for s in sys.argv[3:]: cv2.imwrite(os.path.join(WK, f'still_{s}.jpg'), frame(float(s)))
        sys.exit()
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          os.path.join(WK, 'v.mp4')], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('video', os.path.join(WK, 'v.mp4'))
