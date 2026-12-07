import math, sys, os, random, subprocess, wave
from pixel import (Canvas, View, text, text_w, typed, hero, line, pushup, drift, night, G, CW, CH, SC, FPS, W, H,
                   BLACK, NAVY, PURPLE, DGREEN, BROWN, DGRAY, LGRAY, WHITE, RED, ORANGE, YELLOW, GREEN, BLUE, LAV, PINK, PEACH)
from PIL import Image

G[':'] = ["     ", "  #  ", "  #  ", "     ", "  #  ", "  #  ", "     "]
COFFEE = (120, 70, 40)

def slam(cv, s, y, sc, c, t, t0, x=None):
    if t < t0:
        return
    k = t - t0
    s_now = sc + 1 if k < 0.07 else sc
    dx = dy = 0
    if k < 0.22:
        r = random.Random(int(t * 1000))
        dx, dy = r.randint(-2, 2), r.randint(-2, 2)
    yy = y - (7 * (s_now - sc)) // 2
    xx = (CW - text_w(s, s_now)) // 2 if x is None else x
    text(cv, s, yy + dy, s_now, c, x=xx + dx)

def dissolve(cv, t, dur=0.18):
    if t >= dur:
        return
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    p = t / dur * 16
    B = 6
    for by in range(0, CH, B):
        for bx in range(0, CW, B):
            if bayer[(by // B) % 4][(bx // B) % 4] >= p:
                cv.rect(bx, by, bx + B - 1, by + B - 1, BLACK)

def arrow_v(cv, x, y, up, c, size=10):
    for i in range(size):
        cv.rect(x - 1, y + (i if up else -i), x + 1, y + (i if up else -i), c)
    for i in range(5):
        yy = y - i if up else y + i
        cv.rect(x - 5 + i, yy, x + 5 - i, yy, c)

def sunrise(cv, k):
    bands = [NAVY, (60, 40, 90), PURPLE, (190, 60, 110), PINK, ORANGE]
    for y in range(CH):
        b = min(len(bands) - 1, int(y / 230 * len(bands)))
        cv.rect(0, y, CW - 1, y, bands[b])
    sun_y = 236 - k * 26
    for y in range(int(sun_y - 30), 232):
        for x in range(60, 121):
            if math.hypot(x - 90, y - sun_y) <= 28:
                cv.p(x, y, YELLOW)
    cv.rect(0, 232, CW - 1, CH - 1, BLACK)

def step_dots(cv, n):
    for i in range(4):
        x = 66 + i * 14
        c = YELLOW if i < n else (60, 60, 80)
        cv.rect(x, 26, x + 7, 29, c)

def grid(cv, t, filled_until, empty=(), blink=None, x0=18, y0=96):
    for i in range(28):
        cx, cy = x0 + (i % 7) * 21, y0 + (i // 7) * 21
        cv.rect(cx, cy, cx + 17, cy + 17, (50, 50, 72))
        cv.rect(cx + 1, cy + 1, cx + 16, cy + 16, (20, 20, 34))
        if i in empty:
            if blink is not None and int(t * 4) % 2 == 0:
                cv.rect(cx, cy, cx + 17, cy, YELLOW); cv.rect(cx, cy + 17, cx + 17, cy + 17, YELLOW)
                cv.rect(cx, cy, cx, cy + 17, YELLOW); cv.rect(cx + 17, cy, cx + 17, cy + 17, YELLOW)
            continue
        if i < filled_until:
            for d in range(3, 15):
                cv.rect(cx + d, cy + d, cx + d + 1, cy + d, RED)
                cv.rect(cx + 17 - d - 1, cy + d, cx + 17 - d, cy + d, RED)

# ---------------- scenes ----------------
SPEC, SLAMS = {}, {}

def sc_goals(cv, t, gt):
    drift(cv, gt, (20, 12, 40))
    typed(cv, t, SPEC['goals'])
    arrow_v(cv, 90, 190 - int(6 * abs(math.sin(t * 4))), True, LGRAY, 22)
SPEC['goals'] = [(0.1, "YOU DON'T RISE", 90, 2, WHITE, 30), (0.6, "TO YOUR GOALS.", 110, 2, WHITE, 30)]

def sc_habits(cv, t, gt):
    drift(cv, gt, (40, 10, 24))
    typed(cv, t, SPEC['habits'])
    slam(cv, "YOUR", 110, 4, YELLOW, t, 0.7)
    slam(cv, "HABITS.", 145, 3, YELLOW, t, 0.95)
    if t > 1.0:
        arrow_v(cv, 90, 200 + int(min(1, (t - 1.0) * 3) * 20), False, RED, 18)
SPEC['habits'] = [(0.1, "YOU FALL TO", 80, 2, WHITE, 30)]
SLAMS['habits'] = [0.7, 0.95]

def sc_four(cv, t, gt):
    drift(cv, gt, (12, 20, 44))
    typed(cv, t, SPEC['four'])
    slam(cv, "4", 95, 13, GREEN, t, 0.9)
    slam(cv, "STEPS", 200, 3, WHITE, t, 1.3)
SPEC['four'] = [(0.1, "SO LET'S BUILD ONE.", 60, 1, LGRAY, 30)]
SLAMS['four'] = [0.9, 1.3]

def make_step(n, l1, l2, col, bg):
    key = f'step{n}'
    def fn(cv, t, gt):
        drift(cv, gt, bg)
        step_dots(cv, n)
        typed(cv, t, SPEC[key])
        slam(cv, l1, 110, 3, WHITE, t, 0.35)
        slam(cv, l2, 140, 3, col, t, 0.6)
    SPEC[key] = [(0.05, f"STEP {n}", 70, 2, LGRAY, 25)]
    SLAMS[key] = [0.35, 0.6]
    return fn

def sc_book(cv, t, gt):
    drift(cv, gt, (24, 16, 40))
    typed(cv, t, SPEC['book'])
    # pillow
    cv.rect(40, 180, 140, 212, (170, 170, 190)); cv.rect(44, 182, 136, 206, (215, 215, 230))
    cv.rect(44, 182, 136, 184, WHITE)
    # book drop
    k = min(1, max(0, (t - 0.9) / 0.35))
    by = -20 + (176 - -20) * k
    if k >= 1:
        by = 176 - int(4 * abs(math.sin(min(1, (t - 1.25) / 0.3) * math.pi))) if t < 1.55 else 176
    cv.rect(62, by - 12, 118, by, ORANGE); cv.rect(62, by - 3, 118, by - 1, WHITE); cv.rect(62, by - 12, 65, by, BROWN)
    if t > 1.6 and int(t * 3) % 2 == 0:
        for i, (dx, dy) in enumerate([(0, 0), (8, -10), (16, -20)]):
            text(cv, "Z", 150 + dy, 1 if i < 2 else 2, LAV, x=126 + dx)
SPEC['book'] = [(0.1, "PUT THE BOOK", 60, 2, WHITE, 30), (0.6, "ON YOUR PILLOW.", 80, 2, YELLOW, 30)]

def sc_two(cv, t, gt):
    drift(cv, gt, (10, 30, 30))
    typed(cv, t, SPEC['two'])
    secs = max(0, 120 - int(max(0, t - 0.6) * 9))
    s = f"{secs // 60}:{secs % 60:02d}"
    text(cv, s, 110, 6, WHITE)
    frac = secs / 120
    cv.rect(30, 172, 150, 178, (40, 60, 60)); cv.rect(30, 172, 30 + int(120 * frac), 178, GREEN)
    slam(cv, "2 MINUTES", 200, 2, YELLOW, t, 1.2)
SPEC['two'] = [(0.1, "START WITH JUST", 70, 2, WHITE, 30)]
SLAMS['two'] = [1.2]

CUP = ["..w.w...", "...w.w..", "wwwwww..", "wbbbbwww", "wbbbbw.w", "wbbbbwww", "wbbbbw..", ".wwww..."]
def sc_stack(cv, t, gt):
    drift(cv, gt, (30, 18, 14))
    typed(cv, t, SPEC['stack'])
    v = View(cv, 26, 136, 5)
    for r, row in enumerate(CUP):
        if r < 2 and int(t * 4) % 2 == 1:
            row = row[1:] + "."
        for c, ch in enumerate(row):
            if ch != '.':
                v.p(26 + c, 136 + r, WHITE if ch == 'w' else COFFEE)
    if t > 0.8:
        k = min(1, (t - 0.8) / 0.3)
        x1 = 70 + int(24 * k)
        cv.rect(70, 154, x1, 156, YELLOW)
        if k >= 1:
            for i in range(5):
                cv.rect(94 + i, 150 + i, 94 + i, 160 - i, YELLOW)
    if t > 1.1:
        pushup(View(cv, 108, 168, 4), 108, 169, int(t * 3) % 2 == 0)
    slam(cv, "10 PUSH-UPS", 205, 2, GREEN, t, 1.3)
SPEC['stack'] = [(0.1, "AFTER COFFEE", 60, 2, WHITE, 30)]
SLAMS['stack'] = [1.3]

def sc_track(cv, t, gt):
    drift(cv, gt, (14, 14, 30))
    typed(cv, t, SPEC['track'])
    n = int(max(0, t - 0.5) / 0.075)
    grid(cv, t, min(28, n))
SPEC['track'] = [(0.1, "MARK AN X.", 44, 2, WHITE, 30), (0.5, "EVERY SINGLE DAY.", 66, 1, LGRAY, 32)]

def sc_miss(cv, t, gt):
    drift(cv, gt, (14, 14, 30))
    typed(cv, t, SPEC['miss'])
    grid(cv, t, 28, empty={17}, blink=True)
    slam(cv, "THAT'S FINE.", 205, 2, LGRAY, t, 1.2)
SPEC['miss'] = [(0.1, "MISS A DAY?", 50, 2, WHITE, 30)]
SLAMS['miss'] = [1.2]

def sc_twice(cv, t, gt):
    drift(cv, gt, (44, 6, 16))
    typed(cv, t, SPEC['twice'])
    slam(cv, "NEVER", 80, 4, WHITE, t, 0.4)
    slam(cv, "MISS", 120, 4, RED, t, 0.75)
    slam(cv, "TWICE.", 160, 4, RED, t, 1.0)
    if 1.0 <= t < 1.12:
        for y in range(0, CH, 2):
            cv.rect(0, y, CW - 1, y, (90, 0, 20))
        slam(cv, "TWICE.", 160, 4, WHITE, t, 1.0)
SPEC['twice'] = [(0.05, "JUST", 50, 2, LGRAY, 25)]
SLAMS['twice'] = [0.4, 0.75, 1.0]

def sc_days(cv, t, gt):
    drift(cv, gt, (10, 24, 20))
    typed(cv, t, SPEC['days'])
    k = min(1, max(0, (t - 0.5) / 1.6))
    k = 1 - (1 - k) ** 2
    n = int(66 * k)
    text(cv, f"{n:02d}", 85, 10, GREEN)
    text(cv, "DAYS", 170, 3, WHITE)
    cv.rect(24, 205, 156, 211, (30, 50, 44)); cv.rect(24, 205, 24 + int(132 * k), 211, GREEN)
SPEC['days'] = [(0.05, "IT TAKES ABOUT", 50, 2, WHITE, 30)]

def sc_auto(cv, t, gt):
    drift(cv, gt, (10, 24, 20))
    typed(cv, t, SPEC['auto'])
    slam(cv, "AUTOMATIC.", 125, 3, YELLOW, t, 1.2)
    cv.rect(0, 230, CW - 1, 230, LAV)
    hx = int(20 + (t / 2.8) * 140)
    hero(View(cv, hx, 229, 3), hx, 229, ['w1', 'idle', 'w2', 'idle'][int(t * 10) % 4])
SPEC['auto'] = [(0.05, "FOR A HABIT", 70, 2, WHITE, 30), (0.5, "TO FEEL", 90, 2, WHITE, 30)]
SLAMS['auto'] = [1.2]

def sc_start(cv, t, gt):
    sunrise(cv, min(1, t / 2.8) * 0.6)
    slam(cv, "START SMALL.", 70, 2, WHITE, t, 0.15)
    slam(cv, "START TODAY.", 100, 2, YELLOW, t, 1.2)
    hx = int(30 + (t / 2.8) * 50)
    hero(View(cv, hx, 231, 3), hx, 231, ['w1', 'idle', 'w2', 'idle'][int(t * 10) % 4])
SLAMS['start'] = [0.15, 1.2]

def sc_follow(cv, t, gt):
    sunrise(cv, 0.6 + min(1, t / 2.5) * 0.4)
    slam(cv, "FOLLOW", 70, 4, WHITE, t, 0.1)
    slam(cv, "FOR MORE", 110, 3, YELLOW, t, 0.4)
    if t > 1.0 and int(t * 3) % 2 == 0:
        text(cv, ">>", 150, 2, WHITE)
    hero(View(cv, 80, 231, 3), 80, 231, 'idle', blink=int(t * 10) % 12 == 0)
SLAMS['follow'] = [0.1, 0.4]

SCENES = [
    ('goals', sc_goals, 3.0), ('habits', sc_habits, 2.7), ('four', sc_four, 3.0),
    ('step1', make_step(1, "MAKE IT", "OBVIOUS", GREEN, (20, 30, 50)), 2.6), ('book', sc_book, 2.8),
    ('step2', make_step(2, "MAKE IT", "EASY", BLUE, (30, 16, 46)), 2.4), ('two', sc_two, 2.8),
    ('step3', make_step(3, "STACK", "IT", ORANGE, (36, 22, 14)), 2.3), ('stack', sc_stack, 3.0),
    ('step4', make_step(4, "TRACK", "IT", RED, (16, 16, 36)), 2.3), ('track', sc_track, 3.0),
    ('miss', sc_miss, 2.6), ('twice', sc_twice, 2.6), ('days', sc_days, 2.8), ('auto', sc_auto, 2.8),
    ('start', sc_start, 2.8), ('follow', sc_follow, 2.5),
]

def starts():
    s, out = 0.0, {}
    for n, fn, d in SCENES:
        out[n] = s; s += d
    return out

def frame(name, fn, t, gt):
    cv = Canvas()
    fn(cv, t, gt)
    if name != 'goals':
        dissolve(cv, t)
    return cv.im.resize((W, H), Image.NEAREST)

# ---------------- audio ----------------
SR = 44100
def build_audio(total):
    import numpy as np
    N = int(total * SR); mus = np.zeros(N); sfx = np.zeros(N)
    rng = np.random.default_rng(3)
    def mf(m): return 440 * 2 ** ((m - 69) / 12)
    def sq(f, dur, duty=0.25):
        tt = np.arange(int(dur * SR)) / SR
        return np.where((tt * f) % 1 < duty, 1.0, -1.0)
    def tri(f, dur):
        tt = np.arange(int(dur * SR)) / SR
        return 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
    def env(n, rel=0.1):
        e = np.exp(-np.arange(n) / (SR * rel)); a = min(n, 150); e[:a] *= np.linspace(0, 1, a); return e
    def add(buf, t0, sig, g):
        i = int(t0 * SR)
        if i >= len(buf): return
        j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
    def noise(dur, rel):
        n = int(dur * SR); return rng.uniform(-1, 1, n) * env(n, rel)
    bpm = 120; beat = 60 / bpm; six = beat / 4
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    t, step = 0.0, 0
    end = total - 1.4
    while t < end:
        bar = int(t / (beat * 4)); ch = chords[bar % 4]
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12, ch[0] + 12, ch[1] + 12]
        add(mus, t, sq(mf(arp[step % 8]), six * 0.9) * env(int(six * 0.9 * SR), 0.06), 0.055)
        if step % 2 == 0:
            add(mus, t, tri(mf(ch[0] - 12 + (12 if step % 8 == 6 else 0)), six * 1.8) * env(int(six * 1.8 * SR), 0.2), 0.24)
        if step % 4 == 0:
            n = int(0.12 * SR); tt = np.arange(n) / SR
            add(mus, t, np.sin(2 * np.pi * (120 * np.exp(-tt * 28) + 42) * tt) * np.exp(-tt * 16), 0.5)
        if step % 8 == 4:
            add(mus, t, noise(0.12, 0.04), 0.16)
        if step % 2 == 1:
            add(mus, t, noise(0.03, 0.006), 0.06)
        t += six; step += 1
    for m in [57, 60, 64, 69]:
        add(mus, end, sq(mf(m), 1.3) * env(int(1.3 * SR), 0.45), 0.045)
    add(mus, end, tri(mf(45), 1.3) * env(int(1.3 * SR), 0.5), 0.26)
    st = starts()
    for name, s in st.items():
        if name != 'goals':  # whoosh on cuts
            n = int(0.16 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n))
            add(sfx, s, np.convolve(w, np.ones(6) / 6, 'same'), 0.07)
        for t0, s_, y, sc, c, cps in SPEC.get(name, []):
            for i, ch in enumerate(s_):
                if ch != ' ' and i % 2 == 0:
                    add(sfx, s + t0 + i / cps, sq(1400 if sc == 1 else 900, 0.015, 0.5) * env(int(0.015 * SR), 0.008), 0.04)
        for t0 in SLAMS.get(name, []):
            n = int(0.25 * SR); tt = np.arange(n) / SR
            add(sfx, s + t0, np.sin(2 * np.pi * (90 * np.exp(-tt * 12) + 35) * tt) * np.exp(-tt * 10), 0.4)
            add(sfx, s + t0, noise(0.08, 0.02), 0.08)
    for i in range(28):  # X marks
        add(sfx, st['track'] + 0.5 + i * 0.075, sq(mf(76 + (i % 4) * 2), 0.03, 0.5) * env(int(0.03 * SR), 0.015), 0.05)
    for i in range(16):  # countdown ticks
        add(sfx, st['two'] + 0.6 + i * 0.11, sq(2000, 0.012, 0.5), 0.03)
    for i in range(14):  # day counter
        add(sfx, st['days'] + 0.5 + i * 0.11, sq(mf(72 + i), 0.025, 0.5) * env(int(0.025 * SR), 0.012), 0.04)
    add(sfx, st['book'] + 1.25, noise(0.1, 0.03), 0.12)  # book thud
    mix = mus + sfx
    f = int(0.3 * SR); mix[-f:] *= np.linspace(1, 0, f)
    mix = np.tanh(mix * 1.2) * 0.85
    with wave.open('habits_audio.wav', 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    mode = sys.argv[1]; st = starts(); total = sum(d for _, _, d in SCENES)
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@')
            for name, fn, d in SCENES:
                if name == n:
                    frame(name, fn, float(tt), st[name] + float(tt)).save(f'hst_{n}_{tt}.png')
    elif mode == 'scene':
        for name, fn, d in SCENES:
            if name != sys.argv[2]: continue
            tmp = f'tmp_h_{name}.mp4'
            p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                  '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast',
                                  '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
            for f in range(int(round(d * FPS))):
                p.stdin.write(frame(name, fn, f / FPS, st[name] + f / FPS).tobytes())
            p.stdin.close()
            if p.wait() == 0: os.rename(tmp, f'hscene_{name}.mp4')
            else: sys.exit(1)
    elif mode == 'audio':
        build_audio(total)
    elif mode == 'total':
        print(total, st)
