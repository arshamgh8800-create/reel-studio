"""STYLE E v4 parts (E&S story formula, 16 Dec 2026). Import AFTER style_e.
- shadow_man(): the humanoid smoky figure of the NEW channel logo (head, long neck, broad shoulders, long arms, red rim glow,
  red slit eyes, body dissolves into smoke). Size = habit strength. Arms act (hand on shoulder, close the notebook, hug).
- threads(): the red THREAD = the replayed fight (Catmull-Rom curves with glow). scribble() = the short red flash.
- washer(), box(), sticky(), puddle(): props.  notebook_pov(): POV close-up of his hand writing (skin + blue sleeve + pen).
- closeup(): big Dee head.  real_full(): his real clip full frame + small REAL mark (the formula's POV insert).
- card(): black card, white hand-written letters.  dream(): faded warm wash for the DREAM shots.
All frames are BGR float32 1920x1080 like style_e; colours in BGR unless said.
"""
import math
import numpy as np, cv2
from PIL import Image
import style_e as E
import cast5

W, H = E.W, E.H
P = E.P
INK = (52, 48, 58)                 # RGB ink for text_img (hand-written)
RED = np.array([36, 36, 226], np.float32)
SKIN = np.array([190, 222, 255], np.float32)          # cast5 SKIN (255,222,190) RGB -> BGR
SLEEVE = np.array([255, 130, 80], np.float32)         # Dee's jacket tc (80,130,255) RGB -> BGR


# ---------------- the logo shadow ----------------
def _limb(m, pts, r0, r1, step=6):
    """thick tapering limb through pts (absolute px) on mask m, radius r0 -> r1, ends in a hand blob"""
    pts = np.array(pts, np.float32); seg_l = np.hypot(*np.diff(pts, axis=0).T); L = seg_l.sum()
    if L <= 0: return
    acc = 0
    for (a, b), l in zip(zip(pts[:-1], pts[1:]), seg_l):
        n = max(2, int(l / step))
        for i in range(n):
            f = i / n; x, y = a + (b - a) * f; r = r0 + (r1 - r0) * (acc + l * f) / L
            cv2.circle(m, P(x, y), max(1, int(r)), 1, -1, cv2.LINE_AA)
        acc += l
    hx, hy = pts[-1]; dx, dy = pts[-1] - pts[-2]; ang = math.degrees(math.atan2(dy, dx))
    cv2.ellipse(m, P(hx + dx / (np.hypot(dx, dy) + 1e-6) * r1 * 0.9, hy + dy / (np.hypot(dx, dy) + 1e-6) * r1 * 0.9),
                P(r1 * 2.0, r1 * 1.15), ang, 0, 360, 1, -1, cv2.LINE_AA)        # long flat hand
    for k in (-1, 0, 1):                                                         # three long fingers
        a2 = math.radians(ang + k * 16); x0, y0 = hx + math.cos(a2) * r1 * 2.2, hy + math.sin(a2) * r1 * 2.2
        cv2.line(m, P(x0, y0), P(x0 + math.cos(a2) * r1 * 1.6, y0 + math.sin(a2) * r1 * 1.6), 1, max(2, int(r1 * 0.45)), cv2.LINE_AA)

def shoulders(cx, base, h, lean=0.0):
    """absolute (left, right) shoulder joints of a shadow_man, to start custom arms from"""
    y = base - h + 0.30 * h; x = cx + lean * (base - y) / h
    return (x - 0.215 * h, y), (x + 0.215 * h, y)

def head_xy(cx, base, h, lean=0.0):
    y = base - h + 0.085 * h; return cx + lean * (base - y) / h, y

ARMS = False          # user 17 Dec: the shadow has NO arms (head + body only); it only tempts and sometimes talks

def _body_mask(cx, base, h, lean, arms):
    m = np.zeros((H, W), np.float32); y0 = base - h
    def X(xr, yr): y = y0 + yr * h; return cx + xr * h + lean * (base - y) / h, y
    cv2.ellipse(m, P(*X(0, 0.075)), P(0.07 * h, 0.077 * h), 0, 0, 360, 1, -1, cv2.LINE_AA)            # cranium
    jaw = [X(-0.068, 0.08), X(-0.05, 0.135), X(-0.024, 0.178), X(0.024, 0.178), X(0.05, 0.135), X(0.068, 0.08)]
    cv2.fillPoly(m, [np.array(jaw, np.int32)], 1, cv2.LINE_AA)
    neck = [X(-0.034, 0.15), X(-0.05, 0.245), X(0.05, 0.245), X(0.034, 0.15)]
    cv2.fillPoly(m, [np.array(neck, np.int32)], 1, cv2.LINE_AA)
    torso = [X(-0.06, 0.232), X(-0.19, 0.262), X(-0.232, 0.31), X(-0.19, 0.46), X(-0.135, 0.68), X(-0.14, 1.02),
             X(0.14, 1.02), X(0.135, 0.68), X(0.19, 0.46), X(0.232, 0.31), X(0.19, 0.262), X(0.06, 0.232)]
    cv2.fillPoly(m, [np.array(torso, np.int32)], 1, cv2.LINE_AA)
    sl, sr = shoulders(cx, base, h, lean)
    arms = arms or {}
    for side, s in (('l', sl), ('r', sr)):
        pts = arms.get(side)
        if pts is None:
            if not ARMS: continue
            sx = -1 if side == 'l' else 1
            pts = [(s[0] + sx * 0.05 * h, s[1] + 0.2 * h), (s[0] + sx * 0.045 * h, s[1] + 0.40 * h)]
        if pts: _limb(m, [s] + list(pts), 0.052 * h, 0.026 * h)
    return m

def _composite(fr, t, m, h, base, alpha, glow, eyes_at=None, eyes=1.0, fade=True, ambient=True):
    rng = np.random.default_rng(int(t * 10) + 7)
    nz = cv2.resize(rng.normal(0, 1, (27, 48)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 0.14
    m = np.clip(cv2.GaussianBlur(m, (0, 0), max(1.0, h * 0.006)) + nz * (m > 0.02), 0, 1)
    m = (m > 0.5).astype(np.float32); fill = m
    if fade:                                                                    # dissolve into smoke toward the base
        yy = np.arange(H, dtype=np.float32)[:, None]
        f = np.clip((base - yy) / (0.42 * h), 0, 1)
        smoke = cv2.resize(rng.random((54, 96)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        fill = m * np.clip(f * 1.6 - 0.25 + (smoke - 0.5) * 0.5 * (1 - f), 0, 1)        # dark smoke, ragged
        m = m * f ** 2.2                                                                  # the red rim fades first
    if ambient:
        amb = cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), h * 0.03)
        amb = cv2.resize(amb, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        fr[:] = np.minimum(255, fr + amb * np.array([18, 16, 120], np.float32) * 0.9 * glow * alpha)
    rim = cv2.GaussianBlur(m, (0, 0), max(2, h * 0.018))[..., None]
    fr[:] = np.minimum(255, fr + rim * RED * 1.0 * glow * alpha)
    a = cv2.GaussianBlur(fill, (0, 0), 1.3)[..., None] * alpha
    fr[:] = fr * (1 - a) + np.array([6, 5, 8], np.float32) * a
    if eyes_at and eyes > 0:
        (hx, hy) = eyes_at; ey = np.zeros((H, W), np.float32)
        for sx in (-1, 1):
            cv2.ellipse(ey, P(hx + sx * 0.031 * h, hy + 0.004 * h), P(max(2, 0.024 * h), max(1, 0.0085 * h * eyes)), 12 * sx, 0, 360, 1, -1, cv2.LINE_AA)
        ey *= alpha
        fr[:] = np.minimum(255, fr + cv2.GaussianBlur(ey, (0, 0), max(2, 0.012 * h))[..., None] * np.array([50, 50, 255], np.float32) * 1.8)
        fr[:] = fr * (1 - ey[..., None]) + np.array([120, 130, 255], np.float32) * ey[..., None]

def shadow_man(fr, t, cx, base, h, lean=0.0, arms=None, eyes=1.0, alpha=1.0, glow=1.0, fade=True):
    """cx = x of the body at its base, base = y where it dissolves, h = full height in px (size = habit strength).
    lean = px the head leans right (+) / left (-). arms = {'l': [(x,y),...], 'r': [...]} absolute points AFTER the shoulder
    ([] hides an arm, None = hanging)."""
    if h < 8 or alpha <= 0: return
    m = _body_mask(cx, base, h, lean, arms)
    _composite(fr, t, m, h, base, alpha, glow, head_xy(cx, base, h, lean), eyes, fade)

def shadow_arm(fr, t, start, pts, h, alpha=1.0, glow=1.0):
    """one arm drawn ON TOP (in front of Dee), e.g. the hug. start = its shoulder point, h = the shadow's height."""
    m = np.zeros((H, W), np.float32); _limb(m, [start] + list(pts), 0.062 * h, 0.03 * h)
    _composite(fr, t, m, h, H * 4, alpha, glow, None, 0, fade=False, ambient=False)


# ---------------- red thread ----------------
def _catmull(pts, k=18):
    p = np.array(pts, np.float32)
    if len(p) < 3: return p
    p = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for s in np.linspace(0, 1, k, endpoint=False):
            s2, s3 = s * s, s * s * s
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2 + (-p0 + 3 * p1 - 3 * p2 + p3) * s3))
    out.append(p[-2]); return np.array(out, np.float32)

def thread_path(seed, src, box, n=7):
    rng = np.random.default_rng(seed); pts = [src]
    for _ in range(n): pts.append((rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])))
    return pts

def threads(fr, paths, width=4, alpha=1.0, reveal=1.0, glow=1.0):
    if alpha <= 0: return
    m = np.zeros((H, W), np.float32)
    for pts in paths:
        cs = _catmull(pts); n = max(2, int(len(cs) * reveal))
        cv2.polylines(m, [cs[:n].astype(np.int32)], False, 1, width, cv2.LINE_AA)
    g = cv2.GaussianBlur(m, (0, 0), 9)[..., None]
    fr[:] = np.minimum(255, fr + g * RED * 1.3 * glow * alpha)
    a = m[..., None] * alpha; fr[:] = fr * (1 - a) + RED * a

def scribble(fr, t, cx, cy, rx=80, ry=40, alpha=1.0, seed=0):
    rng = np.random.default_rng(int(t * 8) + seed)
    pts = [(cx + rx * math.cos(a) + rng.normal(0, rx * 0.12), cy + ry * math.sin(a * 1.3) + rng.normal(0, ry * 0.15)) for a in np.linspace(0, 14, 40)]
    threads(fr, [pts], 4, alpha)


# ---------------- props ----------------
def washer(fr, x, floor=E.FLOOR, w=330, h=400, dead=True):
    y = floor - h
    E.rrect(fr, x, y, x + w, floor, (74, 74, 80), 16)
    cv2.rectangle(fr, (x + 10, y + 12), (x + w - 10, y + 70), (60, 60, 66), -1)
    cv2.circle(fr, (x + w - 48, y + 41), 18, (46, 46, 52), -1, cv2.LINE_AA)
    cv2.circle(fr, (x + 40, y + 41), 7, (30, 30, 90) if dead else (60, 200, 60), -1, cv2.LINE_AA)    # power light: off
    cx, cy = x + w // 2, y + 70 + (h - 70) // 2
    cv2.circle(fr, (cx, cy), int(w * 0.36), (98, 98, 106), -1, cv2.LINE_AA)
    cv2.circle(fr, (cx, cy), int(w * 0.27), (34, 36, 42), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (cx - 20, cy - 22), (int(w * 0.12), int(w * 0.05)), -30, 0, 360, (64, 66, 74), -1, cv2.LINE_AA)

def puddle(fr, cx, cy, rx=260, ry=34):
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (cx, cy), (rx, ry), 0, 0, 360, 1, -1, cv2.LINE_AA)
    cv2.ellipse(m, (cx + rx // 2, cy + 8), (rx // 2, ry // 2), 0, 0, 360, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    fr[:] = fr * (1 - m * 0.8) + np.array([70, 52, 38], np.float32) * m * 0.8
    cv2.ellipse(fr, (cx - rx // 3, cy - 6), (rx // 4, 5), 0, 0, 360, (120, 100, 80), -1, cv2.LINE_AA)

def box(fr, x, floor=E.FLOOR, w=360, h=420, label='NEW'):
    E.rrect(fr, x, floor - h, x + w, floor, (44, 74, 104), 6)
    cv2.rectangle(fr, (x + w // 2 - 22, floor - h), (x + w // 2 + 22, floor), (60, 96, 132), -1)
    E.paste(fr, E.text_img(label, 44, 'Bold', (40, 30, 24)), x + w // 2, floor - h // 2)

def sticky(fr, cx, cy, s, size=150, ang=-4):
    im = np.zeros((size, size, 4), np.float32); im[..., :3] = (120, 220, 245); im[..., 3] = 1
    t = E.text_img(s, int(size * 0.3), handw=True, col=INK)
    th, tw = t.shape[:2]; y0, x0 = (size - th) // 2, (size - tw) // 2
    if tw < size:
        sub = im[y0:y0 + th, x0:x0 + tw]; a = t[..., 3:4]; sub[..., :3] = sub[..., :3] * (1 - a) + t[..., :3] * a
    M = cv2.getRotationMatrix2D((size / 2, size / 2), ang, 1.0)
    im = cv2.warpAffine(im, M, (size, size)); E.paste(fr, im, cx, cy)

def chair(fr, x, floor=E.FLOOR):
    cv2.rectangle(fr, (x - 90, floor - 300), (x - 70, floor), (36, 36, 40), -1)
    cv2.rectangle(fr, (x - 90, floor - 300), (x + 80, floor - 280), (44, 44, 50), -1)
    cv2.rectangle(fr, (x - 90, floor - 150), (x + 90, floor - 128), (50, 50, 56), -1)
    cv2.rectangle(fr, (x + 70, floor - 128), (x + 90, floor), (36, 36, 40), -1)


# ---------------- close-ups ----------------
def notebook_pov(fr, lines, reveal=1.0, pen_at=None, hand=True, page_col=(196, 226, 240), ang=-3, size=70):
    """POV close-up of his notebook page: lines = [(text, size or None, colour RGB or None)], hand-written.
    pen_at = (x, y) of the pen tip (default: end of the last line)."""
    fr[:] = np.array([24, 24, 28], np.float32)
    pg = np.zeros((H, W), np.float32); poly = cv2.boxPoints(((W / 2, H / 2 + 30), (W * 0.78, H * 1.05), ang))
    cv2.fillPoly(pg, [poly.astype(np.int32)], 1, cv2.LINE_AA)
    sh = cv2.GaussianBlur(np.roll(np.roll(pg, 18, 0), 14, 1), (0, 0), 14)[..., None]
    fr[:] = fr * (1 - 0.6 * sh)
    pgc = pg[..., None]; fr[:] = fr * (1 - pgc) + np.array(page_col, np.float32) * pgc
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, 1.0)
    rl = np.zeros((H, W), np.float32)
    for y in range(150, H, 92): cv2.line(rl, (0, y), (W, y), 1, 2, cv2.LINE_AA)
    rl = cv2.warpAffine(rl, M, (W, H)) * pg
    fr[:] = fr * (1 - rl[..., None] * 0.35) + np.array([210, 170, 140], np.float32) * rl[..., None] * 0.35
    y = 250; last = (W / 2, y)
    for i, (s, sz, col) in enumerate(lines):
        sz = sz or size; im = E.text_img(s, sz, handw=True, col=col or INK)
        im = cv2.warpAffine(im, cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), ang, 1.0), (im.shape[1], im.shape[0]))
        rv = 1.0 if i < len(lines) - 1 else reveal
        x0 = 330 + (i * 6); E.paste(fr, im, x0, y, anchor='l', reveal=rv)
        last = (x0 + im.shape[1] * rv, y + sz * 0.15); y += int(sz * 1.55)
    if hand: pov_hand(fr, *(pen_at or last))

def pov_hand(fr, px, py):
    """right hand writing: pen tip at (px, py); pen, fingers, palm, wrist, blue sleeve to the lower right"""
    a = math.radians(38); ux, uy = math.cos(a), math.sin(a)
    cv2.line(fr, P(px, py), P(px + ux * 300, py + uy * 300), (30, 30, 36), 22, cv2.LINE_AA)            # pen
    cv2.line(fr, P(px, py), P(px + ux * 40, py + uy * 40), (200, 200, 210), 10, cv2.LINE_AA)
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, P(px + ux * 120, py + uy * 120 + 20), (62, 34), 38, 0, 360, 1, -1, cv2.LINE_AA)          # finger tips
    cv2.ellipse(m, P(px + ux * 170 - 40, py + uy * 170 + 30), (60, 30), 20, 0, 360, 1, -1, cv2.LINE_AA)    # thumb
    cv2.ellipse(m, P(px + ux * 250 + 10, py + uy * 250 + 30), (125, 95), 38, 0, 360, 1, -1, cv2.LINE_AA)   # palm
    cv2.line(m, P(px + ux * 300, py + uy * 300 + 60), P(px + ux * 900, py + uy * 900), 1, 150, cv2.LINE_AA)  # wrist/forearm
    ol = cv2.dilate(m, np.ones((9, 9), np.uint8)); ol = cv2.GaussianBlur(ol, (0, 0), 1.5)[..., None]
    fr[:] = fr * (1 - ol) + np.array([40, 36, 34], np.float32) * ol
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
    fr[:] = fr * (1 - m) + SKIN * 0.92 * m
    sl = np.zeros((H, W), np.float32)
    cv2.line(sl, P(px + ux * 440, py + uy * 440 + 60), P(px + ux * 1100, py + uy * 1100), 1, 230, cv2.LINE_AA)
    so = cv2.GaussianBlur(cv2.dilate(sl, np.ones((9, 9), np.uint8)), (0, 0), 1.5)[..., None]
    fr[:] = fr * (1 - so) + np.array([40, 36, 34], np.float32) * so
    sl = cv2.GaussianBlur(sl, (0, 0), 1.5)[..., None]; fr[:] = fr * (1 - sl) + SLEEVE * 0.8 * sl
    cv2.line(fr, P(px + ux * 440 - 95, py + uy * 440 + 125), P(px + ux * 440 + 80, py + uy * 440 - 40), (200, 110, 70), 10, cv2.LINE_AA)  # cuff

_HEAD = {}
def closeup(fr, mood, cx, cy, r=330, look=None):
    k = (mood, r)
    if k not in _HEAD:
        a = np.asarray(cast5.head('dee', mood, r)).astype(np.float32)
        _HEAD[k] = np.dstack([a[..., 2::-1] * a[..., 3:4] / 255, a[..., 3:4] / 255])
    im = _HEAD[k]; h, w = im.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]; a = sub[..., 3:4]
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - a) + sub[..., :3]

def real_full(fr, img, label='REAL', push=1.0):
    """his real clip, full frame (the formula's POV insert), small REAL mark top-left inside the letterbox area"""
    h0, w0 = img.shape[:2]
    if push != 1: cw, ch = int(w0 / push), int(h0 / push); img = img[(h0 - ch) // 2:(h0 - ch) // 2 + ch, (w0 - cw) // 2:(w0 - cw) // 2 + cw]
    fr[:] = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.92
    return fr

def real_mark(fr, label='REAL'):
    t = E.text_img(label, 26, 'Bold', (250, 250, 250)); w = t.shape[1] + 40
    E.rrect(fr, 60, E.LB + 30, 60 + w, E.LB + 78, (40, 40, 200), 22, 0.9); E.paste(fr, t, 60 + w / 2, E.LB + 54)

def card(fr, s, size=78, col=(245, 245, 240), maxw=1400):
    fr[:] = 0; E.paste(fr, E.text_img(s, size, handw=True, col=col, maxw=maxw), W / 2, H / 2); return fr

def dream(fr, k=1.0):
    """faded + warm wash: the DREAM (what a good day looks like)"""
    warm = np.array([150, 190, 225], np.float32)
    b = cv2.GaussianBlur(fr, (0, 0), 3)
    fr[:] = (b * 0.55 + warm * 0.45) * k + fr * (1 - k)
    return fr

def grade(fr, bright=1.0, cold=0.0, warm=0.0):
    """colour script: bright 0.5..1.2, cold / warm 0..1"""
    fr *= bright
    if cold: fr[:] = fr * (1 - 0.35 * cold) + fr.mean(axis=2, keepdims=True) * np.array([1.25, 1.0, 0.8], np.float32) * 0.35 * cold
    if warm: fr[:] = fr * (1 - 0.25 * warm) + fr.mean(axis=2, keepdims=True) * np.array([0.8, 1.0, 1.25], np.float32) * 0.25 * warm
    return fr

# ---------------- THE SHADOW v2 (user 17 Dec drawing): a floating smoke ghost ----------------
# round head + a tail that tapers down and curls to one side, red oval eyes, crescent grin with jagged teeth, NO arms.
# cx, base = x / y of the tail tip, h = full height (about the character's height), lean = px the head sits right of cx.
GHOST_R = 0.26                                    # head radius / h

def ghost_head(cx, base, h, lean=0.0):
    R = GHOST_R * h; return cx + lean, base - h + R, R

def _taper(m, pts, r0, r1, step=5):
    pts = np.array(pts, np.float32); seg_l = np.hypot(*np.diff(pts, axis=0).T); L = seg_l.sum(); acc = 0
    for (a, b), l in zip(zip(pts[:-1], pts[1:]), seg_l):
        n = max(2, int(l / step))
        for i in range(n):
            f = i / n; x, y = a + (b - a) * f; k = (acc + l * f) / max(L, 1)
            cv2.circle(m, P(x, y), max(1, int(r0 + (r1 - r0) * k ** 0.8)), 1, -1, cv2.LINE_AA)
        acc += l

_GN = {}
def _ghost_noise():
    if 'n' not in _GN:
        rng = np.random.default_rng(5)
        _GN['n'] = cv2.GaussianBlur(cv2.resize(rng.random((60, 28)).astype(np.float32), (W, H * 2), interpolation=cv2.INTER_CUBIC), (0, 0), 14)
    return _GN['n']

def smoke_ghost(fr, t, cx, base, h, lean=0.0, eyes=1.0, mouth=0.0, alpha=1.0, glow=1.0, tail=-1.0, gaze=(0.0, 0.0)):
    """mouth 0 = closed grin, 1 = wide open (talk / laugh). tail = -1 curls left, +1 curls right. gaze = unit-ish (dx, dy): the face turns that way."""
    if h < 8 or alpha <= 0: return None
    hx, hy, R = ghost_head(cx, base, h, lean)
    w1, w2 = 0.05 * h * math.sin(t * 1.7), 0.07 * h * math.sin(t * 1.3 + 1.1)          # the tail swims
    tl = [(hx, hy), (hx + tail * 0.06 * h + w1 * 0.3, hy + 0.36 * h), (cx + tail * 0.17 * h + w1, base - 0.22 * h),
          (cx + tail * 0.30 * h + w2, base)]
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, P(hx, hy), int(R), 1, -1, cv2.LINE_AA); _taper(m, _catmull(tl, 10), R * 0.97, 2.0)
    _composite(fr, t, m, h, base, alpha, glow, None, 0, fade=True)
    # smoke inside: slow grey swirls drifting up
    n = _ghost_noise(); off = int(t * 38) % H
    sw = np.clip((n[off:off + H] - 0.45) * 3.2, 0, 1) * cv2.GaussianBlur(m, (0, 0), 6)
    fr[:] = fr + sw[..., None] * np.array([20, 19, 24], np.float32) * alpha
    hx0, hy0 = hx, hy; hx, hy = hx + 0.16 * R * gaze[0], hy + 0.16 * R * gaze[1]          # the face turns toward what it watches
    # eyes: red ovals, slanted in (angry), glowing
    ey = np.zeros((H, W), np.float32)
    for sx in (-1, 1):
        cv2.ellipse(ey, P(hx + sx * 0.40 * R, hy - 0.14 * R), P(0.19 * R, max(1, 0.27 * R * eyes)), -18 * sx, 0, 360, 1, -1, cv2.LINE_AA)
    ey *= alpha
    fr[:] = np.minimum(255, fr + cv2.GaussianBlur(ey, (0, 0), max(3, 0.09 * R))[..., None] * np.array([40, 40, 255], np.float32) * 1.6 * glow)
    fr[:] = fr * (1 - ey[..., None]) + np.array([40, 40, 225], np.float32) * ey[..., None]
    core = np.zeros((H, W), np.float32)
    for sx in (-1, 1): cv2.ellipse(core, P(hx + sx * 0.40 * R, hy - 0.14 * R), P(0.08 * R, max(1, 0.13 * R * eyes)), -18 * sx, 0, 360, 1, -1, cv2.LINE_AA)
    core = cv2.GaussianBlur(core, (0, 0), 0.04 * R)[..., None] * alpha; fr[:] = fr * (1 - core) + np.array([140, 150, 255], np.float32) * core
    # crescent grin with jagged teeth (wider open when it talks / laughs)
    op = clamp01(mouth); mw = 0.70 * R; my = hy + 0.30 * R
    up = [(hx + mw * math.cos(a), my + 0.10 * R * math.sin(a) - 0.06 * R * (1 - abs(math.cos(a))) * 0) for a in np.linspace(math.pi, 0, 24)]
    lo = [(hx + mw * math.cos(a), my + (0.24 + 0.30 * op) * R * math.sin(a)) for a in np.linspace(0, math.pi, 24)]
    mm = np.zeros((H, W), np.float32); cv2.fillPoly(mm, [np.array([P(*p) for p in up + lo], np.int32)], 1, cv2.LINE_AA)
    tm = np.zeros((H, W), np.float32); nt = 7
    for i in range(nt):                                                              # upper teeth point down
        a0 = math.pi * (1 - (i + 0.15) / nt); a1 = math.pi * (1 - (i + 0.85) / nt); am = (a0 + a1) / 2
        x0, x1, xm = hx + mw * math.cos(a0), hx + mw * math.cos(a1), hx + mw * math.cos(am)
        ytop = my + 0.10 * R * math.sin(am); L = (0.13 + 0.05 * op) * R * (0.55 + 0.45 * math.sin(am))
        cv2.fillPoly(tm, [np.array([P(x0, ytop - 4), P(x1, ytop - 4), P(xm, ytop + L)], np.int32)], 1, cv2.LINE_AA)
    for i in range(4):                                                               # a few lower teeth point up
        am = math.pi * (0.22 + 0.56 * (i + 0.5) / 4); xm = hx + mw * math.cos(am); yb = my + (0.24 + 0.30 * op) * R * math.sin(am)
        L = (0.08 + 0.06 * op) * R; d = 0.06 * R
        cv2.fillPoly(tm, [np.array([P(xm - d, yb + 4), P(xm + d, yb + 4), P(xm, yb - L)], np.int32)], 1, cv2.LINE_AA)
    tm *= mm; mm = mm * alpha; tm = tm * alpha
    fr[:] = np.minimum(255, fr + cv2.GaussianBlur(mm, (0, 0), 0.08 * R)[..., None] * np.array([20, 20, 160], np.float32) * glow)
    fr[:] = fr * (1 - mm[..., None]) + np.array([18, 14, 70], np.float32) * mm[..., None]
    fr[:] = fr * (1 - tm[..., None]) + np.array([196, 200, 212], np.float32) * tm[..., None]
    return dict(head=(hx0, hy0), head_r=R)

def clamp01(v): return 0.0 if v < 0 else 1.0 if v > 1 else v
