"""CAST v4 (user 11 Dec): KEEP the cute cast heads (cast2: Mo, Dee, Ob, Lu, all moods) on SLIM LINE BODIES inspired by
flat-vector 'character constructor' kits: long straight legs, fitted tops, tapered limbs, JOINTED arms/legs with fixed
bone lengths (they bend, they never stretch), small mitten hands, sneakers turned out.

    import cast4
    im = cast4.figure('dee', 'hip', mood='smirk')      # RGBA 560 x 820, feet on y 800
    python3 cast4.py sheet OUT.png

Poses: idle hip hips wave phone phoneup think cross shock cheer point shrug facepalm sad walk run sit sitphone
Moods: every cast2 mood (happy sad angry shock determined smirk scared calm think sleep zombie tired idle)
"""
import math, sys, functools
from PIL import Image, ImageDraw
import cast, cast2

SS = 3
CW, CH = 560, 820
CX, GROUND = 280, 800
SKIN, SKIN_D = (255, 214, 178), (232, 182, 146)

def dk(c, k=0.78): return tuple(int(v * k) for v in c[:3])
def lt(c, k=0.25): return tuple(int(v + (255 - v) * k) for v in c[:3])

class Pen:
    def __init__(s, w=CW, h=CH):
        s.w, s.h = w, h; s.im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def b(s, box): return [v * SS for v in box]
    def el(s, box, fill): s.d.ellipse(s.b(box), fill=fill)
    def rr(s, box, r, fill): s.d.rounded_rectangle(s.b(box), int(r * SS), fill=fill)
    def poly(s, pts, fill): s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)
    def seg(s, a, b, w0, w1, col):
        """Tapered limb segment a->b, width w0 at a, w1 at b, round ends."""
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        pts = [(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2),
               (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)]
        s.poly(pts, col); s.el((a[0] - w0 / 2, a[1] - w0 / 2, a[0] + w0 / 2, a[1] + w0 / 2), col); s.el((b[0] - w1 / 2, b[1] - w1 / 2, b[0] + w1 / 2, b[1] + w1 / 2), col)
    def out(s): return s.im.resize((s.w, s.h), Image.LANCZOS)

def vec(a, l): r = math.radians(a); return math.sin(r) * l, math.cos(r) * l   # 0 = down, + = toward screen right
def fk(base, a1, l1, a2, l2):
    e = (base[0] + vec(a1, l1)[0], base[1] + vec(a1, l1)[1]); return e, (e[0] + vec(a2, l2)[0], e[1] + vec(a2, l2)[1])

# bones (px): upper arm, forearm, thigh, shin
UA, FA, TH, SH = 98, 92, 158, 150
SHY, HIPY = 268, 470            # shoulder / hip height when standing

POSES = {   # la/ra = screen-left / right arm (upper, fore); ll/rl = legs (thigh, shin); dy = body drop; tilt = head deg
    'idle':     dict(la=(-7, -3), ra=(7, 3), ll=(-3, 0), rl=(4, 1)),
    'hip':      dict(la=(-7, -3), ra=(32, -38), ll=(-3, 0), rl=(8, 3), tilt=-5),
    'hips':     dict(la=(-32, 38), ra=(32, -38), ll=(-6, 0), rl=(6, 0)),
    'wave':     dict(la=(-7, -3), ra=(140, 178), ll=(-3, 0), rl=(4, 1), tilt=-6),
    'phone':    dict(la=(-8, 120), ra=(8, -120), ll=(-3, 0), rl=(4, 1), tilt=10, phone='chest'),
    'phoneup':  dict(la=(-7, -3), ra=(14, 172), ll=(-3, 0), rl=(6, 2), tilt=-4, phone='up'),
    'think':    dict(la=(22, 80), ra=(-28, 172), ll=(-3, 0), rl=(4, 1), tilt=-8, front=True),
    'cross':    dict(la=(24, 84), ra=(-24, -84), ll=(-6, 0), rl=(6, 0), front=True),
    'shock':    dict(la=(-140, -172), ra=(140, 172), ll=(-9, 0), rl=(9, 0)),
    'cheer':    dict(la=(-155, -168), ra=(155, 168), ll=(-22, 14), rl=(22, -14), jump=70),
    'point':    dict(la=(-7, -3), ra=(82, 95), ll=(-3, 0), rl=(4, 1)),
    'shrug':    dict(la=(-16, -100), ra=(16, 100), ll=(-3, 0), rl=(4, 1), tilt=-8),
    'facepalm': dict(la=(-7, -3), ra=(165, -102), ll=(-3, 0), rl=(4, 1), tilt=10, front=True),
    'sad':      dict(la=(-3, -1), ra=(3, 1), ll=(-3, 0), rl=(3, 0), tilt=14, dy=10),
    'walk':     dict(la=(18, 40), ra=(-16, -6), ll=(-18, -4), rl=(22, 38)),
    'run':      dict(la=(40, 120), ra=(-45, -10), ll=(-62, 8), rl=(28, 70), dy=-20, tilt=-6),
    'sit':      dict(la=(14, 70), ra=(10, 60), ll=(80, 0), rl=(84, -3), dy=150, chair=True),
    'sitphone': dict(la=(8, 120), ra=(-6, -128), ll=(80, 0), rl=(84, -3), dy=150, chair=True, tilt=12, phone='chest'),
}

@functools.lru_cache(256)
def head(key, mood='idle', px=150):
    """The cast2 head (with hair / cap / band), cropped at the chin; px = head width in pixels."""
    sc = max(4, int(round(px / 16))) ; im = cast2.render(key, mood if mood not in ('w1', 'w2', 'walk', 'run', 'cheer', 'down') else 'idle', sc * 2)
    w, h = im.size; im = im.crop((0, 0, w, int(h * 205 / 380)))
    k = px / (w * 160 / 180); return im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS)

def look(key):
    c = cast.CAST[key]; top = c['tc']
    return dict(top=top, top_d=dk(top), pants=c['pc'], pants_d=dk(c['pc'], 0.8), shoe=c.get('sc', (240, 240, 240)),
                sole=(250, 250, 250) if sum(c.get('sc', (0, 0, 0))) < 300 else (60, 60, 66), kind=c.get('top', 'tshirt'))

def figure(key='dee', pose='idle', mood='idle', prop=True):
    P = POSES[pose]; L = look(key); p = Pen(); dy = P.get('dy', 0) - P.get('jump', 0)
    shY, hipY = SHY + dy, HIPY + dy
    top, topd, kind = L['top'], L['top_d'], L['kind']
    bare = kind == 'tank'
    if P.get('chair'):
        ch = (70, 70, 80)
        p.rr((CX - 70, hipY + 18, CX + 150, hipY + 38), 8, (240, 190, 60)); p.rr((CX - 86, hipY - 190, CX - 64, hipY + 30), 10, (240, 190, 60))
        for x in (CX - 60, CX + 130): p.rr((x, hipY + 34, x + 10, GROUND), 4, ch)
    # legs: pants (tapered) + sneakers turned out
    legs = []
    for (a1, a2), hip, col, side in ((P['ll'], (CX - 26, hipY), L['pants'], -1), (P['rl'], (CX + 26, hipY), L['pants_d'], 1)):
        k, f = fk(hip, a1, TH, a2, SH); legs.append((hip, k, f, col, side))
    for hip, k, f, col, side in legs:
        p.seg(hip, k, 50, 42, col); p.seg(k, f, 42, 34, col)
        fx, fy = f; tx = fx + side * 34 if not P.get('chair') else fx + 34
        p.poly([(fx - 18, fy - 10), (fx + 18, fy - 10), (tx + side * 4 if not P.get('chair') else tx + 4, fy + 6), (tx, fy + 18), (fx - 20 if side > 0 else fx + 20, fy + 18)], L['shoe'])
        p.rr((min(fx - 20, tx) - 4, fy + 12, max(fx + 20, tx) + 4, fy + 22), 5, L['sole'])
    # torso: fitted, slightly tapered
    p.poly([(CX - 62, shY - 4), (CX + 62, shY - 4), (CX + 50, hipY - 30), (CX + 54, hipY + 16), (CX - 54, hipY + 16), (CX - 50, hipY - 30)], top)
    p.el((CX - 74, shY - 12, CX - 40, shY + 26), top); p.el((CX + 40, shY - 12, CX + 74, shY + 26), topd)
    p.poly([(CX + 18, shY - 4), (CX + 62, shY - 4), (CX + 50, hipY - 30), (CX + 54, hipY + 16), (CX + 18, hipY + 16)], topd)
    if kind == 'jacket':   # open jacket over a white tee
        p.poly([(CX - 20, shY - 2), (CX + 20, shY - 2), (CX + 14, hipY + 14), (CX - 14, hipY + 14)], (240, 240, 245))
    elif kind == 'hoodie':
        p.rr((CX - 46, hipY - 70, CX + 46, hipY - 20), 14, dk(top, 0.88)); p.el((CX - 54, shY - 30, CX + 54, shY + 18), dk(top, 0.85))
    elif kind == 'shirt':
        p.poly([(CX - 24, shY - 6), (CX, shY + 26), (CX + 24, shY - 6)], (250, 250, 250)); p.poly([(CX - 6, shY + 20), (CX + 6, shY + 20), (CX, shY + 34)], (250, 250, 250))
    p.rr((CX - 70, hipY + 2, CX + 70, hipY + 20), 6, dk(L['pants'], 0.7))                                              # belt line
    p.rr((CX - 16, shY - 40, CX + 16, shY + 6), 8, SKIN_D)                                                               # neck
    # arms: upper (sleeve) + forearm + hand
    arms = []
    for (a1, a2), sh, col, sgn in ((P['la'], (CX - 56, shY + 10), top, -1), (P['ra'], (CX + 56, shY + 10), topd, 1)):
        e, h = fk(sh, a1, UA, a2, FA); arms.append((sh, e, h, col, sgn))
    def upper():
        for sh, e, h, col, sgn in arms: p.seg(sh, e, 36, 30, SKIN if bare else col)
    def fore():
        for sh, e, h, col, sgn in arms:
            p.seg(e, h, 30, 24, SKIN if bare else col)
            if not bare: p.seg(((e[0] + 4 * h[0]) / 5, (e[1] + 4 * h[1]) / 5), h, 28, 28, dk(col, 0.9))           # cuff
            p.el((h[0] - 17, h[1] - 15, h[0] + 17, h[1] + 19), SKIN); p.el((h[0] + sgn * 8 - 7, h[1] - 14, h[0] + sgn * 8 + 7, h[1] + 2), SKIN_D)  # hand + thumb
    upper()
    if not P.get('front'): fore()
    ph = P.get('phone') if prop else None
    if ph == 'chest':
        mx = (arms[0][2][0] + arms[1][2][0]) / 2; my = (arms[0][2][1] + arms[1][2][1]) / 2
        p.rr((mx - 24, my - 52, mx + 24, my + 26), 8, (28, 28, 34)); p.rr((mx - 19, my - 47, mx + 19, my + 20), 5, (110, 185, 255))
        for sh, e, h, col, sgn in arms: p.el((h[0] - 17, h[1] - 15, h[0] + 17, h[1] + 19), SKIN)
    # head (cast2), tilted around the neck
    hd = head(key, mood); t = P.get('tilt', 0)
    if t: hd = hd.rotate(-t, resample=Image.BICUBIC, expand=True, center=(hd.size[0] / 2, hd.size[1]))
    p.im.alpha_composite(hd.resize((hd.size[0] * SS, hd.size[1] * SS), Image.LANCZOS),
                         (int((CX - hd.size[0] / 2) * SS), int((shY - 26 - hd.size[1]) * SS)))
    if P.get('front'): fore()
    if ph == 'up':
        h = arms[1][2]; p.rr((h[0] - 26, h[1] - 70, h[0] + 22, h[1] + 8), 8, (28, 28, 34)); p.rr((h[0] - 21, h[1] - 65, h[0] + 17, h[1] + 2), 5, (110, 185, 255))
        p.el((h[0] - 17, h[1] - 15, h[0] + 17, h[1] + 19), SKIN)
    return p.out()

def sheet(out):
    import ui
    bg = (226, 224, 218); cw, chh = 230, 360
    row1 = [(k, 'idle', 'idle') for k in cast.ORDER]
    row2 = [('dee', ps, m) for ps, m in [('hip', 'smirk'), ('wave', 'happy'), ('phone', 'calm'), ('phoneup', 'think'), ('think', 'think'),
                                          ('cross', 'determined'), ('shock', 'shock'), ('cheer', 'happy'), ('point', 'smirk'), ('shrug', 'smirk'),
                                          ('facepalm', 'tired'), ('sad', 'sad'), ('hips', 'angry'), ('walk', 'idle'), ('run', 'determined'),
                                          ('sit', 'idle'), ('sitphone', 'calm')]]
    moods = ['idle', 'happy', 'calm', 'smirk', 'think', 'determined', 'shock', 'scared', 'sad', 'angry', 'tired', 'sleep']
    cols = 6
    rows2 = math.ceil(len(row2) / cols)
    H = 90 + chh + 60 + rows2 * chh + 60 + 2 * 230 + 60
    sh = Image.new('RGB', (cols * cw, H), bg); d = ImageDraw.Draw(sh)
    def bar(y, txt):
        d.rectangle([0, y, cols * cw, y + 56], fill=(28, 28, 34)); d.text((20, y + 28), txt, font=ui.font('x', 32), fill=(255, 255, 255), anchor='lm')
    bar(0, 'Same heads, new slim line bodies - the 4 characters'); y = 70
    for i, (k, ps, m) in enumerate(row1):
        im = figure(k, ps, m); im.thumbnail((cw + 60, chh - 40), Image.LANCZOS)
        x = int((i + 1) * cols * cw / (len(row1) + 1)) - im.size[0] // 2; sh.paste(im, (x, y + chh - 40 - im.size[1]), im)
        d.text((x + im.size[0] // 2, y + chh - 18), cast.CAST[k]['name'], font=ui.font('b', 26), fill=(60, 60, 70), anchor='mm')
    y += chh; bar(y, 'Poses (jointed: arms and legs bend, never stretch)'); y += 66
    for i, (k, ps, m) in enumerate(row2):
        im = figure(k, ps, m); im.thumbnail((cw, chh - 40), Image.LANCZOS)
        x, yy = (i % cols) * cw, y + (i // cols) * chh
        sh.paste(im, (x + (cw - im.size[0]) // 2, yy + chh - 40 - im.size[1]), im)
        d.text((x + cw // 2, yy + chh - 18), ps, font=ui.font('s', 22), fill=(110, 110, 120), anchor='mm')
    y += rows2 * chh; bar(y, 'Faces (the same cute heads, every mood)'); y += 66
    for i, m in enumerate(moods):
        im = head('mo' if i < 6 else 'lu', m, 150); x, yy = (i % cols) * cw, y + (i // cols) * 230
        sh.paste(im, (x + (cw - im.size[0]) // 2, yy + 10), im); d.text((x + cw // 2, yy + 212), m, font=ui.font('s', 22), fill=(110, 110, 120), anchor='mm')
    sh.save(out); print(out)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'sheet': sheet(sys.argv[2])
    else: print(__doc__)
