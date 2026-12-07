import math, sys, os, random, subprocess, wave
from pixel import (Canvas, View, text, text_w, hero, line, pushup, drift, G, CW, CH, SC, FPS, W, H, STARS,
                   BLACK, NAVY, PURPLE, BROWN, LGRAY, WHITE, RED, ORANGE, YELLOW, GREEN, BLUE, LAV, PINK, PEACH)
from habits import slam, dissolve, sunrise, grid
from PIL import Image

G[':'] = ["     ", "  #  ", "  #  ", "     ", "  #  ", "  #  ", "     "]
G['/'] = ["    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "]
G['>'] = [" #   ", "  #  ", "   # ", "    #", "   # ", "  #  ", " #   "]
CREAM = (236, 229, 210); INK = (30, 26, 24); GRAYW = (110, 110, 125)

def lerp(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))

def outline(cv, s, y, sc, c, x=None, oc=BLACK):
    xx = (CW - text_w(s, sc)) // 2 if x is None else x
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)]:
        text(cv, s, y + dy * sc, sc, oc, x=xx + dx * sc, shadow=False)
    text(cv, s, y, sc, c, x=xx, shadow=False)

def sfx_word(cv, s, y, c, t, t0, dur=0.9, sc=3):
    if t0 <= t < t0 + dur:
        r = random.Random(int(t * 30))
        k = t - t0
        outline(cv, s, y + (r.randint(-2, 2) if k < 0.3 else 0), sc + (1 if k < 0.06 else 0), c,
                x=(CW - text_w(s, sc)) // 2 + (r.randint(-2, 2) if k < 0.3 else 0))

# ---------------- environments ----------------
def bedroom(cv, t, light, who='bed'):
    wall = lerp((22, 18, 40), (74, 52, 72), light)
    cv.rect(0, 0, CW - 1, 229, wall)
    cv.rect(0, 230, CW - 1, CH - 1, lerp((30, 22, 20), (60, 40, 30), light))
    # window
    for y in range(70, 131):
        k = (y - 70) / 60
        cv.rect(110, y, 160, y, lerp(lerp((8, 8, 26), (14, 14, 40), k), lerp((255, 150, 90), (255, 220, 120), k), light))
    if light < 0.3:
        for sx, sy, ph in STARS[:12]:
            cv.p(112 + sx % 47, 72 + sy % 56, WHITE if math.sin(t * 3 + ph) > 0 else LAV)
    else:
        for y in range(108, 131):
            for x in range(125, 150):
                if math.hypot(x - 137, y - (128 - light * 14)) < 9:
                    cv.p(x, y, YELLOW)
    cv.rect(108, 68, 162, 69, (90, 70, 60)); cv.rect(108, 131, 162, 132, (90, 70, 60))
    cv.rect(108, 68, 109, 132, (90, 70, 60)); cv.rect(161, 68, 162, 132, (90, 70, 60)); cv.rect(134, 68, 135, 132, (90, 70, 60))
    # bed
    cv.rect(8, 196, 98, 229, (90, 56, 40)); cv.rect(8, 176, 13, 229, (90, 56, 40))
    cv.rect(14, 190, 96, 198, (225, 225, 235))
    cv.rect(16, 184, 36, 192, WHITE)
    # nightstand + clock
    cv.rect(104, 204, 128, 229, (110, 70, 48)); cv.rect(102, 192, 130, 203, (16, 16, 20))
    if who != 'bed' or int(t * 4) % 2 == 0 or light > 0.5:
        text(cv, "6:00", 194, 1, RED if light < 0.5 else GREEN, x=104, shadow=False)
    if who == 'bed':
        cv.rect(20, 178, 30, 186, PEACH); cv.rect(20, 176, 30, 179, (60, 36, 24)); cv.p(23, 182, BLACK); cv.p(27, 182, BLACK)
        cv.rect(30, 186, 96, 198, (41, 90, 160)); cv.rect(30, 186, 96, 187, (70, 120, 190))
    else:
        cv.rect(30, 188, 96, 198, (41, 90, 160))
        hero(View(cv, 60, 229, 3), 60, 229, who if who in ('w1', 'w2') else 'idle')

BLD = []
_r = random.Random(11)
_x = 0
while _x < 600:
    w = _r.randint(16, 34); h = _r.randint(50, 130)
    BLD.append((_x, w, h, [(wx, wy) for wx in range(4, w - 4, 5) for wy in range(5, h - 4, 7) if _r.random() < 0.3]))
    _x += w + _r.randint(2, 6)

def street(cv, t, light, rain=False, run=True):
    for y in range(230):
        k = y / 230
        top = (60, 64, 80) if rain else lerp((20, 18, 50), (90, 60, 110), light)
        bot = (100, 104, 118) if rain else lerp((60, 30, 70), (255, 160, 90), light)
        cv.rect(0, y, CW - 1, y, lerp(top, bot, k))
    off = int(t * (40 if run else 4)) % 600
    for bx, bw, bh, wins in BLD:
        x = bx - off
        if x > CW or x + bw < 0:
            x += 600
            if x > CW or x + bw < 0:
                continue
        col = (40, 42, 56) if rain else lerp((26, 20, 44), (70, 40, 70), light)
        cv.rect(x, 230 - bh, x + bw - 1, 229, col)
        for wx, wy in wins:
            cv.rect(x + wx, 230 - bh + wy, x + wx + 1, 230 - bh + wy + 2, (255, 200, 90) if light < 0.6 or rain else (120, 90, 110))
    cv.rect(0, 230, CW - 1, CH - 1, (36, 34, 40)); cv.rect(0, 230, CW - 1, 231, (90, 90, 100))
    for i in range(0, 220, 30):
        x = (i - int(t * (120 if run else 10))) % 220 - 20
        cv.rect(x, 240, x + 14, 241, (70, 70, 78))
    if rain:
        r = random.Random(int(t * 20))
        for _ in range(90):
            x, y = r.randrange(CW + 40), r.randrange(CH)
            line(cv, x, y, x - 3, y + 7, (150, 170, 210))
    if run:
        hero(View(cv, 80, 229, 3), 80, 229, ['w1', 'idle', 'w2', 'idle'][int(t * 14) % 4])

def desk(cv, t):
    cv.rect(0, 0, CW - 1, 229, (30, 24, 44)); cv.rect(0, 230, CW - 1, CH - 1, (44, 32, 30))
    for y in range(110, 196):
        for x in range(96, 176):
            d = math.hypot(x - 140, y - 150)
            if d < 50 and (x + y) % 2 == 0:
                cv.p(x, y, (70, 58, 50) if d > 30 else (100, 84, 60))
    cv.rect(120, 140, 160, 146, (230, 200, 90)); cv.rect(138, 146, 141, 192, (60, 60, 70))
    hero(View(cv, 56, 229, 3), 56, 229, 'idle', blink=int(t * 8) % 14 == 0)
    cv.rect(10, 192, 170, 198, (120, 76, 50)); cv.rect(14, 198, 18, 229, (90, 56, 40)); cv.rect(162, 198, 166, 229, (90, 56, 40))
    cv.rect(70, 184, 130, 191, WHITE); cv.rect(99, 184, 100, 191, (180, 180, 190))
    for yy in (186, 188):
        cv.rect(74, yy, 95, yy, (170, 170, 180)); cv.rect(104, yy, 126, yy, (170, 170, 180))

def phone(cv, t, who, msg):
    cv.rect(0, 0, CW - 1, CH - 1, (16, 14, 26))
    dx = random.Random(int(t * 30)).randint(-2, 2) if t < 0.7 else 0
    cv.rect(34 + dx, 50, 146 + dx, 226, (60, 60, 70)); cv.rect(38 + dx, 62, 142 + dx, 216, (22, 26, 40))
    cv.rect(80 + dx, 55, 100 + dx, 57, (30, 30, 36))
    text(cv, "6:47 PM", 70, 1, LGRAY, x=69 + dx, shadow=False)
    if t > 0.25:
        cv.rect(44 + dx, 96, 136 + dx, 136, WHITE); cv.rect(44 + dx, 96, 136 + dx, 98, ORANGE)
        text(cv, who, 103, 1, INK, x=49 + dx, shadow=False)
        text(cv, msg, 116, 1, INK, x=49 + dx, shadow=False)

def card_rule(cv, t, n, lines):
    cv.rect(0, 0, CW - 1, CH - 1, (16, 16, 18)); cv.rect(8, 40, 171, 41, LGRAY); cv.rect(8, 225, 171, 226, LGRAY)
    cv.rect(8, 40, 9, 226, LGRAY); cv.rect(170, 40, 171, 226, LGRAY)
    slam(cv, f"RULE {n}", 80, 2, ORANGE, t, 0.05)
    for i, l in enumerate(lines):
        slam(cv, l, 108 + i * 20, 2, WHITE, t, 0.25 + i * 0.12)

def card_info(cv, t, title):
    cv.rect(0, 0, CW - 1, CH - 1, CREAM); cv.rect(8, 40, 171, 41, INK); cv.rect(8, 225, 171, 226, INK)
    cv.rect(8, 40, 9, 226, INK); cv.rect(170, 40, 171, 226, INK)
    text(cv, title, 58, 1, INK, shadow=False)
    for i in range(0, 60, 3):
        cv.rect(60 + i, 212, 60 + i, 218, INK)

def hud(cv, day, streak, will, clock, flash=False):
    cv.rect(5, 5, 174, 37, (10, 10, 16)); cv.rect(5, 5, 174, 5, (60, 60, 90)); cv.rect(5, 37, 174, 37, (60, 60, 90))
    text(cv, "DAY", 9, 1, GRAYW, x=10, shadow=False); text(cv, f"{day:02d}", 19, 2, WHITE, x=10, shadow=False)
    text(cv, "STREAK", 9, 1, GRAYW, x=46, shadow=False)
    text(cv, f"{streak:02d}", 19, 2, RED if flash else ORANGE, x=46, shadow=False)
    text(cv, "WILL", 9, 1, GRAYW, x=96, shadow=False)
    cv.rect(122, 10, 170, 14, (40, 40, 50))
    w = int(48 * will / 100); cv.rect(122, 10, 122 + w, 14, lerp(RED, GREEN, will / 100))
    text(cv, clock, 24, 1, LGRAY, x=96, shadow=False)

# ---------------- captions ----------------
def chunks(words):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= 3 or text_w(' '.join(cur + [w]), 2) > 168):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out

def captions(cv, t, line_, dur, t0=0.08, span=0.85):
    if not line_:
        return
    words = line_.upper().split()
    n = len(words)
    times = [t0 + i * (dur * span - t0) / n for i in range(n)]
    spoken = sum(1 for x in times if t >= x)
    if spoken == 0:
        return
    idx = 0
    for ch in chunks(words):
        if idx + len(ch) >= spoken:
            s = ' '.join(ch)
            x = (CW - text_w(s, 2)) // 2
            pos = 0
            for j, w in enumerate(ch):
                col = WHITE if idx + j < spoken else GRAYW
                outline(cv, w, 240, 2, col, x=x + pos * 12)
                pos += len(w) + 1
            return
        idx += len(ch)

# ---------------- scenes ----------------
# each: (name, dur, voice line, draw(cv,t), hud(t) or None, sfx list [(t, kind)])
def S(name, dur, vo, draw, hudf=None, sfx=()):
    return dict(name=name, dur=dur, vo=vo, draw=draw, hud=hudf, sfx=list(sfx))

def H_(day, streak, will, clock, flash=False):
    return lambda t: (day, streak, will, clock, flash)

def d_alarm1(cv, t):
    bedroom(cv, t, 0.05); sfx_word(cv, "BEEP BEEP", 130, YELLOW, t, 0.1, 1.6)
def d_swore(cv, t):
    bedroom(cv, t, 0.08, who='idle')
def d_title(cv, t):
    bedroom(cv, t, 0.05);
    for y in range(0, CH, 2): cv.rect(0, y, CW - 1, y, BLACK)
    slam(cv, "THE", 78, 2, LGRAY, t, 0.05); slam(cv, "66-DAY", 98, 4, WHITE, t, 0.1); slam(cv, "MISSION", 136, 3, ORANGE, t, 0.35)
def d_easy(cv, t):
    street(cv, t, 0.7)
def d_alarm4(cv, t):
    bedroom(cv, t, 0.05); sfx_word(cv, "BEEP BEEP", 130, RED, t, 0.1, 1.5)
def d_negotiate(cv, t):
    bedroom(cv, t, 0.05)
    if t > 0.3:
        cv.rect(30, 120, 150, 150, WHITE); cv.rect(30, 120, 150, 121, INK)
        for i in range(6): cv.rect(40 + i, 151 + i, 46 - i, 151 + i, WHITE)
        text(cv, "JUST 5 MORE", 126, 1, INK, shadow=False); text(cv, "MINUTES...", 138, 1, INK, shadow=False)
def d_trap(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (60, 6, 16))
    for y in range(0, CH, 3): cv.rect(0, y, CW - 1, y, (40, 0, 10))
    slam(cv, "THE TRAP.", 120, 3, WHITE, t, 0.05)
def d_rule1(cv, t):
    card_rule(cv, t, 1, ["MOTIVATION", "FADES.", "SYSTEMS", "STAY."])
def d_two(cv, t):
    card_info(cv, t, "THE 2-MINUTE RULE")
    secs = max(0, 120 - int(max(0, t - 0.5) * 6))
    text(cv, f"{secs // 60}:{secs % 60:02d}", 90, 5, INK, shadow=False)
    if t > 1.2:
        cv.rect(50, 160, 130, 172, WHITE); cv.rect(50, 160, 130, 160, INK); cv.rect(50, 172, 130, 172, INK)
        cv.rect(89, 160, 90, 172, INK)
        text(cv, "1 PAGE", 185, 2, ORANGE, shadow=False)
def d_buzz(cv, t):
    phone(cv, t, "SAM", "PARTY TONIGHT?"); sfx_word(cv, "BZZT", 160, YELLOW, t, 0.05, 1.0)
def d_read(cv, t):
    desk(cv, t)
def d_rain(cv, t):
    street(cv, t, 0.3, rain=True, run=False)
    cv.rect(0, 0, CW - 1, CH - 1, None) if False else None
def d_zero(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (20, 8, 12))
    text(cv, "STREAK", 80, 3, LGRAY)
    slam(cv, "0", 115, 12, RED, t, 0.15)
    sfx_word(cv, "CRACK", 210, WHITE, t, 0.15, 0.8)
def d_quit(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (24, 24, 32)); cv.rect(0, 200, CW - 1, 200, (70, 70, 90))
    r = random.Random(5)
    for i in range(14):
        x0 = r.randrange(10, 170); y0 = 150 + r.randrange(0, 45)
        x = int(x0 - t * (30 + i * 3))
        if x > -10:
            hero(View(cv, x, y0, 2), x, y0, ['w1', 'w2'][int(t * 8 + i) % 2])
def d_know(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (10, 10, 14))
def d_rule2(cv, t):
    card_rule(cv, t, 2, ["NEVER", "MISS TWICE."])
def d_showup(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (20, 30, 44)); cv.rect(0, 230, CW - 1, 230, LAV)
    pushup(View(cv, 60, 229, 4), 60, 230, int(t * 3) % 2 == 0)
    text(cv, "2:00", 90, 4, WHITE)
def d_thirty(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (14, 14, 30))
    grid(cv, t, min(28, int(t / 0.07)), y0=100)
def d_day66(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (8, 8, 12))
    text(cv, "DAY", 90, 3, LGRAY); slam(cv, "66", 120, 10, YELLOW, t, 0.1)
def d_auto(cv, t):
    bedroom(cv, t, 0.9, who='idle')
    if t > 1.6:
        k = t - 1.6
        outline(cv, "AUTOMATIC", 100 - (2 if k < 0.06 else 0), 3, GREEN)
def d_runs(cv, t):
    street(cv, t, 1.0)

RECAP = [("1", "2-MIN START"), ("2", "SYSTEMS > MOOD"), ("3", "NEVER MISS 2X"), ("4", "TRACK STREAK"), ("5", "66 DAYS")]
def d_recap(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (16, 16, 18))
    text(cv, "RECAP", 50, 3, ORANGE)
    i = min(4, int(max(0, t - 0.7) / 0.95))
    if t >= 0.7:
        k = (t - 0.7) - i * 0.95
        num, s = RECAP[i]
        outline(cv, num, 95 - (3 if k < 0.06 else 0), 8 + (1 if k < 0.06 else 0), YELLOW)
        outline(cv, s, 170, 2, WHITE)
        for j in range(5):
            cv.rect(60 + j * 13, 200, 68 + j * 13, 203, YELLOW if j <= i else (60, 60, 70))
def d_end(cv, t):
    sunrise(cv, min(1, t / 3) * 0.8)
    slam(cv, "DAY 1", 52, 4, WHITE, t, 0.1); slam(cv, "IS TODAY.", 90, 3, YELLOW, t, 0.5)
    if t > 1.4 and int(t * 3) % 2 == 0:
        outline(cv, "> FOLLOW FOR PART 2", 130, 1, WHITE)
    hero(View(cv, 90, 231, 3), 90, 231, 'idle')

SCENES = [
    S('alarm1', 2.4, "Day one. Six A.M.", d_alarm1, H_(1, 0, 100, "06:00 AM"), [(0.1, 'beep')]),
    S('swore', 2.6, "You swore this time would be different.", d_swore, H_(1, 0, 100, "06:01 AM")),
    S('title', 2.6, "Sixty-six days. That's the mission.", d_title, None, [(0.1, 'stamp'), (0.35, 'stamp')]),
    S('easy', 2.6, "Day one is easy. Motivation is full.", d_easy, H_(1, 1, 100, "06:20 AM")),
    S('alarm4', 2.4, "Day four. The alarm screams.", d_alarm4, H_(4, 3, 40, "06:00 AM"), [(0.1, 'beep')]),
    S('negotiate', 2.6, "And your brain starts negotiating.", d_negotiate, H_(4, 3, 30, "06:02 AM"), [(0.3, 'pop')]),
    S('trap', 1.8, "That's the trap.", d_trap, None, [(0.05, 'stamp')]),
    S('rule1', 3.0, "Motivation fades. Systems stay.", d_rule1, None, [(0.05, 'stamp')]),
    S('two', 3.0, "So you shrink it. Two minutes. One page.", d_two, None, [(1.2, 'pop')]),
    S('buzz', 2.2, "Day nine. Your phone buzzes.", d_buzz, H_(9, 8, 55, "06:47 PM"), [(0.05, 'buzz')]),
    S('read', 2.8, "You read the page first. Then you go.", d_read, H_(9, 9, 60, "06:49 PM")),
    S('rain', 2.8, "Day twelve. Rain. You skip.", d_rain, lambda t: (12, 11 if t < 1.9 else 0, 25, "06:00 AM", t >= 1.9), [(1.9, 'crack')]),
    S('zero', 1.8, "Streak: zero.", d_zero, None, [(0.15, 'crack')]),
    S('quit', 2.6, "This is where most people quit.", d_quit, None),
    S('know', 1.6, "But you know the rule.", d_know, None),
    S('rule2', 2.0, "Never miss twice.", d_rule2, None, [(0.05, 'stamp')]),
    S('showup', 3.0, "Day thirteen. You show up. Two minutes. That's it.", d_showup, H_(13, 1, 45, "06:00 AM")),
    S('thirty', 2.6, "Day thirty. You stop counting.", d_thirty, None, [(0.0, 'ticks')]),
    S('day66', 1.8, "Day sixty-six.", d_day66, None, [(0.1, 'stamp')]),
    S('auto', 3.2, "Six A.M. No alarm. You're already up.", d_auto, H_(66, 66, 100, "05:58 AM"), [(1.6, 'win')]),
    S('runs', 2.0, "The habit runs you now.", d_runs, H_(66, 66, 100, "06:10 AM")),
    S('recap', 5.6, "Recap. Start with two minutes. Systems over mood. Never miss twice. Track the streak. Sixty-six days.", d_recap, None,
      [(0.7 + i * 0.95, 'pop') for i in range(5)]),
    S('end', 3.0, "Your day one is today. Follow for part two.", d_end, None),
]

def starts():
    s, out = 0.0, {}
    for sc in SCENES:
        out[sc['name']] = s; s += sc['dur']
    return out

def frame(sc, t):
    cv = Canvas()
    sc['draw'](cv, t)
    if sc['hud']:
        hud(cv, *sc['hud'](t))
    if sc['name'] != 'recap':
        captions(cv, t, sc['vo'], sc['dur'])
    if sc['name'] != 'alarm1':
        dissolve(cv, t, 0.14)
    return cv.im.resize((W, H), Image.NEAREST)

# ---------------- audio ----------------
SR = 44100
def build_audio(total):
    import numpy as np
    N = int(total * SR); mus = np.zeros(N); sfx = np.zeros(N)
    rng = np.random.default_rng(9)
    def mf(m): return 440 * 2 ** ((m - 69) / 12)
    def sq(f, dur, duty=0.25):
        tt = np.arange(int(dur * SR)) / SR; return np.where((tt * f) % 1 < duty, 1.0, -1.0)
    def tri(f, dur):
        tt = np.arange(int(dur * SR)) / SR; return 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
    def env(n, rel=0.1):
        e = np.exp(-np.arange(n) / (SR * rel)); a = min(n, 150); e[:a] *= np.linspace(0, 1, a); return e
    def add(buf, t0, sig, g):
        i = int(t0 * SR)
        if i >= len(buf) or i < 0: return
        j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
    def noise(dur, rel):
        n = int(dur * SR); return rng.uniform(-1, 1, n) * env(n, rel)
    st = starts()
    bright_from = st['auto']; recap_from = st['recap']
    tense = [[57, 60, 64], [57, 60, 64], [53, 57, 60], [52, 56, 59]]   # Am Am F E
    bright = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
    bpm = 112; beat = 60 / bpm; six = beat / 4
    t, step = 0.0, 0
    end = total - 1.3
    while t < end:
        br = t >= bright_from
        bar = int(t / (beat * 4)); ch = (bright if br else tense)[bar % 4]
        quiet = st['know'] <= t < st['rule2'] or st['zero'] <= t < st['quit']
        if not quiet:
            pat = [0, 1, 2, 1] if not br else [0, 1, 2, 3]
            notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
            add(mus, t, sq(mf(notes[pat[step % 4]]), six * 0.9) * env(int(six * 0.9 * SR), 0.05), 0.045)
        if step % 2 == 0:
            add(mus, t, tri(mf(ch[0] - 12), six * 1.8) * env(int(six * 1.8 * SR), 0.2), 0.25 if not quiet else 0.12)
        if step % 4 == 0 and not quiet:
            n = int(0.12 * SR); tt = np.arange(n) / SR
            add(mus, t, np.sin(2 * np.pi * (120 * np.exp(-tt * 28) + 42) * tt) * np.exp(-tt * 16), 0.45)
        if step % 8 == 4 and not quiet:
            add(mus, t, noise(0.12, 0.04), 0.13)
        if (step % 2 == 1 or (t >= recap_from)) and not quiet:
            add(mus, t, noise(0.025, 0.005), 0.05)
        t += six; step += 1
    for m in [60, 64, 67, 72]:
        add(mus, end, sq(mf(m), 1.2) * env(int(1.2 * SR), 0.45), 0.045)
    add(mus, end, tri(mf(48), 1.2) * env(int(1.2 * SR), 0.5), 0.26)
    for sc in SCENES:
        s = st[sc['name']]
        if sc['name'] != 'alarm1':
            n = int(0.14 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n))
            add(sfx, s, np.convolve(w, np.ones(6) / 6, 'same'), 0.06)
        for t0, kind in sc['sfx']:
            a = s + t0
            if kind == 'beep':
                for i in range(6):
                    add(sfx, a + i * 0.25, sq(1050, 0.12, 0.5), 0.07)
            elif kind == 'stamp':
                n = int(0.3 * SR); tt = np.arange(n) / SR
                add(sfx, a, np.sin(2 * np.pi * (85 * np.exp(-tt * 10) + 34) * tt) * np.exp(-tt * 9), 0.45)
                add(sfx, a, noise(0.07, 0.02), 0.08)
            elif kind == 'buzz':
                for i in range(2):
                    add(sfx, a + i * 0.35, sq(140, 0.25, 0.5) * env(int(0.25 * SR), 0.2), 0.12)
            elif kind == 'crack':
                add(sfx, a, noise(0.35, 0.08), 0.3)
                n = int(0.3 * SR); tt = np.arange(n) / SR
                add(sfx, a, np.sin(2 * np.pi * (60 * np.exp(-tt * 6) + 30) * tt) * np.exp(-tt * 8), 0.4)
            elif kind == 'pop':
                add(sfx, a, sq(mf(84), 0.05, 0.5) * env(int(0.05 * SR), 0.03), 0.08)
            elif kind == 'ticks':
                for i in range(28):
                    add(sfx, a + i * 0.07, sq(mf(76 + (i % 4) * 2), 0.025, 0.5) * env(int(0.025 * SR), 0.012), 0.045)
            elif kind == 'win':
                add(sfx, a, np.concatenate([sq(mf(m), 0.08, 0.5) for m in [72, 76, 79, 84, 88]]), 0.07)
    mix = mus + sfx
    f = int(0.3 * SR); mix[-f:] *= np.linspace(1, 0, f)
    mix = np.tanh(mix * 1.2) * 0.85
    with wave.open('story_audio.wav', 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    mode = sys.argv[1]; st = starts(); total = sum(s['dur'] for s in SCENES)
    byname = {s['name']: s for s in SCENES}
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@'); frame(byname[n], float(tt)).save(f'sst_{n}_{tt}.png')
    elif mode == 'scene':
        sc = byname[sys.argv[2]]
        tmp = f'tmp_s_{sc["name"]}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        for f in range(int(round(sc['dur'] * FPS))):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'sscene_{sc["name"]}.mp4')
        else: sys.exit(1)
    elif mode == 'audio':
        build_audio(total)
    elif mode == 'total':
        print(round(total, 2)); [print(f"[{int(st[s['name']]//60)}:{st[s['name']]%60:04.1f}]  {s['vo']}") for s in SCENES]
