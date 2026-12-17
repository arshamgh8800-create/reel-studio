"""CAST v5 'A LINE' (user 11 Dec: "با a line بساز. بدنش مستطیل نباشه بیضی شکل باشه. دستاشم انگشت داشته باشه").
Big round head with a thick ink outline, OVAL torso in the character's colour, stick arms / legs that bend at elbow and
knee (fixed bone lengths: never stretch), hands with 4 fingers + thumb, outlined shoes. Same 4 cast + colours.

    import cast5
    im = cast5.figure('mo', 'wave', mood='happy')      # RGBA 680 x 860, feet on y 830
    im = cast5.head('mo', 'shock', r=120)             # just the head (close-ups / bed scenes)
    python3 cast5.py sheet OUT.png
Poses: see POSES. Moods: idle happy calm smirk think determined shock scared sad angry tired sleep zombie (+ ':r' ':l' ':u' ':d' gaze)
"""
import math, sys, functools
from PIL import Image, ImageDraw
import cast, sam, dee_head

SS = 3
CW, CH = 680, 860
CX, GROUND = 340, 830
INK = (24, 22, 28)
SKIN, SKIN_D = (255, 222, 190), (230, 186, 150)
WHITE = (255, 255, 255)
LW = 11            # limb line width
OW = 6             # outline width
LEG_FILL = None    # user 16 Dec (style E): arms + legs as thick limbs with an ink outline in his FACE colour; 'skin' or RGB or None

def dk(c, k=0.78): return tuple(int(v * k) for v in c[:3])
def lt(c, k=0.25): return tuple(int(v + (255 - v) * k) for v in c[:3])

class Pen:
    def __init__(s, w=CW, h=CH):
        s.W, s.H = w, h; s.im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def b(s, box): return [v * SS for v in box]
    def el(s, box, fill, w=0, ol=INK):
        s.d.ellipse(s.b(box), fill=fill, outline=ol if w else None, width=int(w * SS))
    def poly(s, pts, fill, w=0, ol=INK):
        p = [(x * SS, y * SS) for x, y in pts]; s.d.polygon(p, fill=fill)
        if w: s.d.line(p + [p[0]], fill=ol, width=int(w * SS), joint='curve')
    def ln(s, pts, col, w):
        p = [(x * SS, y * SS) for x, y in pts]; s.d.line(p, fill=col, width=int(w * SS), joint='curve')
        r = w * SS / 2
        for x, y in p: s.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    def arc(s, box, a0, a1, col, w): s.d.arc(s.b(box), a0, a1, fill=col, width=int(w * SS))
    def chord(s, box, a0, a1, fill): s.d.chord(s.b(box), a0, a1, fill=fill)
    def out(s): return s.im.resize((s.W, s.H), Image.LANCZOS)

def vec(a, l): r = math.radians(a); return math.sin(r) * l, math.cos(r) * l       # 0 = down, + = toward screen right
def fk(base, a1, l1, a2, l2):
    e = (base[0] + vec(a1, l1)[0], base[1] + vec(a1, l1)[1]); return e, (e[0] + vec(a2, l2)[0], e[1] + vec(a2, l2)[1])

# ---------------- head ----------------
FACE = {   # mood -> eyes, brows, mouth
    'idle': ('open', 'flat', 'smile'), 'happy': ('happy', 'up', 'grin'), 'calm': ('half', 'flat', 'smile'),
    'smirk': ('half', 'smirk', 'smirk'), 'think': ('up', 'smirk', 'flat'), 'determined': ('open', 'down', 'flat'),
    'shock': ('wide', 'raised', 'o'), 'scared': ('wide', 'worry', 'wobble'), 'sad': ('open', 'worry', 'frown'),
    'angry': ('open', 'down', 'teeth'), 'tired': ('half', 'worry', 'wobble'), 'sleep': ('closed', 'flat', 'small'),
    'zombie': ('half', 'flat', 'flat'),
    'sly': ('sly', 'sly', 'smirk'), 'laugh': ('happy', 'up', 'grin'), 'excited': ('wide', 'raised', 'grin'),
    'cry': ('closed', 'worry', 'shout'), 'shout': ('open', 'down', 'shout'), 'regret': ('half', 'worry', 'frown'),
    'yawn': ('closed', 'up', 'shout'), 'soft': ('open', 'up', 'smile')}
GAZES = {'r': (6, 0), 'l': (-6, 0), 'u': (0, -6), 'd': (0, 6), 'dr': (5, 5), 'dl': (-5, 5)}

def _hair_back(p, c, hx, hy, r):
    st, h = c['hair'], c['hc']
    if st == 'band':     # Ob: long-ish dark hair behind
        p.el((hx - r * 1.04, hy - r * 1.02, hx + r * 1.04, hy + r * 0.55), h, OW)
    if st == 'long':
        p.el((hx - r * 1.1, hy - r * 1.05, hx + r * 1.1, hy + r * 1.1), h, OW)

def _hair_front(p, c, hx, hy, r):
    st, h = c['hair'], c['hc']; k = r / 120
    if st == 'messy':    # Mo: soft messy blond fringe (no upward spikes = no crown)
        p.chord((hx - r * 1.0, hy - r * 1.02, hx + r * 1.0, hy + r * 0.6), 180, 360, h); p.arc((hx - r, hy - r * 1.02, hx + r, hy + r * 0.6), 180, 360, INK, OW)
        for i, (dx, w) in enumerate(((-82, 62), (-30, 66), (22, 66), (72, 56))):
            cx, cy = hx + dx * k, hy - 38 * k + (i % 2) * 6 * k
            p.el((cx - w / 2 * k, cy - 28 * k, cx + w / 2 * k, cy + 30 * k), h)
            p.arc((cx - w / 2 * k, cy - 28 * k, cx + w / 2 * k, cy + 30 * k), 20, 160, INK, OW * 0.8)
        p.poly([(hx - 10 * k, hy - r * 0.96), (hx + 6 * k, hy - r * 1.22), (hx + 16 * k, hy - r * 0.95)], h, OW * 0.8)   # one cowlick
        p.arc((hx - 70 * k, hy - 100 * k, hx + 10 * k, hy - 40 * k), 200, 290, lt(h, 0.5), 5 * k)
    elif st == 'cap':    # Dee: cap, brim to the right
        cap = c['cap']
        p.chord((hx - r * 1.0, hy - r * 1.06, hx + r * 1.0, hy + r * 0.5), 180, 360, cap); p.arc((hx - r, hy - r * 1.06, hx + r, hy + r * 0.5), 180, 360, INK, OW)
        p.ln([(hx - r * 0.98, hy - r * 0.28), (hx + r * 0.98, hy - r * 0.28)], INK, OW)
        p.poly([(hx + r * 0.2, hy - r * 0.34), (hx + r * 1.38, hy - r * 0.3), (hx + r * 1.3, hy - r * 0.16), (hx + r * 0.2, hy - r * 0.2)], cap, OW)
        p.el((hx - 9 * k, hy - r * 1.1, hx + 9 * k, hy - r * 0.95), lt(cap, 0.3), OW * 0.6)
        p.arc((hx - 70 * k, hy - 95 * k, hx + 20 * k, hy - 30 * k), 200, 280, lt(cap, 0.35), 5 * k)
    elif st == 'band':   # Ob: dark hair + white headband
        p.chord((hx - r * 1.0, hy - r * 1.02, hx + r * 1.0, hy + r * 0.5), 180, 360, h); p.arc((hx - r, hy - r * 1.02, hx + r, hy + r * 0.5), 180, 360, INK, OW)
        p.poly([(hx - r * 0.99, hy - r * 0.42), (hx + r * 0.99, hy - r * 0.42), (hx + r * 0.97, hy - r * 0.24), (hx - r * 0.97, hy - r * 0.24)], c['band'], OW)
        p.poly([(hx + r * 0.85, hy - r * 0.36), (hx + r * 1.25, hy - r * 0.55), (hx + r * 1.2, hy - r * 0.2)], c['band'], OW * 0.8)   # band tail
    elif st == 'slick':  # Lu: slicked-back purple with a swoop
        p.chord((hx - r * 1.0, hy - r * 1.04, hx + r * 1.0, hy + r * 0.55), 175, 365, h); p.arc((hx - r, hy - r * 1.04, hx + r, hy + r * 0.55), 175, 365, INK, OW)
        p.poly([(hx - r * 0.45, hy - r * 0.78), (hx + r * 0.95, hy - r * 0.5), (hx + r * 1.0, hy - r * 0.08), (hx + r * 0.55, hy - r * 0.34), (hx - r * 0.2, hy - r * 0.42)], h, OW)
        p.arc((hx - r * 0.6, hy - r * 0.95, hx + r * 0.6, hy - r * 0.2), 200, 320, lt(h, 0.4), 5 * k)
    elif st == 'long':
        p.chord((hx - r * 1.02, hy - r * 1.04, hx + r * 1.02, hy + r * 0.5), 180, 360, h); p.arc((hx - r, hy - r * 1.04, hx + r, hy + r * 0.5), 180, 360, INK, OW)
        p.poly([(hx - r * 0.2, hy - r * 0.8), (hx + r * 0.95, hy - r * 0.3), (hx + r * 1.0, hy + r * 0.1), (hx + r * 0.3, hy - r * 0.45)], h, OW * 0.8)
    elif st == 'quiff':  # Dee = the user (16 Dec): short faded sides, dark top pushed up and back, high forehead
        side_c = lt(h, 0.22)
        for sx in (-1, 1):
            p.poly([(hx + sx * r * 0.99, hy - r * 0.2), (hx + sx * r * 0.8, hy - r * 0.55), (hx + sx * r * 0.86, hy - r * 0.05), (hx + sx * r * 0.99, hy - r * 0.05)], side_c)
        p.chord((hx - r * 1.0, hy - r * 1.0, hx + r * 1.0, hy + r * 0.0), 180, 360, h); p.arc((hx - r, hy - r * 1.0, hx + r, hy + r * 0.0), 190, 350, INK, OW)
        top = [(hx - r * 0.84, hy - r * 0.5), (hx - r * 0.66, hy - r * 1.02), (hx - r * 0.2, hy - r * 1.26), (hx + r * 0.32, hy - r * 1.34),
               (hx + r * 0.8, hy - r * 1.14), (hx + r * 0.96, hy - r * 0.72), (hx + r * 0.88, hy - r * 0.5), (hx + r * 0.2, hy - r * 0.62), (hx - r * 0.4, hy - r * 0.58)]
        p.poly(top, h, OW)
        for i in range(4):
            x0 = hx - r * 0.5 + i * r * 0.32
            p.ln([(x0, hy - r * 0.68), (x0 + r * 0.12, hy - r * 0.98), (x0 + r * 0.05, hy - r * 1.18)], lt(h, 0.3), 4 * k)
    elif st in ('short', 'spiky', 'swept'):
        p.chord((hx - r * 1.0, hy - r * 1.02, hx + r * 1.0, hy + r * 0.45), 180, 360, h); p.arc((hx - r, hy - r * 1.02, hx + r, hy + r * 0.45), 180, 360, INK, OW)

def _beard(p, c, hx, hy, r, k):
    b = c['hc']; bl = lt(b, 0.16)
    box = (hx - r, hy - r, hx + r, hy + r)
    rim = [(hx + r * math.cos(math.radians(a)), hy + r * math.sin(math.radians(a))) for a in range(-8, 189, 4)]
    top = [(hx - r * 0.86, hy - r * 0.1), (hx - r * 0.74, hy + r * 0.34), (hx - r * 0.42, hy + r * 0.46), (hx + 6 * k, hy + r * 0.4),
           (hx + r * 0.46, hy + r * 0.46), (hx + r * 0.76, hy + r * 0.34), (hx + r * 0.88, hy - r * 0.1)]
    p.poly(rim[::-1] + top[::-1], bl)                                                  # jaw + chin + lower cheeks; upper cheeks stay skin
    p.arc(box, -8, 188, INK, OW)
    p.el((hx - r * 0.44 + 6 * k, hy + r * 0.38, hx + r * 0.44 + 6 * k, hy + r * 0.54), b)   # moustache
    p.el((hx - r * 0.34 + 6 * k, hy + r * 0.72, hx + r * 0.36 + 6 * k, hy + r * 1.0), b)    # goatee / chin
    p.el((hx - r * 0.08 + 6 * k, hy + r * 0.64, hx + r * 0.08 + 6 * k, hy + r * 0.76), b)   # soul patch

def _neck_tattoo(p, cx, y, w, k=1.0):
    pts = []                                     # one line of cursive script across the throat
    for i in range(46):
        t = i / 45; pts.append((cx - w / 2 + t * w, y + math.sin(t * 38) * 3.2 * k + (2 * k if i % 7 == 0 else 0)))
    p.ln(pts, (52, 56, 66), 2.2 * k)

def draw_mouth(p, c, M, mx, my, k):
    s, lip = 22 * k, (150, 40, 50)
    if c.get('beard'):   # lips show through the beard
        p.el((mx - s * 0.85, my - s * 0.42, mx + s * 0.85, my + s * 0.5), c.get('lips', (196, 120, 112)))
    if M == 'smile': p.arc((mx - s * 0.7, my - s * 0.6, mx + s * 0.7, my + s * 0.4), 20, 160, INK, 5 * k)
    elif M == 'small': p.arc((mx - s * 0.4, my - s * 0.4, mx + s * 0.4, my + s * 0.2), 20, 160, INK, 4 * k)
    elif M == 'grin':
        p.chord((mx - s, my - s * 0.6, mx + s, my + s), 0, 180, lip); p.chord((mx - s * 0.75, my - s * 0.5, mx + s * 0.75, my + s * 0.2), 0, 180, WHITE)
        p.arc((mx - s, my - s * 0.6, mx + s, my + s), 0, 180, INK, 4 * k); p.ln([(mx - s, my + s * 0.2), (mx + s, my + s * 0.2)], INK, 4 * k)
        p.el((mx - s * 0.4, my + s * 0.45, mx + s * 0.4, my + s * 0.75), (235, 120, 120))
    elif M == 'shout':                  # big open mouth (shout / cry / yawn)
        p.el((mx - s * 0.75, my - s * 0.55, mx + s * 0.75, my + s * 1.15), (90, 22, 32), OW * 0.7)
        p.chord((mx - s * 0.5, my + s * 0.45, mx + s * 0.5, my + s * 1.1), 180, 360, (230, 110, 120))
    elif M == 'o': p.el((mx - s * 0.45, my - s * 0.5, mx + s * 0.45, my + s * 0.8), lip, OW * 0.7)
    elif M == 'open':                   # lip sync A: wide open, tongue
        p.el((mx - s * 0.62, my - s * 0.45, mx + s * 0.62, my + s * 0.95), (90, 22, 32), OW * 0.7)
        p.chord((mx - s * 0.42, my + s * 0.35, mx + s * 0.42, my + s * 0.9), 180, 360, (230, 110, 120))
    elif M == 'wide':                   # lip sync E: wide, teeth showing
        p.poly([(mx - s * 0.8, my - s * 0.25), (mx + s * 0.8, my - s * 0.25), (mx + s * 0.6, my + s * 0.45), (mx - s * 0.6, my + s * 0.45)], (90, 22, 32), OW * 0.7)
        p.poly([(mx - s * 0.66, my - s * 0.16), (mx + s * 0.66, my - s * 0.16), (mx + s * 0.6, my + s * 0.06), (mx - s * 0.6, my + s * 0.06)], WHITE)
    elif M == 'talk':                   # lip sync S / small open
        p.el((mx - s * 0.4, my - s * 0.2, mx + s * 0.4, my + s * 0.4), (90, 22, 32), OW * 0.6)
    elif M == 'frown': p.arc((mx - s * 0.7, my - s * 0.1, mx + s * 0.7, my + s * 0.9), 200, 340, INK, 5 * k)
    elif M == 'flat': p.ln([(mx - s * 0.5, my), (mx + s * 0.5, my)], INK, 5 * k)
    elif M == 'smirk': p.ln([(mx - s * 0.6, my + 2 * k), (mx + s * 0.3, my + 2 * k), (mx + s * 0.7, my - 8 * k)], INK, 5 * k)
    elif M == 'wobble':
        pts = [(mx - s * 0.7 + i * s * 0.28, my + (4 * k if i % 2 else -2 * k)) for i in range(6)]; p.ln(pts, INK, 4 * k)
    elif M == 'teeth':
        p.poly([(mx - s, my - s * 0.4), (mx + s, my - s * 0.4), (mx + s * 0.9, my + s * 0.5), (mx - s * 0.9, my + s * 0.5)], WHITE, OW * 0.7)
        p.ln([(mx - s * 0.9, my + 1), (mx + s * 0.9, my + 1)], (190, 190, 190), 3 * k)

def draw_head(p, key, mood, hx, hy, r=110):
    c = cast.CAST[key]; blink = mood.startswith('~'); mood, _, vis = mood.lstrip('~').partition('@'); mood, _, g = mood.partition(':')
    if '@' in g: g, _, vis = g.partition('@')
    E, B, M = FACE.get(mood, FACE['idle']); gx, gy = GAZES.get(g, (0, 0))
    M = {'m': 'flat', 'a': 'open', 'e': 'wide', 'o': 'o', 's': 'talk'}.get(vis, M)      # rig.py lip sync: '@a' etc.
    if blink: E = 'closed'                                          # rig.py blink: eyes only
    if E == 'up': gy = -6
    if c.get('ink') == 'sam': return sam.head(p, c, E, B, M, g, hx, hy, r, draw_mouth)
    if c.get('turn') and dee_head.view_of(g) != 'front': return dee_head.head(p, c, E, B, M, g, hx, hy, r, draw_mouth, mood)
    k = r / 120; sk = c.get('skin', SKIN); skd = dk(sk, 0.88)
    _hair_back(p, c, hx, hy, r)
    p.el((hx - r * 1.09, hy - 4 * k, hx - r * 0.86, hy + 34 * k), sk, OW); p.el((hx + r * 0.86, hy - 4 * k, hx + r * 1.09, hy + 34 * k), sk, OW)  # ears
    p.el((hx - r, hy - r, hx + r, hy + r), sk, OW)
    if c.get('beard'): _beard(p, c, hx, hy, r, k)
    eye = c.get('eye', INK); ey, gap, er = hy + 6 * k, 36 * k, 19 * k
    for ex in (hx - gap + 4 * k, hx + gap + 4 * k):
        if c.get('shades'):
            p.el((ex - er * 1.3, ey - er, ex + er * 1.3, ey + er), INK); continue
        if E in ('open', 'up'):
            p.el((ex - er, ey - er * 1.1, ex + er, ey + er * 1.1), WHITE, OW * 0.6)
            px, py = ex + gx * k, ey + 3 * k + gy * k
            p.el((px - er * 0.55, py - er * 0.62, px + er * 0.55, py + er * 0.62), eye)
            if c.get('iris'): p.el((px - er * 0.24, py - er * 0.27, px + er * 0.24, py + er * 0.27), INK)   # real eye colour = iris + pupil
            p.el((px - er * 0.05, py - er * 0.5, px + er * 0.3, py - er * 0.15), WHITE)
        elif E == 'wide':
            R = er * 1.3; p.el((ex - R, ey - R, ex + R, ey + R), WHITE, OW * 0.6)
            p.el((ex - er * 0.32 + gx * k, ey - er * 0.32, ex + er * 0.32 + gx * k, ey + er * 0.32), eye)
        elif E in ('half', 'sly'):
            p.el((ex - er, ey - er * 1.1, ex + er, ey + er * 1.1), WHITE, OW * 0.6)
            px = ex + gx * k; p.el((px - er * 0.55, ey - er * 0.2, px + er * 0.55, ey + er * 0.95), eye)
            p.chord((ex - er * 1.05, ey - er * 1.2, ex + er * 1.05, ey + er * 0.7), 180, 360, skd)
            p.ln([(ex - er * 1.05, ey - er * 0.25), (ex + er * 1.05, ey - er * 0.25)], INK, 4 * k)
        elif E == 'closed':
            p.arc((ex - er, ey - er * 0.6, ex + er, ey + er * 0.9), 20, 160, INK, 5 * k)
        elif E == 'happy':
            p.arc((ex - er, ey - er * 0.4, ex + er, ey + er * 1.4), 200, 340, INK, 6 * k)
    by = ey - 36 * k; bc = dk(c['hc'], 0.55) if c['hair'] not in ('band', 'cap') else INK; bw = 12 if c.get('thick_brows') else 7
    for side in (-1, 1):
        cx = hx + side * gap + 4 * k; a, b2 = (cx - 18 * k, cx + 18 * k)
        inner, outer = (b2, a) if side < 0 else (a, b2)
        if B == 'flat': pts = [(a, by), (b2, by)]
        elif B == 'up': pts = [(a, by - 2 * k), ((a + b2) / 2, by - 8 * k), (b2, by - 2 * k)]
        elif B == 'raised': pts = [(a, by - 10 * k), ((a + b2) / 2, by - 18 * k), (b2, by - 10 * k)]
        elif B == 'down': pts = [(outer, by - 8 * k), (inner, by + 8 * k)]
        elif B == 'worry': pts = [(outer, by + 6 * k), (inner, by - 8 * k)]
        elif B == 'sly': pts = [(a, by - 16 * k), ((a + b2) / 2, by - 22 * k), (b2, by - 14 * k)] if side < 0 else [(a, by + 6 * k), (b2, by - 2 * k)]
        else: pts = [(a, by), (b2, by)] if side < 0 else [(a, by - 6 * k), ((a + b2) / 2, by - 12 * k), (b2, by - 6 * k)]
        p.ln(pts, bc if not c.get('thick_brows') else (28, 22, 20), bw * k)
    draw_mouth(p, c, M, hx + 6 * k, hy + 62 * k, k)
    if mood in ('happy', 'angry', 'calm'):
        col = (250, 160, 150) if mood != 'angry' else (240, 110, 100)
        for side in (-1, 1): p.el((hx + side * 66 * k - 14 * k, hy + 34 * k, hx + side * 66 * k + 14 * k, hy + 46 * k), col)
    if mood in ('zombie', 'tired') or c.get('bags'):
        for side in (-1, 1): p.arc((hx + side * gap - 14 * k, ey + 14 * k, hx + side * gap + 18 * k, ey + 32 * k), 20, 160, skd, 4 * k)
    if mood in ('scared', 'tired'):
        dx, dy = hx + r * 0.82, hy - r * 0.45
        p.poly([(dx, dy - 18 * k), (dx - 9 * k, dy), (dx + 9 * k, dy)], (140, 205, 255)); p.el((dx - 9 * k, dy - 8 * k, dx + 9 * k, dy + 10 * k), (140, 205, 255))
    if mood == 'angry':
        vx, vy = hx + r * 0.62, hy - r * 0.72
        for a in (45, 135, 225, 315):
            ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.ln([(vx + ux * 5 * k, vy + uy * 5 * k), (vx + ux * 15 * k, vy + uy * 15 * k)], (230, 50, 50), 5 * k)
    _hair_front(p, c, hx, hy, r)

@functools.lru_cache(256)
def head(key, mood='idle', r=120):
    top = 1.6 if cast.CAST[key].get('ink') == 'sam' else 1.3          # Sam's spiky hair is taller
    p = Pen(int(r * 3), int(r * (top + 1.3))); draw_head(p, key, mood, r * 1.5, r * top, r); return p.out()

# ---------------- body ----------------
UA, FA, TH, SH = 92, 86, 150, 142
SHY, HIPY = 382, 530           # shoulder / hip y when standing

POSES = {   # la/ra = screen-left / right arm (upper, fore); ll/rl = legs (thigh, shin) (0 = down, + = screen right)
    'idle':     dict(la=(-12, -4), ra=(12, 4), ll=(-4, 0), rl=(4, 0)),
    'hip':      dict(la=(-12, -4), ra=(40, -40), ll=(-4, 0), rl=(9, 3), tilt=-5),
    'hips':     dict(la=(-40, 40), ra=(40, -40), ll=(-7, 0), rl=(7, 0)),
    'wave':     dict(la=(-12, -4), ra=(140, 178), ll=(-4, 0), rl=(4, 0), tilt=-6, hand_r='open'),
    'phone':    dict(la=(-12, -4), ra=(24, -100), ll=(-4, 0), rl=(4, 0), tilt=8, phone='hand', front=True),   # user 16 Dec: ONE hand holds the phone
    'phoneup':  dict(la=(-12, -4), ra=(18, 168), ll=(-4, 0), rl=(6, 2), tilt=-4, phone='up'),
    'think':    dict(la=(24, 82), ra=(-26, 170), ll=(-4, 0), rl=(4, 0), tilt=-8, front=True),
    'cross':    dict(la=(26, 86), ra=(-26, -86), ll=(-7, 0), rl=(7, 0), front=True),
    'shock':    dict(la=(-140, -172), ra=(140, 172), ll=(-10, 0), rl=(10, 0), hand_l='open', hand_r='open'),
    'cheer':    dict(la=(-155, -168), ra=(155, 168), ll=(-24, 16), rl=(24, -16), jump=70, hand_l='fist', hand_r='fist'),
    'point':    dict(la=(-12, -4), ra=(84, 92), ll=(-4, 0), rl=(4, 0), hand_r='point'),
    'shrug':    dict(la=(-22, -100), ra=(22, 100), ll=(-4, 0), rl=(4, 0), tilt=-8, hand_l='open', hand_r='open'),
    'facepalm': dict(la=(-12, -4), ra=(165, -104), ll=(-4, 0), rl=(4, 0), tilt=10, front=True, hand_r='open'),
    'sad':      dict(la=(-4, -1), ra=(4, 1), ll=(-3, 0), rl=(3, 0), tilt=14, dy=10),
    'walk':     dict(la=(-24, -34), ra=(10, 4), ll=(-20, -4), rl=(24, 38)),        # arms swing OUTSIDE the body (user 16 Dec: they were hidden behind it)
    'walk2':    dict(la=(-10, -4), ra=(24, 34), ll=(-24, -38), rl=(20, 4)),
    'run':      dict(la=(40, 120), ra=(-46, -10), ll=(-62, 8), rl=(30, 72), dy=-20, tilt=-6, hand_l='fist', hand_r='fist'),
    'sit':      dict(la=(16, 70), ra=(12, 60), ll=(82, 0), rl=(86, -3), dy=150, chair=True),
    'sitphone': dict(la=(16, 70), ra=(24, -100), ll=(82, 0), rl=(86, -3), dy=150, chair=True, tilt=10, phone='hand', front=True),
    'sitreach': dict(la=(16, 70), ra=(62, 72), ll=(82, 0), rl=(86, -3), dy=150, chair=True, tilt=7, hand_r='open'),
    'sitthink': dict(la=(24, 82), ra=(-26, 170), ll=(82, 0), rl=(86, -3), dy=150, chair=True, tilt=-8, front=True),
    'reach':    dict(la=(-12, -4), ra=(70, 80), ll=(-4, 0), rl=(4, 0), tilt=6, hand_r='open'),
    'stretch':  dict(la=(-160, -175), ra=(160, 175), ll=(-4, 0), rl=(4, 0), hand_l='open', hand_r='open'),
}

GLOVE, GLOVE_D = SKIN, SKIN_D      # user 11 Dec: real hands in skin colour (no gloves, no cuffs)

def hand(p, wrist, ang, kind='relax', flip=1, S=1.7):
    """Natural cartoon hand (v2, user 11 Dec: fingers looked unnatural): one soft silhouette - rounded palm, 4 fingers
    packed side by side (middle longest, pinky shortest) with short creases between them, thumb on its own side;
    one clean ink outline around the whole shape. kind: relax | open | point | fist. ang = forearm direction."""
    from PIL import ImageFilter
    R = int(64 * S * SS); W2 = 2 * R
    lay = Image.new('L', (W2, W2), 0); ld = ImageDraw.Draw(lay)
    d = vec(ang, 1); n = (-d[1] * flip, d[0] * flip)               # n points to the thumb side
    def L(u, v): return (R + (u * d[0] + v * n[0]) * S * SS, R + (u * d[1] + v * n[1]) * S * SS)   # u along, v across
    def cap(p0, p1, w):
        ld.line([p0, p1], fill=255, width=int(w * S * SS)); r = w * S * SS / 2
        for x, y in (p0, p1): ld.ellipse([x - r, y - r, x + r, y + r], fill=255)
    creases = []
    # palm: rounded blob
    for u, v, r in ((8, 0, 9), (12, -2.5, 9), (12, 3, 8.5)) if kind != 'fist' else ((10, 0, 11.5), (13, 0, 11)):
        cx, cy = L(u, v); rr = r * S * SS; ld.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=255)
    lens = {'relax': (17, 20, 19, 15), 'open': (19, 22, 21, 17), 'point': (24, 6, 5, 4), 'fist': (0.1, 0.1, 0.1, 0.1)}[kind]
    fan = {'relax': 3, 'open': 13, 'point': 0, 'fist': 0}[kind]
    offs = (7.2, 2.4, -2.4, -7.2)                                    # index (thumb side) .. pinky
    tips = []
    for i, (v, ln_) in enumerate(zip(offs, lens)):
        a = (i - 1.5) * -fan; base = (15, v)
        tu, tv = base[0] + math.cos(math.radians(a)) * ln_, base[1] + math.sin(math.radians(a)) * ln_
        (cap(L(*base), L(tu, tv), 5.8) if kind != 'fist' else None); tips.append(((base[0], v), (tu, tv), ln_))
    for i in range(3):                                               # creases between neighbouring fingers
        (b1, t1, l1), (b2, t2, l2) = tips[i], tips[i + 1]
        if min(l1, l2) < 8: continue
        k0, k1 = 0.45, 0.98
        m0 = ((b1[0] + (t1[0] - b1[0]) * k0 + b2[0] + (t2[0] - b2[0]) * k0) / 2, (b1[1] + (t1[1] - b1[1]) * k0 + b2[1] + (t2[1] - b2[1]) * k0) / 2)
        lm = min(l1, l2) * k1
        m1 = ((b1[0] + (t1[0] - b1[0]) * lm / l1 + b2[0] + (t2[0] - b2[0]) * lm / l2) / 2, (b1[1] + (t1[1] - b1[1]) * lm / l1 + b2[1] + (t2[1] - b2[1]) * lm / l2) / 2)
        creases.append((L(*m0), L(*m1)))
    if kind == 'fist':                                               # knuckle bumps
        for v in (4.8, 0, -4.8): creases.append((L(18.5, v), L(23.5, v)))
    # thumb
    ta = {'relax': 35, 'open': 55, 'point': 15, 'fist': 25}[kind]; tl = {'relax': 11, 'open': 13, 'point': 12, 'fist': 9}[kind]
    tb = (8, 7) if kind != 'fist' else (11, 9); te = (tb[0] + math.cos(math.radians(ta)) * tl, tb[1] + math.sin(math.radians(ta)) * tl)
    cap(L(*tb), L(*te), 6.6); cap(L(0, 0), L(6, 0), 8)   # wrist
    thumb_crease = (L(tb[0] + 2, tb[1] - 3.2), L(tb[0] + 6, tb[1] - 2.2))
    # outline = dilated silhouette in ink under the skin fill
    ow = int(3.2 * SS) | 1
    import numpy as _np, cv2 as _cv2                                  # same square max filter, ~30x faster than PIL's
    out = Image.fromarray(_cv2.dilate(_np.asarray(lay), _np.ones((ow * 2 + 1, ow * 2 + 1), _np.uint8)))
    ink = Image.new('RGBA', (W2, W2), INK + (255,)); skin = Image.new('RGBA', (W2, W2), GLOVE + (255,))
    tile = Image.new('RGBA', (W2, W2), (0, 0, 0, 0)); tile.paste(ink, (0, 0), out); tile.paste(skin, (0, 0), lay)
    td = ImageDraw.Draw(tile)
    for p0, p1 in creases: td.line([p0, p1], fill=INK + (255,), width=int(2.4 * SS))
    td.line(thumb_crease, fill=GLOVE_D + (255,), width=int(2.0 * SS))
    wx, wy = wrist[0] * SS, wrist[1] * SS
    p.im.alpha_composite(tile, (int(wx - R), int(wy - R)))

def torso(p, c, shY, hipY):
    top, kind = c['tc'], c.get('top', 'tshirt'); x0, x1 = CX - 84, CX + 84
    box = (x0, shY - 26, x1, hipY + 14)
    p.el(box, top, OW)
    p.chord((box[0] + 3, box[1] + 3, box[2] - 3, box[3] - 3), 290, 70, dk(top, 0.86)) if False else None
    p.arc((x0 + 14, shY - 12, x1 - 14, hipY), 300, 40, lt(top, 0.35), 5)            # shine
    if kind == 'hoodie':
        p.el((CX - 46, shY - 40, CX + 46, shY + 6), dk(top, 0.85), OW * 0.8)            # hood collar
        p.ln([(CX - 12, shY - 2), (CX - 14, shY + 46)], WHITE, 5); p.ln([(CX + 12, shY - 2), (CX + 14, shY + 46)], WHITE, 5)
        p.poly([(CX - 34, hipY - 58), (CX + 34, hipY - 58), (CX + 52, hipY - 6), (CX - 52, hipY - 6)], dk(top, 0.88), 4)   # kangaroo pocket
    elif kind == 'jacket':
        p.poly([(CX - 22, shY - 26), (CX + 22, shY - 26), (CX + 16, hipY + 12), (CX - 16, hipY + 12)], WHITE)
        p.ln([(CX - 22, shY - 24), (CX - 16, hipY + 10)], INK, 4); p.ln([(CX + 22, shY - 24), (CX + 16, hipY + 10)], INK, 4)
        p.el((box[0], box[1], box[2], box[3]), None, OW) if False else p.arc(box, 0, 360, INK, OW)
    elif kind == 'tank':
        p.chord((CX - 40, shY - 50, CX + 40, shY + 14), 0, 180, c.get('skin', SKIN)); p.arc((CX - 40, shY - 50, CX + 40, shY + 14), 0, 180, INK, 4)
    elif kind == 'shirt':
        p.poly([(CX - 26, shY - 24), (CX, shY + 8), (CX + 26, shY - 24)], WHITE, 4)
        for y in (shY + 30, shY + 70, shY + 110): p.el((CX - 5, y - 5, CX + 5, y + 5), dk(top, 0.6))
    elif kind == 'suit':
        p.poly([(CX - 24, shY - 24), (CX + 24, shY - 24), (CX, shY + 60)], WHITE, 4); p.poly([(CX - 7, shY - 10), (CX + 7, shY - 10), (CX, shY + 50)], c.get('tie', (180, 40, 50)))

def _chair(p, hipY):
    wood = (240, 190, 60)
    p.poly([(CX - 90, hipY + 6), (CX + 160, hipY + 6), (CX + 160, hipY + 30), (CX - 90, hipY + 30)], wood, OW)
    p.poly([(CX - 112, hipY - 200), (CX - 86, hipY - 200), (CX - 86, hipY + 20), (CX - 112, hipY + 20)], wood, OW)
    for x in (CX - 76, CX + 140): p.ln([(x, hipY + 30), (x, GROUND)], INK, 9)

def chair():
    """The empty chair of the sit poses (same canvas as figure()), e.g. after a character stands up."""
    p = Pen(); _chair(p, HIPY + POSES['sit']['dy']); return p.out()

PROP_HOOK = None   # rig.py sets it: fn(pen, side, hand_joints, layer) draws held props ('under' the fingers / 'over')

def hand_points(wrist, ang, flip, S=1.7):
    """key points of a hand() in canvas px: palm, pinch (between index + middle finger), tip, thumb, length, dir, across"""
    d = vec(ang, 1); n = (-d[1] * flip, d[0] * flip)
    def L(u, v): return (wrist[0] + (u * d[0] + v * n[0]) * S, wrist[1] + (u * d[1] + v * n[1]) * S)
    return dict(wrist=wrist, palm=L(12, 0), pinch=L(24, 4.8), tip=L(35, 0), thumb=L(14, 13), hl=35 * S, d=d, n=n, ang=ang)

def figure(key='mo', pose='idle', mood='idle', prop=True, joints=False):
    """pose = a POSES name or a dict of the same keys (rig.py). joints=True -> (image, joints dict in canvas px)."""
    c = cast.CAST[key]; P = POSES[pose] if isinstance(pose, str) else pose; p = Pen(); dy = P.get('dy', 0) - P.get('jump', 0)
    J = {}
    shY, hipY = SHY + dy, HIPY + dy
    ink = c.get('ink') == 'sam'; side_view = mood.partition(':')[2][:1] in ('R', 'L')
    if P.get('chair'): _chair(p, hipY)
    # legs + shoes
    shoe = c.get('sc', (240, 240, 240))
    for (a1, a2), hip, side in ((P['ll'], (CX - 30, hipY - 6), -1), (P['rl'], (CX + 30, hipY - 6), 1)):
        k, f = fk(hip, a1, TH, a2, SH); J['hip_' + 'lr'[side > 0]], J['knee_' + 'lr'[side > 0]], J['foot_' + 'lr'[side > 0]] = hip, k, (f[0], f[1] + 14)
        if ink: sam.leg(p, c, hip, k, f, 1 if (P.get('chair') or side_view) else side); continue
        if LEG_FILL: p.ln([hip, k, f], INK, LW + 22); p.ln([hip, k, f], c.get('skin', SKIN) if LEG_FILL == 'skin' else LEG_FILL, LW + 12)
        else: p.ln([hip, k, f], INK, LW)
        toe = 1 if P.get('chair') else side; sx = f[0] + toe * 18
        p.el((sx - 30, f[1] - 14, sx + 30, f[1] + 16), shoe, OW)
        p.ln([(sx - 26, f[1] + 9), (sx + 26, f[1] + 9)], dk(shoe, 0.7) if sum(shoe) > 300 else lt(shoe, 0.5), 3)
    # pants: short shorts-like hip cap in pants colour so legs read as "trousers top"
    pc = c['pc']
    arms = []
    for (a1, a2), sh, sgn, hk in ((P['la'], (CX - 70, shY + 18), -1, P.get('hand_l', 'relax')), (P['ra'], (CX + 70, shY + 18), 1, P.get('hand_r', 'relax'))):
        e, h = fk(sh, a1, UA, a2, FA); arms.append((sh, e, h, a2 if abs(a2) > 0 else a1, sgn, hk))
    def draw_arm(a, front=False):
        sh, e, h, ang, sgn, hk = a
        globals()['GLOVE'], globals()['GLOVE_D'] = (c.get('skin', SKIN), dk(c.get('skin', SKIN), 0.88)) if c.get('skin') else (SKIN, SKIN_D)
        cx_, cy_ = 2 * e[0] - (sh[0] + h[0]) / 2, 2 * e[1] - (sh[1] + h[1]) / 2       # rubber-hose: smooth curve through the elbow
        pts = [((1 - t) ** 2 * sh[0] + 2 * (1 - t) * t * cx_ + t * t * h[0], (1 - t) ** 2 * sh[1] + 2 * (1 - t) * t * cy_ + t * t * h[1]) for t in [i / 24 for i in range(25)]]
        if ink: sam.arm(p, c, pts)
        elif c.get('skin_arms'):   # real skin arms (Dee = the user): outline + skin + forearm tattoos
            sk = c.get('skin', SKIN); p.ln(pts, INK, LW + 16); p.ln(pts, sk, LW + 6)
            if c.get('arm_tat'):
                for j in (15, 17, 19, 21): p.ln([pts[j - 1], pts[j]], (52, 56, 66), 3)
                mid = pts[18]; p.el((mid[0] - 5, mid[1] - 9, mid[0] + 5, mid[1] + 9), None, 2.5, (52, 56, 66))
        elif LEG_FILL:            # style E: cream limbs with an ink outline (read on dark rooms)
            p.ln(pts, INK, LW + 18); p.ln(pts, c.get('skin', SKIN) if LEG_FILL == 'skin' else LEG_FILL, LW + 8)
        else:
            p.ln(pts, INK, LW + 2)
        ang = math.degrees(math.atan2(h[0] - cx_, h[1] - cy_)); sd = 'lr'[sgn > 0]
        hp_ = hand_points(h, ang, -sgn); J.update({'shoulder_' + sd: sh, 'elbow_' + sd: e, 'hand_' + sd: hp_})
        if PROP_HOOK: PROP_HOOK(p, sd, hp_, 'under')
        hand(p, h, ang, hk, flip=-sgn)
        if PROP_HOOK: PROP_HOOK(p, sd, hp_, 'over')
    if not P.get('front'):
        draw_arm(arms[0]); draw_arm(arms[1])
    p.poly([(CX - 62, hipY - 30), (CX + 62, hipY - 30), (CX + 56, hipY + 18), (CX - 56, hipY + 18)], pc, OW)   # pants waist
    if ink: sam.torso(p, c, CX, shY, hipY - 18)
    else: torso(p, c, shY, hipY - 18)
    if c.get('neck_tat'):
        sk = c.get('skin', SKIN); p.poly([(CX - 26, shY - 40), (CX + 30, shY - 40), (CX + 28, shY + 22), (CX - 24, shY + 22)], sk)
        _neck_tattoo(p, CX + 2, shY + 10, 52)
    if P.get('front') and P.get('front') != 'over':
        draw_arm(arms[0]); draw_arm(arms[1])
    ph = P.get('phone') if prop else None
    if ph == 'chest':                   # user 16 Dec: hands hold the phone from below, the phone stays visible on top
        mx = (arms[0][2][0] + arms[1][2][0]) / 2; my = (arms[0][2][1] + arms[1][2][1]) / 2 - 30
        p.poly([(mx - 26, my - 60), (mx + 26, my - 60), (mx + 26, my + 26), (mx - 26, my + 26)], (40, 40, 48), OW * 0.7)
        p.poly([(mx - 19, my - 53), (mx + 19, my - 53), (mx + 19, my + 18), (mx - 19, my + 18)], (255, 105, 180))   # PINK phone (user 16 Dec: blue melted into his blue top)
    # head
    hp = Pen(); draw_head(hp, key, mood, CX + 4, shY - 116, 112)
    hd = hp.im; t = P.get('tilt', 0)                                   # stays at SS size (one resample less, sharper, faster)
    ca, sa = math.cos(math.radians(t)), math.sin(math.radians(t)); pc0 = (CX, shY - 20)
    def rot(x, y): return (pc0[0] + (x - pc0[0]) * ca - (y - pc0[1]) * sa, pc0[1] + (x - pc0[0]) * sa + (y - pc0[1]) * ca)
    hx_, hy_, r_ = CX + 4, shY - 116, 112
    J.update(head=rot(hx_, hy_), head_r=r_, mouth=rot(hx_ + 0.04 * r_, hy_ + 0.52 * r_), eye=rot(hx_ + 4, hy_ + 6),
             ear_l=rot(hx_ - 0.98 * r_, hy_ + 15), ear_r=rot(hx_ + 0.98 * r_, hy_ + 15), neck=(CX, shY - 6),
             torso=(CX - 84, shY - 26, CX + 84, hipY - 4), tilt=t)
    if t: hd = hd.rotate(-t, resample=Image.BICUBIC, center=(CX * SS, (shY - 20) * SS))
    p.im.alpha_composite(hd)
    if P.get('front') == 'over':        # rig.py: a hand at the mouth / ear / eyes is IN FRONT of the face
        draw_arm(arms[0]); draw_arm(arms[1])
    if ph == 'hand':                    # user 16 Dec: ONE hand; the phone stands on the fist, a thumb holds its side
        h = arms[1][2]; sk = c.get('skin', SKIN); bx, by = h[0] - 6, h[1] - 14
        p.poly([(bx - 24, by - 86), (bx + 24, by - 86), (bx + 24, by), (bx - 24, by)], (40, 40, 48), OW * 0.7)
        p.poly([(bx - 17, by - 79), (bx + 17, by - 79), (bx + 17, by - 8), (bx - 17, by - 8)], (255, 105, 180))   # PINK phone (user 16 Dec: blue melted into his blue top)
        p.el((bx - 34, by - 40, bx - 14, by - 14), sk, OW * 0.6)          # thumb
        p.el((bx + 14, by - 30, bx + 32, by - 10), sk, OW * 0.6)          # finger tip on the other side
    if ph == 'up':
        h = arms[1][2]
        p.poly([(h[0] - 26, h[1] - 74), (h[0] + 22, h[1] - 74), (h[0] + 22, h[1] + 4), (h[0] - 26, h[1] + 4)], (40, 40, 48), OW * 0.7)
        p.poly([(h[0] - 19, h[1] - 67), (h[0] + 15, h[1] - 67), (h[0] + 15, h[1] - 4), (h[0] - 19, h[1] - 4)], (255, 105, 180))   # PINK phone (user 16 Dec: blue melted into his blue top)
        hand(p, h, 180, 'relax', flip=-1)
    return (p.out(), J) if joints else p.out()

def sheet(out):
    import ui
    bg = (226, 224, 218); cols, cw, chh = 6, 240, 400
    row1 = [(k, ps, m) for k, ps, m in (('mo', 'wave', 'happy'), ('dee', 'hip', 'smirk'), ('ob', 'cross', 'determined'), ('lu', 'phoneup', 'calm'))]
    row2 = [('mo', ps, m) for ps, m in [('idle', 'idle'), ('phone', 'calm'), ('think', 'think'), ('shock', 'shock'), ('cheer', 'happy'),
                                         ('point', 'smirk'), ('shrug', 'smirk'), ('facepalm', 'tired'), ('sad', 'sad'), ('hips', 'angry'),
                                         ('reach', 'determined'), ('stretch', 'happy'), ('walk', 'idle'), ('run', 'scared'), ('sit', 'idle'), ('sitphone', 'zombie')]]
    moods = ['idle', 'happy', 'calm', 'smirk', 'think', 'determined', 'shock', 'scared', 'sad', 'angry', 'sleep', 'zombie']
    rows2 = math.ceil(len(row2) / cols)
    H = 70 + chh + 70 + rows2 * chh + 70 + 2 * 250 + 20
    sh = Image.new('RGB', (cols * cw, H), bg); d = ImageDraw.Draw(sh)
    def bar(y, txt):
        d.rectangle([0, y, cols * cw, y + 56], fill=(28, 28, 34)); d.text((20, y + 28), txt, font=ui.font('x', 32), fill=(255, 255, 255), anchor='lm')
    bar(0, 'A LINE cast: oval bodies, hands with fingers'); y = 66
    for i, (k, ps, m) in enumerate(row1):
        im = figure(k, ps, m); im.thumbnail((cw + 80, chh - 40), Image.LANCZOS)
        x = int((i + 1) * cols * cw / (len(row1) + 1)) - im.size[0] // 2; sh.paste(im, (x, y + chh - 40 - im.size[1]), im)
        d.text((x + im.size[0] // 2, y + chh - 16), cast.CAST[k]['name'], font=ui.font('b', 28), fill=(60, 60, 70), anchor='mm')
    y += chh; bar(y, 'Poses (elbows and knees bend, arms never stretch)'); y += 66
    for i, (k, ps, m) in enumerate(row2):
        im = figure(k, ps, m); im.thumbnail((cw, chh - 40), Image.LANCZOS)
        x, yy = (i % cols) * cw, y + (i // cols) * chh
        sh.paste(im, (x + (cw - im.size[0]) // 2, yy + chh - 40 - im.size[1]), im)
        d.text((x + cw // 2, yy + chh - 16), ps, font=ui.font('s', 22), fill=(110, 110, 120), anchor='mm')
    y += rows2 * chh; bar(y, 'Faces'); y += 66
    for i, m in enumerate(moods):
        im = head(cast.ORDER[i % 4], m, 70); x, yy = (i % cols) * cw, y + (i // cols) * 250
        sh.paste(im, (x + (cw - im.size[0]) // 2, yy), im); d.text((x + cw // 2, yy + 222), m, font=ui.font('s', 22), fill=(110, 110, 120), anchor='mm')
    sh.save(out); print(out)

def bigsheet(out):
    """EVERY state in one big image: per character all poses (with a fitting mood) + all faces; extras at the end."""
    import ui
    bg = (232, 230, 224); cols, cw, chh, fh = 11, 250, 360, 230
    PM = {'idle': 'idle', 'hip': 'smirk', 'hips': 'angry', 'wave': 'happy', 'phone': 'calm', 'phoneup': 'think', 'think': 'think',
          'cross': 'determined', 'shock': 'shock', 'cheer': 'happy', 'point': 'smirk', 'shrug': 'scared', 'facepalm': 'tired',
          'sad': 'sad', 'walk': 'idle', 'walk2': 'idle', 'run': 'determined', 'sit': 'calm', 'sitphone': 'zombie', 'reach': 'determined',
          'stretch': 'happy'}
    poses, moods = list(POSES), list(FACE)
    prow, frow = math.ceil(len(poses) / cols), math.ceil(len(moods) / cols)
    block = 70 + prow * chh + frow * fh + 30
    ex = [k for k in cast.CAST if k.startswith('x_')]
    H = 110 + 4 * block + 70 + math.ceil(len(ex) / cols) * chh + 20
    sh = Image.new('RGB', (cols * cw, H), bg); d = ImageDraw.Draw(sh)
    d.rectangle([0, 0, cols * cw, 96], fill=(24, 22, 28))
    d.text((30, 48), 'THE CAST - A LINE (cast5.py): every pose + every face', font=ui.font('x', 44), fill=(255, 255, 255), anchor='lm')
    y = 110
    for key in cast.ORDER:
        c = cast.CAST[key]
        d.rectangle([0, y, cols * cw, y + 56], fill=c['col']); d.text((24, y + 28), f"{c['name'].upper()}  -  {c.get('role', '')}", font=ui.font('x', 34), fill=(255, 255, 255), anchor='lm')
        y += 70
        for i, ps in enumerate(poses):
            im = figure(key, ps, PM.get(ps, 'idle')); im.thumbnail((cw + 20, chh - 36), Image.LANCZOS)
            x, yy = (i % cols) * cw, y + (i // cols) * chh
            sh.paste(im, (x + (cw - im.size[0]) // 2, yy + chh - 36 - im.size[1]), im)
            d.text((x + cw // 2, yy + chh - 16), ps, font=ui.font('s', 22), fill=(100, 100, 110), anchor='mm')
        y += prow * chh
        for i, m in enumerate(moods):
            im = head(key, m, 66); x, yy = (i % cols) * cw, y + (i // cols) * fh
            sh.paste(im, (x + (cw - im.size[0]) // 2, yy), im)
            d.text((x + cw // 2, yy + fh - 20), m, font=ui.font('s', 22), fill=(100, 100, 110), anchor='mm')
        y += frow * fh + 30
    d.rectangle([0, y, cols * cw, y + 56], fill=(90, 90, 100)); d.text((24, y + 28), 'EXTRAS (family, boss, crowd - never leads)', font=ui.font('x', 34), fill=(255, 255, 255), anchor='lm')
    y += 70
    for i, k in enumerate(ex):
        im = figure(k, 'idle', 'idle'); im.thumbnail((cw + 20, chh - 36), Image.LANCZOS)
        x, yy = (i % cols) * cw, y + (i // cols) * chh
        sh.paste(im, (x + (cw - im.size[0]) // 2, yy + chh - 36 - im.size[1]), im)
        d.text((x + cw // 2, yy + chh - 16), cast.CAST[k]['name'] or k, font=ui.font('s', 22), fill=(100, 100, 110), anchor='mm')
    sh.save(out, optimize=True); print(out, sh.size)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'all': bigsheet(sys.argv[2]); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == 'sheet': sheet(sys.argv[2])
    else: print(__doc__)
