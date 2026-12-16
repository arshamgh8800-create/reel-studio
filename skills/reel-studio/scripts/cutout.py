#!/usr/bin/env python3
"""cutout.py - CUT-OUT ANIMATION in code (user 16 Dec: "the character must MOVE, not a statue").
One AI scene (character in place) + the same room EMPTY (plate) -> layers (body / head / forearm+phone),
animated in code: breathing, head turns, blinks + eyes (dots, or iris + pupil that look around), arm + phone
buzz, clock hands, rain on the window, line boil (hand-drawn looks only) - and the villain = black smoke that leaves
HIS OWN shoulders/back and becomes the shadow (no arms, no legs, angry yellow eyes). Zero credits per scene after 2 images.
Everything scene-specific lives in WORK/rig.json (examples: assets/dee_real/cutout/rig_B.json, rig_D.json).
usage: python3 cutout.py WORK [still t1 t2 ..]   (WORK has scene.jpg, plate.jpg, rig.json) -> WORK/v.mp4 bg.wav sfx.wav
"""
import os, sys, subprocess, wave, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui
from PIL import Image, ImageDraw

WK = sys.argv[1]; R = json.load(open(os.path.join(WK, 'rig.json')))
W, H, FPS, TOTAL = 1920, 1080, 30, 20.5
S = W / 1344
def P(x, y): return (x * S, y * S)
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))

scene = cv2.imread(os.path.join(WK, 'scene.jpg')); plate = cv2.imread(os.path.join(WK, 'plate.jpg'))

# ---------------- character mask ----------------
d = np.abs(scene.astype(int) - plate.astype(int)).sum(2)
m = ((d > 45) * 255).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
CH = np.zeros_like(m); cv2.drawContours(CH, [c for c in cs if cv2.contourArea(c) > 3000], -1, 255, -1)
CH = cv2.morphologyEx(CH, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
if R.get('grabcut'):          # plate not pixel-aligned: refine with GrabCut seeded by skin / white
    gc = np.full(CH.shape, cv2.GC_BGD, np.uint8); gc[cv2.dilate(CH, np.ones((15, 15))) > 0] = cv2.GC_PR_BGD; gc[CH > 0] = cv2.GC_PR_FGD
    A = scene.astype(int); core = ((A[..., 2] > 170) & (A[..., 1] > 110) & (A[..., 0] < 170) & (A[..., 2] - A[..., 0] > 50)) | (A.min(2) > 190)
    gc[cv2.erode((core & (CH > 0)).astype(np.uint8), np.ones((3, 3))) > 0] = cv2.GC_FGD
    cv2.grabCut(scene, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    r = ((gc == 1) | (gc == 3)).astype(np.uint8) * 255; cs, _ = cv2.findContours(r, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    CH = np.zeros_like(r); cv2.drawContours(CH, [max(cs, key=cv2.contourArea)], -1, 255, -1)
if R.get('phone_poly'): cv2.fillPoly(CH, [np.array(R['phone_poly'], np.int32)], 255)

# ---------------- face ----------------
SKIN = [int(v) for v in scene[R['skin_px'][1], R['skin_px'][0]]]
face = scene.copy(); EYE_MODE = R.get('eye_mode', 'dot')
if EYE_MODE == 'dot':
    EYES = R['eyes']; EYE = tuple(R.get('eye_col', (84, 128, 115)))
    for x, y, rx, ry in EYES: cv2.ellipse(face, (int(x), int(y)), (int(rx + 4), int(ry + 4)), 0, 0, 360, SKIN, -1)
else:                         # iris mode: find each white eye, fill its iris hole, keep the outline
    INT, IRIS = [], R['iris']                   # [x, y, r] per eye
    A = scene.astype(int); white = (A.min(2) > 185).astype(np.uint8)
    for ix, iy, ir in IRIS:
        n, lab, st, _ = cv2.connectedComponentsWithStats(white)
        best = max(range(1, n), key=lambda i: -((st[i][0] + st[i][2] / 2 - ix) ** 2 + (st[i][1] + st[i][3] / 2 - iy) ** 2) if st[i][4] > 200 else -1e12)
        e = (lab == best).astype(np.uint8); cv2.circle(e, (int(ix), int(iy)), int(ir + 1), 1, -1)
        cs, _ = cv2.findContours(e, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); E = np.zeros_like(e); cv2.drawContours(E, cs, -1, 1, -1)
        E = cv2.erode(E, np.ones((3, 3), np.uint8)); INT.append(E)
        face[E > 0] = R.get('sclera', (232, 236, 236))
    IRIS_COL = tuple(R.get('iris_col', (95, 140, 105)))

ARM = np.array(R['arm_poly'], np.int32)
armm = np.zeros_like(CH); cv2.fillPoly(armm, [ARM], 255)
if R.get('phone_poly'): cv2.fillPoly(armm, [np.array(R['phone_poly'], np.int32)], 255)
armm &= CH
hx0, hx1 = R['head_x']; headm = CH.copy(); headm[R['head_cut_y']:] = 0; headm[:, :hx0] = 0; headm[:, hx1:] = 0
bodym = CH & ~headm

if R.get('bg_from_scene'):    # background = the scene itself; only behind head + arm the (colour-matched) plate
    reg = cv2.dilate(headm | armm, np.ones((31, 31), np.uint8))
    ring = (cv2.dilate(reg, np.ones((41, 41), np.uint8)) > 0) & (reg == 0) & (CH == 0)
    gain = (scene[ring].astype(np.float32).mean(0) + 1) / (plate[ring].astype(np.float32).mean(0) + 1)
    pm = np.clip(plate.astype(np.float32) * gain, 0, 255)
    fa = cv2.GaussianBlur(reg.astype(np.float32) / 255, (0, 0), 6)[..., None]
    bgsrc = (scene * (1 - fa) + pm * fa).astype(np.uint8)
    for x0, y0, x1, y1 in R.get('plate_rects', []):   # e.g. the clock: take it from the plate (no painted hands)
        bgsrc[y0:y1, x0:x1] = pm[y0:y1, x0:x1].astype(np.uint8)
    bodym = bodym & ~armm
else:
    bgsrc = plate
body_src = cv2.inpaint(face, cv2.dilate(armm, np.ones((5, 5), np.uint8)), 6, cv2.INPAINT_TELEA)


def up(img, inter=cv2.INTER_CUBIC): return cv2.resize(img, (W, H), interpolation=inter)
def alpha(mask): return cv2.GaussianBlur(up(mask, cv2.INTER_LINEAR).astype(np.float32) / 255, (0, 0), 0.8)
BG = up(bgsrc).astype(np.float32)
L_BODY = np.dstack([up(body_src).astype(np.float32), alpha(bodym)])
L_ARM = np.dstack([up(scene).astype(np.float32), alpha(armm)])
A_HEAD = alpha(headm); HB = cv2.boundingRect(headm)


def warp(L, M): return cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def over(fr, L): a = L[..., 3:4]; fr[:] = fr * (1 - a) + L[..., :3] * a
def rot(cx, cy, deg, dx=0, dy=0, base=None):
    M = cv2.getRotationMatrix2D((cx, cy), deg, 1.0); M[0, 2] += dx; M[1, 2] += dy
    if base is not None: M = (np.vstack([base, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2]
    return M
def apply(M, x, y): return (M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2])


# ---------------- Dee's eyes ----------------
BLINKS = (1.6, 4.3, 9.4, 13.2, 18.1)
def gaze(t):
    """(dx, dy) in eye units: down at the phone, up at the buzz, up-right at the villain."""
    down = (1 - seg(t, 6.1, 6.3)) + seg(t, 8.5, 9.5) * (1 - seg(t, 16.7, 17.0))
    return 0.9 * seg(t, 16.7, 17.0) + 0.25 * np.sin(t * 0.9) * (1 - seg(t, 6, 6.2)), 0.7 * down - 0.8 * seg(t, 16.7, 17.0) - 0.5 * seg(t, 6.1, 6.3) * (1 - seg(t, 7.6, 8.4))
def head_img(t):
    """head layer for time t, eyes drawn in (base res), returned upscaled with alpha."""
    blink = any(abs(t - b) < 0.07 for b in BLINKS)
    wide = seg(t, 6.15, 6.3) * (1 - seg(t, 7.6, 8.4)) + 0.8 * seg(t, 16.8, 17.2)
    gx, gy = gaze(t); im = face.copy()
    if EYE_MODE == 'dot':
        for x, y, rx, ry in EYES:
            cx, cy = x + 3 * gx, y + 2.5 * gy
            if blink: cv2.ellipse(im, (int(cx), int(cy)), (int(rx * 1.2), 3), 0, 0, 180, (30, 36, 52), 2, cv2.LINE_AA)
            else: sc = 1 + 0.35 * wide; cv2.ellipse(im, (int(cx), int(cy)), (int(rx * sc), int(ry * sc)), 0, 0, 360, EYE, -1, cv2.LINE_AA)
    else:
        for E, (ix, iy, ir) in zip(INT, IRIS):
            ys, xs = np.nonzero(E); ex0, ex1, ey0, ey1 = xs.min(), xs.max(), ys.min(), ys.max()
            if blink:
                im[E > 0] = SKIN; cy = int((ey0 + ey1) / 2 + 3)
                cv2.line(im, (ex0, cy), (ex1, cy), (40, 40, 50), 3, cv2.LINE_AA); continue
            r = ir * (1 - 0.18 * wide)                 # fear = smaller iris, more white
            cx = ix + gx * (ex1 - ex0) * 0.22; cy = iy + gy * (ey1 - ey0) * 0.22
            lay = np.zeros_like(im); cv2.circle(lay, (int(cx), int(cy)), int(r), IRIS_COL, -1, cv2.LINE_AA)
            cv2.circle(lay, (int(cx), int(cy)), int(r * 0.5), (30, 34, 36), -1, cv2.LINE_AA)
            cv2.circle(lay, (int(cx + r * 0.35), int(cy - r * 0.35)), max(2, int(r * 0.22)), (245, 248, 248), -1, cv2.LINE_AA)
            msk = np.zeros(E.shape, np.uint8); cv2.circle(msk, (int(cx), int(cy)), int(r), 1, -1); msk &= E
            im[msk > 0] = lay[msk > 0]
    x, y, w, h = HB; pad = 12; x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(1344, x + w + pad), min(756, y + h + pad)
    big = BG_HEAD.copy(); X0, Y0, X1, Y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    big[Y0:Y1, X0:X1, :3] = cv2.resize(im[y0:y1, x0:x1], (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_CUBIC)
    return big
BG_HEAD = np.dstack([up(face).astype(np.float32), A_HEAD])


# ---------------- villain: metaball smoke out of his body ----------------
V = R['villain']; GW, GH = 480, 270; gy_, gx_ = np.mgrid[0:GH, 0:GW].astype(np.float32); GS = W / GW
def villain_field(t):
    grow = seg(t, 8.2, 14.0); lean = seg(t, 15.5, 18.5); vs = V.get('scale', 1.0)
    bx, by = V['back']; hx = bx + V['go'][0] * grow + V['lean'][0] * lean; hy = by + V['go'][1] * grow + V['lean'][1] * lean
    hr = (18 + 52 * grow + 8 * lean) * vs
    f = np.zeros((GH, GW), np.float32)
    def ball(x, y, r):
        X, Y, Rr = x * S / GS, y * S / GS, max(1.0, r * S / GS)
        f[:] += np.exp(-((gx_ - X) ** 2 + (gy_ - Y) ** 2) / (Rr * Rr))
    if t > 8.0:
        n = 9
        for i in range(n):                          # the column: from his back to the head (a body with no limbs)
            k = i / (n - 1); wob = np.sin(t * 2.2 + i * 0.9) * 10 * k * vs
            r = (10 + (hr * 0.9 - 10) * k ** 1.4) * min(1, (t - 8.0) / 1.2 + 0.2)
            if k <= grow + 0.15: ball(bx + (hx - bx) * k ** 0.8 + wob, by + (hy - by) * k, r)
        if grow > 0.3: ball(hx, hy, hr)
        rise = seg(t, 8.0, 10.5); fade = 1 - seg(t, 13.0, 15.0)
        for j, (sx, sy, dirx) in enumerate(V['streams']):   # smoke ribbons out of his shoulders / back
            if fade <= 0.05: continue
            for i in range(32):
                k = i / 31
                if k > rise: break
                x = sx + dirx * 90 * vs * k + np.sin(t * 2.4 - k * 6 + j) * 26 * k * vs
                ball(x, sy - 210 * vs * k, (17 - 10 * k + 2 * np.sin(t * 3 + i * 0.4)) * fade * vs)
    return f, (hx, hy, hr, grow, lean)


def draw_villain(fr, t, seed):
    f, (hx, hy, hr, grow, lean) = villain_field(t)
    if f.max() < 0.6: return None
    big = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    nz = cv2.resize(np.random.default_rng(seed).normal(0, 1, (34, 60)).astype(np.float32), (W, H)) * V.get('wobble', 0.06)
    body = ((big + nz) > 0.62).astype(np.uint8)
    if grow > 0.25:                                 # spiky head: three horn tips
        poly = []
        for ang, ln in ((-120, 1.55), (-90, 1.8), (-60, 1.5)):
            a = np.radians(ang + 8 * np.sin(t * 1.7)); bx_, by_ = hx * S, hy * S; r = hr * S
            poly.append(np.array([(bx_ + np.cos(a - .28) * r * .8, by_ + np.sin(a - .28) * r * .8), (bx_ + np.cos(a) * r * ln, by_ + np.sin(a) * r * ln),
                                  (bx_ + np.cos(a + .28) * r * .8, by_ + np.sin(a + .28) * r * .8)], np.int32))
        cv2.fillPoly(body, poly, 1)
    ew = V.get('edge_w', 7); edge = cv2.dilate(body, np.ones((ew, ew), np.uint8)) - body
    a = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1)[..., None]; e = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 0.8)[..., None]
    if V.get('edge_glow'):
        g = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 12)[..., None] * V['edge_glow'] * min(1, grow * 2 + 0.3)
        fr[:] = np.minimum(255, fr + g * np.array(V['edge'], np.float32))
    fr[:] = fr * (1 - a) + np.array(V['fill'], np.float32) * a
    fr[:] = fr * (1 - e) + np.array(V['edge'], np.float32) * e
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
        dc.polygon([(cx - sx * rx * 1.1, cy - ry * 1.2), (cx + sx * rx * 1.1, cy - ry * 1.2), (cx - sx * rx * 1.1, cy + ry * 0.15)], fill=255)
    a = (np.asarray(im).astype(np.float32) / 255) * (1 - np.asarray(cut).astype(np.float32) / 255)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    glow = cv2.GaussianBlur(a, (0, 0), 14)[..., None] * 0.6 * k
    fr[:] = np.minimum(255, fr + glow * np.array([30, 170, 255], np.float32))
    a = a[..., None]; fr[:] = fr * (1 - a) + np.array([40, 205, 255], np.float32) * a


# ---------------- room ----------------
def clock(fr, t):
    C = R['clock']; cx, cy = P(C['c'][0], C['c'][1]); rr = C['r'] / 112.8; col = tuple(C.get('col', (30, 36, 52)))
    for ang, ln, wd in ((np.radians(-90 + 240 + t * 0.008), 55, 7), (np.radians(-90 + 30 + t * 0.1), 78, 5), (np.radians(-90 + 6 * int(t + 12)), 88, 2.5)):
        cv2.line(fr, (int(cx), int(cy)), (int(cx + np.cos(ang) * ln * rr * S), int(cy + np.sin(ang) * ln * rr * S)), col, max(1, int(wd * rr * S)), cv2.LINE_AA)
    cv2.circle(fr, (int(cx), int(cy)), max(2, int(6 * rr * S)), col, -1, cv2.LINE_AA)


RAIN = np.random.default_rng(9).uniform(size=(140, 3))
def rain(fr, t):
    if not R.get('rain'): return
    x0, y0, x1, y1 = [v * S for v in R['rain']]; lay = np.zeros((H, W), np.float32)
    for u, v, sp in RAIN:
        x = x0 + u * (x1 - x0); y = y0 + ((v + t * (0.8 + sp * 0.6)) % 1) * (y1 - y0); ln = 18 + 22 * sp
        cv2.line(lay, (int(x), int(y)), (int(x - 4), int(y + ln)), 0.55, 1, cv2.LINE_AA)
    fr[:] = np.minimum(255, fr + lay[..., None] * np.array([150, 140, 125], np.float32))


def boil(fr, t):
    amp = R.get('boil', 1.3)
    if amp <= 0: return fr
    rng = np.random.default_rng(1000 + int(t * 8))
    nx = cv2.resize(rng.normal(0, 1, (12, 21)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * amp
    ny = cv2.resize(rng.normal(0, 1, (12, 21)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * amp
    xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return cv2.remap(fr, xx + nx, yy + ny, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def hud():
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if R.get('hud') == 'counters':                # small stat lines top-left inside the letterbox picture
        y = int(H * R.get('letterbox', 0) + 26); f = ui.font('s', 26)
        for lab, val, col in (('DAY', '3 / 66', (255, 200, 60)), ('FOCUS', '0 MIN', (240, 90, 140))):
            d.text((44, y), lab, font=f, fill=(200, 200, 205, 230)); d.text((44 + 110, y), val, font=f, fill=col + (255,)); y += 34
    else:
        f = ui.font('b', 30); txt = 'DAY 3 / 66'; w = int(f.getlength(txt)) + 56
        d.rounded_rectangle((40, 34, w + 40, 90), 28, fill=(40, 30, 28, 200)); d.ellipse((60, 54, 76, 70), fill=(255, 196, 40, 255))
        d.text((88, 62), txt, font=f, fill=(255, 245, 230, 255), anchor='lm')
    return np.asarray(im).astype(np.float32)
HUD = hud()


def frame(t):
    fr = BG.copy(); dusk = seg(t, 8.5, 14.0) * R.get('dusk', 0.55)
    clock(fr, t); rain(fr, t)
    v = draw_villain(fr, t, int(t * 8))
    if v is not None: villain_eyes(fr, t, v)          # behind him: he is in front of his own shadow
    br = 1 + 0.005 * np.sin(2 * np.pi * t / 3.2); sink = R.get('sink', 7) * seg(t, 10.0, 15.5); footy = 756 * S
    Mb = np.float32([[1, 0, 0], [0, br, footy * (1 - br) + sink * S]])
    over(fr, warp(L_BODY, Mb))
    el = apply(Mb, *P(*R['elbow']))
    ang = 0.9 * np.sin(2 * np.pi * t / 1.4) * (1 - seg(t, 5.8, 6.0)) - 2.5 * seg(t, 15.8, 17.0)
    bz = (3.0 * np.sin(t * 95)) if 6.0 < t < 6.8 and (t % 0.4) < 0.28 else 0
    Ma = rot(el[0], el[1], ang * R.get('arm_dir', 1), bz, 0, base=Mb); over(fr, warp(L_ARM, Ma))
    nk = apply(Mb, *P(*R['neck']))
    hd = (1.2 * np.sin(2 * np.pi * t / 4.1) - 5 * seg(t, 6.1, 6.3) * (1 - seg(t, 7.4, 8.4)) + 4 * seg(t, 10, 15.5) * (1 - seg(t, 16.6, 17.1))
          - 5 * seg(t, 16.6, 17.1))
    dy = -6 * S * seg(t, 6.1, 6.3) * (1 - seg(t, 7.4, 8.4))
    over(fr, warp(head_img(t), rot(nk[0], nk[1], hd, 0, dy, base=Mb)))
    lit = seg(t, 6.0, 6.1) * (1 - seg(t, 7.6, 8.2))
    if lit > 0:                                      # phone light on his face
        g = np.zeros((H, W), np.float32); px, py = apply(Ma, *P(*R['phone_c'])); cv2.circle(g, (int(px), int(py - 120 * S)), int(160 * S), 1, -1)
        g = cv2.GaussianBlur(g, (0, 0), 60 * S)[..., None] * 0.22 * lit; fr[:] = np.minimum(255, fr + g * np.array([255, 230, 190], np.float32))
    if dusk > 0:
        mul, add = R.get('dusk_mul', (0.75, 0.42, 0.48)), R.get('dusk_add', (30, 6, 10))
        fr[:] = fr * (1 - dusk) + (fr * np.array(mul, np.float32) + np.array(add, np.float32)) * dusk
    yy, xx = np.mgrid[0:H, 0:W]; vig = ((xx - W / 2) ** 2 / (W * 0.7) ** 2 + (yy - H / 2) ** 2 / (H * 0.7) ** 2)
    fr *= (1 - np.clip(vig - 0.35, 0, 1)[..., None] * (0.25 + 0.6 * dusk))
    c0, c1 = R['cam']                                # camera: push in, pull back for the reveal, push to his face + its eyes
    z = 1 + 0.07 * seg(t, 0, 8) - 0.07 * seg(t, 8.5, 12) + 0.38 * seg(t, 14.5, 20.3)
    cx = c0[0] - 80 * seg(t, 8.5, 12) + (c1[0] - c0[0] + 80) * seg(t, 14.5, 20.3); cy = c0[1] - 40 * seg(t, 8.5, 12) + (c1[1] - c0[1] + 40) * seg(t, 14.5, 20.3)
    cw, chh = W / z, H / z; x0 = min(max(0, cx * S - cw / 2), W - cw); y0 = min(max(0, cy * S - chh / 2), H - chh)
    fr = cv2.warpAffine(fr, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fr = boil(fr, t)
    lb = int(H * R.get('letterbox', 0))
    if lb: fr[:lb] = 0; fr[H - lb:] = 0
    a = HUD[..., 3:4] / 255; fr[:] = fr * (1 - a) + HUD[..., 2::-1] * a
    if t > 19.6: fr *= 1 - seg(t, 19.6, 20.5)
    return np.clip(fr, 0, 255).astype(np.uint8)


def audio():
    SR = 44100; N = int(TOTAL * SR); tt = np.arange(N) / SR; r = np.random.default_rng(4)
    def sine(f, d): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x)
    def env(n, rel): e = np.exp(-np.arange(n) / (SR * rel)); e[:60] *= np.linspace(0, 1, 60); return e
    mf = lambda m: 440 * 2 ** ((m - 69) / 12); mus = np.zeros(N)
    for b, ch in enumerate([[57, 60, 64], [53, 57, 60], [57, 60, 64], [53, 57, 60]]):
        i0, i1 = int(b * 2 * SR), int((b * 2 + 2.6) * SR); sg = tt[i0:i1] - b * 2; e = np.minimum(1, sg / 0.6) * np.exp(-np.maximum(0, sg - 2) * 3)
        for m_ in ch: mus[i0:i1] += 0.05 * e * np.sin(2 * np.pi * mf(m_ - 12) * sg)
    mus *= np.clip((9 - tt) / 1.5, 0, 1)
    dark = np.clip((tt - 8.3) / 2, 0, 1) * np.clip((20.4 - tt) / 0.8, 0, 1)
    mus += 0.11 * dark * (np.sin(2 * np.pi * 49 * tt) + 0.6 * np.sin(2 * np.pi * 73.4 * tt + 0.3 * np.sin(tt))) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * tt))
    mus += 0.03 * dark * np.sin(2 * np.pi * 466 * tt) * np.sin(2 * np.pi * 0.5 * tt) ** 2
    if R.get('rain'): mus += 0.035 * np.convolve(r.uniform(-1, 1, N), np.ones(9) / 9, 'same')        # rain bed
    fx = np.zeros(N)
    def add(t0, sig, g):
        i = int(t0 * SR)
        if 0 <= i < N: j = min(N, i + len(sig)); fx[i:j] += sig[:j - i] * g
    for s in range(0, 20):
        add(s + 0.02, (r.uniform(-1, 1, 500) * env(500, 0.003) + sine(2200, 500 / SR) * env(500, 0.004)), 0.5 * (1 - 0.7 * min(1, max(0, (s - 8) / 4))))
    for k in range(2):
        n = int(0.28 * SR); x = np.arange(n) / SR; add(6.0 + k * 0.4, np.sign(np.sin(2 * np.pi * 170 * x)) * 0.5 * np.sin(np.pi * x / 0.28), 0.5)
    n = int(4.5 * SR); x = np.arange(n) / SR
    add(8.2, np.convolve(r.uniform(-1, 1, n), np.ones(25) / 25, 'same') * (x / 4.5) ** 1.5 * 3.0, 0.5)
    n = int(2.0 * SR); x = np.arange(n) / SR
    add(12.4, np.sin(2 * np.pi * (36 + 80 * np.exp(-x * 7)) * x) * np.exp(-x * 2.0), 1.0)
    for tb in np.cumsum([0.9, 0.85, 0.8, 0.74, 0.68, 0.62, 0.56]):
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
