"""Reel 3: Motivation vs Discipline vs Obsession - UI-explainer style (ui.py)."""
import sys, os, json, math, subprocess
from PIL import Image, ImageDraw
import ui
from ui import (W, H, FPS, Card, place, pill, big_number, bar3d, cursor, mascot, caption, section_flash, k_in, ease,
                lerp, font, WHITE, INK, BLUE, RED, GREEN, ORANGE, YELLOW, MUTED_D, MUTED_L)

TIMING = 'reel3_timing.json'
TM = json.load(open(TIMING))
C_MOT, C_DIS, C_OBS = (255, 149, 0), (80, 130, 255), (232, 72, 60)
CY = 1000  # main card centre

def at(sc, word, n=0):
    """Local time of the n-th occurrence of word (prefix match, case-insensitive) in this scene's line."""
    hits = [t for w, t in sc['words'] if w.lower().rstrip('.,:?!').startswith(word.lower())]
    return hits[min(n, len(hits) - 1)] if hits else 0.0

# ---------------- reusable cards ----------------
def profile_card(n, name, color, tag, dark):
    c = Card(820, 330, dark)
    c.rect(40, 40, 250, 250, ui.lerp(color, (255, 255, 255), 0.75) if not dark else ui.lerp(color, (0, 0, 0), 0.55), r=40)
    c.paste(ui.mascot_img(color, 'idle', 12), 145 - 42, 70)
    c.text(290, 70, f"PERSON {n}", 's', 30, fill=MUTED_D if dark else MUTED_L)
    c.text(290, 110, name, 'b', 64)
    c.paste(pill(tag, dark, dot=color, size=30), 290 - 60, 190 - 60)
    return c.im

def habit_row(c, x, y, days, marks, cell=74, gap=12, dark=False):
    for i in range(days):
        cx = x + (i % 7) * (cell + gap); cy = y + (i // 7) * (cell + gap)
        m = marks[i] if i < len(marks) else None
        if m == 'ok':
            c.rect(cx, cy, cx + cell, cy + cell, GREEN, r=16)
            c.line([(cx + 20, cy + 38), (cx + 33, cy + 52), (cx + 56, cy + 24)], WHITE, 7)
        elif m == 'x':
            c.rect(cx, cy, cx + cell, cy + cell, (255, 228, 225) if not dark else (70, 28, 26), r=16, outline=RED, width=3)
            c.line([(cx + 22, cy + 22), (cx + 52, cy + 52)], RED, 6); c.line([(cx + 52, cy + 22), (cx + 22, cy + 52)], RED, 6)
        else:
            c.rect(cx, cy, cx + cell, cy + cell, (40, 41, 48) if dark else (238, 235, 226), r=16)

# ---------------- scenes (frame RGBA, t local seconds, sc) ----------------
def s0(fr, t, sc):
    k = k_in(t, 0.1)
    c = Card(700, 520, True)
    c.rect(0, 0, 700, 130, RED, r=36); c.rect(0, 80, 700, 130, RED)
    c.text(350, 66, "JANUARY", 'b', 52, fill=WHITE, anchor='mm')
    c.text(350, 330, "1", 'x', 260, anchor='mm')
    c.text(350, 470, "NEW GOAL: GET FIT", 's', 30, fill=MUTED_D, anchor='mm')
    place(fr, c.im, W / 2, 900, k)
    for i, (col, x) in enumerate([(C_MOT, 300), (C_DIS, 540), (C_OBS, 780)]):
        mascot(fr, x, 1500, t + i, col, scale=12, k=k_in(t, 0.3 + i * 0.18, 0.25))

def s1(fr, t, sc):
    items = [("Same gym", "6 PM, 3x A WEEK", at(sc, 'gym')), ("Same plan", "12-WEEK PROGRAM", at(sc, 'plan')), ("Same app", "HABIT TRACKER", at(sc, 'app'))]
    for i, (a, b, t0) in enumerate(items):
        c = Card(820, 190, True)
        c.rect(36, 40, 146, 150, (40, 41, 48), r=28)
        c.text(91, 95, str(i + 1), 'b', 54, anchor='mm')
        c.text(180, 52, a, 'b', 50); c.text(180, 114, b, 's', 30, fill=MUTED_D)
        c.rect(640, 70, 780, 120, (24, 70, 40), r=25); c.text(710, 95, "x3", 'b', 30, fill=GREEN, anchor='mm')
        place(fr, c.im, W / 2, 720 + i * 250, k_in(t, t0 - 0.1, 0.25))

def person(fr, t, sc, n, name, color, tag, dark):
    place(fr, profile_card(n, name, color, tag, dark), W / 2, 820, k_in(t, 0.05))
    mascot(fr, W / 2, 1520, t, color, scale=22, k=k_in(t, 0.3))

def s2(fr, t, sc): person(fr, t, sc, 1, "Mo", C_MOT, "MOTIVATION", False)
def s5(fr, t, sc): person(fr, t, sc, 2, "Dee", C_DIS, "DISCIPLINE", True)
def s8(fr, t, sc): person(fr, t, sc, 3, "Ob", C_OBS, "OBSESSION", False)

def s3(fr, t, sc):
    t1, t4, t9 = at(sc, 'day', 0), at(sc, 'day', 1), at(sc, 'day', 2)
    # post card
    c = Card(820, 300, False)
    c.paste(ui.mascot_img(C_MOT, 'idle', 6), 40, 30)
    c.text(110, 40, "mo.gets.fit", 's', 30); c.text(110, 78, "Day 1", 'r', 26, fill=MUTED_L)
    c.text(40, 150, "NEW ME. LET'S GO!!!", 'b', 52)
    likes = min(48, int(max(0, t - t1) * 60))
    c.text(40, 232, f"{likes} likes", 's', 30, fill=RED)
    place(fr, c.im, W / 2, 720, k_in(t, t1 - 0.1))
    # tracker
    marks = []
    for d in range(14):
        if d < 4: marks.append('ok' if t > t1 + d * 0.35 else None)
        elif d < 9: marks.append('x' if t > t9 + (d - 4) * 0.1 else None)
        else: marks.append(None)
    c2 = Card(820, 330, False)
    c2.text(40, 36, "HABIT: GYM", 's', 30, fill=MUTED_L)
    habit_row(c2, 40, 90, 14, marks, cell=96, gap=14)
    place(fr, c2.im, W / 2, 1150, k_in(t, t4 - 0.15))
    if t > t9:
        place(fr, pill("LAST SEEN 5 DAYS AGO", False, dot=RED, size=34), W / 2, 1450, k_in(t, t9 + 0.3))
    if t > t4 and t < t9:
        mascot(fr, 880, 1620, t, C_MOT, scale=14)

def s4(fr, t, sc):
    tm, te = at(sc, 'mood'), at(sc, 'expire')
    c = Card(820, 420, False)
    c.text(40, 40, "MOTIVATION LEVEL", 's', 30, fill=MUTED_L)
    lvl = 1.0 if t < tm else max(0.0, 1 - (t - tm) / max(0.5, te - tm + 0.4))
    c.rect(40, 110, 700, 290, (238, 235, 226), r=30); c.rect(700, 165, 735, 235, (210, 205, 195), r=8)
    if lvl > 0.01:
        c.rect(52, 122, 52 + 636 * lvl, 278, lerp(RED, GREEN, lvl), r=22)
    c.text(40, 330, f"{int(lvl * 100)}%", 'x', 60, fill=lerp(RED, INK, lvl))
    place(fr, c.im, W / 2, 900, k_in(t, 0.05))
    if t > te:
        k = k_in(t, te, 0.15)
        lay = Image.new('RGBA', (700, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([20, 20, 680, 200], 24, outline=RED, width=10)
        d.text((350, 110), "EXPIRED", font=font('x', 110), fill=RED, anchor='mm')
        lay = lay.rotate(-8, expand=True, resample=Image.BICUBIC)
        place(fr, lay, W / 2, 1350, k)

def s6(fr, t, sc):
    tg = at(sc, 'goes')
    c = Card(820, 380, True)
    c.text(40, 40, "6:00 AM  ·  REMINDER", 's', 28, fill=MUTED_D)
    c.text(40, 90, "Gym session", 'b', 60)
    c.text(40, 180, "Mood today:", 'r', 34, fill=MUTED_D)
    for i in range(10):
        c.rect(260 + i * 50, 180, 300 + i * 50, 220, (RED if i < 2 else (50, 51, 58)), r=8)
    done = t > tg + 0.35
    c.rect(40, 270, 780, 345, GREEN if done else BLUE, r=37)
    c.text(410, 307, "DONE  ✓" if done else "START WORKOUT", 'b', 36, fill=WHITE, anchor='mm')
    place(fr, c.im, W / 2, 950, k_in(t, 0.05))
    if t > tg - 0.5:
        k = ease((t - (tg - 0.5)) / 0.5)
        cursor(fr, int(900 - 330 * k), int(1500 - 340 * k), click=max(0, min(1, (t - tg - 0.3) / 0.4)) if t > tg + 0.3 else 0)
    mascot(fr, 880, 1620, t, C_DIS, scale=14, walk=done)

def s7(fr, t, sc):
    n = 1 + int(89 * ease((t - 0.2) / 2.0)) if t > 0.2 else 1
    big_number(fr, f"{n}", W / 2, 640, size=230, fill=WHITE, k=k_in(t, 0.05))
    ImageDraw.Draw(fr).text((W / 2, 800), "DAY STREAK", font=font('s', 40), fill=MUTED_D, anchor='mm')
    c = Card(820, 600, True)
    for i in range(90):
        x = 40 + (i % 15) * 50; y = 40 + (i // 15) * 90
        c.rect(x, y, x + 38, y + 70, GREEN if i < n else (40, 41, 48), r=8)
    place(fr, c.im, W / 2, 1250, k_in(t, 0.15))

def s9(fr, t, sc):
    rows = [("05:00", "Gym", 'ok', at(sc, 'trains')), ("18:00", "Gym again", 'ok', at(sc, 'twice')),
            ("23:30", "Sleep", 'skip', at(sc, 'skips', 0)), ("20:00", "Friends", 'skip', at(sc, 'skips', 1))]
    c = Card(820, 560, False)
    c.text(40, 36, "OB'S SCHEDULE", 's', 30, fill=MUTED_L)
    for i, (tm, what, st, t0) in enumerate(rows):
        y = 100 + i * 112
        if t < t0: continue
        c.rect(40, y, 780, y + 92, (238, 235, 226), r=20)
        c.text(70, y + 46, tm, 's', 32, fill=MUTED_L, anchor='lm'); c.text(230, y + 46, what, 'b', 40, anchor='lm')
        if st == 'ok':
            c.rect(660, y + 22, 750, y + 70, GREEN, r=24); c.text(705, y + 46, "✓", 'b', 32, fill=WHITE, anchor='mm')
        else:
            w_ = font('b', 40).getlength(what); c.line([(225, y + 48), (240 + w_, y + 48)], RED, 6)
            c.rect(620, y + 22, 750, y + 70, (255, 228, 225), r=24); c.text(685, y + 46, "SKIP", 'b', 26, fill=RED, anchor='mm')
    place(fr, c.im, W / 2, 1000, k_in(t, 0.05))

def chart(c, x0, y0, w, h, series, upto, dark):
    grid = (40, 41, 48) if dark else (230, 226, 216)
    for i in range(5): c.line([(x0, y0 + h * i / 4), (x0 + w, y0 + h * i / 4)], grid, 2)
    for col, f in series:
        pts = []
        n = int(60 * upto)
        for i in range(n + 1):
            u = i / 60; pts.append((x0 + w * u, y0 + h * (1 - f(u))))
        if len(pts) > 1: c.line(pts, col, 9)
        if pts: c.ellipse(pts[-1][0] - 12, pts[-1][1] - 12, pts[-1][0] + 12, pts[-1][1] + 12, col)

f_obs = lambda u: min(0.95, u * 3.2) if u < 0.45 else max(0.02, 0.95 - (u - 0.45) * 9)
f_mot = lambda u: max(0.02, 0.7 - u * 4) if u > 0.05 else 0.7
f_dis = lambda u: 0.08 + 0.85 * u

def s10(fr, t, sc):
    tb, tz = at(sc, 'burns'), at(sc, 'zero')
    c = Card(820, 600, False)
    c.text(40, 36, "OB'S PROGRESS", 's', 30, fill=MUTED_L)
    up = min(1.0, 0.45 * ease(t / max(0.5, tb)) + (0.25 * ease((t - tb) / 0.6) if t > tb else 0))
    chart(c, 50, 110, 720, 420, [(C_OBS, f_obs)], up, False)
    place(fr, c.im, W / 2, 1000, k_in(t, 0.05))
    if t > tz:
        big_number(fr, "0", W / 2, 1480, size=200, fill=RED, k=k_in(t, tz, 0.2))

def s11(fr, t, sc):
    for i, (col, nm) in enumerate([(C_MOT, "Mo"), (C_DIS, "Dee"), (C_OBS, "Ob")]):
        c = Card(280, 380, True)
        c.rect(30, 30, 250, 250, lerp(col, (0, 0, 0), 0.55), r=30)
        c.paste(ui.mascot_img(col, 'idle', 12), 140 - 42, 55)
        c.text(140, 310, nm, 'b', 44, anchor='mm')
        place(fr, c.im, 210 + i * 330, 1000, k_in(t, 0.05 + i * 0.12))
    if t > at(sc, 'wins'):
        big_number(fr, "?", W / 2, 1450, size=220, fill=YELLOW, k=k_in(t, at(sc, 'wins'), 0.2))

def s12(fr, t, sc):
    c = Card(860, 700, True)
    c.text(40, 36, "WHO'S STILL GOING?", 's', 30, fill=MUTED_D)
    up = ease(t / 2.6)
    chart(c, 50, 120, 760, 460, [(C_MOT, f_mot), (C_OBS, f_obs), (C_DIS, f_dis)], up, True)
    for i, (col, nm) in enumerate([(C_MOT, "Motivation"), (C_OBS, "Obsession"), (C_DIS, "Discipline")]):
        c.ellipse(50 + i * 270, 622, 74 + i * 270, 646, col); c.text(86 + i * 270, 634, nm, 's', 28, anchor='lm')
    place(fr, c.im, W / 2, 1000, k_in(t, 0.05))
    if t > at(sc, 'never'):
        place(fr, pill("DISCIPLINE WINS", True, dot=C_DIS, size=40), W / 2, 1500, k_in(t, at(sc, 'never')))

def s13(fr, t, sc):
    c = Card(820, 640, False)
    c.text(40, 36, "DEE'S DAY  (every day)", 's', 30, fill=MUTED_L)
    for i, s in enumerate(["06:00  Gym", "07:00  Read 10 pages", "22:00  Sleep"]):
        y = 110 + i * 150
        c.rect(40, y, 780, y + 120, (238, 235, 226), r=24)
        c.text(80, y + 60, s, 'b', 42, anchor='lm')
        if t > 0.6 + i * 0.4:
            c.rect(660, y + 30, 740, y + 90, GREEN, r=30); c.text(700, y + 60, "✓", 'b', 36, fill=WHITE, anchor='mm')
    c.text(410, 590, "same. same. same.", 'r', 34, fill=MUTED_L, anchor='mm')
    place(fr, c.im, W / 2, 1000, k_in(t, 0.05))
    mascot(fr, 880, 1620, t, C_DIS, scale=14)

def s14(fr, t, sc):
    steps = [("1", "TINY GOAL", "so small you can't fail", at(sc, 'one')),
             ("2", "SAME TIME", "every single day", at(sc, 'two')),
             ("3", "TRACK IT", "never miss twice", at(sc, 'three'))]
    cur = sum(1 for s in steps if t >= s[3] - 0.05) - 1
    # fanned numbered cards
    for i, (n, a, b, t0) in enumerate(steps):
        lay = Image.new('RGBA', (300, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        on = i == cur
        col = (226, 80, 50) if on or cur < 0 else (120, 50, 40)
        d.rounded_rectangle([20, 20, 280, 380], 30, fill=col)
        d.text((150, 170), n, font=font('x', 170), fill=WHITE, anchor='mm')
        d.text((150, 320), ["GOAL", "TIME", "TRACK"][i], font=font('b', 34), fill=WHITE, anchor='mm')
        lay = lay.rotate([10, 0, -10][i], expand=True, resample=Image.BICUBIC)
        place(fr, lay, W / 2 + (i - 1) * 250, 820 - (40 if on else 0), k_in(t, 0.05 + i * 0.1))
    if cur >= 0:
        n, a, b, t0 = steps[cur]
        c = Card(820, 270, True)
        c.text(40, 40, f"STEP {n}", 's', 30, fill=MUTED_D)
        c.text(40, 85, a, 'b', 64); c.text(40, 180, b, 'r', 36, fill=MUTED_D)
        place(fr, c.im, W / 2, 1320, k_in(t, t0 - 0.05, 0.2))
        mascot(fr, 880, 1620, t, C_DIS, scale=14, walk=True)

def s15(fr, t, sc):
    tf = at(sc, 'follow')
    if t < tf - 0.1:
        place(fr, pill("MOTIVATION  →  STARTS IT", True, dot=C_MOT, size=44), W / 2, 850, k_in(t, at(sc, 'motivation')))
        place(fr, pill("DISCIPLINE  →  FINISHES IT", True, dot=C_DIS, size=44), W / 2, 1050, k_in(t, at(sc, 'discipline')))
    else:
        c = Card(820, 330, True)
        c.rect(40, 40, 200, 200, lerp(C_DIS, (0, 0, 0), 0.55), r=100)
        c.paste(ui.mascot_img(C_DIS, 'idle', 9), 120 - 31, 62)
        c.text(240, 70, "Discipline Reels", 'b', 46); c.text(240, 130, "Part 4 coming next", 'r', 30, fill=MUTED_D)
        fol = t > tf + 0.75
        c.rect(40, 230, 780, 300, (40, 41, 48) if fol else BLUE, r=35)
        c.text(410, 265, "Following" if fol else "Follow", 'b', 36, fill=WHITE, anchor='mm')
        place(fr, c.im, W / 2, 950, k_in(t, tf - 0.1))
        k = ease((t - tf) / 0.5)
        cursor(fr, int(900 - 420 * k), int(1500 - 395 * k), click=max(0, min(1, (t - tf - 0.6) / 0.4)) if t > tf + 0.6 else 0)
        mascot(fr, 540, 1560, t, C_DIS, scale=16, k=k_in(t, tf + 0.2))

# scene, background, key words (italic serif + blue box), sfx
LINES = [
    (s0, 'dark', {'same', 'goal', 'first'}, [(0.1, 'pop'), (0.35, 'pop'), (0.55, 'pop'), (0.7, 'pop')]),
    (s1, 'dark', {'gym', 'plan', 'app'}, [(0.25, 'pop'), (1.1, 'pop'), (2.0, 'pop')]),
    (s2, 'light', {'motivation'}, [(0.05, 'pop')]),
    (s3, 'light', {'posts', 'sore', 'gone'}, [(0.3, 'pop'), (1.9, 'pop'), (3.7, 'thud')]),
    (s4, 'light', {'mood', 'expire'}, [(0.05, 'pop'), (2.4, 'thud')]),
    (s5, 'dark', {'discipline'}, [(0.05, 'pop')]),
    (s6, 'dark', {'anyway'}, [(0.05, 'pop'), (2.15, 'click'), (2.2, 'ding')]),
    (s7, 'dark', {'90', 'ninety', 'streak'}, [(0.2, 'tick'), (1.1, 'tick'), (2.2, 'ding')]),
    (s8, 'light', {'obsession'}, [(0.05, 'pop')]),
    (s9, 'light', {'twice', 'sleep', 'friends'}, [(0.3, 'pop'), (0.7, 'pop'), (1.6, 'pop'), (2.5, 'pop')]),
    (s10, 'light', {'burns', 'zero'}, [(0.05, 'pop'), (1.2, 'whoosh'), (2.6, 'thud')]),
    (s11, 'dark', {'wins'}, [(0.05, 'pop'), (0.17, 'pop'), (0.29, 'pop'), (0.5, 'ding')]),
    (s12, 'dark', {'hottest', 'never'}, [(0.05, 'pop'), (2.4, 'ding')]),
    (s13, 'light', {'boring', 'works'}, [(0.6, 'pop'), (1.0, 'pop'), (1.4, 'pop')]),
    (s14, 'dark', {'system', 'small', 'time', 'twice'}, [(0.05, 'pop'), (1.3, 'pop'), (4.4, 'pop'), (6.6, 'pop')]),
    (s15, 'dark', {'starts', 'finishes', 'follow'}, [(0.15, 'pop'), (1.6, 'pop'), (3.2, 'pop'), (3.85, 'click')]),
]

def scene_list():
    st, total = TM['starts'], TM['total']
    out = []
    for i, (fn, bg, keys, _) in enumerate(LINES):
        e = st[i + 1] if i + 1 < len(st) else total
        out.append(dict(i=i, draw=fn, bg=bg, keys=keys, start=st[i], dur=e - st[i], words=TM['words'][i],
                        section=(i == 0 or LINES[i - 1][1] != bg)))
    return out, total

def frame(sc, t):
    fr = ui.background(sc['bg']).copy()
    sc['draw'](fr, t, sc)
    caption(fr, t, sc['words'], sc['keys'], sc['bg'] == 'dark')
    if sc['section'] and sc['i']:
        fr = section_flash(fr, t)
    return fr.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1]
    scenes, total = scene_list()
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@'); frame(scenes[int(n)], float(tt)).save(f'r3_{int(n):02d}_{tt}.png')
    elif mode == 'scene':
        sc = scenes[int(sys.argv[2])]
        tmp = f'tmp_r3_{sc["i"]:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
        for f in range(nf):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'r3scene_{sc["i"]:02d}.mp4')
        else: sys.exit(1)
    elif mode == 'audio':
        sections = {i for i, s in enumerate(scenes) if s['section']}
        ui.build_audio(total, TM['starts'], sections, {i: l[3] for i, l in enumerate(LINES)}, 'reel3_bg.wav',
                       bright_from=TM['starts'][12])
