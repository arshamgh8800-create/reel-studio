"""THE GLOW (Short #16, silent story) - new hand-drawn look engine (15 Dec).
Mix of the 2 references (archive/references/): warm paper + wobbly hand lines + mood colours (ref 2),
dark night + bloom + one accent (ref 1). 9:16, 1080x1920. Villain = the Glow (blue-black smoke from the phone, red dot eye).
Usage: python3 glow.py test  -> media/shorts/glow16/test/*.png"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
FONT = os.path.join(HERE, '../assets/fonts/PatrickHand-Regular.ttf')
W, H, SS = 1080, 1920, 2                     # draw at 2x, downscale = smooth lines

C = dict(ink=(42, 35, 32), skin=(233, 207, 174), hood=(63, 95, 143), pants=(46, 51, 64), cap=(30, 31, 36),
         wood=(122, 84, 58), sheet=(205, 210, 222), blanket=(52, 73, 122), pillow=(222, 223, 230),
         paper=(232, 220, 196), red=(235, 64, 58), blue=(110, 160, 255), amber=(255, 190, 110))


# ---------------- hand-drawn primitives ----------------
def _noise(n, seed, amp, freq=3.0):
    r = np.random.default_rng(seed); u = np.linspace(0, 1, n)
    out = np.zeros(n)
    for k in range(3):
        out += np.sin(2 * np.pi * (freq * (k + 1) * u + r.random())) * amp / (k + 1)
    return out


BOIL = 0


def wobble(pts, seed, amp=1.6, closed=False):
    seed = seed + BOIL * 7919
    """resample a polyline and push it sideways by smooth noise = the hand-drawn wobble."""
    p = np.array(pts, float)
    if closed: p = np.vstack([p, p[:1]])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = seg.sum()
    n = max(8, int(L / 6)); d = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, L, n)
    x = np.interp(t, d, p[:, 0]); y = np.interp(t, d, p[:, 1])
    dx = np.gradient(x); dy = np.gradient(y); nl = np.hypot(dx, dy) + 1e-9
    o = _noise(n, seed, amp * SS, freq=max(1.0, L / 400))
    return list(zip(x - dy / nl * o, y + dx / nl * o))


def ell(cx, cy, rx, ry, a0=0, a1=360, n=48):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in np.linspace(a0, a1, n)]


def rrect(x0, y0, x1, y1, r):
    pts = []
    for cx, cy, a in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        pts += ell(cx, cy, r, r, a, a + 90, 8)
    return pts


def shape(d, pts, fill, seed, w=3.2, line=None, amp=1.4):
    wp = wobble(pts, seed, amp, closed=True)
    if fill is not None: d.polygon(wp, fill=fill)
    d.line(wp + wp[:1], fill=line or C['ink'], width=int(w * SS), joint='curve')


def stroke(d, pts, col, width, seed, outline=True):
    """thick limb: dark outline under a coloured core, round ends."""
    wp = wobble(pts, seed, 1.0)
    if outline:
        d.line(wp, fill=C['ink'], width=int((width + 6) * SS), joint='curve')
        for p in (wp[0], wp[-1]):
            r = (width + 6) * SS / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=C['ink'])
    if outline:
        r = (width + 6) * SS / 2
        for p in wp[::2]: d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=C['ink'])
    r = width * SS / 2
    for p in wp: d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)


def S(x, y): return (x * SS, y * SS)


# ---------------- Dee v2 (side profile, facing right) ----------------
POSES = {   # local coords, hip = (0,0), unit px at scale 1
    'lie_phone': dict(neck=(4, -150), head=(14, -212), sh=(10, -132), el=(62, -170), ha=(112, -196),
                      kn=(8, 88), ft=(8, 172), phone=(128, -206)),
    'sit_write': dict(neck=(22, -148), head=(40, -206), sh=(16, -128), el=(52, -62), ha=(118, -74),
                      kn=(96, 2), ft=(104, 96), phone=None),
    'hug': dict(neck=(20, -128), head=(56, -164), sh=(16, -110), el=(84, -66), ha=(62, -40),
                kn=(76, -86), ft=(104, 0), phone=None),
    'walkA': dict(neck=(8, -150), head=(20, -212), sh=(10, -130), el=(46, -94), ha=(88, -104),
                  kn=(30, 80), ft=(20, 160), kn2=(-14, 82), ft2=(-46, 150), phone=(100, -112)),
    'walkB': dict(neck=(8, -146), head=(20, -208), sh=(10, -126), el=(46, -90), ha=(88, -100),
                  kn=(-6, 82), ft=(-34, 154), kn2=(22, 80), ft2=(34, 158), phone=(100, -108)),
    # the Glow's pose: standing hunched over, no legs (they melt into smoke), arm reaching down
    'loom': dict(neck=(34, -150), head=(62, -204), sh=(26, -128), el=(70, -82), ha=(118, -60),
                 kn=(10, 80), ft=(10, 150), phone=None),
}


def dee(d, pose, x, y, sc=1.0, rot=0, face='tired', seed=1, draw_legs=True, upto=None, flip=False, col=None, cap=True):
    P = POSES[pose]; ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); fx = -1 if flip else 1
    T = lambda p: S(x + (p[0] * fx * ca - p[1] * sa) * sc, y + (p[0] * fx * sa + p[1] * ca) * sc)
    if col:   # one-colour silhouette (used to build the Glow)
        C0 = dict(C); [C.__setitem__(k, col) for k in ('ink', 'skin', 'hood', 'pants', 'cap')]
    if draw_legs and 'kn2' in P:
        stroke(d, [T((0, 0)), T(P['kn2']), T(P['ft2'])], (C['pants'] if isinstance(C['pants'], int) else tuple(int(c * 0.8) for c in C['pants'])), 30 * sc, seed + 11)
        f = T(P['ft2']); d.ellipse([f[0] - 4 * SS, f[1] - 14 * SS * sc, f[0] + 34 * SS * sc, f[1] + 8 * SS * sc], fill=C['ink'])
    if draw_legs:
        stroke(d, [T((0, 0)), T(P['kn']), T(P['ft'])], C['pants'], 30 * sc, seed + 1)
        f = T(P['ft']); d.ellipse([f[0] - 4 * SS, f[1] - 14 * SS * sc, f[0] + 34 * SS * sc, f[1] + 8 * SS * sc], fill=C['ink'])
    # torso (hoodie) as a rounded body between hip and neck
    nk = P['neck']; body = []
    for a in np.linspace(0, 360, 26):
        t = (math.sin(math.radians(a)) + 1) / 2           # 0 at neck, 1 at hip
        cx = nk[0] * (1 - t); cy = nk[1] * (1 - t)
        wdt = 34 + 10 * math.sin(math.pi * t)
        body.append(T((cx + wdt * math.cos(math.radians(a)) * 1.0, cy)))
    shape(d, body, C['hood'], seed + 2, 3.2)
    hd = T(P['head']); r = 62 * sc * SS
    # back arm hidden, front arm:
    stroke(d, [T(P['sh']), T(P['el']), T(P['ha'])], C['hood'], 26 * sc, seed + 3)
    h = T(P['ha']); hr = 15 * sc * SS; d.ellipse([h[0] - hr, h[1] - hr, h[0] + hr, h[1] + hr], fill=C['skin'], outline=C['ink'], width=int(3 * SS))
    # head
    hx, hy = hd
    shape(d, [(hx + px, hy + py) for px, py in ell(0, 0, r, r * 1.04)], C['skin'], seed + 4, 3.4)
    rr = lambda ax, ay: (hx + (ax * fx * ca - ay * sa) * r, hy + (ax * fx * sa + ay * ca) * r)
    # cap: dome on top + brim to the front (right before rotation)
    dome = [rr(math.cos(math.radians(a)) * 1.04, math.sin(math.radians(a)) * 1.06 - 0.08) for a in np.linspace(185, 355, 20)]
    dome += [rr(0.98, -0.18), rr(-1.0, -0.12)]
    if cap:
        shape(d, dome, C['cap'], seed + 5, 3.2)
        shape(d, [rr(0.55, -0.32), rr(1.42, -0.26), rr(1.40, -0.14), rr(0.55, -0.16)], C['cap'], seed + 6, 3.0)
    # face (profile): eye, lid, brow, mouth
    ex, ey = rr(0.52, 0.06); er = 0.1 * r
    if face != 'closed': d.ellipse([ex - er * 0.8, ey - er, ex + er * 0.8, ey + er], fill=C['ink'])
    if face == 'closed':
        d.line(wobble([rr(0.38, 0.08), rr(0.66, 0.12)], seed + 7, 0.6), fill=C['ink'], width=int(3.4 * SS))
        d.line(wobble([rr(0.36, -0.16), rr(0.64, -0.24)], seed + 8, 0.6), fill=C['ink'], width=int(3.4 * SS))
    if face == 'tired':        # heavy lid over the top half of the eye
        d.chord([ex - er * 1.3, ey - er * 1.6, ex + er * 1.3, ey + er * 0.9], 180, 360, fill=C['skin'])
        d.line(wobble([rr(0.36, 0.0), rr(0.68, 0.02)], seed + 7, 0.6), fill=C['ink'], width=int(3 * SS))
        d.line(wobble([rr(0.36, -0.22), rr(0.66, -0.18)], seed + 8, 0.6), fill=C['ink'], width=int(3.4 * SS))
    elif face == 'focus':      # brow low and flat, eye fully open
        d.line(wobble([rr(0.34, -0.2), rr(0.7, -0.12)], seed + 8, 0.6), fill=C['ink'], width=int(4 * SS))
    d.line(wobble([rr(0.6, 0.48), rr(0.8, 0.44)], seed + 9, 0.5), fill=C['ink'], width=int(3 * SS))
    d.ellipse([*rr(-0.12, 0.05), *rr(0.02, 0.25)], outline=C['ink'], width=int(2.6 * SS)) if False else None
    if P.get('phone'):
        p = T(P['phone']); pw, ph = 22 * sc * SS, 40 * sc * SS
        d.rounded_rectangle([p[0] - pw, p[1] - ph, p[0] + pw, p[1] + ph], radius=int(7 * SS), fill=C['ink'] if isinstance(C['ink'], int) else (20, 22, 30), outline=C['ink'], width=int(3 * SS))
    J = {k: (T(v)[0] / SS, T(v)[1] / SS) for k, v in P.items() if v}
    ex, ey = rr(0.52, 0.06)
    J['eye'] = (ex / SS, ey / SS)
    J['mouth'] = tuple(v / SS for v in rr(0.5, 0.5)); J['r'] = r / SS; J['fx'] = fx
    if col: C.update(C0)
    return J


# ---------------- THE GLOW (numpy smoke) ----------------
def _fbm(seed, t, scale=1.0):
    """3-octave value noise at final res, scrolled upward with t (smoke rises)."""
    r = np.random.default_rng(seed); out = np.zeros((H, W), np.float32)
    for k, (gs, amp) in enumerate([(14, 0.55), (30, 0.3), (64, 0.15)]):
        gw, gh = int(gs * scale), int(gs * scale * H / W)
        g = r.random((gh + 4, gw + 4)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W + 4 * W // gw, H + 4 * H // gh), Image.BICUBIC)
        sh = int(t * 90 * (k + 1)) % (4 * H // gh)
        out += np.asarray(im, np.float32)[sh:sh + H, :W] / 255 * amp
    return out


def glow_layer(src, top, t=0.0, size=1.0, seed=7, eye=1.0, spread=1.0, bend=0.0, look=(-1.0, 0.6)):
    """the Glow: dark smoke column from src (phone) to top (its head). returns (additive light, alpha)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ax, ay = top[0] - src[0], top[1] - src[1]; L = math.hypot(ax, ay) + 1e-6
    ux, uy = ax / L, ay / L
    rel_x, rel_y = xx - src[0], yy - src[1]
    u = (rel_x * ux + rel_y * uy) / L                       # 0 at the phone, 1 at the head
    lat = rel_x * (-uy) + rel_y * ux
    n = _fbm(seed, t)
    sway = np.sin(u * 5 + t * 1.6) * 26 * size * np.clip(u, 0, 1) + bend * np.sin(np.pi * np.clip(u, 0, 1))
    uc = np.clip(u, 0, 1.25)
    R = size * (14 + 120 * np.clip(np.sin(np.pi * np.clip(uc * 0.95, 0, 1)), 0, 1) ** 0.6 * spread)
    R = np.where(u > 0.78, np.maximum(R, size * 95 * np.sqrt(np.clip(1 - ((u - 0.9) / 0.2) ** 2, 0, 1))), R)  # round head
    edge = R * (0.75 + 0.6 * n) - np.abs(lat - sway)
    a = np.clip(edge / (10 * size + 1), 0, 1) * (u > -0.03) * (u < 1.12)
    # wisps leaving the edge upward
    wisp = np.clip(1 - np.abs(lat - sway) / (R * 1.6 + 1), 0, 1) * np.clip((n - 0.62) * 4, 0, 1) * (u > 0.2) * (u < 1.15)
    a = np.clip(a + wisp * 0.6, 0, 1).astype(np.float32)
    ai = Image.fromarray((a * 255).astype(np.uint8))
    soft = np.asarray(ai.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    rim = np.clip(np.asarray(ai.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255 - a * 0.92, 0, 1)
    halo = np.asarray(ai.filter(ImageFilter.GaussianBlur(70)), np.float32) / 255
    inner = np.clip((n - 0.5) * 3, 0, 1) * soft * 0.18           # faint blue swirls inside the body
    light = (rim[..., None] * 1.6 + (halo * (1 - soft * 0.85))[..., None] * 0.22 + inner[..., None] * 0.6) * np.array(C['blue'], np.float32) / 255
    if eye > 0:
        ex, ey = top[0] + look[0] * 40 * size, top[1] + look[1] * 40 * size
        dd = (xx - ex) ** 2 + (yy - ey) ** 2
        core = np.exp(-dd / (2 * (8 * size) ** 2)); bloom = np.exp(-dd / (2 * (36 * size) ** 2))
        light += (core[..., None] * 1.8 + bloom[..., None] * 0.6) * eye * np.array([1.0, 0.22, 0.2], np.float32)
        soft = soft * (1 - np.clip(core * 1.5, 0, 1))
    return light, soft * 0.97


def glow_char(anchor, src=None, sc=1.0, flip=True, pose='loom', t=0.0, seed=7, eye=1.0, melt=1.0, rot=0, grin=0.0):
    """the Glow as a CHARACTER: a smoky dark copy of Dee (same bald head - NO cap, user 15 Dec - hunched body), legs melt into a smoke tail
    that ends in the phone (src). Returns (additive light, alpha) at final res + its eye position."""
    m = Image.new('L', (W * SS, H * SS), 0); md = ImageDraw.Draw(m)
    J = dee(md, pose, anchor[0], anchor[1], sc, rot=rot, face='none', seed=seed, draw_legs=False, flip=flip, col=255, cap=False)
    m = m.resize((W, H), Image.LANCZOS)
    a = np.asarray(m, np.float32) / 255
    # warp the silhouette with rising noise = smoke edges
    n1 = _fbm(seed, t); n2 = _fbm(seed + 1, t * 0.8)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (n1 - 0.5) * 34 * sc; dy = (n2 - 0.5) * 24 * sc - 6
    sx = np.clip(xx + dx, 0, W - 1).astype(np.int32); sy = np.clip(yy + dy, 0, H - 1).astype(np.int32)
    a = a[sy, sx]
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255
    # smoke tail: from the hip down to the phone (the legs are smoke)
    if src is not None:
        tl, ta = glow_layer(src, (anchor[0], anchor[1] - 20 * sc), t=t, size=0.55 * sc, seed=seed + 3, eye=0, spread=0.55 * melt)
        a = np.maximum(a, ta)
    # wisps rising off the head and shoulders
    up = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    a = np.clip(np.maximum(a, up * np.clip((n1 - 0.58) * 5, 0, 1) * 0.8), 0, 1)
    ai = Image.fromarray((a * 255).astype(np.uint8))
    rim = np.clip(np.asarray(ai.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255 - a * 0.9, 0, 1)
    halo = np.asarray(ai.filter(ImageFilter.GaussianBlur(60)), np.float32) / 255
    inner = np.clip((n2 - 0.55) * 3, 0, 1) * a * 0.14
    light = (rim[..., None] * 1.7 + (halo * (1 - a * 0.9))[..., None] * 0.25 + inner[..., None]) * np.array(C['blue'], np.float32) / 255
    ex, ey = J['eye']
    if eye > 0:
        dd = (xx - ex) ** 2 + (yy - ey) ** 2
        core = np.exp(-dd / (2 * (4.5 * sc) ** 2)); bloom = np.exp(-dd / (2 * (20 * sc) ** 2))
        light += (core[..., None] * 1.9 + bloom[..., None] * 0.45) * eye * np.array([1.0, 0.22, 0.2], np.float32)
        a = a * (1 - np.clip(core * 1.5, 0, 1))
    if grin > 0:     # red jagged grin (it laughs / speaks) - shown when its voice or chuckle is heard
        g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g); mx, my = J['mouth']; rr_ = J['r']; w_ = rr_ * 0.55
        pts = [(mx - w_ + 2 * w_ * i / 8, my + (rr_ * 0.06 if i % 2 else -rr_ * 0.02) + rr_ * 0.22 * grin * math.sin(math.pi * i / 8)) for i in range(9)]
        pts += [(mx + w_ - 2 * w_ * i / 8, my + rr_ * 0.08 + rr_ * 0.38 * grin * math.sin(math.pi * i / 8)) for i in range(9)]
        gd.polygon(pts, fill=255)
        gm = np.asarray(g.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255; gb = np.asarray(g.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        light += (gm[..., None] * 1.6 + gb[..., None] * 0.5) * grin * np.array([1.0, 0.2, 0.16], np.float32)
        a = a * (1 - gm * grin)
    return light, a * 0.97, (ex, ey)


# ---------------- post: grade, bloom, paper, vignette, grain ----------------
def paper_tex(seed=3):
    r = np.random.default_rng(seed)
    n = r.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    fib = r.normal(0, 1, (H, W)).astype(np.float32)
    fib = np.asarray(Image.fromarray(((fib * 30) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), np.float32) / 255
    return 0.94 + 0.06 * (0.6 * n + 0.4 * fib)


PAPER = None


def finish(img, light=None, glow_alpha=None, glow_col=(6, 8, 16), grade=(1, 1, 1), paper=0.8, vign=0.55, bloom=0.5, seed=0):
    global PAPER
    if PAPER is None: PAPER = paper_tex()
    f = np.asarray(img.resize((W, H), Image.LANCZOS), np.float32) / 255
    f = f * np.array(grade, np.float32)
    if glow_alpha is not None:
        f = f * (1 - glow_alpha[..., None]) + np.array(glow_col, np.float32)[None, None] / 255 * glow_alpha[..., None]
    if light is not None: f = 1 - (1 - f) * (1 - np.clip(light, 0, 1))      # screen
    lum = f.mean(axis=2)
    br = np.clip((lum - 0.62) * 2.5, 0, 1)[..., None] * f
    br = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24)), np.float32) / 255
    f = 1 - (1 - f) * (1 - br * bloom)
    f = f * (1 - paper + paper * PAPER[..., None])
    yy, xx = np.mgrid[0:H, 0:W]; v = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2
    f = f * (1 - vign * np.clip(v, 0, 1)[..., None] ** 1.5)
    f = f + np.random.default_rng(seed).normal(0, 0.012, f.shape[:2])[..., None]
    return Image.fromarray((np.clip(np.nan_to_num(f), 0, 1) * 255).astype(np.uint8))


def text(img, s, y, size=64, col=(169, 198, 255), glow=True, x=None):
    d = ImageDraw.Draw(img); ft = ImageFont.truetype(FONT, size)
    w = d.textlength(s, font=ft); x = (W - w) / 2 if x is None else x
    if glow:
        g = Image.new('L', img.size, 0); ImageDraw.Draw(g).text((x, y), s, font=ft, fill=200)
        g = g.filter(ImageFilter.GaussianBlur(10)); c = Image.new('RGB', img.size, col)
        img.paste(Image.blend(img, c, 0.0), mask=None)
        img = Image.composite(Image.blend(img, c, 0.35), img, g)
        d = ImageDraw.Draw(img)
    d.text((x + 2, y + 3), s, font=ft, fill=(0, 0, 0)); d.text((x, y), s, font=ft, fill=col)
    return img


def meter(img, n):
    d = ImageDraw.Draw(img); ft = ImageFont.truetype(FONT, 46); s = f'DAY {n} / 66'
    w = d.textlength(s, font=ft); x1 = W - 60; x0 = x1 - w - 44
    d.rounded_rectangle([x0, 92, x1, 160], radius=18, fill=C['red'])
    d.text((x0 + 22, 98), s, font=ft, fill=(255, 245, 235))
    return img


# ---------------- scenes ----------------
def scene_night_bed(t=0.0, rise=1.0, whisper='Just one look.', size=1.0, grin=0.0):
    im = Image.new('RGB', (W * SS, H * SS)); d = ImageDraw.Draw(im)
    for yy in range(0, H * SS, 8):                    # wall gradient
        k = yy / (H * SS); d.rectangle([0, yy, W * SS, yy + 8], fill=tuple(int(a + (b - a) * k) for a, b in zip((40, 42, 70), (58, 60, 94))))
    d.rectangle([0, 1400 * SS, W * SS, H * SS], fill=(34, 36, 54))
    d.line(wobble([S(0, 1400), S(W, 1400)], 2, 1.2), fill=C['ink'], width=int(3 * SS))
    shape(d, rrect(*S(740, 330), *S(960, 570), 10 * SS), (66, 80, 124), 11, 3.2)          # window
    d.line(wobble([S(850, 330), S(850, 570)], 12), fill=C['ink'], width=int(3 * SS))
    d.line(wobble([S(740, 450), S(960, 450)], 13), fill=C['ink'], width=int(3 * SS))
    d.ellipse([*S(888, 366), *S(930, 408)], fill=(225, 228, 240))
    shape(d, rrect(*S(30, 1130), *S(200, 1400), 8 * SS), C['wood'], 20, 3.2)                 # nightstand
    shape(d, rrect(*S(44, 1052), *S(186, 1130), 10 * SS), (28, 28, 34), 21, 3.0)             # clock
    ImageDraw.Draw(im).text(S(58, 1052), '02:30', font=ImageFont.truetype(FONT, 60 * SS), fill=C['red'])
    shape(d, rrect(*S(212, 1000), *S(254, 1400), 6 * SS), C['wood'], 30, 3.2)                 # headboard
    shape(d, rrect(*S(1010, 1180), *S(1050, 1400), 6 * SS), C['wood'], 31, 3.2)
    shape(d, rrect(*S(220, 1210), *S(1050, 1300), 14 * SS), C['sheet'], 32, 3.2)
    shape(d, rrect(*S(236, 1150), *S(430, 1222), 30 * SS), C['pillow'], 33, 3.2)
    sc = 1.3; hip = (560, 1200)
    J = dee(d, 'lie_phone', hip[0], hip[1], sc, rot=-90, face='tired', seed=40, draw_legs=False)
    blanket = [S(470, 1172), S(700, 1150), S(1030, 1170), S(1052, 1220), S(1046, 1300), S(450, 1302), S(430, 1240)]
    shape(d, blanket, C['blanket'], 34, 3.4)
    d.line(wobble([S(560, 1210), S(1000, 1222)], 35, 2), fill=(38, 54, 96), width=int(3 * SS))
    # arm + phone again on top of the blanket
    P = POSES['lie_phone']; ca, sa = 0.0, -1.0
    T = lambda p: S(hip[0] + (p[0] * ca - p[1] * sa) * sc, hip[1] + (p[0] * sa + p[1] * ca) * sc)
    stroke(d, [T(P['sh']), T(P['el']), T(P['ha'])], C['hood'], 26 * sc, 43)
    h = T(P['ha']); hr = 15 * sc * SS; d.ellipse([h[0] - hr, h[1] - hr, h[0] + hr, h[1] + hr], fill=C['skin'], outline=C['ink'], width=int(3 * SS))
    p = T(P['phone']); pw, ph_ = 40 * sc * SS, 22 * sc * SS
    d.rounded_rectangle([p[0] - pw, p[1] - ph_, p[0] + pw, p[1] + ph_], radius=int(7 * SS), fill=(20, 22, 30), outline=C['ink'], width=int(3 * SS))
    shape(d, rrect(*S(240, 1300), *S(1040, 1334), 8 * SS), C['wood'], 36, 3.2)                # frame
    ph = J['phone']
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    pl = np.exp(-((xx - ph[0]) ** 2 + (yy - ph[1] - 40) ** 2) / (2 * 110 ** 2))[..., None] * np.array([0.3, 0.5, 0.95], np.float32)
    cl = np.exp(-((xx - 115) ** 2 + (yy - 1090) ** 2) / (2 * 60 ** 2))[..., None] * np.array([0.5, 0.08, 0.06], np.float32)
    # the Glow stands up out of the phone, a dark smoky copy of him, hunched over his face
    anc = (ph[0] + 250, ph[1] - 60 - 200 * rise)
    gl, ga, _ = glow_char(anc, src=(ph[0], ph[1] - 16), sc=1.45 * size, flip=True, t=t, rot=-22, grin=grin)
    out = finish(im, light=pl + cl + gl, glow_alpha=ga, grade=(0.66, 0.7, 0.92), paper=0.5, vign=0.7, bloom=0.6)
    return text(out, whisper, 1500, 72) if whisper else out


def scene_desk(day=3, line='It still whispers. I just stopped answering.', tallies=3):
    im = Image.new('RGB', (W * SS, H * SS), C['paper']); d = ImageDraw.Draw(im)
    d.rectangle([0, 1320 * SS, W * SS, H * SS], fill=(196, 176, 146))
    d.line(wobble([S(0, 1320), S(W, 1320)], 2, 1.2), fill=C['ink'], width=int(3 * SS))
    # door (left) - closed; the Glow leaks under it
    shape(d, rrect(*S(40, 520), *S(300, 1322), 6 * SS), (150, 112, 80), 50, 3.4)
    shape(d, rrect(*S(70, 560), *S(270, 1300), 4 * SS), (166, 126, 92), 51, 2.6)
    d.ellipse([*S(240, 920), *S(262, 942)], fill=C['ink'])
    d.rectangle([*S(60, 1306), *S(282, 1322)], fill=(16, 18, 30))
    # desk + lamp + notebook + timer (right)
    shape(d, rrect(*S(560, 1000), *S(1060, 1032), 6 * SS), C['wood'], 52, 3.2)
    shape(d, rrect(*S(600, 1032), *S(626, 1322), 4 * SS), C['wood'], 53, 3.0)
    shape(d, rrect(*S(1000, 1032), *S(1026, 1322), 4 * SS), C['wood'], 54, 3.0)
    d.line(wobble([S(960, 1000), S(930, 820), S(870, 770)], 55), fill=C['ink'], width=int(8 * SS))
    shape(d, [S(820, 740), S(900, 730), S(910, 800), S(810, 812)], (70, 70, 74), 56, 3.0)
    shape(d, [S(x, y) for x, y in ell(960, 994, 46, 10)], (70, 70, 74), 57, 3.0)
    shape(d, [S(700, 986), S(860, 978), S(866, 998), S(694, 1002)], (246, 242, 230), 58, 2.6)   # notebook (seen from the side)
    shape(d, rrect(*S(900, 950), *S(990, 1000), 8 * SS), (40, 40, 46), 59, 2.6)
    ImageDraw.Draw(im).text(S(908, 948), '00:00', font=ImageFont.truetype(FONT, 40 * SS), fill=C['red'])
    # chair
    shape(d, rrect(*S(392, 1080), *S(560, 1104), 6 * SS), (92, 66, 48), 60, 3.0)
    shape(d, rrect(*S(392, 860), *S(414, 1322), 6 * SS), (92, 66, 48), 61, 3.0)
    shape(d, rrect(*S(536, 1104), *S(556, 1322), 4 * SS), (92, 66, 48), 62, 3.0)
    dee(d, 'sit_write', 470, 1078, 1.0, face='focus', seed=70)
    # light: warm lamp cone + the Glow squeezed under the door (tiny), blue leak on the floor
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-((xx - 850) ** 2 / (2 * 220 ** 2) + (yy - 960) ** 2 / (2 * 160 ** 2)))[..., None] * np.array([0.55, 0.36, 0.12], np.float32)
    leak = np.exp(-((xx - 170) ** 2 / (2 * 140 ** 2) + (yy - 1330) ** 2 / (2 * 26 ** 2)))[..., None] * np.array([0.25, 0.45, 0.95], np.float32)
    gl, ga = glow_layer((90, 1316), (250, 1306), t=0, size=0.16, eye=1.0, spread=0.6)
    out = finish(im, light=lamp + leak + gl, glow_alpha=ga, grade=(1.0, 0.97, 0.92), paper=1.0, vign=0.45, bloom=0.35)
    out = meter(out, day)
    return text(out, line, 1470, 56, col=(48, 40, 36), glow=False) if line else out


def scene_notebook(day=3, tallies=3, tick=True):
    im = Image.new('RGB', (W * SS, H * SS), (150, 112, 80)); d = ImageDraw.Draw(im)
    for i in range(14): d.line(wobble([S(0, 140 * i + 40), S(W, 140 * i + 60)], 200 + i, 3), fill=(136, 100, 70), width=int(4 * SS))  # wood grain
    shape(d, rrect(*S(120, 360), *S(960, 1500), 14 * SS), (250, 246, 236), 210, 3.6)
    for i in range(9): d.line([S(150, 520 + 100 * i), S(930, 520 + 100 * i)], fill=(196, 210, 230), width=int(2 * SS))
    ft = ImageFont.truetype(FONT, 92 * SS); dd = ImageDraw.Draw(im)
    dd.text(S(190, 410), f'DAY {day} / 66', font=ft, fill=C['ink'])
    dd.text(S(190, 610), {1: '13 DEC', 2: '14 DEC'}.get(day, '15 DEC'), font=ImageFont.truetype(FONT, 70 * SS), fill=C['ink'])
    dd.text(S(190, 710), '90 MIN - CONTENT ONLY', font=ImageFont.truetype(FONT, 70 * SS), fill=C['ink'])
    dd.text(S(190, 880), 'URGES:', font=ft, fill=C['ink'])
    for k in range(tallies):
        x = 500 + k * 60
        d.line(wobble([S(x, 900), S(x + 8, 1000)], 220 + k, 1.4), fill=C['ink'], width=int(9 * SS))
    if tick:
        d.line(wobble([S(830, 740), S(860, 780), S(920, 690)], 230, 1.2), fill=(30, 130, 70), width=int(10 * SS))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-((xx - 900) ** 2 + (yy - 300) ** 2) / (2 * 520 ** 2))[..., None] * np.array([0.35, 0.22, 0.06], np.float32)
    out = finish(im, light=lamp, grade=(1, 0.97, 0.92), paper=1.0, vign=0.5, bloom=0.3)
    return meter(out, day)


if __name__ == '__main__':
    out = os.path.join(ROOT, 'media/shorts/glow16/test'); os.makedirs(out, exist_ok=True)
    if 'test' in sys.argv:
        scene_night_bed().save(f'{out}/A_night_0230.png')
        scene_desk().save(f'{out}/B_desk_day3.png')
        scene_notebook().save(f'{out}/C_notebook_day3.png')
        print('ok', out)


def motion_test(out, secs=3.5, fps=24):
    """hook shot in motion: the Glow climbs out of the phone (rise 0 -> 1), smoke keeps moving."""
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', out], stdin=subprocess.PIPE)
    n = int(secs * fps)
    for i in range(n):
        t = i / fps; k = min(1, t / 2.2); rise = 0.05 + 0.95 * (1 - (1 - k) ** 3)
        fr = scene_night_bed(t=t, rise=rise, whisper='Just one look.' if t > 2.0 else None, size=0.35 + 0.65 * rise)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__' and 'motion' in sys.argv:
    motion_test(os.path.join(ROOT, 'media/shorts/glow16/test/A_motion.mp4'))
    print('motion ok')
