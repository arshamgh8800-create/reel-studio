import math, sys, os, random, subprocess, wave, struct
from PIL import Image

CW, CH, SC, FPS = 180, 320, 6, 30
W, H = CW * SC, CH * SC

# palette
BLACK = (0, 0, 0); NAVY = (29, 43, 83); PURPLE = (126, 37, 83); DGREEN = (0, 135, 81)
BROWN = (171, 82, 54); DGRAY = (95, 87, 79); LGRAY = (194, 195, 199); WHITE = (255, 241, 232)
RED = (255, 0, 77); ORANGE = (255, 163, 0); YELLOW = (255, 236, 39); GREEN = (0, 228, 54)
BLUE = (41, 173, 255); LAV = (131, 118, 156); PINK = (255, 119, 168); PEACH = (255, 204, 170)
NIGHT = (14, 14, 30); BLDG = (34, 30, 58)

G = {
'A':[" ### ","#   #","#   #","#####","#   #","#   #","#   #"],
'B':["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
'C':[" ### ","#   #","#    ","#    ","#    ","#   #"," ### "],
'D':["#### ","#   #","#   #","#   #","#   #","#   #","#### "],
'E':["#####","#    ","#    ","#### ","#    ","#    ","#####"],
'F':["#####","#    ","#    ","#### ","#    ","#    ","#    "],
'G':[" ### ","#   #","#    ","# ###","#   #","#   #"," ####"],
'H':["#   #","#   #","#   #","#####","#   #","#   #","#   #"],
'I':[" ### ","  #  ","  #  ","  #  ","  #  ","  #  "," ### "],
'J':["  ###","   # ","   # ","   # ","   # ","#  # "," ##  "],
'K':["#   #","#  # ","# #  ","##   ","# #  ","#  # ","#   #"],
'L':["#    ","#    ","#    ","#    ","#    ","#    ","#####"],
'M':["#   #","## ##","# # #","# # #","#   #","#   #","#   #"],
'N':["#   #","##  #","# # #","#  ##","#   #","#   #","#   #"],
'O':[" ### ","#   #","#   #","#   #","#   #","#   #"," ### "],
'P':["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
'Q':[" ### ","#   #","#   #","#   #","# # #","#  # "," ## #"],
'R':["#### ","#   #","#   #","#### ","# #  ","#  # ","#   #"],
'S':[" ####","#    ","#    "," ### ","    #","    #","#### "],
'T':["#####","  #  ","  #  ","  #  ","  #  ","  #  ","  #  "],
'U':["#   #","#   #","#   #","#   #","#   #","#   #"," ### "],
'V':["#   #","#   #","#   #","#   #","#   #"," # # ","  #  "],
'W':["#   #","#   #","#   #","# # #","# # #","# # #"," # # "],
'X':["#   #","#   #"," # # ","  #  "," # # ","#   #","#   #"],
'Y':["#   #","#   #"," # # ","  #  ","  #  ","  #  ","  #  "],
'Z':["#####","    #","   # ","  #  "," #   ","#    ","#####"],
'0':[" ### ","#   #","#  ##","# # #","##  #","#   #"," ### "],
'1':["  #  "," ##  ","  #  ","  #  ","  #  ","  #  "," ### "],
'2':[" ### ","#   #","    #","   # ","  #  "," #   ","#####"],
'3':["#### ","    #","    #"," ### ","    #","    #","#### "],
'4':["   # ","  ## "," # # ","#  # ","#####","   # ","   # "],
'5':["#####","#    ","#### ","    #","    #","#   #"," ### "],
'6':[" ### ","#    ","#    ","#### ","#   #","#   #"," ### "],
'7':["#####","    #","   # ","  #  "," #   "," #   "," #   "],
'8':[" ### ","#   #","#   #"," ### ","#   #","#   #"," ### "],
'9':[" ### ","#   #","#   #"," ####","    #","    #"," ### "],
'.':["     ","     ","     ","     ","     ","     ","  #  "],
',':["     ","     ","     ","     ","     ","  #  "," #   "],
"'":["  #  ","  #  ","     ","     ","     ","     ","     "],
'!':["  #  ","  #  ","  #  ","  #  ","  #  ","     ","  #  "],
'?':[" ### ","#   #","    #","   # ","  #  ","     ","  #  "],
'%':["##   ","##  #","   # ","  #  "," #   ","#  ##","   ##"],
'-':["     ","     ","     "," ### ","     ","     ","     "],
'>':[" #   ","  #  ","   # ","    #","   # ","  #  "," #   "],
' ':["     "]*7,
}

class Canvas:
    def __init__(self, bg=BLACK):
        self.im = Image.new('RGB', (CW, CH), bg)
        self.px = self.im.load()
    def p(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < CW and 0 <= y < CH:
            self.px[x, y] = c
    def rect(self, x0, y0, x1, y1, c):  # inclusive
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.p(x, y, c)
    def get(self, x, y):
        return self.px[x, y]

class View:
    """draws on cv, magnified sc times around anchor (ox, oy)"""
    def __init__(self, cv, ox, oy, sc):
        self.cv, self.ox, self.oy, self.sc = cv, ox, oy, sc
    def p(self, x, y, c):
        X = self.ox + (round(x) - self.ox) * self.sc
        Y = self.oy + (round(y) - self.oy) * self.sc
        self.cv.rect(X, Y, X + self.sc - 1, Y + self.sc - 1, c)
    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.p(x, y, c)

def text_w(s, sc):
    return len(s) * 6 * sc - sc

def text(cv, s, y, sc, c, x=None, shadow=True):
    if x is None:
        x = (CW - text_w(s, sc)) // 2
    for i, ch in enumerate(s):
        g = G.get(ch, G[' '])
        for gy, row in enumerate(g):
            for gx, v in enumerate(row):
                if v == '#':
                    bx, by = x + (i * 6 + gx) * sc, y + gy * sc
                    if shadow:
                        cv.rect(bx + sc, by + sc, bx + 2 * sc - 1, by + 2 * sc - 1, BLACK)
                    cv.rect(bx, by, bx + sc - 1, by + sc - 1, c)

# typewriter specs per scene: (t0, string, y, scale, color, cps)
def n_chars(t, t0, s, cps):
    return max(0, min(len(s), int((t - t0) * cps)))

def typed(cv, t, spec):
    for t0, s, y, sc, c, cps in spec:
        n = n_chars(t, t0, s, cps)
        if n > 0:
            x = (CW - text_w(s, sc)) // 2
            text(cv, s[:n], y, sc, c, x=x)
            if n < len(s) and int(t * 6) % 2 == 0:
                cx = x + n * 6 * sc
                cv.rect(cx, y, cx + 5 * sc - 1, y + 7 * sc - 1, c)

# ---------- sprites ----------
SPR = {
 'h': (60, 36, 24), 's': PEACH, 'k': BLACK, 'o': ORANGE, 'd': NAVY, 'w': WHITE,
}
HEAD = ["..hhh..", ".hhhhh.", ".sksks.", ".sssss."]
BODY = ["..ooo..", ".ooooo.", "o.ooo.o", "..ddd.."]
LEGS = {
 'idle': ["..d.d..", ".ww.ww."],
 'w1':   [".d...d.", "ww...ww"],
 'w2':   ["...d...", "..ww..."],
}
def hero(cv, x, y, frame='idle', blink=False):
    """x,y = feet bottom-center."""
    rows = HEAD[:] + BODY + LEGS[frame]
    if blink:
        rows[2] = ".sssss."
    top = y - len(rows) + 1
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != '.':
                cv.p(x - 3 + c, top + r, SPR[ch])

def line(cv, x0, y0, x1, y1, c):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        k = i / max(1, n)
        cv.p(round(x0 + (x1 - x0) * k), round(y0 + (y1 - y0) * k), c)

def pushup(cv, x, y, up):
    """x = feet x, y = ground row."""
    sh = 3 if up else 1
    sx = x + 11
    line(cv, x, y - 1, sx, y - 1 - sh, NAVY)
    line(cv, x + 5, y - 2 - sh // 2, sx, y - 2 - sh, ORANGE)
    line(cv, x + 5, y - 1 - sh // 2, sx, y - 1 - sh, ORANGE)
    line(cv, sx, y - 1 - sh, sx, y - 1, PEACH)
    hx, hy = sx + 1, y - 4 - sh
    cv.rect(hx, hy, hx + 2, hy + 2, PEACH)
    cv.rect(hx, hy, hx + 2, hy, (60, 36, 24))
    cv.p(x, y - 1, WHITE)

# ---------- backgrounds ----------
rnd = random.Random(7)
STARS = [(rnd.randrange(CW), rnd.randrange(0, 200), rnd.random() * 6) for _ in range(70)]
BUILD = []
x = -4
while x < CW:
    w = rnd.randint(14, 30); h = rnd.randint(40, 120)
    wins = [(wx, wy) for wx in range(x + 3, x + w - 3, 4) for wy in range(300 - h + 4, 296, 6) if rnd.random() < 0.28]
    BUILD.append((x, w, h, wins)); x += w + rnd.randint(0, 3)

def night(cv, gt):
    for y in range(CH):
        k = y / CH
        c = tuple(int(a + (b - a) * k) for a, b in zip(NIGHT, (40, 26, 60)))
        cv.rect(0, y, CW - 1, y, c)
    for sx, sy, ph in STARS:
        v = math.sin(gt * 2 + ph)
        if v > -0.3:
            cv.p(sx, sy, WHITE if v > 0.6 else LAV)
    for bx, bw, bh, wins in BUILD:
        cv.rect(bx, 300 - bh, bx + bw - 1, CH - 1, BLDG)
        for wx, wy in wins:
            cv.rect(wx, wy, wx + 1, wy + 2, (255, 200, 80))

PART = [(rnd.randrange(CW), rnd.randrange(CH), rnd.uniform(4, 14), rnd.choice([PURPLE, LAV, NAVY])) for _ in range(40)]
def drift(cv, gt, base=(18, 14, 32)):
    cv.rect(0, 0, CW - 1, CH - 1, base)
    for px_, py, sp, c in PART:
        cv.p(px_, (py - gt * sp) % CH, c)

def dither_dark(cv, cx, cy, r):
    """darken outside radius r with a 2-step pixel dither"""
    for y in range(CH):
        for x in range(CW):
            d = math.hypot(x - cx, (y - cy) * 0.8)
            if d > r + 10:
                cv.px[x, y] = BLACK
            elif d > r and (x + y) % 2 == 0:
                cv.px[x, y] = BLACK

# ---------- scenes ----------
S1_SPEC = [(0.3, "NOBODY'S", 46, 2, WHITE, 16), (0.9, "COMING TO", 64, 2, WHITE, 16), (1.6, "SAVE YOU.", 82, 2, YELLOW, 16),
           (3.0, "NOT MOTIVATION.", 112, 1, LGRAY, 22), (4.4, "NOT A PERFECT MONDAY.", 126, 1, LGRAY, 22)]
def s1(cv, t, gt):
    night(cv, gt)
    cv.rect(0, 250, CW - 1, CH - 1, (20, 16, 34))
    cv.rect(0, 250, CW - 1, 250, LAV)
    hero(View(cv, 90, 249, 3), 90, 249, 'idle', blink=(int(t * 10) % 30 == 0))
    typed(cv, t, S1_SPEC)

S2_SPEC = [(0.2, "HERE'S THE THING.", 40, 1, LGRAY, 22), (1.3, "YOU DON'T NEED", 60, 1, WHITE, 22), (2.0, "A HUGE CHANGE.", 72, 1, WHITE, 22)]
S2_WORDS = [(4.6, "EVERY."), (5.2, "SINGLE."), (5.8, "DAY.")]
def s2(cv, t, gt):
    drift(cv, gt)
    typed(cv, t, S2_SPEC)
    if t >= 3.4:
        k = min(1, (t - 3.4) / 0.35)
        bounce = int(-14 * math.sin(k * math.pi)) if k < 1 else 0
        text(cv, "1%", 112 + bounce, 8, GREEN)
        if k >= 1 and int(t * 4) % 2 == 0:
            for a in range(8):
                ang = a * math.pi / 4 + t
                cv.p(90 + math.cos(ang) * 62, 140 + math.sin(ang) * 40, YELLOW)
    for i, (t0, w) in enumerate(S2_WORDS):
        if t >= t0:
            text(cv, w, 196 + i * 16, 2, YELLOW if i == 2 else WHITE)

def growth(cv, t, gt, better):
    drift(cv, gt, (10, 18, 22) if better else (24, 10, 16))
    col = GREEN if better else RED
    text(cv, "1% BETTER EVERY DAY" if better else "1% WORSE EVERY DAY", 28, 1, col)
    x0, x1, ytop, ybot = 18, 162, 108, 236
    for gx in range(x0, x1 + 1, 18):
        for gy in range(ytop, ybot + 1, 3):
            cv.p(gx, gy, (40, 40, 56))
    cv.rect(x0, ybot, x1, ybot, LAV)
    k = min(1, max(0, (t - 1.0) / 6.0))
    k = k * k * (3 - 2 * k)
    n = int(365 * k)
    rate = 1.01 if better else 0.99
    vmax = 1.01 ** 365
    def yv(v):
        return ybot - (v - 1) / (vmax - 1) * (ybot - ytop) if better else ybot - v * (ybot - ytop)
    last = None
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / 365
        yy = yv(rate ** i)
        if last:
            line(cv, last[0], last[1], xx, yy, col)
        last = (xx, yy)
    v = rate ** n
    text(cv, f"DAY {n:03d}", 44, 1, LGRAY)
    text(cv, f"X{v:.1f}" if better else f"X{v:.2f}", 60, 4, col)
    if last:
        frame = ['w1', 'idle', 'w2', 'idle'][int(t * 8) % 4] if 0 < k < 1 else 'idle'
        hx, hy = round(last[0]), int(last[1]) - 1
        hero(View(cv, hx, hy, 2), hx, hy, frame)
    return k

S3_FINAL = [(8.0, "ALMOST 38X BETTER.", 120, 1, YELLOW, 20)]
def s3(cv, t, gt):
    growth(cv, t, gt, True)
    if t >= 8.0:
        cv.rect(30, 116, 150, 132, BLACK)
    typed(cv, t, S3_FINAL)

S4_FINAL = [(6.2, "BASICALLY ZERO.", 150, 1, WHITE, 20)]
def s4(cv, t, gt):
    growth(cv, t, gt, False)
    if t >= 6.2:
        cv.rect(36, 146, 144, 162, BLACK)
    typed(cv, t, S4_FINAL)

S5_SPEC = [(0.2, "QUIT WAITING", 34, 2, WHITE, 18), (0.9, "TO FEEL READY.", 52, 2, WHITE, 18)]
S5_LIST = [(3.0, 3.8, "READ 1 PAGE"), (4.6, 5.4, "10 PUSH-UPS"), (6.4, 7.6, "SHOW UP ANYWAY")]
def s5(cv, t, gt):
    drift(cv, gt)
    typed(cv, t, S5_SPEC)
    for i, (ta, tc, s) in enumerate(S5_LIST):
        if t < ta:
            continue
        y = 96 + i * 22
        bx = 34
        cv.rect(bx, y, bx + 8, y + 8, LGRAY); cv.rect(bx + 1, y + 1, bx + 7, y + 7, (18, 14, 32))
        if t >= tc:
            for (a, b) in [(2, 4), (3, 5), (4, 6), (5, 5), (6, 4), (7, 3), (8, 2)]:
                cv.p(bx + a, y + b, GREEN); cv.p(bx + a, y + b + 1, GREEN)
        text(cv, s, y + 1, 1, GREEN if t >= tc else WHITE, x=bx + 14)
    cv.rect(0, 232, CW - 1, 232, LAV)
    pushup(View(cv, 64, 231, 3), 64, 232, int(t * 2.4) % 2 == 0)

STEPS = 26
def step_xy(i):
    return 16 + i * 5.4, 244 - i * 6

S6_A = [(0.2, "SMALL STEPS DON'T", 26, 1, WHITE, 20), (1.1, "LOOK LIKE MUCH...", 38, 1, WHITE, 20)]
S6_B = [(4.0, "UNTIL YOU", 22, 2, YELLOW, 16), (4.7, "LOOK BACK.", 40, 2, YELLOW, 16)]
def s6(cv, t, gt):
    drift(cv, gt, (16, 12, 28))
    for i in range(STEPS):
        x, y = step_xy(i)
        cv.rect(x, y, x + 9, y + 3, LAV if i < STEPS - 1 else YELLOW)
        cv.rect(x, y + 4, x + 9, 250, (44, 36, 70))
        if i % 5 == 0 and i < STEPS - 1:
            cv.p(x + 4, y - 2, WHITE)
    tx, ty = step_xy(STEPS - 1)
    hero(View(cv, int(tx + 5), int(ty) - 1, 2), int(tx + 5), int(ty) - 1, 'idle')
    r = 26 if t < 4.0 else 26 + (t - 4.0) / 1.2 * 260
    dither_dark(cv, tx + 5, ty - 4, r)
    if t >= 5.4:
        bx, by = step_xy(0)
        text(cv, "DAY 1", int(by) + 8, 1, LGRAY, x=int(bx))
        text(cv, "DAY 365", int(ty) - 2, 1, YELLOW, x=int(tx) - 46)
    if t < 3.8:
        typed(cv, t, S6_A)
    else:
        typed(cv, t, S6_B)

S7_SPEC = [(0.2, "START", 52, 4, WHITE, 10), (0.8, "TODAY.", 90, 4, YELLOW, 10)]
def s7(cv, t, gt):
    bands = [NAVY, (60, 40, 90), PURPLE, (190, 60, 110), PINK, ORANGE]
    for y in range(CH):
        k = min(len(bands) - 1, int(y / 230 * len(bands)))
        cv.rect(0, y, CW - 1, y, bands[k])
    sun_y = 232 - min(1, t / 4) * 22
    for y in range(int(sun_y - 30), 232):
        for x in range(60, 121):
            if math.hypot(x - 90, y - sun_y) <= 28:
                cv.p(x, y, YELLOW)
    cv.rect(0, 232, CW - 1, CH - 1, BLACK)
    typed(cv, t, S7_SPEC)
    if t >= 2.6 and int(t * 2.5) % 2 == 0:
        text(cv, "> FOLLOW FOR MORE", 150, 1, WHITE)
    hx = int(20 + min(1, t / 6) * 70)
    hero(View(cv, hx, 231, 3), hx, 231, ['w1', 'idle', 'w2', 'idle'][int(t * 8) % 4] if t < 6 else 'idle')

SCENES = [('p1', s1, 7.0), ('p2', s2, 7.0), ('p3', s3, 11.0), ('p4', s4, 9.0),
          ('p5', s5, 11.0), ('p6', s6, 8.0), ('p7', s7, 7.0)]
SPECS = {'p1': S1_SPEC, 'p2': S2_SPEC, 'p3': S3_FINAL, 'p4': S4_FINAL, 'p5': S5_SPEC, 'p6': S6_A + S6_B, 'p7': S7_SPEC}

def starts():
    s, out = 0.0, {}
    for n, fn, d in SCENES:
        out[n] = s; s += d
    return out

def frame(name, fn, t, gt):
    cv = Canvas()
    fn(cv, t, gt)
    return cv.im.resize((W, H), Image.NEAREST)

# ---------- audio ----------
SR = 44100
def build_audio(total):
    import numpy as np
    N = int(total * SR)
    mus = np.zeros(N); sfx = np.zeros(N)
    def mf(m): return 440 * 2 ** ((m - 69) / 12)
    def sq(f, dur, duty=0.25):
        tt = np.arange(int(dur * SR)) / SR
        return np.where((tt * f) % 1 < duty, 1.0, -1.0)
    def tri(f, dur):
        tt = np.arange(int(dur * SR)) / SR
        return 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
    def env(n, a=0.004, rel=None):
        e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
        e *= np.exp(-np.arange(n) / (SR * (rel or 0.12)))
        return e
    def add(buf, t0, sig, g):
        i = int(t0 * SR)
        if i >= len(buf): return
        j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
    bpm = 96; beat = 60 / bpm; six = beat / 4
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    st = starts()
    t = 0.0; step = 0
    while t < total - 1.6:
        bar = int(t / (beat * 4)); ch = chords[bar % 4]
        sec4 = st['p4'] <= t < st['p5']
        intro = t < st['p2']
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
        if not sec4:
            n = arp[step % 4]
            add(mus, t, sq(mf(n), six * 0.95, 0.25) * env(int(six * 0.95 * SR), rel=0.07), 0.05 if intro else 0.07)
        if not intro and step % 2 == 0:
            b = ch[0] - 12
            add(mus, t, tri(mf(b), six * 1.9) * env(int(six * 1.9 * SR), rel=0.25), 0.22 if not sec4 else 0.16)
        if not intro and not sec4:
            if step % 8 == 0:
                n = int(0.12 * SR); tt = np.arange(n) / SR
                add(mus, t, np.sin(2 * np.pi * (110 * np.exp(-tt * 25) + 40) * tt) * np.exp(-tt * 18), 0.45)
            if step % 4 == 2:
                n = int(0.03 * SR)
                add(mus, t, np.random.uniform(-1, 1, n) * np.exp(-np.arange(n) / (SR * 0.008)), 0.08)
        if sec4 and step % 16 == 0:
            add(mus, t, sq(mf(ch[0] + 12), beat * 2, 0.5) * env(int(beat * 2 * SR), rel=0.8), 0.035)
        t += six; step += 1
    # ending chord
    te = total - 1.6
    for m in [57, 60, 64, 69]:
        add(mus, te, sq(mf(m), 1.5, 0.25) * env(int(1.5 * SR), rel=0.5), 0.04)
    add(mus, te, tri(mf(45), 1.5) * env(int(1.5 * SR), rel=0.6), 0.25)
    # sfx: typing blips
    for name, spec in SPECS.items():
        for t0, s, y, sc, c, cps in spec:
            for i, ch in enumerate(s):
                if ch != ' ':
                    tb = st[name] + t0 + i / cps
                    add(sfx, tb, sq(1500 if sc == 1 else 900, 0.018, 0.5) * env(int(0.018 * SR), rel=0.01), 0.05)
    # 1% pop + word pops
    add(sfx, st['p2'] + 3.4, np.concatenate([sq(mf(m), 0.06, 0.5) for m in [72, 76, 79, 84]]), 0.08)
    for t0, _ in S2_WORDS:
        add(sfx, st['p2'] + t0, sq(mf(79), 0.08, 0.5) * env(int(0.08 * SR), rel=0.04), 0.09)
    # counters
    for name, sem in [('p3', 1), ('p4', -1)]:
        for i in range(60):
            k = i / 60
            add(sfx, st[name] + 1.0 + 6.0 * k, sq(mf(72 + sem * int(k * 12)), 0.02, 0.5) * env(int(0.02 * SR), rel=0.01), 0.03)
    # fail slide
    n = int(0.7 * SR); tt = np.arange(n) / SR
    add(sfx, st['p4'] + 6.2, np.where((np.cumsum(600 * np.exp(-tt * 2.5)) / SR) % 1 < 0.5, 1, -1) * np.exp(-tt * 2), 0.07)
    # win jingle
    add(sfx, st['p3'] + 8.0, np.concatenate([sq(mf(m), 0.09, 0.5) for m in [72, 76, 79, 84, 88]]), 0.07)
    # checks
    for ta, tc, s in S5_LIST:
        add(sfx, st['p5'] + tc, np.concatenate([sq(mf(84), 0.06, 0.5), sq(mf(91), 0.12, 0.5)]) * env(int(0.18 * SR), rel=0.1), 0.09)
    # reveal shimmer
    for i, m in enumerate([69, 72, 76, 81, 84, 88]):
        add(sfx, st['p6'] + 4.0 + i * 0.12, sq(mf(m), 0.15, 0.25) * env(int(0.15 * SR), rel=0.1), 0.05)
    mix = mus + sfx
    fade = int(0.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.2) * 0.85
    data = (mix * 32767).astype(np.int16)
    with wave.open('pixel_audio.wav', 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(data.tobytes())

if __name__ == '__main__':
    mode = sys.argv[1]; st = starts()
    total = sum(d for _, _, d in SCENES)
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@')
            for name, fn, d in SCENES:
                if name == n:
                    frame(name, fn, float(tt), st[name] + float(tt)).save(f'pst_{n}_{tt}.png')
    elif mode == 'scene':
        for name, fn, d in SCENES:
            if name != sys.argv[2]: continue
            tmp = f'tmp_{name}.mp4'
            p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                  '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast',
                                  '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
            for f in range(int(round(d * FPS))):
                p.stdin.write(frame(name, fn, f / FPS, st[name] + f / FPS).tobytes())
            p.stdin.close()
            if p.wait() == 0: os.rename(tmp, f'pscene_{name}.mp4')
            else: sys.exit(1)
    elif mode == 'audio':
        build_audio(total)
