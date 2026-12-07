import math, sys, os, random, subprocess, wave, json
from pixel import Canvas, View, text, text_w, hero, line, pushup, PINK, CW, CH, FPS, W, H, BLACK, NAVY, PURPLE, LGRAY, WHITE, RED, ORANGE, YELLOW, GREEN, BLUE, LAV, PEACH
from habits import slam, dissolve, sunrise
from story import (bedroom, street, phone, card_rule, card_info, hud, captions, outline, sfx_word, lerp, CREAM, INK, GRAYW)
from PIL import Image
import fine
from pixel import G
G['+'] = ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "]

fine.install(sys.modules[__name__])

def bubble(cv, x0, y0, x1, y1, lines, tail_x):
    cv.rect(x0, y0, x1, y1, WHITE); cv.rect(x0, y0, x1, y0, INK); cv.rect(x0, y1, x1, y1, INK)
    for i in range(6): cv.rect(tail_x + i, y1 + 1 + i, tail_x + 6 - i, y1 + 1 + i, WHITE)
    for i, l in enumerate(lines):
        text(cv, l, y0 + 5 + i * 11, 1, INK, x=x0 + (x1 - x0 - text_w(l, 1)) // 2, shadow=False)


# ---------- Locked In: Your Next 6 Months (reel 2) ----------
TIMING = 'lockedin_timing.json'
RECAP_IDX = 16; BRIGHT_IDX = 12
DARK = (14, 12, 24); STEEL = (150, 156, 170)

def hud2(cv, month, streak, will, clock, flash=False):
    cv.rect(5, 5, 174, 37, (10, 10, 16)); cv.rect(5, 5, 174, 5, (60, 60, 90)); cv.rect(5, 37, 174, 37, (60, 60, 90))
    text(cv, "MONTH", 9, 1, GRAYW, x=10, shadow=False); text(cv, f"{month}/6", 19, 2, WHITE, x=10, shadow=False)
    text(cv, "STREAK", 9, 1, GRAYW, x=50, shadow=False)
    text(cv, f"{streak:03d}", 19, 2, RED if flash else ORANGE, x=50, shadow=False)
    text(cv, "WILL", 9, 1, GRAYW, x=96, shadow=False)
    cv.rect(122, 10, 170, 14, (40, 40, 50))
    w = int(48 * will / 100); cv.rect(122, 10, 122 + w, 14, lerp(RED, GREEN, will / 100))
    text(cv, clock, 24, 1, LGRAY, x=96, shadow=False)

def padlock(cv, cx, cy, closed, c=STEEL):
    lift = 0 if closed else 8
    cv.rect(cx - 13, cy - 26 - lift, cx + 13, cy - 22 - lift, c)
    cv.rect(cx - 13, cy - 26 - lift, cx - 9, cy - 2 - (lift if not closed else 0), c)
    cv.rect(cx + 9, cy - 26 - lift, cx + 13, cy - 2 - lift, c)
    cv.rect(cx - 20, cy - 4, cx + 20, cy + 26, ORANGE); cv.rect(cx - 20, cy - 4, cx + 20, cy - 2, YELLOW)
    cv.rect(cx - 3, cy + 6, cx + 3, cy + 12, INK); cv.rect(cx - 1, cy + 12, cx + 1, cy + 18, INK)

def mprog(cv, n, y=210):
    for j in range(6):
        cv.rect(36 + j * 19, y, 50 + j * 19, y + 5, YELLOW if j < n else (60, 60, 70))

def d1(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, DARK)
    months = ["DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN"]
    k = min(6, int(t * 4))
    cv.rect(50, 60, 130, 150, CREAM); cv.rect(50, 60, 130, 78, RED)
    text(cv, months[k], 66, 1, WHITE, shadow=False)
    text(cv, "1", 95, 6, INK, shadow=False)
    if t > 1.7:
        slam(cv, "6 MONTHS", 165, 3, YELLOW, t, 1.7)
        hero(View(cv, 90, 229, 3), 90, 229, 'idle')

def d2(cv, t):
    bedroom(cv, t, 0.0)
    g = 0.6 + 0.4 * math.sin(t * 9)
    cv.rect(32, 168, 40, 180, (60, 60, 70)); cv.rect(33, 169, 39, 179, lerp((60, 90, 160), (150, 200, 255), g))
    for y in range(160, 190):
        for x in range(20, 50):
            if (x + y) % 3 == 0 and math.hypot(x - 36, y - 174) < 14: cv.p(x, y, (70, 90, 150))
    outline(cv, "02:00 AM", 90, 3, RED)

def d3(cv, t):
    card_info(cv, t, "MY PROJECTS")
    items = [("GYM", 12), ("BOOK", 3), ("COURSE", 7), ("BUSINESS", 1)]
    for i, (s, p) in enumerate(items):
        if t > 0.2 + i * 0.3:
            y = 85 + i * 30
            text(cv, s, y, 1, INK, x=24, shadow=False)
            cv.rect(24, y + 11, 150, y + 16, (200, 192, 172)); cv.rect(24, y + 11, 24 + int(126 * p / 100), y + 16, RED)
            text(cv, f"{p}%", y, 1, RED, x=130, shadow=False)
    if t > 2.0:
        slam(cv, "FINISHED: 0", 198, 1, RED, t, 2.0)

def d4(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (8, 8, 14))
    closed = t > 0.9
    padlock(cv, 90, 120, closed, YELLOW if closed and t < 1.1 else STEEL)
    if closed: sfx_word(cv, "CLICK", 60, WHITE, t, 0.9, 0.7, 2)
    slam(cv, "LOCKED", 168, 4, WHITE, t, 1.0); slam(cv, "IN.", 200, 3, ORANGE, t, 1.25)

def d5(cv, t):
    street(cv, t, 0.0, rain=True, run=True)
    sfx_word(cv, "UGH", 120, LGRAY, t, 1.3, 1.0)

def d6(cv, t):
    cv.rect(0, 0, 99, 229, (30, 24, 44)); cv.rect(100, 0, CW - 1, 229, (22, 30, 34)); cv.rect(98, 60, 102, 229, (90, 70, 60))
    cv.rect(0, 230, CW - 1, CH - 1, (44, 32, 30))
    cv.rect(118, 196, 168, 202, (120, 76, 50)); cv.rect(122, 202, 125, 229, (90, 56, 40)); cv.rect(161, 202, 164, 229, (90, 56, 40))
    cv.rect(134, 190, 146, 195, (16, 16, 20))
    text(cv, "OTHER", 150, 1, GRAYW, x=118, shadow=False); text(cv, "ROOM", 162, 1, GRAYW, x=121, shadow=False)
    hero(View(cv, 50, 229, 3), 50, 229, 'idle')
    if t > 1.6:
        outline(cv, "ALARM 6:00", 80, 2, YELLOW)

def d7(cv, t):
    cv.rect(0, 0, CW - 1, 229, (26, 20, 40)); cv.rect(0, 230, CW - 1, CH - 1, (40, 30, 30))
    hero(View(cv, 90, 229, 3), 90, 229, 'idle', blink=int(t * 8) % 12 == 0)
    if t < 2.2:
        r = random.Random(int(t * 20))
        bubble(cv, 25, 110, 155, 142, ["JUST 5 MIN...", "PLEASE..."], 80)
        if int(t * 6) % 2 == 0: text(cv, "SCROLL?", 70 + r.randint(-1, 1), 1, PINK)
    else:
        slam(cv, "NO.", 110, 5, RED, t, 2.2)

def d8(cv, t):
    card_rule(cv, t, 1, ["MAKE IT", "BORING."])
    slam(cv, "SAME TIME. EVERY DAY.", 170, 1, YELLOW, t, 2.5)

def d9(cv, t):
    street(cv, t, 0.15, run=False)
    for x in (34, 62, 150):
        hero(View(cv, x, 229, 2), x, 229, 'idle')
    hero(View(cv, 118, 229, 3), 118, 229, 'idle')
    if t > 1.2: bubble(cv, 14, 120, 130, 152, ["YOU CHANGED,", "BRO."], 50)

def d10(cv, t):
    bedroom(cv, t, 0.0)
    outline(cv, "10:00 PM", 80, 3, BLUE)
    if t > 0.9:
        for i in range(3):
            if t > 0.9 + i * 0.35:
                text(cv, "Z", 160 - i * 14 - int(t * 3) % 3, 1 + i, LAV, x=40 + i * 12)

def d11(cv, t):
    street(cv, t, 0.0, rain=True, run=False)
    sfx_word(cv, "BAD WEEK", 110, RED, t, 1.6, 1.3)

def d12(cv, t):
    card_rule(cv, t, 2, ["BAD DAYS", "STILL COUNT."])
    slam(cv, "DO THE MINIMUM.", 170, 1, YELLOW, t, 2.6)

def d13(cv, t):
    cv.rect(0, 0, CW - 1, 229, (34, 40, 60)); cv.rect(0, 230, CW - 1, CH - 1, (50, 38, 32))
    pushup(View(cv, 30, 229, 4), 30, 229, int(t * 4) % 2 == 0)
    n = min(9, int(t * 3.2))
    for i in range(n):
        cv.rect(118 + (i % 2) * 3, 222 - i * 7, 158 + (i % 2) * 3, 228 - i * 7, [RED, BLUE, GREEN, ORANGE, LAV][i % 5])
        cv.rect(118 + (i % 2) * 3, 225 - i * 7, 158 + (i % 2) * 3, 225 - i * 7, WHITE)
    text(cv, f"x{20 + int(t * 8)}", 120, 2, YELLOW, x=20)

def d14(cv, t):
    street(cv, t, 0.5, run=False)
    for i, x in enumerate([30, 150]):
        hero(View(cv, x, 229, 2), x, 229, 'idle')
    hero(View(cv, 90, 229, 3), 90, 229, 'idle')
    if t > 1.2: bubble(cv, 20, 120, 160, 152, ["WHAT HAPPENED", "TO YOU?"], 40)

def d15(cv, t):
    street(cv, t, 0.6, run=True)
    if t > 0.4: outline(cv, "NO EXPLAINING.", 90, 2, WHITE)
    if t > 1.4: outline(cv, "JUST RESULTS.", 115, 2, YELLOW)

def mirror(cv, t, glow):
    cv.rect(0, 0, CW - 1, 229, (34, 30, 48)); cv.rect(0, 230, CW - 1, CH - 1, (44, 32, 30))
    cv.rect(96, 90, 160, 229, (120, 90, 60)); cv.rect(100, 94, 156, 229, lerp((60, 70, 90), (110, 130, 160), glow))
    hero(View(cv, 128, 229, 3), 128, 229, 'idle')
    hero(View(cv, 50, 229, 3), 50, 229, 'idle')

def d16(cv, t):
    mirror(cv, t, min(1, t / 2))
    if t > 2.4 and int(t * 4) % 2 == 0:
        for x, y in [(110, 120), (148, 150), (120, 200)]:
            cv.rect(x - 2, y, x + 2, y, YELLOW); cv.rect(x, y - 2, x, y + 2, YELLOW)
    if t > 2.5: slam(cv, "NOT THE OLD YOU.", 60, 1, YELLOW, t, 2.5)
    if t > 0.3: mprog(cv, 6, 75)

RECAP = ["LOCK IN TONIGHT", "PHONE OUT", "MAKE IT BORING", "BAD DAYS COUNT", "JUST SHOW"]
RECAP_AT = []
def d17(cv, t):
    cv.rect(0, 0, CW - 1, CH - 1, (16, 16, 18))
    text(cv, "RECAP", 50, 3, ORANGE)
    i = sum(1 for a in RECAP_AT if t >= a) - 1
    if i >= 0:
        k = t - RECAP_AT[i]
        outline(cv, str(i + 1), 95 - (3 if k < 0.06 else 0), 8 + (1 if k < 0.06 else 0), YELLOW)
        outline(cv, RECAP[i], 170, 2, WHITE)
        for j in range(5):
            cv.rect(60 + j * 13, 200, 68 + j * 13, 203, YELLOW if j <= i else (60, 60, 70))

def d18(cv, t):
    sunrise(cv, min(1, t / 2) * 0.7)
    slam(cv, "YOUR 6 MONTHS", 52, 2, WHITE, t, 0.05)
    slam(cv, "START", 76, 4, ORANGE, t, 0.3); slam(cv, "TONIGHT.", 112, 3, YELLOW, t, 0.6)
    if t > 1.9 and int(t * 3) % 2 == 0: outline(cv, "> FOLLOW FOR PART 3", 150, 1, YELLOW)
    hero(View(cv, 90, 231, 3), 90, 231, 'idle')

LINES = [
    ("Give me six months. You won't recognize yourself.", d1, None),
    ("Right now, you scroll until two A.M.", d2, None),
    ("You start everything. You finish nothing.", d3, None),
    ("So tonight, you lock in.", d4, None),
    ("Month one. It's ugly.", d5, (1, 3, 30, "06:00 AM")),
    ("Phone in another room. Alarm at six.", d6, (1, 5, 35, "11:00 PM")),
    ("Your brain begs for the scroll. You don't give in.", d7, (1, 9, 40, "11:30 PM")),
    ("Rule one: make it boring. Same time, every day.", d8, None),
    ("Month two. Your friends say: You changed, bro.", d9, (2, 41, 60, "08:30 PM")),
    ("You laugh. You're asleep by ten.", d10, (2, 42, 65, "10:00 PM")),
    ("Month three. Your first bad week.", d11, "bad"),
    ("Rule two: bad days still count. Do the minimum.", d12, None),
    ("Month four. The push-ups get easy. The books pile up.", d13, (4, 103, 80, "06:00 AM")),
    ("Month five. People ask: What happened to you?", d14, (5, 134, 88, "06:10 PM")),
    ("You don't explain. You just keep going.", d15, (5, 141, 92, "06:00 AM")),
    ("Month six. You look in the mirror. That's not the old you.", d16, (6, 182, 100, "06:00 AM")),
    ("Quick recap. Lock in tonight. Phone out of the room. Make it boring. Bad days still count. Don't explain, just show.", d17, None),
    ("Your six months start tonight. Follow for part three.", d18, None),
]
SFX = {0: [(1.7, 'stamp')], 1: [(0.3, 'buzz')], 2: [(2.0, 'crack')], 3: [(0.9, 'click'), (1.0, 'stamp'), (1.25, 'stamp')],
       4: [(1.3, 'crack')], 5: [(1.6, 'beep')], 6: [(2.2, 'stamp')], 7: [(0.05, 'stamp')], 10: [(1.6, 'crack')],
       11: [(0.05, 'stamp')], 15: [(2.5, 'win')], 17: [(0.3, 'stamp')]}


WORDS = json.load(open(TIMING))['words']
def load_timing():
    tm = json.load(open(TIMING))
    return tm['starts'], tm['total'], tm.get('recap', [])

NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "ten": "10"}
def disp(w):
    core = w.rstrip('.,:?!'); tail = w[len(core):]
    lw = core.lower()
    if lw == 'a.m':
        return 'AM' + tail
    return (NUM.get(lw, core) + tail).upper()

def sent_chunks(words):
    out, cur = [], []
    for i, (w, t) in enumerate(words):
        d = disp(w)
        if cur and (len(cur) >= 3 or text_w(' '.join(c[0] for c in cur + [(d, t)]), 2) > 168):
            out.append(cur); cur = []
        cur.append((d, t))
        if w.endswith(('.', '?', '!', ':')):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def caps(cv, t, words):
    chs = sent_chunks(words)
    cur = None
    for ch in chs:
        if t >= ch[0][1]:
            cur = ch
    if cur is None:
        return
    k = t - cur[0][1]
    dy = int(max(0, 6 - k * 60))          # chunk slides up into place
    s_ = ' '.join(d for d, _ in cur); x = (CW - text_w(s_, 2)) // 2; pos = 0
    for d, wt in cur:
        if t >= wt:
            age = t - wt
            col = YELLOW if age < 0.25 and (d, wt) == [w for w in cur if t >= w[1]][-1] else WHITE
            outline(cv, d, 240 + dy - (2 if age < 0.06 else 0), 2, col, x=x + pos * 12)
        pos += len(d) + 1

def scene_list():
    starts, total, recap = load_timing()
    out = []
    for i, (vo, fn, hudv) in enumerate(LINES):
        s = starts[i]; e = starts[i + 1] if i + 1 < len(LINES) else total
        out.append(dict(i=i, vo=vo, draw=fn, hud=hudv, start=s, dur=e - s, words=WORDS[i]))
    RECAP_AT[:] = [a - starts[RECAP_IDX] for a in recap]
    return out, total

_SPEECH = None
def tm_speech(i):
    global _SPEECH
    if _SPEECH is None:
        _SPEECH = json.load(open(TIMING))['speech']
    return _SPEECH[i]

def frame(sc, t):
    cv = Canvas()
    sc['draw'](cv, t)
    h = sc['hud']
    if h == "bad":
        hud2(cv, 3, 77, max(15, 60 - int(t * 40)), "06:00 AM", int(t * 4) % 2 == 0)
    elif h:
        hud2(cv, *h)
    if sc['i'] != RECAP_IDX:
        caps(cv, t, sc['words'])
    if sc['i'] != 0:
        dissolve(cv, t, 0.12)
    return cv.im.resize((W, H), Image.NEAREST)

if __name__ == '__main__':
    mode = sys.argv[1]
    scenes, total = scene_list()
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@'); frame(scenes[int(n)], float(tt)).save(f'lst_{n}_{tt}.png')
    elif mode == 'scene':
        sc = scenes[int(sys.argv[2])]
        tmp = f'tmp_l_{sc["i"]:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
        for f in range(nf):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'lscene_{sc["i"]:02d}.mp4')
        else: sys.exit(1)


def build_audio(total, starts):
    import numpy as np
    SR = 44100; N = int(total * SR); mus = np.zeros(N); sfx = np.zeros(N); rng = np.random.default_rng(4)
    mf = lambda m: 440 * 2 ** ((m - 69) / 12)
    def sq(f, d, duty=0.25):
        tt = np.arange(int(d * SR)) / SR; return np.where((tt * f) % 1 < duty, 1.0, -1.0)
    def tri(f, d):
        tt = np.arange(int(d * SR)) / SR; return 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
    def env(n, rel=0.1):
        e = np.exp(-np.arange(n) / (SR * rel)); a = min(n, 150); e[:a] *= np.linspace(0, 1, a); return e
    def add(buf, t0, sig, g):
        i = int(t0 * SR)
        if i >= len(buf) or i < 0: return
        j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
    def noise(d, rel):
        n = int(d * SR); return rng.uniform(-1, 1, n) * env(n, rel)
    bright_from = starts[BRIGHT_IDX]; recap_from = starts[RECAP_IDX]
    tense = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [52, 56, 59]]
    bright = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    beat = 60 / 104; six = beat / 4; t = 0.0; step = 0; end = total - 1.2
    while t < end:
        br = t >= bright_from; ch = (bright if br else tense)[int(t / (beat * 4)) % 4]
        notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
        add(mus, t, sq(mf(notes[step % 4]), six * 0.9) * env(int(six * 0.9 * SR), 0.05), 0.035)
        if step % 2 == 0: add(mus, t, tri(mf(ch[0] - 12), six * 1.8) * env(int(six * 1.8 * SR), 0.2), 0.2)
        if step % 4 == 0 and t > starts[3]:
            n = int(0.12 * SR); tt = np.arange(n) / SR
            add(mus, t, np.sin(2 * np.pi * (120 * np.exp(-tt * 28) + 42) * tt) * np.exp(-tt * 16), 0.35)
        if step % 8 == 4 and t > starts[3]: add(mus, t, noise(0.12, 0.04), 0.08)
        if step % 2 == 1 or t >= recap_from: add(mus, t, noise(0.025, 0.005), 0.035)
        t += six; step += 1
    for m in [60, 64, 67, 72]: add(mus, end, sq(mf(m), 1.1) * env(int(1.1 * SR), 0.45), 0.035)
    add(mus, end, tri(mf(48), 1.1) * env(int(1.1 * SR), 0.5), 0.2)
    for i, s in enumerate(starts):
        if i:
            n = int(0.14 * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n))
            add(sfx, s, np.convolve(w, np.ones(6) / 6, 'same'), 0.04)
        for t0, kind in SFX.get(i, []):
            a = s + t0
            if kind == 'beep':
                for k in range(5): add(sfx, a + k * 0.25, sq(1050, 0.1, 0.5), 0.04)
            elif kind == 'stamp':
                n = int(0.3 * SR); tt = np.arange(n) / SR
                add(sfx, a, np.sin(2 * np.pi * (85 * np.exp(-tt * 10) + 34) * tt) * np.exp(-tt * 9), 0.3)
            elif kind == 'buzz':
                for k in range(2): add(sfx, a + k * 0.35, sq(140, 0.22, 0.5) * env(int(0.22 * SR), 0.2), 0.07)
            elif kind == 'crack':
                add(sfx, a, noise(0.3, 0.07), 0.16)
            elif kind == 'click':
                add(sfx, a, noise(0.04, 0.01), 0.25); add(sfx, a + 0.05, sq(mf(76), 0.06, 0.5) * env(int(0.06 * SR), 0.03), 0.06)
            elif kind == 'pop':
                add(sfx, a, sq(mf(84), 0.05, 0.5) * env(int(0.05 * SR), 0.03), 0.05)
            elif kind == 'win':
                add(sfx, a, np.concatenate([sq(mf(m), 0.08, 0.5) for m in [72, 76, 79, 84]]), 0.04)
    for a in RECAP_T:
        add(sfx, a, sq(mf(84), 0.05, 0.5) * env(int(0.05 * SR), 0.03), 0.05)
    mix = mus + sfx
    f = int(0.4 * SR); mix[-f:] *= np.linspace(1, 0, f)
    mix = np.tanh(mix * 1.1) * 0.8
    with wave.open('lockedin_bg.wav', 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())

RECAP_T = json.load(open(TIMING))['recap']
if __name__ == '__main__' and sys.argv[1] == 'audio':
    st, tot, _ = load_timing(); build_audio(tot, st)
