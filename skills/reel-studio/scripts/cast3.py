"""CAST v3 - FLAT style (user 11 Dec picked option C): real proportions, no outlines, flat two-tone shading,
JOINTED limbs (shoulder-elbow-hand, hip-knee-foot, fixed bone lengths: arms NEVER stretch), mullet hair.

    import cast3
    im = cast3.figure('idle', expr='happy')                 # front view, RGBA 520 x 800 (feet at y 780)
    im = cast3.figure('walk1', expr='idle')                 # side view poses start with walk / run / sit / lie
    im = cast3.face('shock')                                 # head close-up
    python3 cast3.py sheet OUT_POSES.png OUT_FACES.png

Poses (front): idle wave phone think cross shock facepalm cheer sad angry stretch point shrug
Poses (side):  walk1 walk2 run1 run2 sit sitphone lie
Expressions:   idle happy smile smirk shock sad angry tired sleep think determined cry
"""
import math, sys, functools
from PIL import Image, ImageDraw

SS = 3
W0, H0 = 520, 800
CX, GROUND = 260, 780
SKIN, SKIN_D = (255, 220, 188), (232, 188, 152)
HAIR, HAIR_D = (52, 36, 28), (36, 24, 18)
INK = (34, 28, 30)
LOOK = dict(top=(52, 92, 160), top_d=(40, 72, 130), pants=(232, 226, 214), pants_d=(205, 198, 184), shoe=(40, 40, 46),
            hair=HAIR, hair_d=HAIR_D)

class Pen:
    def __init__(s, w=W0, h=H0):
        s.w, s.h = w, h; s.im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def b(s, box): return [v * SS for v in box]
    def el(s, box, fill): s.d.ellipse(s.b(box), fill=fill)
    def rr(s, box, r, fill): s.d.rounded_rectangle(s.b(box), int(r * SS), fill=fill)
    def poly(s, pts, fill): s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)
    def ln(s, pts, col, w):
        p = [(x * SS, y * SS) for x, y in pts]; s.d.line(p, fill=col, width=int(w * SS), joint='curve')
        for x, y in p: r = w * SS / 2; s.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    def arc(s, box, a0, a1, col, w): s.d.arc(s.b(box), a0, a1, fill=col, width=max(1, int(w * SS)))
    def chord(s, box, a0, a1, fill): s.d.chord(s.b(box), a0, a1, fill=fill)
    def out(s): return s.im.resize((s.w, s.h), Image.LANCZOS)

def vec(a, l): r = math.radians(a); return math.sin(r) * l, math.cos(r) * l   # 0 = straight down, +90 = screen right
def fk(base, a1, l1, a2, l2):
    e = (base[0] + vec(a1, l1)[0], base[1] + vec(a1, l1)[1]); h = (e[0] + vec(a2, l2)[0], e[1] + vec(a2, l2)[1]); return e, h

# ---------------- faces ----------------
def draw_face(p, hx, hy, s, expr, side=False):
    """Eyes / brows / mouth on a head centred at (hx, hy); s = scale (1 = full-body head)."""
    ex_list = [hx + 30 * s] if side else [hx - 22 * s, hx + 22 * s]
    ey = hy + 4 * s; br = {'angry': (8, -4), 'determined': (6, -3), 'sad': (-6, 6), 'cry': (-6, 6), 'shock': (-10, -10),
                           'tired': (-2, 4), 'think': (0, -8), 'smirk': (0, -6)}.get(expr, (0, 0))
    for i, ex in enumerate(ex_list):
        inner = 1 if (ex < hx) else -1   # direction toward the nose
        if expr in ('happy',):
            p.arc((ex - 9 * s, ey - 6 * s, ex + 9 * s, ey + 10 * s), 200, 340, INK, 3.2 * s)
        elif expr == 'sleep':
            p.arc((ex - 9 * s, ey - 8 * s, ex + 9 * s, ey + 6 * s), 20, 160, INK, 3.2 * s)
        elif expr == 'shock':
            p.el((ex - 9 * s, ey - 9 * s, ex + 9 * s, ey + 9 * s), (255, 255, 255)); p.el((ex - 3.5 * s, ey - 3.5 * s, ex + 3.5 * s, ey + 3.5 * s), INK)
        else:
            ry = 6.5 * s if expr != 'tired' else 4 * s
            p.el((ex - 5 * s, ey - ry + (2 * s if expr == 'tired' else 0), ex + 5 * s, ey + ry), INK)
            p.el((ex - 2 * s, ey - ry + 1.5 * s, ex + 1 * s, ey - ry + 4.5 * s), (255, 255, 255))
            if expr == 'tired':
                p.ln([(ex - 8 * s, ey - 3 * s), (ex + 8 * s, ey - 3 * s)], SKIN_D, 3 * s)
                p.arc((ex - 8 * s, ey + 4 * s, ex + 8 * s, ey + 12 * s), 20, 160, (205, 160, 140), 2 * s)
        # brow: (inner dy, outer dy)
        bi, bo = br
        if expr == 'smirk' and i == 0: bi, bo = 0, 0
        x_in, x_out = ex + inner * 9 * s, ex - inner * 9 * s
        p.ln([(x_out, ey - 20 * s + bo * s), (x_in, ey - 20 * s + bi * s)], HAIR, 3.6 * s)
        if expr == 'cry': p.el((ex - 3 * s, ey + 10 * s, ex + 3 * s, ey + 22 * s), (120, 190, 255))
    mx = hx + (34 * s if side else 0); my = hy + 36 * s
    if expr in ('happy',):
        p.chord((mx - 14 * s, my - 8 * s, mx + 14 * s, my + 14 * s), 0, 180, (150, 50, 60)); p.chord((mx - 10 * s, my - 7 * s, mx + 10 * s, my + 2 * s), 0, 180, (255, 255, 255))
    elif expr in ('smile', 'idle', 'sleep'):
        w_ = 9 if expr != 'idle' else 7
        p.arc((mx - w_ * s, my - 7 * s, mx + w_ * s, my + 5 * s), 25, 155, INK, 3 * s)
    elif expr == 'smirk':
        p.ln([(mx - 9 * s, my + 2 * s), (mx + 4 * s, my + 2 * s), (mx + 11 * s, my - 4 * s)], INK, 3 * s)
    elif expr == 'shock':
        p.el((mx - 7 * s, my - 4 * s, mx + 7 * s, my + 14 * s), (150, 50, 60))
    elif expr in ('sad', 'cry'):
        p.arc((mx - 9 * s, my + 1 * s, mx + 9 * s, my + 13 * s), 205, 335, INK, 3 * s)
    elif expr == 'angry':
        p.rr((mx - 11 * s, my - 2 * s, mx + 11 * s, my + 8 * s), 3 * s, (255, 255, 255)); p.ln([(mx - 10 * s, my + 3 * s), (mx + 10 * s, my + 3 * s)], (200, 200, 200), 1.5 * s)
    elif expr == 'tired':
        p.ln([(mx - 9 * s, my + 3 * s), (mx - 3 * s, my + 1 * s), (mx + 3 * s, my + 3 * s), (mx + 9 * s, my + 1 * s)], INK, 2.6 * s)
    elif expr == 'think':
        p.ln([(mx - 6 * s, my + 3 * s), (mx + 8 * s, my + 1 * s)], INK, 3 * s)
    else:   # determined
        p.ln([(mx - 8 * s, my + 2 * s), (mx + 8 * s, my + 2 * s)], INK, 3.2 * s)

def draw_head(p, hx, hy, s, expr, look=LOOK, side=False, back=False):
    """Head 120 x 150 at s=1. MULLET (pigeon tail): short on top and at the sides, long only at the back of the neck,
    flicking out at the ends. From the front it only peeks out behind the neck, below the ears."""
    h, hd = look['hair'], look['hair_d']
    if back:
        p.el((hx - 70 * s, hy - 5 * s, hx - 52 * s, hy + 25 * s), SKIN); p.el((hx + 52 * s, hy - 5 * s, hx + 70 * s, hy + 25 * s), SKIN_D)
        p.rr((hx - 60 * s, hy - 78 * s, hx + 60 * s, hy + 60 * s), 52 * s, h)
        p.poly([(hx - 50 * s, hy + 30 * s), (hx - 52 * s, hy + 96 * s), (hx - 72 * s, hy + 116 * s), (hx - 20 * s, hy + 106 * s), (hx, hy + 112 * s),
                (hx + 20 * s, hy + 106 * s), (hx + 72 * s, hy + 116 * s), (hx + 52 * s, hy + 96 * s), (hx + 50 * s, hy + 30 * s)], h)
        return
    if side:
        p.poly([(hx - 40 * s, hy + 20 * s), (hx - 48 * s, hy + 96 * s), (hx - 72 * s, hy + 116 * s), (hx - 22 * s, hy + 104 * s),
                (hx - 8 * s, hy + 60 * s)], hd)                                                                            # mullet tail
        p.rr((hx - 52 * s, hy - 75 * s, hx + 56 * s, hy + 75 * s), 50 * s, SKIN)
        p.poly([(hx + 50 * s, hy + 2 * s), (hx + 68 * s, hy + 24 * s), (hx + 52 * s, hy + 30 * s)], SKIN)                # nose
        p.poly([(hx + 54 * s, hy - 40 * s), (hx + 52 * s, hy - 64 * s), (hx + 20 * s, hy - 86 * s), (hx - 30 * s, hy - 84 * s), (hx - 58 * s, hy - 50 * s),
                (hx - 60 * s, hy + 10 * s), (hx - 52 * s, hy + 60 * s), (hx - 30 * s, hy + 62 * s), (hx - 14 * s, hy + 20 * s), (hx - 16 * s, hy - 20 * s),
                (hx + 20 * s, hy - 36 * s)], h)                                                                              # hair: top + back
        p.el((hx - 14 * s, hy - 2 * s, hx + 6 * s, hy + 26 * s), SKIN_D)                                                    # ear
        draw_face(p, hx, hy, s, expr, side=True)
        return
    for sg in (-1, 1):   # mullet peeking out behind the neck (front view)
        p.poly([(hx + sg * 30 * s, hy + 50 * s), (hx + sg * 46 * s, hy + 56 * s), (hx + sg * 50 * s, hy + 98 * s), (hx + sg * 70 * s, hy + 114 * s),
                (hx + sg * 30 * s, hy + 106 * s), (hx + sg * 20 * s, hy + 80 * s)], hd)
    p.el((hx - 70 * s, hy - 8 * s, hx - 52 * s, hy + 24 * s), SKIN); p.el((hx + 52 * s, hy - 8 * s, hx + 70 * s, hy + 24 * s), SKIN_D)   # ears
    p.rr((hx - 58 * s, hy - 75 * s, hx + 58 * s, hy + 75 * s), 50 * s, SKIN)
    p.chord((hx + 22 * s, hy - 75 * s, hx + 58 * s, hy + 75 * s), 270, 450, SKIN_D)                                      # soft side shade
    draw_face(p, hx, hy, s, expr)
    # top: short, a little volume, swept fringe; sides cut short above the ears
    p.chord((hx - 63 * s, hy - 100 * s, hx + 63 * s, hy + 6 * s), 180, 360, h)
    p.poly([(hx - 63 * s, hy - 46 * s), (hx - 36 * s, hy - 36 * s), (hx - 6 * s, hy - 50 * s), (hx + 28 * s, hy - 32 * s), (hx + 63 * s, hy - 44 * s),
            (hx + 63 * s, hy - 60 * s), (hx - 63 * s, hy - 60 * s)], h)
    p.rr((hx - 63 * s, hy - 52 * s, hx - 54 * s, hy - 14 * s), 4 * s, h); p.rr((hx + 54 * s, hy - 52 * s, hx + 63 * s, hy - 14 * s), 4 * s, hd)

# ---------------- front body ----------------
FRONT = {   # la/ra = screen-left / right arm (upper, fore) in degrees, 0 = down, + = toward screen right; ll/rl legs
    'idle':     dict(la=(-8, -3), ra=(8, 3), ll=(-3, 0), rl=(3, 0)),
    'wave':     dict(la=(-8, -3), ra=(125, 175), ll=(-3, 0), rl=(3, 0), tilt=-6),
    'phone':    dict(la=(-12, 135), ra=(12, -135), ll=(-3, 0), rl=(3, 0), tilt=8, phone=True),
    'think':    dict(la=(20, 80), ra=(-60, 160), ll=(-3, 0), rl=(3, 0), tilt=-8, fore_front=True),
    'cross':    dict(la=(25, 82), ra=(-25, -82), ll=(-6, 0), rl=(6, 0), fore_front=True),
    'shock':    dict(la=(-130, -170), ra=(130, 170), ll=(-8, 0), rl=(8, 0)),
    'facepalm': dict(la=(-8, -3), ra=(160, -95), ll=(-3, 0), rl=(3, 0), tilt=10, fore_front=True),
    'cheer':    dict(la=(-150, -165), ra=(150, 165), ll=(-25, 10), rl=(25, -10), jump=60),
    'sad':      dict(la=(-3, -1), ra=(3, 1), ll=(-3, 0), rl=(3, 0), tilt=14, dy=8),
    'angry':    dict(la=(-22, -8), ra=(22, 8), ll=(-10, 0), rl=(10, 0)),
    'stretch':  dict(la=(-170, -178), ra=(170, 178), ll=(-3, 0), rl=(3, 0), tilt=-4),
    'point':    dict(la=(-8, -3), ra=(70, 95), ll=(-3, 0), rl=(3, 0)),
    'shrug':    dict(la=(-15, -95), ra=(15, 95), ll=(-3, 0), rl=(3, 0), tilt=-8),
}
UA, FA, TH, SH = 112, 102, 150, 142

def front(pose='idle', expr='idle', look=LOOK, prop=True):
    P = FRONT[pose]; p = Pen(); jump = P.get('jump', 0); dy = P.get('dy', 0) - jump
    hipY, shY = 470 + dy, 262 + dy; hx, hy = CX, 150 + dy
    top, topd, pants, pantsd, shoe = look['top'], look['top_d'], look['pants'], look['pants_d'], look['shoe']
    # legs
    for (a1, a2), hip, col in ((P['ll'], (CX - 30, hipY), pants), (P['rl'], (CX + 30, hipY), pantsd)):
        k, f = fk(hip, a1, TH, a2, SH); p.ln([hip, k, f], col, 46); p.rr((f[0] - 30, f[1] - 4, f[0] + 30, f[1] + 20), 10, shoe)
    # torso
    p.rr((CX - 74, shY - 8, CX + 74, hipY + 12), 40, top); p.rr((CX + 20, shY - 8, CX + 74, hipY + 12), 36, topd)
    p.rr((CX - 18, shY - 40, CX + 18, shY + 4), 8, SKIN_D)                                                                # neck
    # arms (upper arm + forearm + hand); arms in front of the torso when crossing
    arms = []
    for (a1, a2), sh, col in ((P['la'], (CX - 66, shY + 12), top), (P['ra'], (CX + 66, shY + 12), topd)):
        e, h = fk(sh, a1, UA, a2, FA); arms.append((sh, e, h, col))
    for sh, e, h, col in arms: p.ln([sh, e], col, 38)
    def forearms():
        for sh, e, h, col in arms: p.ln([e, h], col, 34); p.el((h[0] - 17, h[1] - 17, h[0] + 17, h[1] + 17), SKIN)
    if not P.get('fore_front'): forearms()
    if P.get('phone') and prop:
        mx, my = (arms[0][2][0] + arms[1][2][0]) / 2, (arms[0][2][1] + arms[1][2][1]) / 2
        p.rr((mx - 26, my - 52, mx + 26, my + 30), 8, (30, 30, 36)); p.rr((mx - 21, my - 47, mx + 21, my + 24), 5, (120, 190, 255))
    # head (tilted on its own layer)
    t = P.get('tilt', 0)
    if t:
        q = Pen(); draw_head(q, CX, 150, 1, expr, look); hd = q.im.rotate(-t, resample=Image.BICUBIC, center=(CX * SS, 230 * SS))
        p.im.alpha_composite(hd, (0, int(dy * SS)))
    else: draw_head(p, hx, hy, 1, expr, look)
    if P.get('fore_front'): forearms()
    if pose == 'phone' and prop:   # re-draw the hands over the phone
        for sh, e, h, col in arms: p.el((h[0] - 17, h[1] - 17, h[0] + 17, h[1] + 17), SKIN)
    return p.out()

# ---------------- side body (facing right) ----------------
SIDE = {   # fa/ba = front/back arm (upper, fore; + = forward); fl/bl legs (thigh, shin); dy; lean deg
    'walk1': dict(fa=(-25, -10), ba=(25, 55), fl=(28, 5), bl=(-22, -40)),
    'walk2': dict(fa=(25, 55), ba=(-25, -10), fl=(-22, -40), bl=(28, 5)),
    'run1':  dict(fa=(-45, 40), ba=(50, 130), fl=(60, -10), bl=(-35, -80), lean=12, dy=-10),
    'run2':  dict(fa=(50, 130), ba=(-45, 40), fl=(-35, -80), bl=(60, -10), lean=12, dy=-10),
    'sit':   dict(fa=(20, 75), ba=(15, 70), fl=(88, 0), bl=(86, -4), dy=150),
    'sitphone': dict(fa=(25, 135), ba=(20, 130), fl=(88, 0), bl=(86, -4), dy=150, tilt=12, phone=True),
    'lie':   dict(fa=(6, 4), ba=(4, 2), fl=(2, 0), bl=(-2, 0)),
}

def side(pose='walk1', expr='idle', look=LOOK, prop=True):
    P = SIDE[pose]; p = Pen(); dy = P.get('dy', 0); lean = P.get('lean', 0)
    hipY, shY = 470 + dy, 268 + dy; sx = CX + math.sin(math.radians(lean)) * 200; hx, hy = sx + 6, 150 + dy
    top, topd, pants, pantsd, shoe = look['top'], look['top_d'], look['pants'], look['pants_d'], look['shoe']
    def arm(a, col, hand=True):
        e, h = fk((sx, shY + 14), a[0] * -1 * -1, UA, a[1], FA)   # + = forward (screen right)
        p.ln([(sx, shY + 14), e], col, 36); p.ln([e, h], col, 32)
        if hand: p.el((h[0] - 16, h[1] - 16, h[0] + 16, h[1] + 16), SKIN if col == top else SKIN_D)
        return h
    def leg(a, col):
        k, f = fk((CX, hipY), a[0], TH, a[1], SH); p.ln([(CX, hipY), k, f], col, 44)
        fa_ = math.radians(a[1]); p.rr((f[0] - 14, f[1] - 4, f[0] + 42, f[1] + 18), 9, shoe)
    if pose == 'sit' or pose == 'sitphone':   # a simple chair
        p.rr((CX - 70, hipY + 16, CX + 130, hipY + 36), 8, (150, 110, 80)); p.rr((CX - 80, hipY - 170, CX - 60, GROUND), 8, (130, 92, 64))
        p.rr((CX + 110, hipY + 30, CX + 128, GROUND), 6, (130, 92, 64))
    arm(P['ba'], topd); leg(P['bl'], pantsd); leg(P['fl'], pants)
    p.rr((sx - 42, shY - 6, sx + 42, hipY + 14), 34, top); p.rr((sx - 42, shY - 6, sx - 8, hipY + 14), 30, topd)
    p.rr((sx - 14, shY - 36, sx + 18, shY + 6), 8, SKIN_D)
    t = P.get('tilt', 0) + lean * 0.5
    if t:
        q = Pen(); draw_head(q, hx, 150, 1, expr, look, side=True); hd = q.im.rotate(-t, resample=Image.BICUBIC, center=(hx * SS, 230 * SS))
        p.im.alpha_composite(hd, (0, int(dy * SS)))
    else: draw_head(p, hx, hy, 1, expr, look, side=True)
    h = arm(P['fa'], top)
    if P.get('phone') and prop:
        p.rr((h[0] - 8, h[1] - 60, h[0] + 14, h[1] + 4), 6, (30, 30, 36)); p.el((h[0] - 16, h[1] - 16, h[0] + 16, h[1] + 16), SKIN)
    return p.out()

def figure(pose='idle', expr='idle', look=LOOK, prop=True):
    if pose in SIDE:
        im = side(pose, expr, look, prop)
        if pose == 'lie': im = im.rotate(90, expand=True)   # head to the left, feet right
        return im
    return front(pose, expr, look, prop)

def face(expr='idle', look=LOOK, view='front', size=360):
    p = Pen(400, 400); draw_head(p, 200, 190, 2.0, expr, look, side=view == 'side', back=view == 'back')
    return p.out().resize((size, size), Image.LANCZOS)

# ---------------- sheets ----------------
POSES = ['idle', 'wave', 'phone', 'think', 'cross', 'shock', 'facepalm', 'cheer', 'sad', 'angry', 'stretch', 'point',
         'shrug', 'walk1', 'run1', 'sit', 'sitphone', 'lie']
POSE_EXPR = dict(idle='idle', wave='happy', phone='smile', think='think', cross='determined', shock='shock', facepalm='tired',
                 cheer='happy', sad='sad', angry='angry', stretch='happy', point='smirk', shrug='smirk', walk1='idle', run1='determined',
                 sit='idle', sitphone='smile', lie='sleep')
EXPRS = ['idle', 'happy', 'smile', 'smirk', 'shock', 'sad', 'angry', 'tired', 'sleep', 'think', 'determined', 'cry']

def sheets(out_poses, out_faces):
    sys.path.insert(0, __file__.rsplit('/', 1)[0]); import ui
    cols, cw, ch = 6, 260, 440; bg = (238, 236, 232)
    rows = math.ceil(len(POSES) / cols); sh = Image.new('RGB', (cols * cw, rows * ch + 90), bg); d = ImageDraw.Draw(sh)
    d.rectangle([0, 0, cols * cw, 80], fill=(28, 28, 34)); d.text((24, 40), 'C FLAT - poses (jointed limbs, mullet)', font=ui.font('x', 40), fill=(255, 255, 255), anchor='lm')
    for i, ps in enumerate(POSES):
        im = figure(ps, POSE_EXPR[ps]); im.thumbnail((cw, ch - 40), Image.LANCZOS)
        x, y = (i % cols) * cw, 90 + (i // cols) * ch
        sh.paste(im, (x + (cw - im.size[0]) // 2, y + (ch - 40 - im.size[1])), im)
        d.text((x + cw // 2, y + ch - 20), ps, font=ui.font('s', 24), fill=(110, 110, 120), anchor='mm')
    sh.save(out_poses)
    cols, cw = 5, 240; items = [(e, 'front') for e in EXPRS] + [('idle', 'side'), ('smirk', 'side'), ('idle', 'back')]
    rows = math.ceil(len(items) / cols); sh = Image.new('RGB', (cols * cw, rows * (cw + 40) + 90), bg); d = ImageDraw.Draw(sh)
    d.rectangle([0, 0, cols * cw, 80], fill=(28, 28, 34)); d.text((24, 40), 'C FLAT - faces + mullet (side / back)', font=ui.font('x', 40), fill=(255, 255, 255), anchor='lm')
    for i, (e, v) in enumerate(items):
        im = face(e, view=v, size=cw); x, y = (i % cols) * cw, 90 + (i // cols) * (cw + 40)
        sh.paste(im, (x, y), im); d.text((x + cw // 2, y + cw + 14), e if v == 'front' else f'{v} view', font=ui.font('s', 24), fill=(110, 110, 120), anchor='mm')
    sh.save(out_faces); print(out_poses, out_faces)

if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[1] == 'sheet': sheets(sys.argv[2], sys.argv[3])
    else: print(__doc__)
