"""9:16 cover candidates for the Short "IT STARTS WITH ONE" (thumb_gate kind short, spec.json). Run:
python3 startone_covers.py OUT_DIR   (uses episodes/startone_e.py parts; all drawn in code, 0 credits)"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'episodes'))
import startone_e as S
from style_e import *
import kit_v4 as K
import numpy as np, cv2

def ink_box(im):
    a = im[..., 3] > 0.5; ys, xs = np.nonzero(a); return xs.min(), ys.min(), xs.max(), ys.max()

def put_text(fr, s, cx, top, size, col=(250, 250, 250), weight='ExtraBold', stroke=0):
    im = text_img(s, size, weight, col); x0, y0, x1, y1 = ink_box(im); h_, w_ = im.shape[:2]
    X = int(cx - w_ / 2); Y = int(top - y0)
    if stroke:
        dark = im.copy(); dark[..., :3] = (10, 10, 14); k = np.ones((stroke * 2 + 1,) * 2, np.uint8); dark[..., 3] = cv2.dilate(dark[..., 3], k)
        paste(fr, dark, X + w_ / 2, Y + h_ / 2)
    paste(fr, im, X + w_ / 2, Y + h_ / 2)
    return [int(X + x0), int(top), int(X + x1), int(top + (y1 - y0))], int(y1 - y0)

def base(red=0.5):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    fr = (np.array([30, 24, 150], np.float32) * (1 - yy) + np.array([14, 10, 60], np.float32) * yy) * np.ones((1, W, 1), np.float32) * red * 2
    return fr

def frame(fr):
    cv2.rectangle(fr, (0, 0), (W - 1, H - 1), (40, 40, 232), 44)
    fr = fr * VIG_C; return fr

VIG_C = np.ones((H, W, 1), np.float32)

def cand_A():       # JUST ONE. - Dee with the cigarette, the shadow behind
    fr = base(0.55)
    K.shadow_man(fr, 1.0, 790, 1760, 1100, lean=-150, eyes=1.0, glow=1.2)
    S.bust(fr, 430, 1220, 300); S.head(fr, 'scared:r', 430, 1220, 300)
    mx, my = S.mouth_xy(430, 1220, 300); S.cig(fr, 1.0, mx - 6, my + 6, 20, 190, 1.8, 16); S.wisp(fr, 1.0, mx + 170, my, 6, 380, 0.55)
    tb, ph = put_text(fr, 'JUST ONE.', W / 2, 330, 178, stroke=5)
    return frame(fr), ['JUST ONE.'], [ph], [tb], [dict(kind='cartoon', box=[130, 900, 730, 1700])]

def cand_B():       # TAKE IT. - the shadow says it
    fr = base(0.5)
    K.shadow_man(fr, 1.0, 640, 1800, 1500, lean=-60, eyes=1.0, glow=1.3)
    S.bust(fr, 470, 1500, 250); S.head(fr, 'idle:u', 470, 1500, 250)
    bx0, by0, bx1, by1 = 120, 300, 960, 640
    rrect(fr, bx0, by0, bx1, by1, (40, 215, 255), 50)
    cv2.fillPoly(fr, [np.array([[420, by1 - 6], [560, by1 - 6], [520, by1 + 130]])], (40, 215, 255), cv2.LINE_AA)
    tb, ph = put_text(fr, 'TAKE IT.', W / 2, 395, 215, col=(18, 14, 24), stroke=0)
    return frame(fr), ['TAKE IT.'], [ph], [tb], [dict(kind='bubble', box=[bx0, by0, bx1, by1 + 130]), dict(kind='cartoon', box=[200, 1230, 740, 1900])]

def cand_C():       # IT STARTS WITH ONE. - the cost: old Dee
    fr = base(0.45)
    S.smoke(fr, 3.0, 0.5, (140, 138, 150), 0.5)
    K.shadow_man(fr, 1.0, 640, 1800, 1650, lean=-40, eyes=0.6, glow=1.2, alpha=0.9)
    S.bust(fr, 540, 1330, 285, aged=True); S.head(fr, 'zombie', 540, 1330, 285, aged=True)
    t1, h1 = put_text(fr, 'IT STARTS', W / 2, 300, 170, stroke=5); t2, h2 = put_text(fr, 'WITH ONE.', W / 2, 300 + h1 + 50, 170, col=(255, 215, 60), stroke=5)
    return frame(fr), ['IT STARTS', 'WITH ONE.'], [h1, h2], [t1, t2], [dict(kind='cartoon', box=[220, 960, 860, 1760])]

def cand_D():       # JUST ONE? - the tired middle Dee (his reference 17 Dec): cap, half-closed red eyes, bags, cigarette in the mouth, red shadow behind
    fr = base(0.5)
    S.smoke(fr, 5.0, 0.3, (120, 80, 110), 0.2)
    K.shadow_man(fr, 1.0, 560, 1640, 1000, lean=-40, eyes=1.0, glow=1.5)
    cx, cy, r = 540, 1420, 320
    S.bust(fr, cx, cy, r, aged=True); S.head(fr, 'zombie', cx, cy, r, aged=True)
    for sx in (-1, 1):                                                                    # heavy lids: half-closed, tired
        ex, ey = cx + sx * 0.30 * r, cy + 0.03 * r
        cv2.ellipse(fr, P(ex, ey - 0.07 * r), P(0.2 * r, 0.14 * r), 0, 180, 360, (150, 192, 216), -1, cv2.LINE_AA)
        cv2.line(fr, P(ex - 0.2 * r, ey - 0.0 * r), P(ex + 0.2 * r, ey - 0.0 * r), (30, 26, 34), 7, cv2.LINE_AA)
    mx, my = S.mouth_xy(cx, cy, r); S.cig(fr, 1.0, mx - 30, my + 4, 12, 230, 1.8, 20)
    rng = np.random.default_rng(3); tx, ty = mx + 195, my + 52                         # the cigarette tip: thick smoke pours from it and from his mouth
    def plume(x0, y0, hgt, drift, w0, w1, a0, seed):
        m = np.zeros((H, W), np.float32); ph = np.random.default_rng(seed).uniform(0, 6); pts = []
        for k in range(48):
            f = k / 47; pts.append((x0 + drift * f + 90 * math.sin(f * 6 + ph) * (0.2 + f), y0 - f * hgt))
        for k in range(47):
            cv2.line(m, P(*pts[k]), P(*pts[k + 1]), 1.0 - 0.75 * k / 47, int(w0 + (w1 - w0) * k / 47), cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 16)[..., None] * a0 * 0.5; fr[:] = fr * (1 - m) + np.array([232, 226, 236], np.float32) * m
    for i, (dr, hg, w1, a0) in enumerate(((90, 1250, 120, 0.8), (-60, 1150, 130, 0.7), (230, 1000, 110, 0.7), (20, 1400, 150, 0.6), (380, 850, 100, 0.55))):
        plume(tx + (i - 2) * 8, ty - 10, hg, dr, 26, w1, a0, 10 + i)
    for i, (dr, hg, w1, a0) in enumerate(((-160, 900, 160, 0.6), (-300, 700, 150, 0.5))):
        plume(mx - 10, my - 20, hg, dr, 20, w1, a0, 30 + i)
    t1, h1 = put_text(fr, 'JUST', W / 2, 270, 170, stroke=6); t2, h2 = put_text(fr, 'ONE?', W / 2, 270 + h1 + 16, 225, col=(255, 215, 60), stroke=7)
    return frame(fr), ['JUST', 'ONE?'], [h1, h2], [t1, t2], [dict(kind='cartoon', box=[170, 1050, 920, 1900])]

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); spec = dict(video='startone', kind='short', title='Take It. Only Kids Say No.', candidates=[])
    for name, concept, fn in (('D', 'just-one-tired-face', cand_D), ('A', 'one-cigarette', cand_A), ('B', 'peer-voice', cand_B), ('C', 'cost-years-later', cand_C)):
        fr, text, px, tbs, obj = fn(); p = os.path.join(out, f'startone_cover_{name}.jpg')
        cv2.imwrite(p, np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
        spec['candidates'].append(dict(file=p, concept=concept, text=text, text_px=px, src_h=H, src_w=W, text_boxes=tbs, objects=obj))
    json.dump(spec, open(os.path.join(out, 'spec.json'), 'w'), indent=1); print('ok')
