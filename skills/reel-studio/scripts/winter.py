import math, sys, os, random, subprocess, wave, json
from pixel import Canvas, View, text, text_w, hero, line, CW, CH, FPS, W, H, BLACK, NAVY, PURPLE, LGRAY, WHITE, RED, ORANGE, YELLOW, GREEN, BLUE, LAV, PEACH
from habits import slam, dissolve, sunrise
from story import (bedroom, street, phone, card_rule, card_info, hud, captions, outline, sfx_word, lerp, CREAM, INK, GRAYW)
from PIL import Image
import fine
from pixel import G
G['+'] = ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "]

fine.install(sys.modules[__name__])

def snow(cv, t, n=110, speed=18):
    r = random.Random(3)
    for i in range(n):
        x0 = r.randrange(CW); y0 = r.randrange(CH); sp = speed * (0.6 + r.random())
        x = int(x0 + 6 * math.sin(t * 1.3 + i)) % CW
        y = int(y0 + t * sp) % 232
        X, Y = x * 2 + (i % 2), y * 2
        cv.fp(X, Y, WHITE if i % 3 else LGRAY)
        if i % 4 == 0: cv.fp(X + 1, Y, WHITE); cv.fp(X, Y + 1, WHITE); cv.fp(X + 1, Y + 1, WHITE)

def night_bg(cv, t, base=(12, 14, 30)):
    cv.rect(0, 0, CW - 1, CH - 1, base)
    snow(cv, t)

def bubble(cv, x0, y0, x1, y1, lines, tail_x):
    cv.rect(x0, y0, x1, y1, WHITE); cv.rect(x0, y0, x1, y0, INK); cv.rect(x0, y1, x1, y1, INK)
    for i in range(6): cv.rect(tail_x + i, y1 + 1 + i, tail_x + 6 - i, y1 + 1 + i, WHITE)
    for i, l in enumerate(lines):
        text(cv, l, y0 + 5 + i * 11, 1, INK, x=x0 + (x1 - x0 - text_w(l, 1)) // 2, shadow=False)

# ---------- scene draws (t = seconds into scene) ----------
def d1(cv, t):
    night_bg(cv, t)
    n = max(24, 31 - int(t * 6))
    cv.rect(50, 70, 130, 170, CREAM); cv.rect(50, 70, 130, 88, RED)
    text(cv, "DEC", 76, 1, WHITE, shadow=False)
    text(cv, f"{n}", 105, 6, INK, shadow=False)
    if n == 24:
        outline(cv, "DAYS LEFT", 190, 3, YELLOW)

def d2(cv, t):
    street(cv, t, 0.0, run=False); snow(cv, t)
    r = random.Random(5)
    for i in range(9):
        x = int(r.randrange(20, 170) - t * (14 + i * 2)); y = 229 - r.randrange(0, 4)
        if x > -10: hero(View(cv, x, y, 2), x, y, ['w1', 'w2'][int(t * 6 + i) % 2])

def d3(cv, t):
    street(cv, t, 0.0, run=False); snow(cv, t)
    for i, x in enumerate([40, 90, 140]):
        hero(View(cv, x, 229, 2), x, 229, 'idle')
    if t > 0.3:
        bubble(cv, 30, 120, 150, 152, ["I'LL START", "IN JANUARY."], 86)

def d4(cv, t):
    night_bg(cv, t, (8, 12, 28))
    slam(cv, "THE", 70, 2, LGRAY, t, 0.05)
    slam(cv, "WINTER", 92, 4, WHITE, t, 0.25)
    slam(cv, "ARC", 130, 6, BLUE, t, 0.55)
    hero(View(cv, 90, 229, 3), 90, 229, 'idle')

def d5(cv, t):
    bedroom(cv, t, 0.0); snow(cv, t, 25, 10)
    sfx_word(cv, "BEEP BEEP", 130, YELLOW, t, 0.05, 1.4)
    text(cv, "-3 C", 150, 2, BLUE, x=118)

def d6(cv, t):
    bedroom(cv, t, 0.0)
    if t > 2.85: bubble(cv, 30, 120, 150, 152, ["NOT TODAY..."], 40)

def d7(cv, t):
    bedroom(cv, t, 0.05, who='idle')
    slam(cv, "GET UP.", 120, 3, YELLOW, t, 0.3)

def d8(cv, t):
    card_rule(cv, t, 1, ["NO ZERO", "DAYS."])
    slam(cv, "10 MIN COUNTS", 170, 1, YELLOW, t, 0.8)

def d9(cv, t):
    phone(cv, t, "JAKE", "PARTY TONIGHT?"); sfx_word(cv, "BZZT", 160, YELLOW, t, 0.4, 1.0)

def d10(cv, t):
    street(cv, t, 0.0, run=True); snow(cv, t)
    k = min(1, t / 1.5)
    outline(cv, "10:00 PM", 80, 3, YELLOW)
    if t > 1.2: outline(cv, "ALARM: 5:00", 115, 2, WHITE)

def d11(cv, t):
    street(cv, t, 0.2, run=False); snow(cv, t, 120, 30)
    sfx_word(cv, "CRACK", 120, WHITE, t, 1.0, 0.9)

def d12(cv, t):
    card_rule(cv, t, 2, ["NEVER", "MISS TWICE."])

def mirror(cv, t, glow):
    cv.rect(0, 0, CW - 1, 229, (34, 30, 48)); cv.rect(0, 230, CW - 1, CH - 1, (44, 32, 30))
    cv.rect(96, 90, 160, 229, (120, 90, 60)); cv.rect(100, 94, 156, 229, lerp((60, 70, 90), (110, 130, 160), glow))
    hero(View(cv, 128, 229, 3), 128, 229, 'idle')
    hero(View(cv, 50, 229, 3), 50, 229, 'idle')

def d13(cv, t):
    mirror(cv, t, 0.2)

def d14(cv, t):
    mirror(cv, t, min(1, t / 1.5))
    if t > 0.8 and int(t * 4) % 2 == 0:
        for x, y in [(110, 120), (148, 150), (120, 200)]:
            cv.rect(x - 2, y, x + 2, y, YELLOW); cv.rect(x, y - 2, x, y + 2, YELLOW)
    slam(cv, "DIFFERENT.", 60, 2, YELLOW, t, 0.9)

def d15(cv, t):
    card_info(cv, t, "2027 RESOLUTIONS")
    for i, s in enumerate(["1. GYM", "2. READ", "3. WAKE UP EARLY", "4. START... MONDAY"]):
        if t > 0.3 + i * 0.35:
            text(cv, s, 90 + i * 22, 1, INK, x=30, shadow=False)
    if t > 1.9: cv.rect(26, 166, 150, 167, RED)

def d16(cv, t):
    sunrise(cv, min(1, t / 2) * 0.7)
    slam(cv, "+24", 70, 7, GREEN, t, 0.4); slam(cv, "DAYS AHEAD", 130, 2, WHITE, t, 0.7)
    hx = int(20 + t * 30); hero(View(cv, hx, 231, 3), hx, 231, ['w1', 'idle', 'w2', 'idle'][int(t * 12) % 4])

RECAP = ["START NOW", "NO ZERO DAYS", "NEVER MISS 2X", "LEAVE EARLY", "WIN 5 AM"]
RECAP_AT = []  # filled from audio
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
    night_bg(cv, t, (10, 12, 30))
    slam(cv, "YOUR", 52, 2, LGRAY, t, 0.05); slam(cv, "WINTER", 72, 3, BLUE, t, 0.15); slam(cv, "ARC", 98, 3, BLUE, t, 0.3)
    slam(cv, "STARTS TONIGHT.", 132, 2, WHITE, t, 0.8)
    if t > 2.2 and int(t * 3) % 2 == 0: outline(cv, "> FOLLOW FOR PART 2", 165, 1, YELLOW)
    hero(View(cv, 90, 229, 3), 90, 229, 'idle'); cv.rect(0, 230, CW - 1, CH - 1, (30, 30, 44))

LINES = [
    ("Twenty-four days left in the year.", d1, None),
    ("Everyone around you is already done.", d2, None),
    ("They say: I'll start in January.", d3, None),
    ("You don't. This is your winter arc.", d4, None),
    ("Five A.M. It's dark. It's freezing.", d5, (1, 0, 70, "05:00 AM")),
    ("Your bed is warm. Your brain says: Not today.", d6, (1, 0, 40, "05:01 AM")),
    ("You get up anyway.", d7, (1, 1, 60, "05:02 AM")),
    ("Rule one: no zero days. Even ten minutes counts.", d8, None),
    ("Day six. Your phone buzzes: Party tonight?", d9, (6, 6, 55, "07:40 PM")),
    ("You go. But you leave at ten. The alarm's still set.", d10, (6, 6, 70, "10:00 PM")),
    ("Day twelve. You miss a workout.", d11, "miss"),
    ("You don't spiral. Rule two: never miss twice.", d12, None),
    ("Day eighteen. The mirror looks different.", d13, (18, 17, 85, "05:00 AM")),
    ("Not much. But different.", d14, (18, 17, 90, "05:01 AM")),
    ("December thirty-first. They're writing resolutions.", d15, None),
    ("You're twenty-four days ahead.", d16, (24, 23, 100, "05:00 AM")),
    ("Quick recap. Start now, not January. No zero days. Never miss twice. Leave early, keep the alarm. Win the dark mornings.", d17, None),
    ("Your winter arc starts tonight. Follow for part two.", d18, None),
]
SFX = {0: [(0.1, 'pop')], 3: [(0.25, 'stamp'), (0.55, 'stamp')], 4: [(0.05, 'beep')], 6: [(0.3, 'stamp')], 7: [(0.05, 'stamp')],
       8: [(0.4, 'buzz')], 10: [(1.0, 'crack')], 11: [(0.05, 'stamp')], 13: [(0.9, 'win')], 15: [(0.4, 'stamp')], 17: [(0.3, 'stamp')]}

WORDS = json.load(open('winter_timing.json'))['words']
def load_timing():
    tm = json.load(open('winter_timing.json'))
    return tm['starts'], tm['total'], tm.get('recap', [])

NUM = {"twenty-four": "24", "five": "5", "a.m.": "AM", "six": "6", "ten": "10", "twelve": "12", "eighteen": "18",
       "thirty-first": "31ST", "one": "1", "two": "2"}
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
    RECAP_AT[:] = [a - starts[16] for a in recap]
    return out, total

_SPEECH = None
def tm_speech(i):
    global _SPEECH
    if _SPEECH is None:
        _SPEECH = json.load(open('winter_timing.json'))['speech']
    return _SPEECH[i]

def frame(sc, t):
    cv = Canvas()
    sc['draw'](cv, t)
    h = sc['hud']
    if h == "miss":
        hud(cv, 12, 11 if t < 1.0 else 0, 25, "05:00 AM", t >= 1.0)
    elif h:
        hud(cv, *h)
    if sc['i'] != 16:
        caps(cv, t, sc['words'])
    if sc['i'] != 0:
        dissolve(cv, t, 0.12)
    return cv.im.resize((W, H), Image.NEAREST)

if __name__ == '__main__':
    mode = sys.argv[1]
    scenes, total = scene_list()
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@'); frame(scenes[int(n)], float(tt)).save(f'wst_{n}_{tt}.png')
    elif mode == 'scene':
        sc = scenes[int(sys.argv[2])]
        tmp = f'tmp_w_{sc["i"]:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
        for f in range(nf):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'wscene_{sc["i"]:02d}.mp4')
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
    bright_from = starts[15]; recap_from = starts[16]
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
            elif kind == 'pop':
                add(sfx, a, sq(mf(84), 0.05, 0.5) * env(int(0.05 * SR), 0.03), 0.05)
            elif kind == 'win':
                add(sfx, a, np.concatenate([sq(mf(m), 0.08, 0.5) for m in [72, 76, 79, 84]]), 0.04)
    for a in RECAP_T:
        add(sfx, a, sq(mf(84), 0.05, 0.5) * env(int(0.05 * SR), 0.03), 0.05)
    mix = mus + sfx
    f = int(0.4 * SR); mix[-f:] *= np.linspace(1, 0, f)
    mix = np.tanh(mix * 1.1) * 0.8
    with wave.open('winter_bg.wav', 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes())

RECAP_T = json.load(open('winter_timing.json'))['recap']
if __name__ == '__main__' and sys.argv[1] == 'audio':
    st, tot, _ = load_timing(); build_audio(tot, st)
