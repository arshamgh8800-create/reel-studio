"""SHORT "IT STARTS WITH ONE" (user 16 Dec 2026) - STYLE E vertical (9:16, 1080x1920), no real footage, subtitles only while someone speaks.
Render: STYLE_E_VERT=1 python3 ../scripts/style_e.py startone_e.py WORK     (WORK/vo/*.wav + lines.json from the voices)
Shots = (start, end, draw(t, u, d, clips)).  Story: scenarios/shorts/startone.md.
"""
import math, os, sys
os.environ['STYLE_E_VERT'] = '1'
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from style_e import *
import kit_v4 as K

SKINB = np.array([190, 222, 255], np.float32)
CIGW = np.array([235, 238, 240], np.float32)
TOT = 41.5
INK = (40, 34, 38)

# ---------------- parts ----------------
cast5.POSES['smokeR'] = dict(cast5.POSES['idle'], ra=(40, -130), hand_r='fist')
cast5.POSES['sofa'] = dict(cast5.POSES['sit'], chair=False, tilt=6)
_F = {}
def fg(key, pose, mood, sc, flip=False):
    k = (key, pose, mood, round(sc, 3), flip)
    if k not in _F:
        im = cast5.figure(key, pose, mood=mood)
        if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32); f = np.dstack([a[..., 2::-1] * a[..., 3:4] / 255, a[..., 3:4] / 255])
        _F[k] = np.ascontiguousarray(f[:, ::-1]) if flip else f
    return _F[k]

def actor(fr, t, key, pose, mood, x, feet, sc=1.0, flip=False, dim=1.0, breathe=True):
    """returns map(image_x, image_y) -> screen point (unscaled figure coords, e.g. the hand tip)"""
    f = fg(key, pose, mood, sc, flip); h, w = f.shape[:2]
    br = 1 + (0.008 * math.sin(2 * math.pi * t / 3.6) if breathe else 0)
    x0, y0 = x - w / 2, feet - 830 * sc
    M = np.float32([[1, 0, x0], [0, br, y0 + 830 * sc * (1 - br)]])
    o = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR)
    fr[:] = fr * (1 - o[..., 3:4]) + o[..., :3] * dim
    return lambda ix, iy: ((x0 + (w - ix * sc) if flip else x0 + ix * sc), y0 + iy * sc)

def cig(fr, t, x, y, ang, ln=120, lit=1.0, w=11):
    """cigarette from (x,y) = the fingers, pointing at angle ang (deg, 0 = right, 90 = down); lit tip at the far end"""
    a = math.radians(ang); ex, ey = x + math.cos(a) * ln, y + math.sin(a) * ln
    cv2.line(fr, P(x, y), P(ex, ey), (30, 40, 50), w + 4, cv2.LINE_AA)
    cv2.line(fr, P(x, y), P(ex, ey), (235.0, 238.0, 240.0), w, cv2.LINE_AA)
    cv2.line(fr, P(x, y), P(x + math.cos(a) * ln * 0.28, y + math.sin(a) * ln * 0.28), (110, 160, 205), w, cv2.LINE_AA)   # filter
    if lit > 0:
        g = np.zeros((H, W), np.float32); cv2.circle(g, P(ex, ey), 16, 1, -1, cv2.LINE_AA)
        fr[:] = np.minimum(255, fr + cv2.GaussianBlur(g, (0, 0), 14)[..., None] * np.array([40, 110, 255], np.float32) * (1.0 + 0.2 * math.sin(t * 9)) * lit)
        cv2.circle(fr, P(ex, ey), int(w * 0.55), (40, 120, 255), -1, cv2.LINE_AA)
    return ex, ey

def wisp(fr, t, x, y, n=7, height=420, alpha=0.5, drift=1.0, size=1.0):
    m = np.zeros((H, W), np.float32)
    for i in range(n):
        ph = (t * 0.35 + i / n) % 1; px = x + 34 * math.sin(ph * 7 + i * 1.7) * (0.4 + ph * 2) * drift; py = y - ph * height
        cv2.circle(m, P(px, py), int((8 + ph * 46) * size), (1 - ph) ** 1.3, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 9 * size)[..., None] * alpha
    fr[:] = fr * (1 - m) + np.array([200, 198, 205], np.float32) * m

_SM = None
def smoke(fr, t, level, tint=(172, 170, 178), amax=0.88, ydrift=0.0):
    """room smoke: level 0 none .. 1.3 everything"""
    global _SM
    if _SM is None:
        rng = np.random.default_rng(11); a = np.zeros((H // 4, W // 4), np.float32)
        for s_, wt in ((40, 1.0), (80, 0.8), (160, 0.6), (320, 0.4)):
            a += wt * cv2.resize(rng.random((H // s_ + 3, W // s_ + 3)).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
        _SM = (a - a.min()) / (a.max() - a.min())
    if level <= 0: return
    a = np.roll(np.roll(_SM, int(t * 9) % _SM.shape[0], axis=0), int(t * 6) % _SM.shape[1], axis=1)
    m = np.clip((a - (1.0 - level)) * 2.4, 0, 1); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 18)[..., None] * amax
    fr[:] = fr * (1 - m) + np.array(tint, np.float32) * m

def sub(fr, t, spk, s, t0, t1):
    """subtitle ONLY while someone speaks (user 16 Dec). spk 'shadow' = red-tinted, 'dee' = white."""
    if not (t0 <= t < t1): return
    k = min(1, (t - t0) / 0.12)
    im = text_img(s, 58, 'Bold', (255, 120, 120) if spk == 'shadow' else (250, 250, 250))
    h_, w_ = im.shape[:2]; cx, cy = W / 2, 1560
    rrect(fr, int(cx - w_ / 2 - 34), int(cy - h_ / 2 - 14), int(cx + w_ / 2 + 34), int(cy + h_ / 2 + 14), (8, 8, 12), 30, 0.62 * k)
    paste(fr, im, cx, cy, k)

def wobble(fr, t, amp=1.0):
    """drunk / dizzy: rotation sway + double vision"""
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 4.5 * amp * math.sin(t * 2.3), 1.04 + 0.02 * amp * math.sin(t * 1.7))
    a = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    M2 = cv2.getRotationMatrix2D((W / 2, H / 2), -3.5 * amp * math.sin(t * 2.9 + 1), 1.0)
    b = cv2.warpAffine(fr, M2, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fr[:] = a * 0.62 + b * 0.38
    fr[..., 2] = np.roll(fr[..., 2], int(10 * amp), axis=1)

def card(fr, s, k=1.0, size=130, sub_=None):
    fr[:] = 0
    paste(fr, text_img(s, size, handw=True, col=(245, 245, 240), maxw=900), W / 2, H / 2 - 40, k)
    if sub_: paste(fr, text_img(sub_, 38, 'SemiBold', (165, 165, 172), maxw=900), W / 2, 1480, k)
    return fr

# ---------------- heads ----------------
_H = {}
def head_img(mood, r, aged=False):
    k = (mood, r, aged)
    if k in _H: return _H[k]
    im = np.array(cast5.head('dee', mood, r))
    if aged:
        rgb = im[..., :3].astype(np.int32); sk = (np.abs(rgb - np.array([255, 222, 190])).sum(2) < 30) & (im[..., 3] > 200)
        im[sk, :3] = (216, 192, 150)                                                    # grey-yellow, unhealthy
        cx, cy = int(1.5 * r), int(1.3 * r); ln = (128, 96, 72, 255); lw = max(2, int(r * 0.014))
        for sx in (-1, 1):
            cv2.polylines(im, [np.array([[cx + sx * .11 * r, cy + .26 * r], [cx + sx * .2 * r, cy + .42 * r], [cx + sx * .2 * r, cy + .6 * r]]).astype(np.int32)], False, ln, lw, cv2.LINE_AA)
            for k2 in range(2): cv2.line(im, (cx + sx * int(.5 * r), cy + int((.1 + .05 * k2) * r)), (cx + sx * int(.58 * r), cy + int((.17 + .08 * k2) * r)), ln, lw, cv2.LINE_AA)
            cv2.ellipse(im, (cx + sx * int(.3 * r), cy + int(.19 * r)), (int(.18 * r), int(.07 * r)), 0, 0, 180, (96, 62, 100, 255), max(3, int(r * .03)), cv2.LINE_AA)
        wh = (rgb.min(2) > 225) & (im[..., 3] > 200) & (np.abs(np.mgrid[0:im.shape[0], 0:im.shape[1]][0] - (cy + .03 * r)) < .16 * r)
        im[wh, :3] = (222, 70, 64)                                                      # red, tired eyes
        rng = np.random.default_rng(4)
        for _ in range(260):
            a_ = rng.uniform(0.15, 0.85) * math.pi; rr = rng.uniform(.5, .95) * r
            x_, y_ = int(cx + math.cos(a_) * rr * 0.9), int(cy + math.sin(a_) * rr * 0.95)
            if 0 <= y_ < im.shape[0] and 0 <= x_ < im.shape[1] and sk[y_, x_] and y_ > cy + .55 * r: im[y_, x_, :3] = (150, 130, 110)
    a = im.astype(np.float32); _H[k] = np.dstack([a[..., 2::-1] * a[..., 3:4] / 255, a[..., 3:4] / 255]); return _H[k]

def head(fr, mood, cx, cy, r, aged=False, rot=0.0):
    im = head_img(mood, r, aged)
    if rot:
        M = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), rot, 1.0); im = cv2.warpAffine(im, M, (im.shape[1], im.shape[0]))
    paste(fr, im, cx, cy)

def mouth_xy(cx, cy, r): return cx + 0.04 * r, cy + 0.52 * r

def bust(fr, cx, cy, r, aged=False):
    """shoulders + neck under a close-up head"""
    jac = np.array([255, 130, 80], np.float32) * (0.78 if aged else 1.0)
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, P(cx, cy + r * 1.85), P(r * 1.45, r * 1.0), 0, 0, 360, 1, -1, cv2.LINE_AA)
    cv2.rectangle(m, P(cx - r * .3, cy + r * .6), P(cx + r * .3, cy + r * 1.2), 1, -1)
    skin = np.zeros((H, W), np.float32); cv2.rectangle(skin, P(cx - r * .27, cy + r * .6), P(cx + r * .27, cy + r * 1.2), 1, -1)
    ol = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - ol) + np.array([36, 30, 30], np.float32) * ol
    mm = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - mm) + jac * mm
    cv2.rectangle(fr, P(cx - r * .09, cy + r * 1.28), P(cx + r * .09, cy + r * 2.9), (240, 240, 240) if not aged else (200, 200, 205), -1)
    sk = cv2.GaussianBlur(skin, (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - sk) + (SKINB * (0.88 if aged else 1.0)) * sk
    cv2.line(fr, P(cx - r * .27, cy + r * .6), P(cx - r * .27, cy + r * 1.2), (36, 30, 30), 5, cv2.LINE_AA); cv2.line(fr, P(cx + r * .27, cy + r * .6), P(cx + r * .27, cy + r * 1.2), (36, 30, 30), 5, cv2.LINE_AA)

def fist_cig(fr, t, x, y, ang, sleeve=(60, 60, 220), s=1.0, lit=1.0, ln=170):
    """a hand holding a cigarette at (x,y); forearm to the lower right; ang = direction of the cigarette"""
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, P(x + 70 * s, y + 38 * s), P(78 * s, 52 * s), 20, 0, 360, 1, -1, cv2.LINE_AA)
    for k_ in range(3): cv2.ellipse(m, P(x + 8 * s, y + (k_ - 1) * 30 * s), P(52 * s, 17 * s), 4, 0, 360, 1, -1, cv2.LINE_AA)
    cv2.line(m, P(x + 100 * s, y + 70 * s), P(x + 520 * s, y + 360 * s), 1, int(110 * s), cv2.LINE_AA)
    ol = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - ol) + np.array([38, 34, 36], np.float32) * ol
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - m) + SKINB * 0.95 * m
    sl = np.zeros((H, W), np.float32); cv2.line(sl, P(x + 330 * s, y + 235 * s), P(x + 900 * s, y + 620 * s), 1, int(150 * s), cv2.LINE_AA)
    so = cv2.GaussianBlur(cv2.dilate(sl, np.ones((9, 9), np.uint8)), (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - so) + np.array([38, 34, 36], np.float32) * so
    sl = cv2.GaussianBlur(sl, (0, 0), 1.2)[..., None]; fr[:] = fr * (1 - sl) + np.array(sleeve, np.float32) * sl
    return cig(fr, t, x - 10 * s, y, ang, ln * s, lit, int(14 * s))

# ---------------- rooms ----------------
def bg_party(t, blur=0):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    fr = (np.array([48, 26, 42], np.float32) * (1 - yy) + np.array([30, 22, 30], np.float32) * yy) * np.ones((1, W, 1), np.float32)
    fr[1500:] = (26, 20, 28); cv2.line(fr, (0, 1500), (W, 1500), (50, 40, 52), 4)
    sm = np.zeros((H // 8, W // 8, 3), np.float32)
    for i, (col, ph, sp) in enumerate((((210, 60, 230), 0.0, 0.7), ((235, 130, 40), 2.0, 0.5), ((200, 210, 40), 4.0, 0.6), ((120, 60, 255), 1.0, 0.8))):
        x_ = (0.5 + 0.42 * math.sin(t * sp + ph)) * W / 8; y_ = (0.34 + 0.2 * math.cos(t * sp * 0.8 + ph)) * H / 8
        cv2.circle(sm, P(x_, y_), int(150 / 8 * 1.6), tuple(c * 0.62 for c in col), -1, cv2.LINE_AA)
    sm = cv2.GaussianBlur(sm, (0, 0), 14); fr += cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC) * (0.75 + 0.25 * math.sin(t * 6.0))
    for x in range(-20, W + 60, 62):                                              # string lights
        y = 230 + 70 * math.sin(x / W * math.pi); g = np.zeros((H, W), np.float32); cv2.circle(g, (x, int(y)), 7, 1, -1)
        cv2.circle(fr, (x, int(y)), 6, (140, 215, 255), -1, cv2.LINE_AA)
    cv2.line(fr, (0, 232), (W, 232), (40, 40, 46), 2, cv2.LINE_AA)
    cv2.rectangle(fr, (0, 1380), (360, 1500), (38, 52, 70), -1); cv2.rectangle(fr, (0, 1380), (360, 1394), (70, 92, 120), -1)      # table
    for i, (bx, col) in enumerate(((40, (60, 130, 60)), (110, (50, 80, 130)), (190, (70, 140, 90)), (270, (40, 70, 110)))):
        cv2.rectangle(fr, (bx, 1290), (bx + 46, 1380), col, -1); cv2.rectangle(fr, (bx + 15, 1236), (bx + 31, 1292), col, -1)
    for gx in range(0, 360, 90): cv2.rectangle(fr, (gx + 20, 1340), (gx + 52, 1380), (210, 80, 70), -1)                              # cups
    if blur: fr = cv2.GaussianBlur(fr, (0, 0), blur)
    return fr

def bg_street(t):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    fr = (np.array([54, 30, 22], np.float32) * (1 - yy) + np.array([34, 24, 26], np.float32) * yy) * np.ones((1, W, 1), np.float32)
    rng = np.random.default_rng(5); x = -30
    while x < W:
        w_ = int(rng.integers(150, 300)); h_ = int(rng.integers(520, 1000)); y0 = 1500 - h_
        cv2.rectangle(fr, (x, y0), (x + w_, 1500), (30, 24, 26), -1)
        for wy in range(y0 + 40, 1440, 90):
            for wx in range(x + 24, x + w_ - 40, 64):
                if rng.random() < 0.38: cv2.rectangle(fr, (wx, wy), (wx + 30, wy + 44), (110, 190, 235) if rng.random() < 0.6 else (150, 150, 235), -1)
        x += w_ + int(rng.integers(0, 40))
    fr[1500:] = (46, 42, 46); cv2.line(fr, (0, 1500), (W, 1500), (80, 78, 86), 5)
    lx = 880; cv2.line(fr, (lx, 1500), (lx, 560), (34, 34, 38), 14)
    g = np.zeros((H, W), np.float32); cv2.fillPoly(g, [np.array([[lx - 40, 590], [lx + 60, 590], [lx + 300, 1500], [lx - 380, 1500]])], 1)
    fr += cv2.GaussianBlur(g, (0, 0), 50)[..., None] * np.array([90, 150, 200], np.float32) * 0.5
    cv2.circle(fr, (lx - 20, 580), 28, (170, 230, 255), -1, cv2.LINE_AA)
    return fr

def bg_living(t):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    fr = (np.array([34, 30, 26], np.float32) * (1 - yy) + np.array([22, 20, 20], np.float32) * yy) * np.ones((1, W, 1), np.float32)
    fr[1500:] = (24, 22, 24)
    cv2.rectangle(fr, (60, 760), (980, 1500), (28, 34, 40), -1); cv2.rectangle(fr, (60, 760), (980, 800), (40, 48, 58), -1)         # armchair back
    cv2.rectangle(fr, (0, 520), (150, 880), (26, 26, 30), -1); cv2.rectangle(fr, (14, 534), (136, 866), (200 + 40 * math.sin(t * 13), 180, 150), -1)  # TV at the left edge
    for y in range(534, 866, 9): cv2.line(fr, (14, y), (136, y), (150, 130, 110), 1)
    return fr

def tv_light(fr, t, k=1.0):
    fl = 0.55 + 0.25 * math.sin(t * 11) * math.sin(t * 3.1) + 0.2 * (math.sin(t * 27) > 0.6)
    g = np.zeros((H, W), np.float32); cv2.circle(g, (0, 700), 900, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 160)[..., None]
    fr[:] = np.minimum(255, fr + g * np.array([230, 170, 90], np.float32) * 0.5 * fl * k)

def ashtray(fr, t, k=1.0):
    y = 1700
    E = np.zeros((H, W), np.float32); cv2.ellipse(E, (540, y), (300, 78), 0, 0, 360, 1, -1, cv2.LINE_AA)
    fr[:] = fr * (1 - E[..., None]) + np.array([60, 66, 74], np.float32) * E[..., None]
    cv2.ellipse(fr, (540, y - 8), (260, 56), 0, 0, 360, (28, 26, 30), -1, cv2.LINE_AA)
    rng = np.random.default_rng(9)
    for i in range(int(46 * k)):
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0, 1) ** 0.6; x = 540 + math.cos(a) * 230 * rr; yy_ = y - 14 + math.sin(a) * 40 * rr
        an = rng.uniform(0, 180); dx, dy = math.cos(math.radians(an)) * 30, math.sin(math.radians(an)) * 8
        cv2.line(fr, P(x - dx, yy_ - dy - 14 + 14 * (1 - rr) - 8), P(x + dx, yy_ + dy - 8), (170, 190, 205) if i % 3 else (110, 160, 205), 8, cv2.LINE_AA)
    cv2.line(fr, (520, y - 40), (620, y - 120), (235, 238, 240), 14, cv2.LINE_AA); cv2.circle(fr, (626, y - 126), 9, (40, 120, 255), -1, cv2.LINE_AA)

def dark(fr, k): fr *= (1 - k)

def tilt(fr, deg):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), deg, 1.12); fr[:] = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- shots ----------------
def party_wide(t, u):
    fr = bg_party(t)
    for x, key, pose, flipp in ((210, 'mo', 'cheer', False), (470, 'lu', 'idle', True), (760, 'x_friend', 'hip', False), (980, 'ob', 'cheer', True)):
        actor(fr, t, key, pose, 'happy', x, 1430, 0.5, flipp, dim=0.42)
    return fr

def sA(t, u, d, c):                 # 0-3: party, a friend holds a cigarette out to Dee (the picture IS the hook)
    fr = party_wide(t, u); smoke(fr, t, 0.35, (130, 110, 140), 0.35)
    actor(fr, t, 'dee', 'idle', 'idle:r', 330, 1590, 1.3)
    mp = actor(fr, t, 'ob', 'reach', 'smirk', 770, 1590, 1.3, flip=True)
    hx, hy = mp(640, 440); k = seg(u, 0.0, 0.5)
    cig(fr, t, hx + 70 * (1 - k), hy, 180, 120 * 1.3)
    wisp(fr, t, hx - 150 * 1.3 + 70 * (1 - k), hy - 6, 6, 380, 0.4)
    return finish(fr, t, 1.0 + 0.06 * u / d, beat=False)

def sB(t, u, d, c):                 # 3-6.8: close-up, the shadow rises behind his ear, the hand brings the cigarette
    fr = bg_party(t, 16); smoke(fr, t, 0.3, (120, 100, 130), 0.3)
    k = seg(u, 0.0, 1.2)
    K.shadow_man(fr, t, 860, 1620, 700 + 520 * k, lean=-190 * (0.4 + 0.6 * k), eyes=seg(u, 0.5, 0.9), alpha=seg(u, 0.0, 0.7), glow=0.9)
    bust(fr, 400, 880 + 10 * math.sin(t * 2), 285); head(fr, 'scared:r' if u > 1.6 else 'idle:r', 400, 880 + 10 * math.sin(t * 2), 285)
    hk = seg(u, 0.4, 2.2); fist_cig(fr, t, 900 - 270 * hk, 1170 - 160 * hk, 180, s=0.95)
    return finish(fr, t, 1.0 + 0.05 * u / d, beat=False)

def sC(t, u, d, c):                 # 6.8-9.5: he takes it, lights, drags
    fr = bg_party(t, 16)
    mx, my = mouth_xy(400, 880, 285)
    drag = seg(u, 1.0, 1.7) * (1 - seg(u, 1.9, 2.3))
    K.shadow_man(fr, t, 860, 1620, 1220, lean=-150, eyes=0.7, glow=0.9)
    bust(fr, 400, 880, 285); head(fr, 'scared:d' if u < 1.8 else 'scared', 400, 880, 285)
    cig(fr, t, mx - 6, my + 6, 20, 150, 1.0 + 1.4 * drag, 14)
    wisp(fr, t, mx + 140, my + 6, 6, 380, 0.5 * seg(u, 1.0, 1.4))
    smoke(fr, t, 0.3 + 0.5 * seg(u, 2.0, 2.7), (140, 138, 148), 0.5)
    return finish(fr, t, 1.04 + 0.05 * u / d, beat=False)

def sD(t, u, d, c):                 # 9.5-12.5: cough, the room tilts, the picture goes black
    fr = bg_party(t, 20)
    sh = 9 * math.sin(u * 34) * (1 - seg(u, 1.6, 2.3))
    K.shadow_man(fr, t, 860, 1620, 1220, lean=-150, eyes=0.6, glow=0.9, alpha=1 - seg(u, 0.6, 2.2))
    bust(fr, 400 + sh, 900, 285); head(fr, 'sleep', 400 + sh, 900, 285, rot=sh * 0.5)
    cig(fr, t, 120 + 200 * seg(u, 0.1, 0.9), 1000 + 700 * seg(u, 0.1, 0.9) ** 2, 80, 120, 0.9 * (1 - seg(u, 0.6, 1.0)))
    smoke(fr, t, 0.55 + 0.8 * seg(u, 0.0, 2.2), (136, 134, 144), 0.8)
    tilt(fr, 7 * math.sin(u * 2.2)); wobble(fr, t, 0.7 * seg(u, 0.5, 2.0)); dark(fr, seg(u, 2.0, 3.0))
    return finish(fr, t, 1.0, beat=False)

def sE(t, u, d, c):                 # 12.5-14.5 card
    return finish(card(np.zeros((H, W, 3), np.float32), 'A FEW DAYS\nLATER', seg(u, 0, 0.35), 120), t, 1.0, grain=False, beat=False)

def sF(t, u, d, c):                 # 14.5-19.8 street, everyone smokes, the shadow behind Dee
    fr = bg_street(t); k = seg(u, 0.0, 1.0)
    K.shadow_man(fr, t, 735, 1600, 1150 + 40 * k, lean=-190, eyes=seg(u, 0.1, 0.5), glow=0.95, alpha=min(1, u / 0.5 + 0.0))
    for key, x, flipp, sc in (('ob', 175, False, 1.1), ('mo', 930, True, 1.1)):
        mp = actor(fr, t, key, 'smokeR', 'smirk', x, 1590, sc, flipp)
        hx, hy = mp(403, 415)                                               # the raised hand, chest height
        ex, ey = cig(fr, t, hx, hy + 10, -80 - (10 if flipp else -10), 170 * sc, 1.4, 18)
        wisp(fr, t, ex, ey, 8, 620, 0.85, 1.3, 1.5)
    actor(fr, t, 'dee', 'idle', 'idle:l', 545, 1600, 1.3)
    smoke(fr, t, 0.28, (110, 100, 100), 0.28)
    return finish(fr, t, 1.0 + 0.05 * u / d, beat=False)

def sG(t, u, d, c):                 # 19.8-25: second one, dizzy, the shadow smiles
    fr = bg_street(t) * 0.8; fr = cv2.GaussianBlur(fr, (0, 0), 12)
    K.shadow_man(fr, t, 770, 1700, 1500, lean=-160, eyes=0.55 + 0.1 * math.sin(t * 2), glow=1.0)
    mx, my = mouth_xy(400, 900, 285)
    bust(fr, 400, 900, 285); head(fr, 'idle' if u < 1.1 else ('scared' if u < 2.4 else 'zombie'), 400, 900, 285)
    cig(fr, t, mx - 6, my + 6, 20, 150, 1.4, 14); wisp(fr, t, mx + 140, my, 6, 400, 0.5)
    smoke(fr, t, 0.35 + 0.35 * seg(u, 1.5, 4.0), (150, 146, 156), 0.55)
    wobble(fr, t, seg(u, 1.0, 2.2))
    return finish(fr, t, 1.0 + 0.04 * u / d, beat=False)

def sH(t, u, d, c):                 # 25-27 card
    return finish(card(np.zeros((H, W, 3), np.float32), 'YEARS\nLATER', seg(u, 0, 0.35)), t, 1.0, grain=False, beat=False)

def old(fr, t, cx, cy, r, mood='zombie'):
    bust(fr, cx, cy, r, aged=True); head(fr, mood, cx, cy, r, aged=True)

# ---- night living room: sofa + TV in front of him + table with a bowl of butts (user 17 Dec) ----
SOFA_X, SOFA_FEET, SOFA_SC = 690, 1640, 1.7
def bg_sofa(t):
    fr = np.zeros((H, W, 3), np.float32); yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    fr[:] = (np.array([30, 20, 16], np.float32) * (1 - yy) + np.array([20, 16, 16], np.float32) * yy)          # deep night wall (BGR)
    cv2.rectangle(fr, (620, 160), (1000, 640), (70, 44, 30), -1); cv2.rectangle(fr, (632, 172), (988, 628), (52, 34, 22), -1)   # night window
    cv2.line(fr, (810, 172), (810, 628), (70, 44, 30), 8); cv2.line(fr, (632, 400), (988, 400), (70, 44, 30), 8)
    cv2.circle(fr, (900, 270), 34, (190, 215, 225), -1, cv2.LINE_AA)
    fr[1480:] = (26, 24, 30); cv2.line(fr, (0, 1480), (W, 1480), (44, 40, 52), 4)                                 # floor
    # TV on a stand, seen at an angle, screen on the left side facing him
    cv2.rectangle(fr, (30, 1250), (330, 1480), (36, 40, 52), -1)
    scr = np.array([[40, 700], [330, 780], [330, 1230], [40, 1250]], np.int32)
    cv2.fillPoly(fr, [scr + np.array([[-14, -14], [8, -14], [8, 14], [-14, 14]])], (22, 22, 26), cv2.LINE_AA)
    fl = 0.8 + 0.2 * math.sin(t * 11) * math.sin(t * 2.3) + 0.1 * (math.sin(t * 29) > 0.7)
    cv2.fillPoly(fr, [scr], (np.array([255, 190, 90]) * fl).tolist(), cv2.LINE_AA)
    for y in range(760, 1200, 14): cv2.line(fr, (46, y + int((330 - 46) * 0.0)), (326, y + 36 * (1 if y > 700 else 0) - 20), (225 * fl, 160 * fl, 70 * fl), 1)
    cv2.circle(fr, (150, 980), 70, (255, 225, 160), -1, cv2.LINE_AA)                                              # a blank figure on screen
    return fr

def sofa_back(fr):
    x = SOFA_X
    for (x0, y0, x1, y1, c) in ((x - 330, 1010, x + 360, 1560, (52, 44, 78)), (x - 340, 960, x + 370, 1020, (66, 58, 96))):
        cv2.rectangle(fr, (x0, y0), (x1, y1), c, -1)
    cv2.rectangle(fr, (x - 340, 960), (x + 370, 1560), (26, 20, 34), 6)

def sofa_front(fr):
    x = SOFA_X
    cv2.rectangle(fr, (x - 360, 1420), (x + 400, 1640), (62, 52, 92), -1); cv2.rectangle(fr, (x - 360, 1420), (x + 400, 1640), (26, 20, 34), 6)   # seat
    cv2.rectangle(fr, (x + 300, 1180), (x + 420, 1640), (74, 62, 108), -1); cv2.rectangle(fr, (x + 300, 1180), (x + 420, 1640), (26, 20, 34), 6)   # arm rest

def coffee_table(fr, t, fill=1.0):
    cv2.rectangle(fr, (60, 1640), (520, 1676), (40, 62, 96), -1); cv2.rectangle(fr, (60, 1640), (520, 1676), (22, 24, 34), 5)   # table top
    for lx in (84, 480): cv2.rectangle(fr, (lx, 1676), (lx + 22, 1790), (30, 46, 72), -1)
    cx, y = 290, 1640                                                                                           # the bowl, heaped with butts
    rng = np.random.default_rng(21)
    cv2.ellipse(fr, (cx, y - 30), (150, 52), 0, 0, 180, (70, 70, 84), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (cx, y - 30), (150, 52), 0, 0, 180, (24, 22, 30), 5, cv2.LINE_AA)
    for i in range(int(95 * fill)):
        px = cx + rng.uniform(-125, 125); py = y - 32 - rng.uniform(0, 1) ** 1.5 * 58 * (1 - abs(px - cx) / 190)
        an = rng.uniform(-70, 70); ln = rng.uniform(26, 44)
        dx, dy = math.cos(math.radians(an)) * ln / 2, math.sin(math.radians(an)) * ln / 2
        col = (110, 160, 205) if i % 3 == 0 else (190, 205, 215)
        cv2.line(fr, P(px - dx, py - dy), P(px + dx, py + dy), (24, 22, 30), 11, cv2.LINE_AA); cv2.line(fr, P(px - dx, py - dy), P(px + dx, py + dy), col, 7, cv2.LINE_AA)
    cv2.ellipse(fr, (cx, y - 30), (150, 14), 0, 0, 180, (90, 90, 104), 6, cv2.LINE_AA)

def tv_glow(fr, t, k=1.0):
    fl = 0.7 + 0.3 * math.sin(t * 11) * math.sin(t * 2.3) + 0.12 * (math.sin(t * 29) > 0.7)
    g = np.zeros((H, W), np.float32); cv2.circle(g, (40, 1000), 760, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 140)[..., None]
    fr[:] = np.minimum(255, fr + g * np.array([255, 190, 90], np.float32) * 0.36 * fl * k)         # cool blue-white TV light
    fr[:] = fr * np.array([1.0, 0.96, 0.92], np.float32)

def sofa_scene(fr, t, u, laugh=0.0, shadow_a=1.0, shadow_h=1500, mood='zombie', smoke_lv=0.3):
    """Dee (old) on the sofa, facing the TV on the left, cigarette in his hand; nobody else; the shadow laughs behind the sofa"""
    lau = 16 * math.sin(t * 15) * laugh + 7 * math.sin(t * 9.3) * laugh                                       # silent laugh: shoulders shake
    sofa_back(fr)
    K.shadow_man(fr, t, SOFA_X + 40 + lau * 0.5, 1560, shadow_h, lean=-150 + lau, eyes=0.5 + 0.4 * laugh, glow=1.0, alpha=shadow_a)
    if laugh > 0.05 and shadow_a > 0.3:                                                                          # silent evil grin, jaw opening and closing
        gx, gy = K.head_xy(SOFA_X + 40 + lau * 0.5, 1560, shadow_h, -150 + lau); op = (0.5 + 0.5 * math.sin(t * 15)) * laugh
        gy += 0.052 * shadow_h; gw = 0.075 * shadow_h
        g = np.zeros((H, W), np.float32)
        cv2.ellipse(g, P(gx, gy), P(gw, 10 + 30 * op), 0, 0, 180, 1, -1, cv2.LINE_AA)
        cv2.ellipse(g, P(gx, gy), P(gw, 10 + 30 * op), 0, 0, 180, 1, 5, cv2.LINE_AA)
        for k_ in range(-3, 4): cv2.line(g, P(gx + k_ * gw / 3.6, gy), P(gx + k_ * gw / 3.6 + 4, gy + 14 + 6 * op), 0, 3, cv2.LINE_AA)
        a_ = (g * shadow_a * min(1, laugh * 2))[..., None]; fr[:] = fr * (1 - a_) + np.array([70, 70, 235], np.float32) * a_
    mp = actor(fr, t, 'dee', 'sofa', 'sad', SOFA_X - 20, SOFA_FEET - 110, SOFA_SC, flip=True)
    sofa_front(fr)
    # aged head over the young one (figure head centre at image (CX+4, SHY-116+dy), r = 112)
    hx, hy = mp(344, 382 + 150 - 116); r = int(112 * SOFA_SC)
    hh = head_img(mood if mood else 'sad', r, True)
    # the figure is flipped: draw the aged head mirrored
    hh = np.ascontiguousarray(hh[:, ::-1]); paste(fr, hh, hx - 0.0, hy)
    ex, ey = mp(504, 683)                                                                                   # hand on the knee holds the cigarette
    cx_, cy_ = cig(fr, t, ex, ey - 6, -78, 150, 1.2, 15)
    wisp(fr, t, cx_, cy_, 8, 700, 0.7, 1.3, 1.4)
    coffee_table(fr, t)
    smoke(fr, t, smoke_lv + 0.08 * math.sin(t), (120, 118, 126), 0.6)
    tv_glow(fr, t)
    return mp

def sI(t, u, d, c):                 # 27-32 years later: night, sofa, TV in front, butts bowl, flash-back to the party
    fr = bg_sofa(t); sofa_scene(fr, t, u, laugh=seg(u, 3.4, 4.2) * 0.8, shadow_a=seg(u, 3.0, 3.8), shadow_h=800 + 330 * seg(u, 3.2, 5.0),
                                mood='zombie:l' if u < 2.2 else 'sad')
    cough = 0.6 * max(0, math.sin((u - 0.55) * 30)) * (1 if 0.55 < u < 0.95 else 0)
    if cough: fr[:] = np.roll(fr, int(7 * math.sin(u * 60)), axis=0)
    fl = u - 1.6                                                           # 1 s flash-back: the party, warm + faded
    if 0 <= fl < 1.0:
        a = bg_party(t); smoke(a, t, 0.3, (130, 110, 140), 0.3); actor(a, t, 'dee', 'idle', 'idle:r', 330, 1590, 1.3)
        mp = actor(a, t, 'ob', 'reach', 'smirk', 770, 1590, 1.3, flip=True); hx, hy = mp(640, 440); cig(a, t, hx, hy, 180, 156)
        g = a.mean(axis=2, keepdims=True); a = (a * 0.4 + g * 0.6) * 1.35 + np.array([14, 30, 44], np.float32)
        kk = min(1, fl / 0.12) * (1 - seg(fl, 0.8, 1.0)); fr[:] = fr * (1 - kk) + a * kk
        fr[:] = fr + 70 * max(0, 1 - fl / 0.1) * (fl < 0.1)
    return finish(fr, t, 1.0 + 0.04 * u / d, beat=False)

def sJ(t, u, d, c):                 # 32-35.5 the shadow laughs at him, no sound
    fr = bg_sofa(t); sofa_scene(fr, t, u, laugh=1.0, shadow_h=1130, mood='sad', smoke_lv=0.3 + 0.2 * seg(u, 1.5, 3.5))
    return finish(fr, t, 1.0 + 0.04 * u / d, beat=False)

def sK(t, u, d, c):                 # 35.5-38 smoke fills everything, black
    fr = bg_sofa(t); sofa_scene(fr, t, u, laugh=1.0 - seg(u, 0.3, 1.4), shadow_a=1 - seg(u, 0.3, 1.4), shadow_h=1130, mood='sad', smoke_lv=0.8 + 0.7 * seg(u, 0.0, 1.6))
    dark(fr, seg(u, 1.4, 2.5)); return finish(fr, t, 1.0, beat=False)

def sL(t, u, d, c):                 # 38-41.5 end card
    fr = np.zeros((H, W, 3), np.float32)
    card(fr, 'IT STARTS\nWITH ONE.', seg(u, 0.1, 0.7), 150, 'Nearly 9 in 10 adults who smoke daily first tried it by age 18.\nU.S. Surgeon General, 2012')
    return finish(fr, t, 1.0 + 0.05 * u / d, grain=True, beat=False)

SHOTS = [(0.0, 3.0, sA), (3.0, 6.8, sB), (6.8, 9.5, sC), (9.5, 12.5, sD), (12.5, 14.5, sE), (14.5, 19.8, sF), (19.8, 25.0, sG),
         (25.0, 27.0, sH), (27.0, 32.0, sI), (32.0, 35.5, sJ), (35.5, 38.0, sK), (38.0, TOT, sL)]

# subtitles ride on top of every shot (only while a character speaks)
_inner = {s[0]: s[2] for s in SHOTS}
SUBS = [('shadow', 'Take it. Only kids say no.', 3.15, 6.5), ('shadow', 'Everyone does. We do.', 14.95, 17.4),
        ('shadow', 'See? Feels good.', 21.9, 23.9), ('dee', 'It was just one.', 30.0, 31.6), ('shadow', 'Take it. Only kids quit.', 32.3, 35.2)]
def _wrap(fn):
    def f(t, u, d, c):
        fr = fn(t, u, d, c)
        for spk, s, t0, t1 in SUBS: sub(fr, t, spk, s, t0, t1)
        return fr
    return f
SHOTS = [(a, b, _wrap(fn)) for a, b, fn in SHOTS]

# ---------------- sound ----------------
VO = [(3.15, 'shadow1', 'Take it. Only kids say no.'), (14.95, 'shadow2', 'Everyone does. We do.'), (21.9, 'shadow3', 'See? Feels good.'),
      (30.0, 'dee1', 'It was just one.'), (32.3, 'shadow4', 'Take it. Only kids quit.')]
SFX = [(0.05, 'whoosh'), (3.0, 'whoosh'), (3.3, 'boom'), (6.9, 'tick'), (7.7, 'crackle'), (9.8, 'cough'), (10.25, 'cough'), (10.7, 'cough'), (12.5, 'thud'),
       (19.9, 'whoosh'), (21.0, 'crackle'), (24.0, 'whoosh'), (25.0, 'thud'), (28.3, 'cough'), (28.6, 'cough'), (32.0, 'boom'), (35.6, 'whoosh'), (38.1, 'boom')]
SFX_GAIN = {'boom': 0.32, 'whoosh': 0.22, 'thud': 0.3, 'tick': 0.3, 'cough': 0.5, 'crackle': 0.5}
CUES = [(0.0, 12.5, 'dark_tense_pulse', 0.30), (14.0, 38.0, 'dark_tense_pulse', 0.36)]
QUIET = [(38.6, TOT)]
MUSIC = []
