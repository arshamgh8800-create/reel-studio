"""Reel 4: 7 Days in Monk Mode - UI-explainer style (ui.py)."""
import sys, os, json, math, subprocess
from PIL import Image, ImageDraw
import ui
from ui import (W, H, FPS, Card, place, pill, big_number, bar3d, cursor, mascot, caption, section_flash, k_in, ease,
                lerp, font, WHITE, INK, BLUE, RED, GREEN, ORANGE, YELLOW, MUTED_D, MUTED_L)

TIMING = 'reel4_timing.json'
TM = json.load(open(TIMING))
C_ME = (120, 200, 255)   # mascot shirt: calm blue for monk mode
PURPLE = (150, 110, 255)

def at(sc, word, n=0):
    hits = [t for w, t in sc['words'] if w.lower().rstrip('.,:?!').startswith(word.lower())]
    return hits[min(n, len(hits) - 1)] if hits else 0.0

# ---------------- helpers ----------------
def day_badge(fr, n, dark, t):
    """'DAY n / 7' pill with 7 progress dots, under the caption."""
    c = Card(520, 110, dark, radius=55)
    c.text(40, 55, f"DAY {n}", 'b', 44, anchor='lm')
    for i in range(7):
        x = 250 + i * 36
        col = GREEN if i < n - 1 else (YELLOW if i == n - 1 else ((50, 51, 58) if dark else (225, 220, 208)))
        c.ellipse(x, 42, x + 26, 68, col)
    place(fr, c.im, W / 2, 560, k_in(t, 0.0, 0.2))

def phone_img(on=False, scale=1.0, notif=0):
    w, h = int(300 * scale), int(600 * scale)
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 26, 20 + w, 26 + h], int(50 * scale), fill=(0, 0, 0, 120))
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], int(50 * scale), fill=(30, 31, 36), outline=(70, 71, 80), width=4)
    scr = (52, 120, 255) if on else (8, 8, 10)
    d.rounded_rectangle([34, 34, 6 + w, 6 + h], int(40 * scale), fill=scr)
    d.rounded_rectangle([20 + w / 2 - 50 * scale, 44, 20 + w / 2 + 50 * scale, 44 + 24 * scale], 12, fill=(0, 0, 0))
    if on:
        d.text((20 + w / 2, 20 + h * 0.3), "9:41", font=font('x', int(90 * scale)), fill=WHITE, anchor='mm')
        if notif:
            r = 60 * scale; cx, cy = 20 + w - 10, 30
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
            d.text((cx, cy), str(notif), font=font('b', int(44 * scale)), fill=WHITE, anchor='mm')
    return im

def box_img(open_=0.0):
    """Wooden-ish lock box, lid opens with open_ 0->1."""
    im = Image.new('RGBA', (620, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    body, dark = (176, 120, 72), (128, 84, 48)
    d.rounded_rectangle([40, 260, 580, 540], 30, fill=body, outline=dark, width=6)
    d.rectangle([40, 300, 580, 330], fill=dark)
    # lock
    if open_ < 0.5:
        d.rounded_rectangle([270, 360, 350, 450], 14, fill=YELLOW, outline=(170, 130, 0), width=4)
        d.arc([280, 320, 340, 390], 180, 360, fill=(170, 130, 0), width=10)
    lid_y = 260 - 200 * open_
    d.rounded_rectangle([30, lid_y - 70, 590, lid_y + 10], 26, fill=lerp(body, (255, 255, 255), 0.12), outline=dark, width=6)
    return im

# ---------------- scenes ----------------
def s0(fr, t, sc):
    tb, ts = at(sc, 'box'), at(sc, 'seven')
    drop = ease((t - (tb - 0.4)) / 0.5) if t > tb - 0.4 else 0
    place(fr, box_img(1 - ease((t - tb - 0.1) / 0.3) if t > tb else 1.0), W / 2, 1300, k_in(t, 0.0, 0.2))
    if drop < 1:
        ph = phone_img(on=True, scale=0.8, notif=9)
        place(fr, ph, W / 2, 700 + 560 * drop, 1.0)
    if t > ts - 0.05:
        place(fr, pill("LOCKED  ·  7 DAYS", True, dot=RED, size=46), W / 2, 1700, k_in(t, ts - 0.05, 0.2))

def s1(fr, t, sc):
    th = at(sc, 'hours')
    c = Card(840, 760, True)
    c.text(40, 40, "SCREEN TIME  ·  LAST WEEK", 's', 30, fill=MUTED_D)
    hrs = 7 * ease((t - 0.3) / max(0.5, th - 0.3)) if t > 0.3 else 0
    c.text(40, 100, f"{int(hrs)}h {int((hrs % 1) * 60):02d}m", 'x', 120)
    c.text(40, 240, "daily average", 'r', 32, fill=MUTED_D)
    vals = [6.6, 7.4, 7.1, 6.8, 7.6, 7.9, 6.9]
    for i, v in enumerate(vals):
        g = ease((t - 0.4 - i * 0.12) / 0.5)
        bar3d(c.d, 100 + i * 100, 720, 60, 380 * v / 8 * g, RED if v > 7.5 else ORANGE)
        c.text(70 + i * 100 + 30, 700, "MTWTFSS"[i], 's', 26, fill=MUTED_D, anchor='mm')
    place(fr, c.im, W / 2, 1110, k_in(t, 0.05))
    te = at(sc, 'every')
    if t > te:
        place(fr, pill("EVERY. SINGLE. DAY.", True, dot=RED, size=36), W / 2, 1600, k_in(t, te, 0.2))

def s2(fr, t, sc):
    day_badge(fr, 1, False, t)
    tr, tf, tn = at(sc, 'reach'), at(sc, 'fifty'), at(sc, 'there')
    n = int(50 * ease((t - tr) / max(0.4, tf + 0.3 - tr))) if t > tr else 0
    c = Card(820, 300, False)
    c.text(40, 40, "TIMES YOU REACHED FOR IT", 's', 30, fill=MUTED_L)
    c.text(40, 100, str(n), 'x', 150, fill=RED if n >= 50 else INK)
    for i in range(min(n, 50)):
        c.rect(380 + (i % 10) * 38, 110 + (i // 10) * 30, 408 + (i % 10) * 38, 132 + (i // 10) * 30, RED, r=6)
    place(fr, c.im, W / 2, 870, k_in(t, 0.1))
    # empty phone slot: dashed outline where the phone used to be
    lay = Image.new('RGBA', (360, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for y in range(20, 500, 40): d.line([(20, y), (20, y + 22)], fill=MUTED_L, width=5); d.line([(340, y), (340, y + 22)], fill=MUTED_L, width=5)
    for x in range(20, 340, 40): d.line([(x, 20), (x + 22, 20)], fill=MUTED_L, width=5); d.line([(x, 500), (x + 22, 500)], fill=MUTED_L, width=5)
    d.text((180, 260), "EMPTY", font=font('b', 44), fill=MUTED_L, anchor='mm')
    place(fr, lay, 380, 1420, k_in(t, 0.3))
    tap = (t * 2.2) % 1
    cursor(fr, 430, 1380 - int(40 * math.sin(tap * math.pi)), click=tap if tap > 0.5 else 0)
    if t > tn:
        place(fr, pill("NOT THERE", False, dot=RED, size=36), 790, 1420, k_in(t, tn, 0.2))

def s3(fr, t, sc):
    day_badge(fr, 2, False, t)
    tt = at(sc, 'ten')
    c = Card(620, 620, False)
    c.text(310, 50, "1 MINUTE", 's', 30, fill=MUTED_L, anchor='mm')
    cx, cy, r = 310, 340, 220
    c.ellipse(cx - r, cy - r, cx + r, cy + r, (238, 235, 226), outline=(210, 205, 195), width=6)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        c.line([(cx + (r - 30) * math.sin(a), cy - (r - 30) * math.cos(a)), (cx + (r - 12) * math.sin(a), cy - (r - 12) * math.cos(a))], MUTED_L, 6)
    a = t * 0.15  # painfully slow hand
    c.line([(cx, cy), (cx + 180 * math.sin(a), cy - 180 * math.cos(a))], RED, 8)
    c.ellipse(cx - 14, cy - 14, cx + 14, cy + 14, INK)
    place(fr, c.im, W / 2, 1050, k_in(t, 0.05))
    if t > tt - 0.05:
        place(fr, pill("FEELS LIKE 10", False, dot=ORANGE, size=42), W / 2, 1520, k_in(t, tt - 0.05, 0.2))
    mascot(fr, 900, 1620, t * 0.3, C_ME, scale=12)

def s4(fr, t, sc):
    day_badge(fr, 3, True, t)
    tq, tth = at(sc, 'quiet'), at(sc, 'thoughts')
    c = Card(820, 300, True)
    c.text(40, 40, "NOISE LEVEL", 's', 30, fill=MUTED_D)
    lvl = max(0.02, 1 - ease((t - tq) / 1.6)) if t > tq else 1.0
    for i in range(24):
        hh = 20 + 150 * lvl * (0.5 + 0.5 * abs(math.sin(i * 1.7 + t * 9)))
        c.rect(40 + i * 31, 250 - hh, 62 + i * 31, 250, lerp(GREEN, RED, lvl), r=5)
    place(fr, c.im, W / 2, 850, k_in(t, 0.05))
    if t > tth - 0.2:
        for i, (txt, x, y) in enumerate([("what do I actually want?", W / 2, 1200), ("why am I always tired?", W / 2 - 60, 1360),
                                         ("I miss drawing", W / 2 + 80, 1500)]):
            place(fr, pill(txt, True, dot=PURPLE, size=34), x, y, k_in(t, tth - 0.2 + i * 0.35, 0.3))
    mascot(fr, 160, 1620, t, C_ME, scale=12)

def s5(fr, t, sc):
    day_badge(fr, 4, False, t)
    ts = at(sc, 'sixty')
    p = int(60 * ease((t - 0.2) / max(0.5, ts + 0.3))) if t > 0.2 else 0
    c = Card(820, 520, False)
    c.text(40, 40, "READING", 's', 30, fill=MUTED_L)
    c.text(40, 90, f"{p}", 'x', 160); c.text(40 + font('x', 160).getlength(str(p)) + 20, 200, "pages", 'm', 44, fill=MUTED_L)
    c.rect(40, 330, 780, 380, (238, 235, 226), r=25)
    if p: c.rect(40, 330, 40 + 740 * p / 60, 380, GREEN, r=25)
    c.text(40, 420, "goal today: none", 'r', 32, fill=MUTED_L)
    place(fr, c.im, W / 2, 1000, k_in(t, 0.05))
    mascot(fr, 880, 1620, t, C_ME, scale=13)

def s6(fr, t, sc):
    day_badge(fr, 5, False, t)
    tw, tn = at(sc, 'week'), at(sc, 'noon')
    tasks = ["Mon  ·  Report", "Tue  ·  Emails", "Wed  ·  Slides", "Thu  ·  Budget", "Fri  ·  Review"]
    c = Card(820, 700, False)
    c.text(40, 36, "THIS WEEK'S WORK", 's', 30, fill=MUTED_L)
    span = max(0.6, tn - tw)
    for i, s in enumerate(tasks):
        y = 100 + i * 115
        c.rect(40, y, 780, y + 95, (238, 235, 226), r=22)
        c.text(80, y + 48, s, 'b', 40, anchor='lm')
        if t > tw + i * span / 5:
            c.rect(670, y + 22, 750, y + 74, GREEN, r=26); c.text(710, y + 48, "✓", 'b', 32, fill=WHITE, anchor='mm')
    place(fr, c.im, W / 2, 1060, k_in(t, 0.05))
    if t > tn:
        place(fr, pill("DONE BY 12:00", False, dot=GREEN, size=42), W / 2, 1560, k_in(t, tn, 0.2))

def s7(fr, t, sc):
    tb, ts = at(sc, 'broken'), at(sc, 'stolen')
    c = Card(820, 420, True)
    c.text(40, 40, "YOUR FOCUS", 's', 30, fill=MUTED_D)
    c.rect(40, 120, 780, 220, (40, 41, 48), r=30)
    lvl = 0.92 if t < ts else 0.92
    c.rect(52, 132, 52 + 716 * lvl, 208, GREEN, r=24)
    c.text(40, 280, "status:", 'r', 34, fill=MUTED_D)
    st = "WORKS FINE" if t > tb + 0.3 else "..."
    c.text(170, 280, st, 'b', 34, fill=GREEN)
    place(fr, c.im, W / 2, 900, k_in(t, 0.05))
    if t > ts:
        k = k_in(t, ts, 0.15)
        lay = Image.new('RGBA', (720, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([20, 20, 700, 210], 24, outline=RED, width=10)
        d.text((360, 115), "STOLEN", font=font('x', 120), fill=RED, anchor='mm')
        lay = lay.rotate(-8, expand=True, resample=Image.BICUBIC)
        place(fr, lay, W / 2, 1380, k)

def s8(fr, t, sc):
    day_badge(fr, 6, False, t)
    tm, tr = at(sc, 'music'), at(sc, 'reason')
    c = Card(820, 520, False)
    c.text(40, 36, "WALK  ·  2.4 KM", 's', 30, fill=MUTED_L)
    pts = [(60 + 700 * u, 320 - 110 * math.sin(u * 5) * (1 - u * 0.4)) for u in [i / 60 for i in range(61)]]
    n = int(60 * ease(t / 2.2)) + 1
    c.line([(x, y) for x, y in pts], (225, 220, 208), 12)
    c.line(pts[:n], GREEN, 12)
    x, y = pts[n - 1]; c.ellipse(x - 16, y - 16, x + 16, y + 16, GREEN, outline=WHITE, width=4)
    place(fr, c.im, W / 2, 980, k_in(t, 0.05))
    if t > tm - 0.1:
        tg = Card(380, 120, False, radius=60)
        tg.text(40, 60, "MUSIC", 'b', 36, anchor='lm')
        tg.rect(230, 30, 340, 90, (210, 205, 195), r=30); tg.ellipse(236, 36, 284, 84, WHITE)
        place(fr, tg.im, 330, 1420, k_in(t, tm - 0.1, 0.2))
    if t > tr - 0.1:
        place(fr, pill("GOAL: none", False, dot=PURPLE, size=36), 780, 1420, k_in(t, tr - 0.1, 0.2))
    mascot(fr, 160 + 60 * t, 1620, t, C_ME, scale=12, walk=True)

def s9(fr, t, sc):
    day_badge(fr, 7, True, t)
    to = at(sc, 'open')
    k = ease((t - to) / 0.5) if t > to else 0
    place(fr, box_img(k), W / 2, 1250, k_in(t, 0.05))
    if k > 0.3:
        ph = phone_img(on=k > 0.9, scale=0.8)
        place(fr, ph, W / 2, 1250 - 330 * ease((k - 0.3) / 0.7), 1.0)

def s10(fr, t, sc):
    tn, tc = at(sc, 'notif'), at(sc, 'clear')
    n = int(142 * ease((t - 0.05) / max(0.6, tn + 0.4))) if t > 0.05 else 0
    clearing = t > tc
    apps = [("Messages", BLUE), ("Instagram", (225, 48, 108)), ("News", RED), ("YouTube", RED), ("Group chat", GREEN)]
    shown = min(5, n // 22 + 1) if n else 0
    for i in range(shown):
        if clearing and t > tc + 0.2 + i * 0.15: continue
        nm, col = apps[i]
        c = Card(820, 120, True, radius=30)
        c.rect(30, 25, 100, 95, col, r=18)
        c.text(130, 40, nm, 'b', 34); c.text(130, 80, "new notification", 'r', 26, fill=MUTED_D)
        place(fr, c.im, W / 2, 900 + i * 150, k_in(t, 0.05 + i * 0.12, 0.2))
    big_number(fr, str(n), W / 2, 600, size=200, fill=RED, k=k_in(t, 0.05, 0.15))
    if clearing:
        sec = int(240 * ease((t - tc) / 1.0))
        place(fr, pill(f"CLEARED IN {sec // 60}:{sec % 60:02d}", True, dot=GREEN, size=40), W / 2, 775, k_in(t, tc, 0.2))

def s11(fr, t, sc):
    tn = at(sc, 'not', 1)
    c = Card(820, 380, True)
    c.text(40, 40, "IMPORTANT", 's', 30, fill=MUTED_D)
    c.text(40, 90, "0", 'x', 180, fill=WHITE)
    c.text(240, 180, "/ 142", 'm', 60, fill=MUTED_D)
    place(fr, c.im, W / 2, 1000, k_in(t, 0.05))
    if t > tn:
        place(fr, pill("NOT ONE", True, dot=RED, size=44), W / 2, 1360, k_in(t, tn, 0.2))

def s12(fr, t, sc):
    tr, tl = at(sc, 'reward'), at(sc, 'leak')
    c = Card(820, 260, False)
    c.text(40, 40, "WHAT YOU THOUGHT", 's', 30, fill=MUTED_L)
    c.text(40, 100, "REWARD", 'x', 90)
    if t > tr + 0.4:
        c.line([(30, 150), (30 + 420 * ease((t - tr - 0.4) / 0.3), 150)], RED, 10)
    place(fr, c.im, W / 2, 760, k_in(t, 0.05))
    if t > tl - 0.4:
        c2 = Card(820, 560, False)
        c2.text(40, 40, "WHAT IT WAS", 's', 30, fill=MUTED_L)
        c2.text(40, 100, "A LEAK", 'x', 90, fill=RED)
        # tank draining focus
        lvl = max(0.1, 1 - (t - tl) / 1.8) if t > tl else 1.0
        c2.rect(500, 120, 740, 480, (238, 235, 226), r=24, outline=(210, 205, 195), width=4)
        c2.rect(510, 470 - 340 * lvl, 730, 470, BLUE, r=18)
        c2.text(620, 300, f"{int(lvl * 100)}%", 'b', 44, fill=WHITE if lvl > 0.5 else INK, anchor='mm')
        for i in range(4):
            yy = 480 + ((t * 300 + i * 40) % 80)
            c2.ellipse(612, yy, 628, yy + 22, BLUE)
        c2.text(40, 260, "focus", 'm', 40, fill=MUTED_L); c2.text(40, 320, "attention", 'm', 40, fill=MUTED_L); c2.text(40, 380, "time", 'm', 40, fill=MUTED_L)
        place(fr, c2.im, W / 2, 1250, k_in(t, tl - 0.4, 0.25))

def s13(fr, t, sc):
    steps = [("1", "PHONE OUT", "in another room", at(sc, 'one'), "ROOM"),
             ("2", "1 HOUR FIRST", "deep work before any screen", at(sc, 'two'), "DEEP"),
             ("3", "2 CHECKS", "messages twice a day", at(sc, 'three'), "TWICE")]
    cur = sum(1 for s in steps if t >= s[3] - 0.05) - 1
    for i, (n, a, b, t0, lab) in enumerate(steps):
        lay = Image.new('RGBA', (300, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        on = i == cur
        col = BLUE if on or cur < 0 else (40, 60, 120)
        d.rounded_rectangle([20, 20, 280, 380], 30, fill=col)
        d.text((150, 170), n, font=font('x', 170), fill=WHITE, anchor='mm')
        d.text((150, 320), lab, font=font('b', 34), fill=WHITE, anchor='mm')
        lay = lay.rotate([10, 0, -10][i], expand=True, resample=Image.BICUBIC)
        place(fr, lay, W / 2 + (i - 1) * 250, 820 - (40 if on else 0), k_in(t, 0.05 + i * 0.1))
    if cur >= 0:
        n, a, b, t0, _ = steps[cur]
        c = Card(820, 270, True)
        c.text(40, 40, f"RULE {n}", 's', 30, fill=MUTED_D)
        c.text(40, 85, a, 'b', 64); c.text(40, 180, b, 'r', 36, fill=MUTED_D)
        place(fr, c.im, W / 2, 1320, k_in(t, t0 - 0.05, 0.2))
    mascot(fr, 880, 1620, t, C_ME, scale=12, walk=cur >= 0)

def s14(fr, t, sc):
    c = Card(840, 330, False)
    c.text(40, 36, "MONK MODE", 's', 30, fill=MUTED_L)
    for i in range(7):
        x = 40 + i * 110; on = t > 0.2 + i * 0.18
        c.rect(x, 100, x + 92, 192, GREEN if on else (238, 235, 226), r=20)
        if on: c.line([(x + 24, 148), (x + 40, 166), (x + 70, 128)], WHITE, 8)
        c.text(x + 46, 240, f"D{i + 1}", 's', 28, fill=MUTED_L, anchor='mm')
    place(fr, c.im, W / 2, 900, k_in(t, 0.05))
    if t > 1.6:
        place(fr, pill("7 / 7  COMPLETE", False, dot=GREEN, size=44), W / 2, 1260, k_in(t, 1.6, 0.2))
    mascot(fr, W / 2, 1620, t, C_ME, scale=16)

def s15(fr, t, sc):
    tb, tc, ty, tn = at(sc, 'be'), at(sc, 'could'), at(sc, 'yes'), at(sc, 'no', 1)
    # YES / NO buttons light as they are said
    for i, (lab, col, t0) in enumerate([("YES", GREEN, ty), ("NO", RED, tn)]):
        on = t >= t0
        c = Card(380, 200, True, radius=40)
        c.rect(20, 20, 360, 180, col if on else (40, 41, 48), r=30)
        c.text(190, 100, lab, 'x', 80, fill=WHITE if on else MUTED_D, anchor='mm')
        place(fr, c.im, W / 2 + (i * 2 - 1) * 220, 800 - (20 if on else 0), k_in(t, tc - 0.1 + i * 0.1))
    place(fr, phone_img(on=False, scale=0.45), W / 2, 1110, k_in(t, 0.05))
    # real channel card stays on screen silently after the question
    place(fr, ui.channel_card("comment yes or no ↓"), W / 2, 1460, k_in(t, tn + 0.3))

# scene, background, key words (italic serif + blue box), sfx
LINES = [
    (s0, 'dark', {'box', 'seven'}, [(0.05, 'pop'), (0.9, 'thud'), (1.6, 'click')]),
    (s1, 'dark', {'seven', 'hours', 'every'}, [(0.3, 'tick'), (2.6, 'thud')]),
    (s2, 'light', {'fifty', 'there'}, [(0.05, 'pop'), (1.0, 'tick'), (1.6, 'tick'), (2.6, 'thud')]),
    (s3, 'light', {'boredom', 'ten'}, [(0.05, 'pop'), (1.8, 'pop')]),
    (s4, 'dark', {'quiet', 'thoughts'}, [(0.05, 'pop'), (2.6, 'pop'), (2.95, 'pop'), (3.3, 'pop')]),
    (s5, 'light', {'sixty', 'trying'}, [(0.05, 'pop'), (0.3, 'tick'), (1.4, 'ding')]),
    (s6, 'light', {'week', 'noon'}, [(0.05, 'pop'), (1.0, 'pop'), (1.3, 'pop'), (1.6, 'pop'), (1.9, 'ding')]),
    (s7, 'dark', {'broken', 'stolen'}, [(0.05, 'pop'), (1.6, 'thud')]),
    (s8, 'light', {'walk', 'music', 'reason'}, [(0.05, 'pop'), (1.5, 'click'), (2.3, 'pop')]),
    (s9, 'dark', {'open', 'box'}, [(0.05, 'pop'), (1.0, 'whoosh'), (1.4, 'ding')]),
    (s10, 'dark', {'142', 'notifications', 'four'}, [(0.05, 'tick'), (0.9, 'tick'), (2.2, 'whoosh')]),
    (s11, 'dark', {'nothing', 'one'}, [(0.05, 'pop'), (1.1, 'thud')]),
    (s12, 'light', {'reward', 'leak'}, [(0.05, 'pop'), (1.3, 'click'), (2.0, 'thud')]),
    (s13, 'dark', {'room', 'deep', 'twice'}, [(0.05, 'pop')]),
    (s14, 'light', {'hear', 'think'}, [(0.2, 'pop'), (0.56, 'pop'), (0.92, 'pop'), (1.28, 'pop'), (1.6, 'ding')]),
    (s15, 'dark', {'seven', 'yes', 'no'}, [(0.05, 'pop')]),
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
            n, tt = spec.split('@'); frame(scenes[int(n)], float(tt)).save(f'r4_{int(n):02d}_{tt}.png')
    elif mode == 'scene':
        sc = scenes[int(sys.argv[2])]
        tmp = f'tmp_r4_{sc["i"]:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
        for f in range(nf):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'r4scene_{sc["i"]:02d}.mp4')
        else: sys.exit(1)
    elif mode == 'audio':
        sections = {i for i, s in enumerate(scenes) if s['section']}
        ui.build_audio(total, TM['starts'], sections, {i: l[3] for i, l in enumerate(LINES)}, 'reel4_bg.wav',
                       bright_from=TM['starts'][13])
