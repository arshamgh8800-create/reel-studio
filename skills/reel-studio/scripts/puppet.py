#!/usr/bin/env python3
"""puppet.py - Dee as a REAL cut-out puppet (user 16 Dec: "split the character into parts like a rig sheet; the head cut
on the shoulders looked ugly"). Parts come from two AI rig sheets with transparent background
(assets/dee_real/rig/head_sheet.png + body_sheet.png): heads with a blank face, eye whites, irises, lids, brows,
10 mouths (lip-sync), torso WITH a long neck (the head's neck stub sits on it -> no seam), upper arms, forearms, hands.
Each part has a pivot + an axis; the puppet is posed with angles (forward kinematics) and drawn into any room plate.
usage (demo): python3 puppet.py OUT_DIR   -> OUT_DIR/demo.mp4 (8 s test on the bedroom plate)
"""
import os, sys, subprocess, wave
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
RIG = os.path.join(HERE, '..', 'assets', 'dee_real', 'rig')


def comps(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32); a = (im[..., 3] > 20).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((9, 9), np.uint8)))
    ids = sorted([i for i in range(1, n) if st[i][4] > 800], key=lambda i: (round(st[i][1] / 250), st[i][0]))
    out = []
    for i in ids:
        x, y, w, h = st[i][:4]; c = im[y:y + h, x:x + w].copy(); c[..., 3] *= (lab[y:y + h, x:x + w] == i)
        c[..., :3] *= c[..., 3:4] / 255; c[..., 3] /= 255; out.append(c)      # premultiplied, alpha 0..1
    return out


HEAD = comps(os.path.join(RIG, 'head_sheet.png')); BODY = comps(os.path.join(RIG, 'body_sheet.png'))
# ids (sorted row by row on the sheets)
H_FRONT, H_34L, H_34R, H_SIDE, H_DOWN = HEAD[0:5]
EYE_W = HEAD[5:7]; IRIS = HEAD[9]
BROWS = {'neutral': HEAD[15:17], 'raised': HEAD[17:19], 'sad': HEAD[19:21], 'angry': HEAD[21:23], 'worried': HEAD[23:25]}
MOUTHS = dict(zip(['rest', 'sad', 'smile', 'A', 'E', 'O', 'U', 'MBP', 'FV', 'shock'], HEAD[25:35]))
TORSO, TORSO34, SHORTS = BODY[0], BODY[5], BODY[16]; UARM = {'L': BODY[1], 'R': BODY[2]}; FARM = {'L': BODY[8], 'R': BODY[9]}
HAND = {'phone_R': BODY[10], 'phone_L': BODY[11], 'pen_R': BODY[14], 'pen_L': BODY[15], 'flat_L': BODY[18], 'flat_R': BODY[19], 'open': BODY[21]}


def axis_ends(p, flip=False):
    """limb end points along its main axis (PCA of the alpha), inset by the cap radius"""
    ys, xs = np.nonzero(p[..., 3] > 0.5); pts = np.stack([xs, ys], 1).astype(np.float32); c = pts.mean(0)
    u = np.linalg.svd(pts - c, full_matrices=False)[2][0]; pr = (pts - c) @ u; v = np.array([-u[1], u[0]])
    wdt = np.percentile(np.abs((pts - c) @ v), 90); a, b = c + u * (pr.min() + wdt * 0.8), c + u * (pr.max() - wdt * 0.8)
    if flip: a, b = b, a
    return a, b


class Limb:
    def __init__(s, img, a=None, b=None, flip=False):
        s.img = img
        if a is None: a, b = axis_ends(img, flip)
        s.a, s.b = np.array(a, np.float32), np.array(b, np.float32); d = s.b - s.a
        s.axis = np.degrees(np.arctan2(d[1], d[0])); s.len = float(np.hypot(*d))


def place(fr, img, piv, P, ang, sc, sx=1.0, axis=0.0):
    """draw premultiplied RGBA img into fr so that local point piv lands on world P, local axis -> world angle ang.
    sx = squash along the axis (foreshortening)."""
    th = np.radians(ang - axis); c, s_ = np.cos(th), np.sin(th)
    ca, sa = np.cos(np.radians(axis)), np.sin(np.radians(axis))
    A0 = np.array([[ca, sa], [-sa, ca]]); Sq = np.diag([sx, 1.0]); A1 = A0.T @ Sq @ A0   # squash along the axis
    L = sc * np.array([[c, -s_], [s_, c]]) @ A1; t = np.array(P) - L @ np.array(piv)
    h, w = img.shape[:2]; cor = np.array([[0, 0], [w, 0], [0, h], [w, h]], np.float32) @ L.T + t
    x0, y0 = np.floor(cor.min(0)).astype(int); x1, y1 = np.ceil(cor.max(0)).astype(int)
    H, W = fr.shape[:2]; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0: return
    M = np.hstack([L, (t - [X0, Y0])[:, None]]).astype(np.float32)
    o = cv2.warpAffine(img, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    roi = fr[Y0:Y1, X0:X1]; roi[:] = roi * (1 - o[..., 3:4]) + o[..., :3]


def paste(dst, img, cx, cy, sc=1.0, clip=None):
    """local composite (head canvas): premultiplied img centred at cx, cy"""
    if sc != 1.0: img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    h, w = img.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    H, W = dst.shape[:2]; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    o = img[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].copy()
    if clip is not None: o *= clip[Y0:Y1, X0:X1, None]
    roi = dst[Y0:Y1, X0:X1]; a = o[..., 3:4]; roi[..., :3] = roi[..., :3] * (1 - a) + o[..., :3]; roi[..., 3:4] = roi[..., 3:4] * (1 - a) + a


# ---------------- head with a face ----------------
HF = dict(eyes=((152, 335), (316, 335)), eye_sc=1.12, iris_sc=0.62, brows=((150, 262), (318, 262)), mouth=(233, 522), neck=(233, 610))
SKIN = H_FRONT[250, 233, :3] / max(1e-3, H_FRONT[250, 233, 3])
_white_alpha = []
for k, (ex, ey) in enumerate(HF['eyes']):
    m = np.zeros(H_FRONT.shape[:2], np.float32); paste_img = cv2.resize(EYE_W[k], None, fx=HF['eye_sc'], fy=HF['eye_sc'])
    tmp = np.zeros(H_FRONT.shape[:2] + (4,), np.float32); paste(tmp, paste_img, ex, ey)
    inner = (tmp[..., :3].min(2) > 0.75 * 255 * tmp[..., 3]) & (tmp[..., 3] > 0.9)          # the white inside the outline
    _white_alpha.append(cv2.GaussianBlur(cv2.erode(inner.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.7))


def face(gx=0.0, gy=0.0, shut=0.0, smile=0.0, brow='neutral', brow_dy=0.0, mouth='rest'):
    c = H_FRONT.copy()
    for k, (ex, ey) in enumerate(HF['eyes']):
        paste(c, EYE_W[k], ex, ey, HF['eye_sc'])
        wa = _white_alpha[k]; ys, xs = np.nonzero(wa > 0.5); ew, eh = xs.max() - xs.min(), ys.max() - ys.min()
        paste(c, IRIS, ex + gx * ew * 0.22, ey + gy * eh * 0.2, HF['iris_sc'], clip=wa)
        if shut > 0.02 or smile > 0.02:
            lid = np.zeros(c.shape[:2], np.float32); y0, y1 = ys.min() - 3, ys.max() + 3
            if shut > 0.02: lid[:int(y0 + (y1 - y0) * min(1, shut))] = 1
            if smile > 0.02: lid[int(y1 - (y1 - y0) * 0.3 * smile):] = 1
            lid *= cv2.dilate(wa, np.ones((7, 7), np.uint8)); lid = cv2.GaussianBlur(lid, (0, 0), 0.8)
            c[..., :3] = c[..., :3] * (1 - lid[..., None]) + SKIN * lid[..., None]
            col = (40, 34, 38)
            if shut > 0.9: cv2.ellipse(c, (int(ex), int(y0 + (y1 - y0) * 0.62)), (int(ew / 2), 9), 0, 10, 170, col + (1.0,), 4, cv2.LINE_AA)
            elif shut > 0.02:
                yl = int(y0 + (y1 - y0) * shut); cv2.line(c, (int(xs.min()), yl), (int(xs.max()), yl), col + (1.0,), 4, cv2.LINE_AA)
            if smile > 0.02:
                yl = int(y1 - (y1 - y0) * 0.3 * smile); cv2.ellipse(c, (int(ex), yl + 6), (int(ew / 2), int(7 * smile) + 1), 0, 195, 345, col + (1.0,), 4, cv2.LINE_AA)
    for k, (bx, by) in enumerate(HF['brows']): paste(c, BROWS[brow][k], bx, by + brow_dy)
    paste(c, MOUTHS[mouth], *HF['mouth'])
    a = c[..., 3].copy(); hh = a.shape[0]; fade = np.clip((hh - 2 - np.arange(hh)) / 24.0, 0, 1)[:, None]  # soft neck end
    c *= np.where(np.arange(hh)[:, None] > HF['neck'][1] - 10, fade, 1.0)[..., None]
    return c


# ---------------- the puppet ----------------
T_NECK = (250, 236); T_SH = {'L': (70, 345), 'R': (378, 345)}
LIMB = {'UL': Limb(UARM['L'], flip=False), 'UR': Limb(UARM['R'], flip=False), 'FL': Limb(FARM['L']), 'FR': Limb(FARM['R'])}
for k in ('UL', 'UR'):                      # shoulder end = the top
    l = LIMB[k]
    if l.a[1] > l.b[1]: LIMB[k] = Limb(l.img, l.b, l.a)
for k in ('FL', 'FR'):
    l = LIMB[k]
    if l.a[1] > l.b[1]: LIMB[k] = Limb(l.img, l.b, l.a)
HANDS = {'phone_R': Limb(HAND['phone_R'], (200, 160), (60, 80)), 'flat_R': Limb(HAND['flat_R'], (230, 50), (20, 90)),
         'flat_L': Limb(HAND['flat_L'], (20, 50), (230, 90)), 'pen_R': Limb(HAND['pen_R'], (215, 120), (40, 150)), 'open': Limb(HAND['open'], (160, 200), (40, 30))}


def draw_puppet(fr, pose, root, sc):
    """pose: head (deg), head_dx/dy, torso (deg), breath, arms {side: (upper ang, upper squash, fore ang, fore squash, hand, hand ang)}, face kwargs"""
    rx, ry = root; br = 1 + 0.012 * pose.get('breath', 0)
    tor_ang = pose.get('torso', 0.0)
    def T(p):                                # torso local -> world (torso rotates around its centre bottom)
        q = (np.array(p, np.float32) - (223, 790)); th = np.radians(tor_ang); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        return np.array([rx, ry]) + sc * (R @ (q * [1, br]))
    arms = pose['arms']; ends = {}
    for side in ('L', 'R'):                  # upper arms BEHIND the torso: its shoulder caps cover their tops
        ua, usq, fa, fsq, hand, ha = arms[side]; U = LIMB['U' + side]; S = T(T_SH[side])
        place(fr, U.img, U.a, S, ua, sc, usq, U.axis); ends[side] = S + sc * U.len * usq * np.array([np.cos(np.radians(ua)), np.sin(np.radians(ua))])
    if pose.get('shorts', True): place(fr, SHORTS, (318, 30), T((223, 728)), tor_ang * 0.3, sc, 1.0, 0.0)
    if br == 1: place(fr, TORSO, (223, 790), (rx, ry), tor_ang, sc, 1.0, 0.0)
    else: place(fr, cv2.resize(TORSO, (TORSO.shape[1], int(TORSO.shape[0] * br))), (223, 790 * br), (rx, ry), tor_ang, sc, 1.0, 0.0)
    if pose.get('after_torso'): pose['after_torso'](fr)
    hd = face(**pose.get('face', {})); N = T(T_NECK) + np.array([pose.get('head_dx', 0), pose.get('head_dy', 0)]) * sc
    place(fr, hd, HF['neck'], N, pose.get('head', 0.0) + tor_ang, sc * 0.84, 1.0, 0.0)
    for side in ('L', 'R'):                  # forearms + hands in front
        ua, usq, fa, fsq, hand, ha = arms[side]; F = LIMB['F' + side]; E = ends[side]
        place(fr, F.img, F.a, E, fa, sc, fsq, F.axis); Wr = E + sc * F.len * fsq * np.array([np.cos(np.radians(fa)), np.sin(np.radians(fa))])
        if hand: Hd = HANDS[hand]; place(fr, Hd.img, Hd.a, Wr, ha, sc * pose.get('hand_sc', 1.0), 1.0, Hd.axis)


# ---------------- 8 s demo on the bedroom plate ----------------
def demo(out, stills=None):
    W, H, FPS, TOT = 1920, 1080, 30, 8.0
    plate = cv2.imread(os.path.join(HERE, '..', 'assets', 'dee_real', 'ep1d', 'Ap.jpg'))
    BG = cv2.resize(plate, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
    def seg(t, a, b): return ease((t - a) / (b - a))
    vis = 'MBP A E O rest U A FV E rest A O MBP E'.split()
    p = None if stills else subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(out, 'demo_v.mp4')], stdin=subprocess.PIPE)
    for i in ([int(x * FPS) for x in stills] if stills else range(int(TOT * FPS))):
        t = i / FPS; fr = BG.copy()
        up_ = seg(t, 2.0, 2.6); talk = 3.0 < t < 6.6
        m = vis[int((t - 3.0) * 7) % len(vis)] if talk else ('smile' if t > 6.9 else 'rest')
        blink = any(abs(t - b) < 0.07 for b in (1.2, 4.4, 6.8))
        pose = dict(breath=np.sin(2 * np.pi * t / 3.4), torso=1.0 * np.sin(t * 0.8),
                    head=-7 * (1 - up_) + 2.5 * np.sin(t * 2.1) * talk + 4 * seg(t, 6.8, 7.4), head_dy=10 * (1 - up_),
                    face=dict(gx=0.4 * (1 - up_), gy=0.9 * (1 - up_), shut=1.0 if blink else 0.0, smile=0.7 * seg(t, 6.9, 7.3),
                              brow='sad' if t > 6.8 else ('raised' if 2.3 < t < 3.4 else 'worried'), brow_dy=-6 * pulse(t, 2.3, 3.4), mouth=m),
                    arms={'R': (78, 0.8, -112 - 98 * up_ + 4 * np.sin(t * 3) * (1 - up_), 0.62, 'phone_R', -128 - 92 * up_),
                          'L': (103, 0.8, 62, 0.7, 'flat_L', 15)})
        draw_puppet(fr, pose, (560, 930), 0.62)
        if stills: cv2.imwrite(os.path.join(out, f'pst_{t:.1f}.jpg'), cv2.resize(np.clip(fr, 0, 255).astype(np.uint8), (960, 540))); continue
        p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    if p: p.stdin.close(); p.wait()


def pulse(t, a, b, r=0.25):
    def e(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
    return e((t - a) / r) * (1 - e((t - (b - r)) / r))


if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == 'face':
        c = face(); cv2.imwrite(os.path.join(out, 'face.png'), np.dstack([c[..., :3] / np.maximum(c[..., 3:4], 1e-3), c[..., 3:4] * 255]).astype(np.uint8)); sys.exit()
    demo(out, [float(x) for x in sys.argv[3:]] if len(sys.argv) > 2 and sys.argv[2] == 'still' else None)
