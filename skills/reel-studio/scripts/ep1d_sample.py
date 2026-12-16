#!/usr/bin/env python3
"""ep1d_sample.py - EP1 'DAY THREE' 1-min sample in STYLE D (user 16 Dec, final format):
NO narrator, NO captions, only the SHADOW speaks (one ElevenLabs take, split per line); Dee is silent and acts with
his face (eyes, lids, head). Cut-out animation in code on AI scene + empty-room plate pairs (A bedroom, B desk) and
3 inserts (C open book with the study card printed on the page, D sheet he writes on, E phone alone in another room).
usage: python3 ep1d_sample.py WORK [still t1 t2 ..]
WORK: A.jpg Ap.jpg B.jpg Bp.jpg C.jpg D.jpg E.jpg voice.wav (the 12 approved lines, one take)
out : WORK/v.mp4 (no audio), vo.wav, bg.wav, sfx.wav  -> mix.sh
"""
import os, sys, subprocess, wave
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui
from PIL import Image, ImageDraw, ImageFont

WK = sys.argv[1]
W, H, FPS, TOTAL = 1920, 1080, 30, 67.0
S = W / 1344; LB = int(H * 0.1)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))
def pulse(t, a, b, r=0.25): return seg(t, a, a + r) * (1 - seg(t, b - r, b))
def lerp(a, b, k): return a + (b - a) * k
def up(img, inter=cv2.INTER_CUBIC): return cv2.resize(img, (W, H), interpolation=inter)
def warp(L, M): return cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def over(fr, L): a = L[..., 3:4]; fr[:] = fr * (1 - a) + L[..., :3] * a
def rot(cx, cy, deg, dx=0, dy=0, base=None):
    M = cv2.getRotationMatrix2D((cx, cy), deg, 1.0); M[0, 2] += dx; M[1, 2] += dy
    if base is not None: M = (np.vstack([base, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2]
    return M
def apply(M, x, y): return (M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2])
def img(n): return cv2.imread(os.path.join(WK, n))

# ============ the 12 shadow lines: global start times (s) ============
LINES = [2.0, 5.8, 10.3, 16.4, 20.6, 25.0, 31.6, 34.6, 45.6, 52.2, 56.8, 61.4]


# ============ RIG: one scene + its empty plate -> body / head layers, eyes, clock ============
class Rig:
    def __init__(self, scene, plate, cfg):
        self.c = cfg; self.scene = scene
        d = np.abs(scene.astype(int) - plate.astype(int)).sum(2)
        m = ((d > 45) * 255).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        CH = np.zeros_like(m); cv2.drawContours(CH, [max(cs, key=cv2.contourArea)], -1, 255, -1)
        gc = np.full(CH.shape, cv2.GC_BGD, np.uint8); gc[cv2.dilate(CH, np.ones((15, 15))) > 0] = cv2.GC_PR_BGD; gc[CH > 0] = cv2.GC_PR_FGD
        gc[cv2.erode(CH, np.ones((25, 25))) > 0] = cv2.GC_FGD
        cv2.grabCut(scene, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        r = ((gc == 1) | (gc == 3)).astype(np.uint8) * 255; cs, _ = cv2.findContours(r, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        CH = np.zeros_like(r); cv2.drawContours(CH, [max(cs, key=cv2.contourArea)], -1, 255, -1)
        self.CH = CH
        # ---- face: white eyes -> fill the iris hole, iris + pupil are drawn per frame
        self.SKIN = [int(v) for v in scene[cfg['skin_px'][1], cfg['skin_px'][0]]]
        face = scene.copy(); A = scene.astype(int); white = (A.min(2) > 175).astype(np.uint8); self.INT = []
        n, lab, st, _ = cv2.connectedComponentsWithStats(white)
        for ix, iy, ir in cfg['iris']:
            best = min((i for i in range(1, n) if st[i][4] > 150), key=lambda i: (st[i][0] + st[i][2] / 2 - ix) ** 2 + (st[i][1] + st[i][3] / 2 - iy) ** 2)
            e = (lab == best).astype(np.uint8); cv2.circle(e, (int(ix), int(iy)), int(ir + 3), 1, -1)
            cs, _ = cv2.findContours(e, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); E = np.zeros_like(e); cv2.drawContours(E, cs, -1, 1, -1)
            E = cv2.erode(E, np.ones((3, 3), np.uint8)); self.INT.append(E); face[E > 0] = cfg.get('sclera', (236, 240, 240))
        self.face = face
        hx0, hx1 = cfg['head_x']; headm = CH.copy(); headm[cfg['head_cut_y']:] = 0; headm[:, :hx0] = 0; headm[:, hx1:] = 0
        if cfg.get('not_head'): cv2.fillPoly(headm, [np.array(cfg['not_head'], np.int32)], 0)
        self.headm = headm; bodym = CH & ~headm
        # ---- background: the scene, and the (colour-matched) plate behind the head only
        reg = cv2.dilate(headm, np.ones((41, 41), np.uint8))
        ring = (cv2.dilate(reg, np.ones((41, 41), np.uint8)) > 0) & (reg == 0) & (CH == 0)
        gain = (scene[ring].astype(np.float32).mean(0) + 1) / (plate[ring].astype(np.float32).mean(0) + 1)
        pm = np.clip(plate.astype(np.float32) * gain, 0, 255)
        fa = cv2.GaussianBlur(reg.astype(np.float32) / 255, (0, 0), 6)[..., None]
        bg = (scene * (1 - fa) + pm * fa).astype(np.uint8)
        # ---- clock: paint the hands out (they are drawn in code)
        cx, cy, cr = cfg['clock']; yy, xx = np.mgrid[0:756, 0:1344]; dd = np.hypot(xx - cx, yy - cy)
        hands = ((bg.astype(int).max(2) < 120) & (dd < cr * 0.74)).astype(np.uint8) * 255
        bg = cv2.inpaint(bg, cv2.dilate(hands, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)
        self.BG = up(bg).astype(np.float32)
        a = lambda mm: cv2.GaussianBlur(up(mm, cv2.INTER_LINEAR).astype(np.float32) / 255, (0, 0), 0.8)
        self.L_BODY = np.dstack([up(scene).astype(np.float32), a(bodym)])
        self.HEAD0 = np.dstack([up(face).astype(np.float32), a(headm)]); self.HB = cv2.boundingRect(headm)

    def head(self, e):
        """e: gx, gy (gaze, -1..1), shut (0..1 lids down), wide (0..1), smile (0..1 lower lids up)"""
        im = self.face.copy()
        for E, (ix, iy, ir) in zip(self.INT, self.c['iris']):
            ys, xs = np.nonzero(E); ex0, ex1, ey0, ey1 = xs.min(), xs.max(), ys.min(), ys.max(); eh = ey1 - ey0
            r = ir * (1 - 0.18 * e.get('wide', 0))
            cx = ix + e['gx'] * (ex1 - ex0) * 0.22; cy = iy + e['gy'] * eh * 0.2
            lay = im.copy(); cv2.circle(lay, (int(cx), int(cy)), int(r), self.c['iris_col'], -1, cv2.LINE_AA)
            cv2.circle(lay, (int(cx), int(cy)), int(r * 0.5), (30, 34, 36), -1, cv2.LINE_AA)
            cv2.circle(lay, (int(cx + r * 0.35), int(cy - r * 0.35)), max(2, int(r * 0.22)), (245, 248, 248), -1, cv2.LINE_AA)
            msk = np.zeros(E.shape, np.uint8); cv2.circle(msk, (int(cx), int(cy)), int(r), 1, -1); msk &= E
            im[msk > 0] = lay[msk > 0]
            shut = e.get('shut', 0); sm = e.get('smile', 0) * (1 - shut)
            Ed = cv2.dilate(E, np.ones((9, 9), np.uint8)); ys2, xs2 = np.nonzero(Ed); dx0, dx1, dy0, dy1 = xs2.min(), xs2.max(), ys2.min(), ys2.max()
            mx, ln = (dx0 + dx1) / 2, (40, 36, 42)
            if shut > 0.02:                                  # upper lid comes down over the whole eye (outline too)
                yl = int(dy0 + (dy1 - dy0) * 0.62 * min(1, shut / 0.9)); rows = Ed.copy()
                if shut <= 0.9: rows[yl + 1:] = 0
                im[rows > 0] = self.SKIN
                if shut > 0.9:                               # closed: one soft curve + small lashes
                    cv2.ellipse(im, (int(mx), yl - 3), (int((dx1 - dx0) / 2) - 2, 7), 0, 10, 170, ln, 3, cv2.LINE_AA)
                else:
                    xs_ = np.nonzero(Ed[yl])[0]
                    if len(xs_): cv2.line(im, (xs_.min(), yl), (xs_.max(), yl), ln, 3, cv2.LINE_AA)
            if sm > 0.02:                                    # tired smile: lower lids rise, curved
                yl = int(dy1 - (dy1 - dy0) * 0.3 * sm); rows = Ed.copy(); rows[:yl] = 0; im[rows > 0] = self.SKIN
                xs_ = np.nonzero(Ed[yl])[0]
                if len(xs_): cv2.ellipse(im, (int(mx), yl + int(5 * sm)), (int((xs_.max() - xs_.min()) / 2), int(6 * sm) + 1), 0, 195, 345, ln, 3, cv2.LINE_AA)
        x, y, w, h = self.HB; pad = 12; x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(1344, x + w + pad), min(756, y + h + pad)
        big = self.HEAD0.copy(); X0, Y0, X1, Y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
        big[Y0:Y1, X0:X1, :3] = cv2.resize(im[y0:y1, x0:x1], (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_CUBIC)
        return big

    def clock(self, fr, hours):
        cx, cy, cr = self.c['clock']; cx, cy, rr = cx * S, cy * S, cr * S; col = (40, 38, 42)
        for ang, ln, wd in ((np.radians(-90 + 30 * hours), 0.5, 0.085), (np.radians(-90 + 360 * (hours % 1)), 0.72, 0.06)):
            cv2.line(fr, (int(cx), int(cy)), (int(cx + np.cos(ang) * ln * rr), int(cy + np.sin(ang) * ln * rr)), col, max(2, int(wd * rr)), cv2.LINE_AA)
        cv2.circle(fr, (int(cx), int(cy)), max(3, int(0.07 * rr)), col, -1, cv2.LINE_AA)

    def draw_dee(self, fr, p):
        """p: breath (0..1 extra), sink px, ang (deg), dx, dy (px base res), eyes dict"""
        t = p['t']; br = 1 + 0.006 * np.sin(2 * np.pi * t / 3.4) + 0.012 * p.get('breath', 0); footy = 756 * S
        Mb = np.float32([[1, 0, 0], [0, br, footy * (1 - br) + p.get('sink', 0) * S]]); over(fr, warp(self.L_BODY, Mb))
        nk = apply(Mb, *(v * S for v in self.c['neck']))
        ang = 1.0 * np.sin(2 * np.pi * t / 4.3) + p.get('ang', 0)
        over(fr, warp(self.head(p['eyes']), rot(nk[0], nk[1], ang, p.get('dx', 0) * S, p.get('dy', 0) * S, base=Mb)))


# ============ the shadow: metaball smoke, no arms, no legs, horns, angry yellow eyes ============
GW, GH = 480, 270; GY, GX = np.mgrid[0:GH, 0:GW].astype(np.float32); GS = W / GW
class Shadow:
    def __init__(s, fill=(28, 20, 30), edge=(150, 60, 255)): s.fill, s.edge = np.array(fill, np.float32), np.array(edge, np.float32)
    def draw(s, fr, t, v):
        """v: base(x,y) head(x,y) hr, grow 0..1 (column), rise 0..1 / sfade (ribbons), streams, eyes 0..1, narrow, alpha, scatter"""
        f = np.zeros((GH, GW), np.float32)
        def ball(x, y, r):
            X, Y, Rr = x * S / GS, y * S / GS, max(1.0, r * S / GS); f[:] += np.exp(-((GX - X) ** 2 + (GY - Y) ** 2) / (Rr * Rr))
        bx, by = v['base']; hx, hy = v['head']; hr = v['hr']; grow = v.get('grow', 1); sc = hr / 80
        if grow > 0.02:
            n = 9
            for i in range(n):
                k = i / (n - 1); wob = np.sin(t * 2.2 + i * 0.9) * 10 * k * sc
                rr = (10 * sc + (hr * 0.9 - 10 * sc) * k ** 1.4) * min(1, grow * 1.5 + 0.2)
                if k <= grow + 0.15: ball(bx + (hx - bx) * k ** 0.8 * grow + wob, by + (hy - by) * k * grow, rr)
            if grow > 0.3: ball(bx + (hx - bx) * grow, by + (hy - by) * grow, hr * min(1, (grow - 0.3) / 0.5 + 0.3))
        rise, sf = v.get('rise', 0), v.get('sfade', 1)
        if rise > 0 and sf > 0.05:
            for j, (sx, sy, dirx) in enumerate(v.get('streams', [])):
                for i in range(32):
                    k = i / 31
                    if k > rise: break
                    ball(sx + dirx * 90 * k + np.sin(t * 2.4 - k * 6 + j) * 26 * k, sy - 210 * k, (17 - 10 * k + 2 * np.sin(t * 3 + i * 0.4)) * sf)
        if f.max() < 0.6: return
        big = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        nz = cv2.resize(np.random.default_rng(int(t * 8)).normal(0, 1, (34, 60)).astype(np.float32), (W, H)) * (0.04 + 0.25 * v.get('scatter', 0))
        body = ((big + nz) > 0.62).astype(np.uint8)
        g2 = grow if grow > 0.3 else 0
        HX, HY = (bx + (hx - bx) * grow) * S, (by + (hy - by) * grow) * S
        if g2 > 0:
            poly = []
            for ang, ln in ((-120, 1.55), (-90, 1.8), (-60, 1.5)):
                a = np.radians(ang + 8 * np.sin(t * 1.7)); r = hr * S * min(1, (g2 - 0.3) / 0.5 + 0.3)
                poly.append(np.array([(HX + np.cos(a - .28) * r * .8, HY + np.sin(a - .28) * r * .8), (HX + np.cos(a) * r * ln, HY + np.sin(a) * r * ln),
                                      (HX + np.cos(a + .28) * r * .8, HY + np.sin(a + .28) * r * .8)], np.int32))
            cv2.fillPoly(body, poly, 1)
        edge = cv2.dilate(body, np.ones((5, 5), np.uint8)) - body; al = v.get('alpha', 1)
        a = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1 + 6 * v.get('scatter', 0))[..., None] * al
        e = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 0.8)[..., None] * al
        gl = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 12)[..., None] * 0.6 * al
        fr[:] = np.minimum(255, fr + gl * s.edge); fr[:] = fr * (1 - a) + s.fill * a; fr[:] = fr * (1 - e) + s.edge * e
        k = v.get('eyes', 0) * al
        if k > 0 and g2 > 0:
            r = hr * min(1, (g2 - 0.3) / 0.5 + 0.3); narrow = 1 - 0.45 * v.get('narrow', 0)
            blink = 0.12 if (t % 4.7) < 0.12 else 1.0
            im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); cut = Image.new('L', (W, H)); dc = ImageDraw.Draw(cut)
            for sx in (-1, 1):
                cx, cy = HX + sx * r * 0.42 * S, HY + r * 0.05 * S; rx, ry = r * 0.26 * S, r * 0.2 * S * k * blink * narrow
                d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
                dc.polygon([(cx - sx * rx * 1.1, cy - ry * 1.2), (cx + sx * rx * 1.1, cy - ry * 1.2), (cx - sx * rx * 1.1, cy + ry * 0.15)], fill=255)
            ea = (np.asarray(im).astype(np.float32) / 255) * (1 - np.asarray(cut).astype(np.float32) / 255); ea = cv2.GaussianBlur(ea, (0, 0), 0.8)
            fr[:] = np.minimum(255, fr + cv2.GaussianBlur(ea, (0, 0), 14)[..., None] * 0.6 * k * np.array([30, 170, 255], np.float32))
            ea = ea[..., None] * k; fr[:] = fr * (1 - ea) + np.array([40, 205, 255], np.float32) * ea
SH = Shadow()


# ============ ghost bubbles (the morning replaying): faceless, no words ============
def bubbles(fr, t, items):
    """items: (x, y, r, t_in, t_pop, tail_to(x,y))"""
    lay = np.zeros((H, W, 4), np.float32)
    for i, (x, y, r, ti, tp, tail) in enumerate(items):
        if t < ti or t > tp + 0.5: continue
        a = seg(t, ti, ti + 0.6); x += 6 * np.sin(t * 1.3 + i); y += 5 * np.sin(t * 1.7 + 2 * i)
        X, Y, R = x * S, y * S, r * S * (0.6 + 0.4 * a)
        if t > tp:                                       # pop: ring grows + droplets fly
            k = (t - tp) / 0.5; c = np.zeros((H, W), np.uint8)
            cv2.circle(c, (int(X), int(Y)), int(R * (1 + 0.5 * k)), 255, max(1, int(5 * (1 - k))), cv2.LINE_AA)
            for j in range(8):
                ang = j * np.pi / 4 + i; cv2.circle(c, (int(X + np.cos(ang) * R * (1 + k)), int(Y + np.sin(ang) * R * (1 + k))), max(1, int(7 * (1 - k))), 255, -1, cv2.LINE_AA)
            al = c.astype(np.float32) / 255 * (1 - k) * 0.8; lay[..., :3] = np.where(al[..., None] > 0, (225, 215, 230), lay[..., :3]); lay[..., 3] = np.maximum(lay[..., 3], al); continue
        c = np.zeros((H, W), np.uint8); cv2.circle(c, (int(X), int(Y)), int(R), 255, -1, cv2.LINE_AA)
        tx, ty = tail
        for j, k in enumerate((0.35, 0.6, 0.8)):
            cv2.circle(c, (int(lerp(X, tx * S, k)), int(lerp(Y, ty * S, k))), int(R * (0.22 - 0.06 * j)), 255, -1, cv2.LINE_AA)
        fill = c.astype(np.float32) / 255 * 0.42 * a; ring = cv2.dilate(c, np.ones((5, 5), np.uint8)) - cv2.erode(c, np.ones((3, 3), np.uint8))
        sq = np.zeros((H, W), np.uint8)                  # scribbles inside: a memory, no words
        for j in range(3):
            yy = int(Y - R * 0.35 + j * R * 0.33); pts = [(int(X - R * 0.55 + q * R * 0.11), int(yy + 5 * np.sin(q * 1.9 + t * 4 + j))) for q in range(11 - 2 * (j == 2))]
            cv2.polylines(sq, [np.array(pts, np.int32)], False, 255, 3, cv2.LINE_AA)
        lay[..., :3] = np.where(c[..., None] > 0, (205, 190, 215), lay[..., :3]); lay[..., 3] = np.maximum(lay[..., 3], fill)
        rr = ring.astype(np.float32) / 255 * 0.85 * a; lay[..., :3] = np.where(rr[..., None] > 0, (120, 95, 130), lay[..., :3]); lay[..., 3] = np.maximum(lay[..., 3], rr)
        ss = sq.astype(np.float32) / 255 * 0.55 * a; lay[..., :3] = np.where(ss[..., None] > 0, (110, 80, 120), lay[..., :3]); lay[..., 3] = np.maximum(lay[..., 3], ss)
    over(fr, lay)


# ============ shots ============
RA = RB = None
def rigs():
    global RA, RB
    RA = Rig(img('A.jpg'), img('Ap.jpg'), dict(skin_px=[420, 205], iris=[[380.5, 284.5, 11], [459, 291, 11]], iris_col=(95, 140, 105),
             head_x=[250, 520], head_cut_y=394, neck=[388, 394], not_head=[[478, 350], [600, 350], [600, 400], [478, 400]], clock=(630, 151, 41)))
    RB = Rig(img('B.jpg'), img('Bp.jpg'), dict(skin_px=[420, 195], iris=[[379.5, 274.5, 12], [460.5, 279.5, 12]], iris_col=(95, 140, 105),
             head_x=[250, 520], head_cut_y=394, neck=[390, 394], clock=(894, 182, 45)))


def grade(fr, mul, add, k):
    if k > 0: fr[:] = fr * (1 - k) + (fr * np.array(mul, np.float32) + np.array(add, np.float32)) * k
YY, XX = np.mgrid[0:H, 0:W]; VIG = np.clip(((XX - W / 2) ** 2 / (W * 0.7) ** 2 + (YY - H / 2) ** 2 / (H * 0.7) ** 2) - 0.35, 0, 1)[..., None].astype(np.float32)
def cam(fr, z, cx, cy):
    cw, chh = W / z, H / z; x0 = min(max(0, cx * S - cw / 2), W - cw); y0 = min(max(0, cy * S - chh / 2), H - chh)
    return cv2.warpAffine(fr, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shot_A(t):                                           # 1 MORNING: bed edge, the message, the shadow is born
    fr = RA.BG.copy(); RA.clock(fr, 7 + 10 / 60 + t / 3600)
    grow = seg(t, 3.5, 9.0)
    SH.draw(fr, t, dict(base=(392, 440), head=(735, 245), hr=78, grow=grow, rise=seg(t, 1.5, 4.5), sfade=1 - seg(t, 8.5, 10.5),
                        streams=[[300, 420, -0.4], [480, 415, 0.6], [392, 445, 0.2]], eyes=seg(t, 6.4, 6.9), narrow=seg(t, 10.3, 11.5)))
    fall = seg(t, 1.0, 1.6); swallow = pulse(t, 5.5, 6.1, 0.2); shut = seg(t, 10.2, 10.6); up_ = pulse(t, 8.7, 10.2, 0.3)
    blink = 1.0 if any(abs(t - b) < 0.07 for b in (0.4, 3.9, 7.6, 13.6)) else 0
    eyes = dict(gx=0.55 - 0.9 * up_, gy=0.45 + 0.3 * fall - 1.0 * up_, wide=0.4 * pulse(t, 6.4, 8.0), shut=max(blink, shut))
    RA.draw_dee(fr, dict(t=t, sink=4 * fall + 2 * shut, ang=-2.5 * fall + 0.8 * np.sin(t * 40) * shut * (1 - seg(t, 12, 13)), dy=3 * fall + 3 * swallow, eyes=eyes))
    lit = 1 - seg(t, 12.0, 13.5)                         # phone glow on his face
    g = np.zeros((H, W), np.float32); cv2.circle(g, (int(520 * S), int(330 * S)), int(150 * S), 1, -1)
    fr[:] = np.minimum(255, fr + cv2.GaussianBlur(g, (0, 0), 55 * S)[..., None] * (0.18 + 0.12 * pulse(t, 0.4, 1.2, 0.1)) * lit * np.array([255, 225, 185], np.float32))
    bubbles(fr, t, [(560, 120, 50, 8.6, 99, (450, 200)), (250, 140, 40, 9.0, 99, (320, 200)), (600, 300, 36, 9.4, 99, (500, 290))])
    dusk = seg(t, 3, 9) * 0.5; grade(fr, (0.82, 0.62, 0.8), (20, 0, 16), dusk)
    fr *= 1 - VIG * (0.3 + 0.5 * dusk)
    z = 1.25 - 0.22 * seg(t, 3.5, 8.5) + 0.3 * seg(t, 9.5, 14.0)
    return cam(fr, z, lerp(lerp(420, 560, seg(t, 3.5, 8.5)), 430, seg(t, 9.5, 14)), lerp(lerp(330, 330, 0), 300, seg(t, 9.5, 14)))


def shadow_B(t, tl):
    """the shadow in the desk room over the whole B timeline (tl = global time)"""
    lean = pulse(tl, 25.0, 30.6, 1.5); shrink = seg(tl, 48.0, 50.0)
    base = (lerp(392, 1010, shrink), lerp(440, 560, shrink)); head = (lerp(650 - 110 * lean, 1010, shrink), lerp(215 + 45 * lean, 470, shrink))
    hr = lerp(92 + 10 * lean, 30, shrink); fade = seg(tl, 62.6, 65.2)
    return dict(base=base, head=(head[0], head[1] - 60 * fade), hr=hr, grow=1.0, eyes=1.0 - 0.6 * pulse(tl, 45.4, 46.8, 0.3),
                narrow=max(pulse(tl, 25.5, 30.6, 0.8), 0.6 * pulse(tl, 52.0, 55.0, 0.5)), alpha=1 - fade, scatter=fade)


def shot_B(t, tl):                                       # desk room: THE HOUR, THE LOOK, NOON
    fr = RB.BG.copy()
    hours = 9 + 0.3 * (tl - 14.4) / 6 + seg(tl, 15.0, 19.0)  # one hour flies by
    if tl > 50.5: hours = 12 + 2 * seg(tl, 51.5, 56.0)        # noon -> two hours of focus
    RB.clock(fr, hours)
    SH.draw(fr, tl, shadow_B(t, tl))
    look_down = pulse(tl, 19.3, 21, 0.25); shut = max(seg(tl, 28.4, 28.8) * (1 - seg(tl, 30.4, 30.8)), 0)
    shelf = pulse(tl, 31.0, 33.9, 0.35); at_him = pulse(tl, 44.8, 50.2, 0.4); work = seg(tl, 50.6, 51.2) * (1 - pulse(tl, 58.5, 63.6, 0.3))
    counter = pulse(tl, 58.5, 60.3, 0.3)
    blink = 1.0 if any(abs(tl - b) < 0.07 for b in (15.2, 17.9, 24.8, 27.0, 32.5, 46.3, 53.0, 55.4, 64.2)) else 0
    gx = 0.15 * np.sin(tl * 0.7) + 0.5 * look_down - 1.0 * shelf + 0.95 * at_him + 0.25 * work - 0.9 * counter
    gy = 0.8 * look_down - 0.35 * shelf - 0.75 * at_him + 0.9 * work - 0.9 * counter + 0.25 * seg(tl, 64.0, 64.6)
    smile = 0.8 * pulse(tl, 60.4, 66.5, 0.5)
    eyes = dict(gx=gx, gy=gy, wide=0.5 * pulse(tl, 14.4, 16.4, 0.4) + 0.35 * pulse(tl, 34.0, 36.0), shut=max(blink, shut), smile=smile)
    shake = pulse(tl, 47.0, 49.2, 0.3) * np.sin(2 * np.pi * 1.4 * (tl - 47.0))
    nod = pulse(tl, 60.6, 61.6, 0.2) * np.sin(np.pi * (tl - 60.6) / 0.5) ** 2
    exhale = pulse(tl, 30.3, 31.4, 0.4)
    ang = -3 * shelf + 2.5 * at_him - 2.5 * pulse(tl, 26.0, 30.4, 0.8) + 5.5 * shake + 2 * work
    RB.draw_dee(fr, dict(t=tl, sink=3 * pulse(tl, 25.5, 30.5, 1.0) - 3 * exhale, breath=exhale, ang=ang, dx=4 * shake, dy=4 * nod + 3 * work, eyes=eyes))
    bubbles(fr, tl, [(560, 110, 46, 44.6, 47.3, (450, 190)), (250, 130, 38, 44.8, 47.9, (320, 190)), (600, 300, 34, 45.0, 48.5, (500, 290))])
    warm = seg(tl, 50.0, 51.2); grade(fr, (0.82, 0.62, 0.8), (20, 0, 16), 0.45 * (1 - warm) * (1 - seg(tl, 46.5, 50.0) * 0.6))
    grade(fr, (0.85, 0.98, 1.12), (0, 8, 22), 0.7 * warm)
    fr *= 1 - VIG * 0.45
    if tl < 24.4: z, cx, cy = 1.12 + 0.05 * seg(tl, 14.4, 20), lerp(560, 600, seg(tl, 14.4, 20)), 300
    elif tl < 33.8: z, cx, cy = 1.15 + 0.25 * seg(tl, 24.4, 30.0) - 0.15 * seg(tl, 30.2, 32), lerp(560, 470, seg(tl, 24.4, 30)), 300
    elif tl < 50.0: z, cx, cy = 1.3 + 0.12 * seg(tl, 44.6, 48), lerp(530, 500, seg(tl, 44.6, 48)), 290
    else: z, cx, cy = 1.05 + 0.08 * seg(tl, 50, 58) + 0.15 * seg(tl, 58.5, 66), lerp(620, 520, seg(tl, 58.5, 66)), 330
    return cam(fr, z, cx, cy)


def shot_E(t):                                           # the phone, alone, in another room
    fr = up(EI).astype(np.float32); grade(fr, (0.9, 0.85, 0.95), (10, 0, 8), 0.6); fr *= 1 - VIG * 0.5
    if 1.0 < t < 1.6 and (t % 0.3) < 0.18:              # it buzzes, nobody comes
        dx = 3 * np.sin(t * 90); fr = cv2.warpAffine(fr, np.float32([[1, 0, 0], [0, 1, 0]]), (W, H))
        fr[int(470 * S):int(520 * S), int(580 * S):int(760 * S)] = np.roll(fr[int(470 * S):int(520 * S), int(580 * S):int(760 * S)], int(dx), 1)
    return cam(fr, 1.05 + 0.12 * seg(t, 0, 4.2), 672, 420)


CARD = None
def book_card():
    """the study, printed on the right page like the book's own text (no captions: it IS the book)"""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    f_t = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', 38)
    f_b = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf', 34)
    f_n = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', 150)
    f_s = ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf', 28)
    x0 = int(700 * S); y = int(120 * S); ink = (52, 40, 34, 255)
    d.text((x0, y), 'Chapter 4  -  The worry test', font=f_s, fill=(120, 95, 80, 255)); y += 60
    d.text((x0, y), 'LaFreniere & Newman, 2020', font=f_t, fill=ink); y += 66
    for ln in ('29 people wrote down their worries', 'for 10 days, then checked', 'which ones came true.'):
        d.text((x0, y), ln, font=f_b, fill=ink); y += 46
    y += 14; d.rectangle((x0 - 10, y + 40, x0 + 300, y + 150), fill=(255, 214, 70, 150))    # his highlighter
    d.text((x0, y), '91%', font=f_n, fill=(150, 30, 30, 255)); y += 168
    d.text((x0, y), 'of them never happened.', font=f_t, fill=ink)
    xl = int(285 * S)                                    # left page: plain body text lines (unreadable at this size)
    for i in range(16):
        yy = int(130 * S) + i * 34; ln = 0.62 + 0.3 * ((i * 37) % 7) / 7 if i % 5 != 4 else 0.35
        d.rounded_rectangle((xl, yy, xl + int(340 * S * ln), yy + 7), 3, fill=(120, 105, 95, 120))
    return np.asarray(im).astype(np.float32)


def shot_C(t):                                           # the page
    fr = up(CI).astype(np.float32); k = seg(t, 0.2, 1.0); a = CARD[..., 3:4] / 255 * k; fr[:] = fr * (1 - a) + CARD[..., :3][..., ::-1] * a
    creep = pulse(t, 0.4, 4.6, 1.2)                      # the shadow's smoke creeps in from the edges, then gives up
    if creep > 0:
        rng = np.random.default_rng(int(t * 6)); n = cv2.resize(rng.normal(0, 1, (9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        e = np.clip((np.minimum.reduce([XX / W, (W - XX) / W, YY / H * 1.6, (H - YY) / H * 1.6]) * -1 + 0.16 * creep + 0.03 * n) * 9, 0, 1)[..., None]
        fr[:] = fr * (1 - e) + np.array([28, 20, 30], np.float32) * e
    fr *= 1 - VIG * 0.35
    return cam(fr, 1.02 + 0.2 * seg(t, 0, 7.2), lerp(672, 860, seg(t, 0.5, 6)), lerp(378, 360, seg(t, 0.5, 6)))


HAND = os.path.join(FONTS, 'PatrickHand-Regular.ttf')
def writing(t0, t, text_lines, strokes):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(HAND, 92)
    tot = sum(len(s) for s in text_lines); n = int(tot * min(1, max(0, (t - t0) / 2.6)))
    y = int(190 * S)
    for ln in text_lines:
        s = ln[:max(0, n)]; n -= len(ln); d.text((int(400 * S), y), s, font=f, fill=(35, 40, 70, 255)); y += 110
    for i, (ts, (xa, ya, xb, yb)) in enumerate(strokes):
        k = min(1, max(0, (t - ts) / 0.35))
        if k > 0: d.line((xa * S, ya * S, lerp(xa, xb, k) * S, lerp(ya, yb, k) * S), fill=(35, 40, 70, 255), width=9)
    return np.asarray(im).astype(np.float32)


STROKES = [(0.3, (560, 470, 552, 570)), (1.0, (610, 468, 602, 568))]   # two short lines = two urges he did not follow
def shot_D(t, two=False):                                # the sheet: DID THIS ACTUALLY HAPPEN? (and later: two urges)
    fr = up(DI).astype(np.float32)
    lay = writing(-9 if two else 0.3, t, ['DID THIS', 'ACTUALLY HAPPEN?'], [(ts, ln) for ts, ln in STROKES] if two else [])
    a = lay[..., 3:4] / 255; fr[:] = fr * (1 - a) + lay[..., :3][..., ::-1] * a
    if two: grade(fr, (0.85, 0.98, 1.12), (0, 8, 22), 0.6)
    fr *= 1 - VIG * 0.35
    return cam(fr, 1.08 + 0.06 * seg(t, 0, 3.5), 640 if not two else 600, 330 if not two else 420)


# global edit: (start, end, fn(local t, global t))
EDIT = [(0.0, 14.4, lambda t, g: shot_A(t)), (14.4, 20.2, shot_B), (20.2, 24.4, lambda t, g: shot_E(t)), (24.4, 33.8, shot_B),
        (33.8, 41.0, lambda t, g: shot_C(t)), (41.0, 44.6, lambda t, g: shot_D(t)), (44.6, 56.3, shot_B),
        (56.3, 58.3, lambda t, g: shot_D(t, True)), (58.3, TOTAL, shot_B)]
DIPS = [(14.4, 0.35), (33.8, 0.2), (50.3, 0.0)]


def hud(t):
    im = Image.new('RGBA', (560, 110)); d = ImageDraw.Draw(im); f = ui.font('s', 26); fb = ui.font('b', 26)
    if t < 51.5: foc = '0 MIN'
    elif t < 59.3: foc = f'{int(120 * seg(t, 51.5, 56.0))} MIN'
    else: foc = '3 / 10'
    pop = 1 + 0.25 * pulse(t, 59.3, 59.8, 0.15) + 0.15 * pulse(t, 56.0, 56.5, 0.15)
    y = 8
    for lab, val, col in (('DAY', '3 / 66', (255, 200, 60)), ('FOCUS', foc, (240, 90, 140))):
        d.text((4, y), lab, font=f, fill=(200, 200, 205, 230)); d.text((114, y), val, font=fb if lab == 'FOCUS' and pop > 1.01 else f, fill=col + (255,)); y += 34
    a = np.asarray(im).astype(np.float32)
    if pop > 1.01: a = cv2.resize(a, None, fx=pop, fy=pop)[:110, :560]; a = np.pad(a, ((0, 110 - a.shape[0]), (0, 560 - a.shape[1]), (0, 0)))
    return a


def frame(tg):
    for a, b, fn in EDIT:
        if a <= tg < b: fr = fn(tg - a, tg); break
    else: fr = EDIT[-1][2](tg - EDIT[-1][0], tg)
    for td, d in DIPS:                                   # dip through dark between parts
        if d and abs(tg - td) < d: fr *= abs(tg - td) / d
    fr *= seg(tg, 0, 0.8) * (1 - seg(tg, TOTAL - 1.0, TOTAL))
    fr[:LB] = 0; fr[H - LB:] = 0
    h = hud(tg); x, y = 44, LB + 18; a = h[..., 3:4] / 255; fr[y:y + 110, x:x + 560] = fr[y:y + 110, x:x + 560] * (1 - a) + h[..., 2::-1] * a
    return np.clip(fr, 0, 255).astype(np.uint8)


# ============ sound: shadow voice placed per line, score, foley ============
SR = 44100
def wr(name, sig):
    a = (np.clip(sig, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(WK, name), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
def rd(name):
    with wave.open(os.path.join(WK, name)) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def audio():
    N = int(TOTAL * SR); tt = np.arange(N) / SR; r = np.random.default_rng(4)
    v = rd('voice.wav'); env_ = np.convolve(np.abs(v), np.ones(441) / 441, 'same')
    guess = [3.2, 7.1, 10.7, 14.16, 17.45, 22.68, 24.88, 26.19, 27.34, 29.9, 33.41]   # gaps between the 12 lines (from word times)
    cuts = [0]
    for g in guess:
        i0, i1 = int((g - 0.3) * SR), int((g + 0.3) * SR); cuts.append((i0 + int(np.argmin(env_[i0:i1]))) / SR)
    cuts.append(len(v) / SR)
    vo = np.zeros(N)
    for k, t0 in enumerate(LINES):
        a, b = int(cuts[k] * SR), int(cuts[k + 1] * SR); seg_ = v[a:b].copy(); f = min(len(seg_), 400)
        seg_[:f] *= np.linspace(0, 1, f); seg_[-f:] *= np.linspace(1, 0, f)
        i = int(t0 * SR); j = min(N, i + len(seg_)); vo[i:j] += seg_[:j - i]
    # a little room on the shadow's whisper (inside his head)
    rv = np.zeros_like(vo)
    for d_, g in ((0.031, 0.32), (0.047, 0.22), (0.071, 0.15), (0.113, 0.1)): rv[int(d_ * SR):] += vo[:-int(d_ * SR)] * g
    wr('vo.wav', (vo + rv) * 0.9)
    print('line cuts', [round(c, 2) for c in cuts])
    def sine(f, d): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x)
    def env(n, rel): e = np.exp(-np.arange(n) / (SR * rel)); e[:60] *= np.linspace(0, 1, 60); return e
    mf = lambda m: 440 * 2 ** ((m - 69) / 12)
    mus = np.zeros(N)
    def pad(t0, t1, chords, g, dur=2.4):
        b = 0; tc = t0
        while tc < t1:
            ch = chords[b % len(chords)]; i0, i1 = int(tc * SR), min(N, int((tc + dur + 0.6) * SR)); sg = tt[i0:i1] - tc
            e = np.minimum(1, sg / 0.7) * np.exp(-np.maximum(0, sg - dur) * 3)
            for m_ in ch: mus[i0:i1] += g * e * (np.sin(2 * np.pi * mf(m_ - 12) * sg) + 0.3 * np.sin(2 * np.pi * mf(m_) * sg))
            tc += dur; b += 1
    pad(0.0, 14.0, [[57, 60, 64], [53, 57, 60]], 0.035)                         # grey morning (A minor / F)
    pad(14.4, 33.6, [[57, 60, 64], [52, 55, 59]], 0.025)
    pad(41.0, 50.0, [[53, 57, 60], [55, 59, 62]], 0.03)                         # the turn
    pad(50.4, 66.8, [[60, 64, 67], [65, 69, 72], [57, 60, 64], [67, 71, 74]], 0.04)  # noon: C F Am G
    dark = np.clip((tt - 3.5) / 3, 0, 1) * np.clip((49.5 - tt) / 1.5, 0, 1) * (1 - 0.6 * ((tt > 33.8) & (tt < 41)))
    mus += 0.09 * dark * (np.sin(2 * np.pi * 49 * tt) + 0.6 * np.sin(2 * np.pi * 73.4 * tt + 0.3 * np.sin(tt))) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * tt))
    mus += 0.012 * np.convolve(r.uniform(-1, 1, N), np.ones(30) / 30, 'same')    # room tone
    fx = np.zeros(N)
    def add(t0, sig, g):
        i = int(t0 * SR)
        if 0 <= i < N: j = min(N, i + len(sig)); fx[i:j] += sig[:j - i] * g
    def buzz(t0, n=2):
        for k in range(n):
            m = int(0.25 * SR); x = np.arange(m) / SR; add(t0 + k * 0.35, np.sign(np.sin(2 * np.pi * 170 * x)) * 0.5 * np.sin(np.pi * x / 0.25), 0.4)
    def tick(t0, g=0.4): add(t0, r.uniform(-1, 1, 500) * env(500, 0.003) + sine(2200, 500 / SR) * env(500, 0.004), g)
    def boom(t0, g=0.9): x = np.arange(int(2 * SR)) / SR; add(t0, np.sin(2 * np.pi * (36 + 80 * np.exp(-x * 7)) * x) * np.exp(-x * 2.0), g)
    def whoosh(t0, d=1.2, g=0.5):
        m = int(d * SR); x = np.arange(m) / SR; add(t0, np.convolve(r.uniform(-1, 1, m), np.ones(25) / 25, 'same') * np.sin(np.pi * x / d) ** 2 * 3, g)
    def pop(t0): m = int(0.12 * SR); x = np.arange(m) / SR; add(t0, np.sin(2 * np.pi * (900 - 3000 * x) * x) * np.exp(-x * 40), 0.5)
    def scratch(t0, d, g=0.35):
        m = int(d * SR); x = np.arange(m) / SR; n_ = r.uniform(-1, 1, m); n_ = n_ - np.convolve(n_, np.ones(6) / 6, 'same')
        add(t0, n_ * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5.5 * x))) * np.minimum(1, x / 0.05) * np.minimum(1, (d - x) / 0.05), g)
    buzz(0.4); add(1.5, np.convolve(r.uniform(-1, 1, int(7 * SR)), np.ones(25) / 25, 'same') * np.linspace(0, 1, int(7 * SR)) ** 1.5 * 2.2, 0.4)
    boom(6.4)
    for k, tb in enumerate([8.6, 9.0, 9.4]): add(tb, sine(520 + 90 * k, 0.4) * env(int(0.4 * SR), 0.12), 0.08)
    for s in np.arange(14.6, 20.2, 1.0): tick(s, 0.35)
    for s in np.arange(15.0, 19.0, 0.09): tick(s, 0.18)                           # the clock races
    buzz(21.2, 2); whoosh(24.6, 1.0, 0.35)
    for s in np.arange(24.6, 33.8, 1.0): tick(s, 0.25)
    add(30.3, np.convolve(r.uniform(-1, 1, int(1.1 * SR)), np.ones(60) / 60, 'same') * np.sin(np.pi * np.arange(int(1.1 * SR)) / (1.1 * SR)) * 3, 0.35)  # exhale
    whoosh(33.5, 0.7, 0.5); add(33.85, np.convolve(r.uniform(-1, 1, int(0.4 * SR)), np.ones(4) / 4, 'same') * env(int(0.4 * SR), 0.08), 0.5)  # page
    scratch(41.3, 1.0); scratch(42.45, 1.4)
    boom(44.7, 0.4)
    for tp in (47.3, 47.9, 48.5): pop(tp)
    whoosh(48.0, 2.0, 0.4)
    for s in np.arange(51.5, 56.0, 0.5): tick(s, 0.15)
    for m_, dl in ((72, 0), (76, 0.12), (79, 0.24)): add(56.0 + dl, sine(mf(m_), 1.2) * env(int(1.2 * SR), 0.35), 0.18)  # timer done
    scratch(56.6, 0.3, 0.4); scratch(57.3, 0.3, 0.4)
    add(59.3, sine(mf(84), 0.4) * env(int(0.4 * SR), 0.1), 0.15)
    whoosh(62.6, 2.6, 0.45)
    wr('bg.wav', np.clip(mus, -1, 1)); wr('sfx.wav', np.tanh(fx * 1.2) * 0.9)


if __name__ == '__main__':
    rigs(); EI, CI, DI = img('E.jpg'), img('C.jpg'), img('D.jpg'); CARD = book_card()
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        for s in sys.argv[3:]: cv2.imwrite(os.path.join(WK, f'still_{s}.jpg'), cv2.resize(frame(float(s)), (960, 540)))
        sys.exit()
    audio()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          os.path.join(WK, 'v.mp4')], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('video', os.path.join(WK, 'v.mp4'))
