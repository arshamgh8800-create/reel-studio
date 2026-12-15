"""Short #16 v2 'LATER' (silent story + the Voice speaks, 9:16, 52 s, 24 fps). Scenario: skills/library/scenarios/shorts/glow16.md (v2)
Reuses glow.py (look) + glow16_build.py (cloud, desk pieces). Run: python3 later16_build.py [frames|still T|sheet|audio|final]"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glow as G
import glow16_build as B
from glow import W, H, SS, C, S, shape, rrect, ell, wobble, stroke, dee, glow_char, glow_layer, finish, text, meter, FONT

OUT = B.OUT; AUD = B.AUD; FPS, TOTAL = 24, 52.0
F = B.F; ease = B.ease; canvas = B.canvas
INK = (48, 40, 36); RED = B.RED

# the Voice: (voice file, start, bubble from, bubble to, text). Dee: on-screen only (white cloud).
VL = [('q1', 0.3, 0.2, 2.1, 'I never tell him to quit.'), ('q2', 2.2, 2.1, 4.0, 'I just say... later.'),
      ('v1', 5.4, 5.2, 7.9, 'Just one look.'), ('q3', 13.4, 13.2, 15.0, 'Start fresh. Monday.'),
      ('v3', 15.6, 15.4, 19.9, 'It has to be perfect first.'), ('q4', 21.4, 21.2, 25.0, "You're tired. Rest."),
      ('q5', 25.7, 25.6, 26.9, 'Tomorrow.'), ('v5', 31.5, 31.4, 33.0, 'Just check once.'),
      ('q6', 37.6, 37.5, 40.9, "Today doesn't count."), ('q7', 46.3, 46.2, 47.6, '...later?')]
DEE = [(27.0, 28.9, 'No. Today.'), (47.6, 50.0, 'It still talks. I just stopped listening.')]
LAUGH = [('laugh1', 9.7, 0.9), ('laugh2', 23.6, 1.0)]
TAILS = [(0, 4, (560, 520)), (4, 8, (300, 760)), (11, 15, (300, 760)), (15, 20, (60, 1960)), (20, 25, (700, 960)),
         (25, 27, (300, 820)), (31, 33, (560, 1500)), (37, 41, (170, 1300)), (46, 48, (170, 1300))]
VDUR = {}
B.fade_text = lambda img, *a, **k: img      # old v1 texts off (sh_door etc.)


def grin_at(t):
    g = 0.0
    for n, v, a, b, s in VL:
        if v <= t <= v + VDUR.get(n, 1.5): g = max(g, 0.45 + 0.35 * abs(math.sin((t - v) * 11)))
    for n, a, ln in LAUGH:
        if a <= t <= a + ln: g = max(g, 0.7 + 0.3 * abs(math.sin((t - a) * 16)))
    return g


def cloud(img, s, y, t, t0, t1, size=76, fill=(10, 8, 12), col=RED, tail=True):
    a = max(0, min(1, (t - t0) / 0.25, (t1 - t) / 0.3)); pop = 0.86 + 0.14 * ease((t - t0) / 0.3)
    ft = ImageFont.truetype(FONT, size); tw = ImageDraw.Draw(img).textlength(s, font=ft)
    if tw > W - 220: size = int(size * (W - 220) / tw); ft = ImageFont.truetype(FONT, size); tw = ImageDraw.Draw(img).textlength(s, font=ft)
    cx, cy = W / 2, y + size * 0.55; rx, ry = (tw / 2 + 80) * pop, (size * 0.95 + 30) * pop
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m); rng = np.random.default_rng(int(t * 8) % 3 + 5)
    md.ellipse([cx - rx * 0.92, cy - ry * 0.8, cx + rx * 0.92, cy + ry * 0.8], fill=255)
    for i in range(14):
        an = 2 * math.pi * i / 14; pr = ry * (0.55 + 0.12 * rng.random())
        px, py = cx + rx * 0.86 * math.cos(an), cy + ry * 0.78 * math.sin(an)
        md.ellipse([px - pr, py - pr, px + pr, py + pr], fill=255)
    tgt = next((p for a_, b_, p in TAILS if a_ <= t < b_), None) if tail else None
    if tgt:
        dx, dy = tgt[0] - cx, tgt[1] - cy; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
        ex, ey = cx + ux * rx * 0.95, cy + uy * ry * 1.05
        for j, (f, r) in enumerate([(0.0, 30), (0.18, 20), (0.33, 12)]):
            d0 = min(L * 0.5, 420) * f + 34 * j; px, py = ex + ux * d0, ey + uy * d0
            md.ellipse([px - r * pop, py - r * pop, px + r * pop, py + r * pop], fill=255)
    soft = m.filter(ImageFilter.GaussianBlur(22)); core = m.filter(ImageFilter.GaussianBlur(3))
    al = np.maximum(np.asarray(core, np.float32) / 255 * 0.95, np.asarray(soft, np.float32) / 255 * 0.5) * a
    f = np.asarray(img.convert('RGB'), np.float32)
    f = f * (1 - al[..., None]) + np.array(fill, np.float32) * al[..., None]
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).text((cx - tw / 2, y), s, font=ft, fill=255)
    gt = np.asarray(g.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 * a
    if col == RED:
        gb = np.asarray(g.filter(ImageFilter.GaussianBlur(12)), np.float32) / 255 * 0.6 * a
        f = 255 - (255 - f) * (1 - gb[..., None] * np.array(RED, np.float32)[None, None] / 255)
    f = f * (1 - gt[..., None]) + np.array(col, np.float32) * gt[..., None]
    return Image.fromarray(f.clip(0, 255).astype(np.uint8))


def talk(img, t, y=1520):
    for n, v, a, b, s in VL:
        if a <= t <= b:
            yy = 1640 if 31 <= t < 33 else y
            img = cloud(img, s, yy, t, a, b, size=64 if n == 'v5' else 76)
    for a, b, s in DEE:
        if a <= t <= b: img = cloud(img, s, y, t, a, b, size=70, fill=(250, 247, 240), col=INK, tail=False)
    return img


def label(img, s):
    """time label top-left: always tells WHEN we are."""
    d = ImageDraw.Draw(img); ft = ImageFont.truetype(FONT, 50); w = d.textlength(s, font=ft)
    d.rounded_rectangle([50, 52, 50 + w + 44, 128], radius=20, fill=(250, 247, 240), outline=INK, width=3)
    d.text((72, 58), s, font=ft, fill=INK)
    return img


def laptop(d, x0, y0, x1, y1, lines, col=(60, 70, 90)):
    """laptop on a desk / floor, screen text lines [(s, size, colour)]."""
    shape(d, rrect(*S(x0, y0), *S(x1, y1), 10 * SS), (30, 32, 40), 500, 3.2)
    shape(d, rrect(*S(x0 + 18, y0 + 18), *S(x1 - 18, y1 - 14), 6 * SS), (220, 230, 244), 501, 2.4)
    shape(d, [S(x0 - 30, y1 + 26), S(x1 + 30, y1 + 26), S(x1, y1), S(x0, y1)], (44, 46, 56), 502, 3)
    yy = y0 + 34
    for s, sz, c in lines:
        d.text(S(x0 + 40, yy), s, font=F(sz), fill=c or col); yy += sz * 1.25


def room_desk(t, night=False, face='focus', phone=True, glow_char_on=0.0, timer=None, sticky=None, door_glow=None, lines=None):
    """Dee at his desk with the laptop (right). night = blue room."""
    if night: im, d = B.night_room(floor=1320)
    else: im, d = B.day_room()
    shape(d, rrect(*S(40, 520), *S(300, 1322), 6 * SS), (150, 112, 80), 50, 3.4)          # door
    shape(d, rrect(*S(70, 560), *S(270, 1300), 4 * SS), (166, 126, 92), 51, 2.6)
    d.ellipse([*S(240, 920), *S(262, 942)], fill=C['ink'])
    d.rectangle([*S(60, 1306), *S(282, 1322)], fill=(16, 18, 30))
    shape(d, rrect(*S(540, 1000), *S(1060, 1032), 6 * SS), C['wood'], 52, 3.2)
    shape(d, rrect(*S(580, 1032), *S(606, 1322), 4 * SS), C['wood'], 53, 3.0)
    shape(d, rrect(*S(1000, 1032), *S(1026, 1322), 4 * SS), C['wood'], 54, 3.0)
    laptop(d, 720, 850, 930, 975, lines or [('script', 30, None)])
    if timer:
        shape(d, rrect(*S(950, 940), *S(1050, 1000), 8 * SS), (40, 40, 46), 59, 2.6); d.text(S(958, 944), timer, font=F(40), fill=C['red'])
    if phone:
        shape(d, rrect(*S(620, 982), *S(700, 1000), 5 * SS), (22, 24, 32), 60, 2.4)
    shape(d, rrect(*S(372, 1080), *S(540, 1104), 6 * SS), (92, 66, 48), 61, 3.0)
    shape(d, rrect(*S(372, 860), *S(394, 1322), 6 * SS), (92, 66, 48), 62, 3.0)
    shape(d, rrect(*S(516, 1104), *S(536, 1322), 4 * SS), (92, 66, 48), 63, 3.0)
    dee(d, 'sit_write', 450, 1078, 1.0, face=face, seed=70)
    if sticky:
        shape(d, rrect(*S(560, 300), *S(980, 300 + 84 * len(sticky) + 60), 8 * SS), (244, 214, 104), 900, 3.2)
        for i, s in enumerate(sticky): d.text(S(596, 322 + i * 84), s, font=F(70 if i == 0 else 60), fill=C['red'] if i == 0 else C['ink'])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = np.exp(-((xx - 830) ** 2 / (2 * 200 ** 2) + (yy - 920) ** 2 / (2 * 150 ** 2)))[..., None] * np.array([0.35, 0.45, 0.7] if night else [0.5, 0.36, 0.14], np.float32)
    ga = None
    if glow_char_on > 0:
        gl, ga, _ = glow_char((300, 1000 - 120 * glow_char_on), src=(660, 990), sc=1.15 + 0.25 * glow_char_on, flip=False, t=t, rot=18, grin=grin_at(t))
        dm = B.dee_mask('sit_write', 450, 1078, 1.0, face=face, seed=70); ga = ga * (1 - dm) * glow_char_on; gl = gl * (1 - dm[..., None] * 0.8) * glow_char_on
        light = light + gl
    if door_glow is not None:
        gl2, ga2 = glow_layer((90, 1316), (90 + 260 * door_glow, 1316 - 160 * door_glow), t=t, size=0.1 + 0.35 * door_glow, eye=1.0, spread=0.6, look=(0.4, 0.2))
        light = light + gl2; ga = ga2 if ga is None else np.maximum(ga, ga2)
    return finish(im, light=light, glow_alpha=ga, grade=(0.7, 0.72, 0.92) if night else (1, 0.97, 0.92), paper=0.5 if night else 1,
                  vign=0.7 if night else 0.45, bloom=0.4)


# ---------------- shots ----------------
def sh_hook(t, k):
    im, d = B.night_room(floor=1360)
    shape(d, rrect(*S(430, 1320), *S(650, 1370), 10 * SS), (22, 24, 32), 950, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lt = np.exp(-((xx - 540) ** 2 + (yy - 1320) ** 2) / (2 * 150 ** 2))[..., None] * np.array([0.3, 0.5, 0.95], np.float32)
    rise = ease(t / 1.2)
    gl, ga, _ = glow_char((560, 1260 - 300 * rise), src=(540, 1330), sc=1.6 + 0.6 * rise, flip=False, t=t, rot=-6, grin=grin_at(t))
    return B.push(finish(im, light=lt + gl, glow_alpha=ga, grade=(0.7, 0.72, 0.92), paper=0.5, vign=0.8, bloom=0.6), k, 0.06)


def sh_desk19(t, k):
    picked = t > 6.6
    out = room_desk(t, face='focus' if not picked else 'tired', phone=not picked, glow_char_on=ease((t - 5.0) / 1.2),
                    lines=[('VIDEO 1 - SCRIPT', 22, C['ink']), ('|', 22, None)])
    if not picked and t > 4.6:   # buzz: phone shakes (drawn as red notification dot glow)
        ImageDraw.Draw(out).ellipse([690 + 4 * math.sin(t * 60), 970, 708 + 4 * math.sin(t * 60), 988], fill=C['red'])
    return label(out, '19:00')


def sh_clock(t, k):
    if t >= 9.5:
        return label(B.G.scene_night_bed(t=t, rise=1.0, whisper=None, size=1.0, grin=grin_at(t)), '02:30')
    im = canvas((40, 42, 70)); d = ImageDraw.Draw(im)
    q = min(1, max(0, (t - 8.0) / 1.45)); mins = 19 * 60 + 5 + q * (7 * 60 + 25)
    cx, cy, r = 540, 820, 330
    shape(d, [S(cx + x, cy + y) for x, y in ell(0, 0, r, r)], (246, 242, 230), 960, 3.4)
    for i in range(12):
        a = math.radians(i * 30); d.line([S(cx + 0.85 * r * math.sin(a), cy - 0.85 * r * math.cos(a)), S(cx + 0.95 * r * math.sin(a), cy - 0.95 * r * math.cos(a))], fill=C['ink'], width=int(6 * SS))
    ha = math.radians((mins / 60 % 12) * 30); ma = math.radians((mins % 60) * 6)
    d.line(wobble([S(cx, cy), S(cx + 0.5 * r * math.sin(ha), cy - 0.5 * r * math.cos(ha))], 961, 0.6), fill=C['ink'], width=int(16 * SS))
    d.line(wobble([S(cx, cy), S(cx + 0.8 * r * math.sin(ma), cy - 0.8 * r * math.cos(ma))], 962, 0.6), fill=C['red'], width=int(9 * SS))
    hh = int(mins // 60) % 24; mm = int(mins % 60)
    out = finish(im, grade=(0.8, 0.82, 0.95), paper=0.6, vign=0.6, bloom=0.3)
    out = text(out, f'{hh:02d}:{mm:02d}', 1250, 150, col=(250, 247, 240), glow=False)
    return label(out, 'STILL SCROLLING')


def laptop_close(lines, wall=(196, 176, 146), night=False):
    im = canvas((36, 38, 64) if night else C['paper']); d = ImageDraw.Draw(im)
    laptop(d, 110, 420, 970, 1080, lines)
    return finish(im, grade=(0.75, 0.78, 0.95) if night else (1, 0.97, 0.92), paper=0.6 if night else 1, vign=0.55, bloom=0.3)


def sh_morning(t, k):
    if t < 13.0:
        out = laptop_close([('VIDEO 1 - SCRIPT', 84, C['ink']), ('1. hook: ...', 76, None), ('2. why it is hard', 76, None),
                            ('3.', 76, None), ('only 3 lines', 76, C['red'])])
        return label(B.push(out, (t - 11) / 2, 0.04), 'NEXT MORNING')
    out = room_desk(t, face='tired', phone=True, glow_char_on=ease((t - 13.2) / 0.8), lines=[('VIDEO 1', 22, C['ink']), ('3 lines', 22, C['red'])])
    return label(out, 'NEXT MORNING')


def sh_calendar(t, k):
    im, d = B.sticky_bg()
    if t < 18.0:
        e = lambda a: min(1, max(0, (t - a) / 0.4))
        starts = [0] + ([1] if t > 16.6 else []) + ([2] if t > 17.5 else [])
        B.calendar(d, 'JULY', starts, [e(16.2), e(17.1), e(17.9)], 1 + int(max(0, t - 15) * 6))
        lab = 'MONDAY... MONDAY... MONDAY'
    else:
        i = min(4, int((t - 18.0) / 0.4)); B.calendar(d, B.MONTHS[i], [0, 1, 2, 3][: 2 + i % 3], [1, 1, 1, 1], [43, 74, 104, 135, 146][i])
        lab = ['AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER'][i]
    out = finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.2)
    return label(out, lab)


def sh_low(t, k, turn=False):
    im, d = B.night_room()
    laptop(d, 640, 980, 1010, 1220, [('my channel', 40, None), ('last upload:', 40, None), ('146 days ago', 46, C['red'])])
    if not turn:
        hip = (300, 1300); J = dee(d, 'hug', hip[0], hip[1], 1.3, face='closed' if t < 21 or t > 22.5 else 'tired', seed=510); pose, kw = 'hug', dict(face='closed', seed=510)
    else:
        hip = (330, 1160); dee(d, 'walkA', hip[0], hip[1], 1.25, face='focus', seed=520); pose, kw = 'walkA', dict(face='focus', seed=520)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    scr = np.exp(-((xx - 820) ** 2 / (2 * 260 ** 2) + (yy - 1120) ** 2 / (2 * 200 ** 2)))[..., None] * np.array([0.35, 0.45, 0.7], np.float32)
    if not turn:
        wrap = ease((t - 21.0) / 2.5)
        gl, ga, _ = glow_char((hip[0] - 90 + 50 * wrap, hip[1] - 150 - 10 * wrap), src=(140, 1296), sc=1.35, flip=False, t=t, rot=14 + 16 * wrap, grin=grin_at(t))
        dm = B.dee_mask('hug', hip[0], hip[1], 1.3, **kw)
    else:      # he stands and turns to it; it shrinks back when he answers
        back = ease((t - 27.2) / 1.2)
        gl, ga, _ = glow_char((150 - 60 * back, 1050 + 60 * back), src=(140, 1296), sc=1.35 - 0.4 * back, flip=False, t=t, rot=10, grin=grin_at(t))
        dm = B.dee_mask('walkA', hip[0], hip[1], 1.25, **kw)
    ga = ga * (1 - dm); gl = gl * (1 - dm[..., None] * 0.8)
    out = finish(im, light=scr + gl, glow_alpha=ga, grade=(0.7, 0.72, 0.92), paper=0.5, vign=0.75, bloom=0.5)
    return label(B.push(out, k, 0.05), 'DECEMBER')


def sh_day1(t, k):
    if t < 31.0:     # the new sticky
        im, d = B.sticky_bg()
        shape(d, rrect(*S(150, 520), *S(930, 1160), 10 * SS), (244, 214, 104), 620, 3.4)
        tip = B.write(d, [('TODAY: 90 MIN', 200, 600, 100), ('PHONE:', 200, 780, 100), ('OTHER ROOM', 200, 920, 110)], min(1, (t - 29.1) / 1.6))
        if tip: B.pov_hand(d, tip)
        out = finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.3)
    else:            # the door shuts on the Voice + the study card
        out = B.sh_door(t, (t - 31) / 2)
        dd = ImageDraw.Draw(out); dd.rounded_rectangle([90, 170, 990, 310], radius=18, fill=(250, 247, 240), outline=INK, width=3)
        dd.text((120, 182), 'Ward et al., 2017:', font=ImageFont.truetype(FONT, 40), fill=C['red'])
        dd.text((120, 236), 'a phone in sight lowers focus, even when off', font=ImageFont.truetype(FONT, 40), fill=INK)
    return meter(label(out, 'DAY 1'), 1)


def sh_work1(t, k):
    if t < 35.4:
        mm = 90 - int((t - 33) * 3)
        return meter(label(room_desk(t, phone=False, timer=f'{mm}:00', door_glow=0.35, lines=[('VIDEO 1 - SCRIPT', 22, C['ink']), ('...........', 22, None)]), 'DAY 1'), 1)
    out = G.scene_notebook(day=1, tallies=1 if t > 36.0 else 0, tick=False)
    return meter(label(B.push(out, (t - 35.4) / 1.6, 0.05), 'DAY 1 - URGE = 1 LINE'), 1)


def sh_day2(t, k):
    if t < 39.0:
        im, d = B.day_room(1400)
        shape(d, rrect(*S(330, 760), *S(750, 1400), 16 * SS), (236, 238, 240), 970, 3.6)     # washing machine
        d.ellipse([*S(400, 900), *S(680, 1180)], fill=(70, 80, 96), outline=C['ink'], width=int(5 * SS))
        d.ellipse([*S(440, 940), *S(640, 1140)], fill=(120, 150, 190))
        shape(d, [S(x, y) for x, y in ell(560, 1430, 330, 40)], (120, 160, 210), 971, 3)       # water on the floor
        shape(d, rrect(*S(560, 640), *S(900, 760), 8 * SS), (250, 247, 240), 972, 3); d.text(S(590, 652), 'BROKEN', font=F(84), fill=C['red'])
        shape(d, rrect(*S(30, 420), *S(230, 1402), 6 * SS), (150, 112, 80), 973, 3.2); d.rectangle([*S(40, 1388), *S(220, 1402)], fill=(16, 18, 30))
        gl, ga = glow_layer((80, 1396), (80 + 300 * ease((t - 37.2) / 1), 1300), t=t, size=0.45, eye=1.0, spread=0.6, look=(0.4, 0.2))
        out = finish(im, light=gl, glow_alpha=ga, grade=(1, 0.97, 0.92), paper=1, vign=0.5, bloom=0.3)
    else:
        mm = 90 - int((t - 39) * 2)
        out = room_desk(t, phone=False, timer=f'{mm}:00', door_glow=0.6, sticky=['DAY 2', '90 min', 'anyway.'], lines=[('VIDEO 1 - EDIT', 22, C['ink'])])
    return meter(label(out, 'DAY 2'), 2)


def sh_day3(t, k):
    if t < 43.0:
        out = room_desk(t, phone=False, timer='00:00' if t > 41.3 else '00:01', door_glow=0.2, lines=[('VIDEO 1', 22, C['ink']), ('DONE', 22, C['red'])])
        if t > 41.4:
            d = ImageDraw.Draw(out); c = min(1, (t - 41.4) / 0.4)
            d.line(wobble([(960, 900), (990, 925), (990 + 50 * c, 925 - 80 * c)], 990, 1), fill=(40, 160, 70), width=12)
            d.text((560, 640), '| | |', font=ImageFont.truetype(FONT, 110), fill=INK)
            d.text((560, 760), '3 urges. 0 answered.', font=ImageFont.truetype(FONT, 50), fill=INK)
    else:
        out = laptop_close([('my channel', 60, None), ('', 20, None), ('VIDEO UPLOADED', 76, C['ink']), ('last upload:', 60, None),
                            ('today', 92, (40, 150, 70))])
        out = B.push(out, (t - 43) / 3, 0.04)
    return meter(label(out, 'DAY 3'), 3)


def sh_payoff(t, k):
    return meter(label(room_desk(t, phone=False, timer='00:00', door_glow=0.08 * max(0.2, 1 - (t - 46) / 3),
                                 lines=[('VIDEO 2 - SCRIPT', 22, C['ink'])]), 'DAY 3'), 3)


def sh_end(t, k):
    im = canvas((20, 20, 28)); out = finish(im, paper=0.4, vign=0.6, bloom=0.1)
    out = text(out, 'DAY 3 / 66', 640, 110, col=(250, 247, 240), glow=False)
    out = text(out, 'What does yours say?', 900, 80, col=(250, 247, 240), glow=False)
    return text(out, 'LATER  or  TOMORROW', 1040, 84, col=RED, glow=False)


SHOTS = [(0, 4, sh_hook), (4, 8, sh_desk19), (8, 11, sh_clock), (11, 15, sh_morning), (15, 20, sh_calendar), (20, 25, sh_low),
         (25, 29, lambda t, k: sh_low(t, k, turn=True)), (29, 33, sh_day1), (33, 37, sh_work1), (37, 41, sh_day2), (41, 46, sh_day3),
         (46, 50, sh_payoff), (50, 52, sh_end)]


def frame(i):
    t = i / FPS; G.BOIL = (i // 3) % 3
    for a, b, fn in SHOTS:
        if a <= t < b or (b == TOTAL and t >= a):
            return np.asarray(talk(fn(t, (t - a) / (b - a)).convert('RGB'), t), np.uint8).tobytes()


SFX = [('buzz', 0.0, 0.7), ('buzz', 4.6, 0.9), ('tick', 8.1, 0.6), ('tick', 8.5, 0.6), ('tick', 8.9, 0.6), ('flip', 18.0, 0.7), ('flip', 18.4, 0.7),
       ('flip', 18.8, 0.7), ('flip', 19.2, 0.7), ('flip', 19.6, 0.7), ('erase', 16.2, 0.9), ('erase', 17.1, 0.9), ('erase', 17.9, 0.8),
       ('pen', 29.2, 0.9), ('door', 31.0, 1.0), ('tick', 33.2, 0.5), ('tick', 36.0, 1.0), ('washer', 37.0, 1.0), ('beep', 41.3, 0.9),
       ('tick', 41.5, 0.8)]
VO = [(n, v, 1.0) for n, v, a, b, s in VL] + [(n, a, 0.9) for n, a, ln in LAUGH] + [('sigh', 13.0, 0.9), ('sigh', 21.0, 0.8)]


def audio():
    duck = '+'.join(f'between(t,{at - 0.1:.2f},{at + 2.2:.2f})' for n, at, v in VO)
    inp = ['-i', f'{AUD}/music_b.mp3', '-stream_loop', '-1', '-i', f'{AUD}/room.mp3']; fl = []
    fl.append(f"[0:a]volume='if(between(t,26.9,27.2),0.2,if({duck},0.45,1))':eval=frame,volume=0.85[m]")
    fl.append("[1:a]atrim=0:52,volume='if(lt(t,29),0.5,0)':eval=frame[r]")
    mix = ['[m]', '[r]']
    for j, (n, at, v) in enumerate(SFX + [(n, at, v * 1.9) for n, at, v in VO]):
        inp += ['-i', f'{AUD}/{n}.mp3']; idx = j + 2
        extra = ',lowpass=f=900' if n == 'v5' else ''      # muffled behind the door
        fl.append(f'[{idx}:a]volume={v * 1.6}{extra},adelay={int(at * 1000)}|{int(at * 1000)}[s{j}]'); mix.append(f'[s{j}]')
    fl.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 1.2}:d=1.2,'
              'loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000',
                    f'{OUT}/later16_audio.wav'], check=True)


def load_vdur():
    for n, *_ in VL:
        p = f'{AUD}/{n}.mp3'
        if os.path.exists(p):
            VDUR[n] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                           capture_output=True, text=True).stdout or 1.5)


load_vdur()

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'frames'
    if cmd == 'sheet':     # one contact sheet of key moments (cheap check)
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.frombytes('RGB', (W, H), frame(int(t * FPS))).resize((270, 480)) for t in ts]
        c = Image.new('RGB', (270 * len(ims), 480)); [c.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]
        c.save('/tmp/claude-0/s/207575187869/scratchpad/later_sheet.png'); print('ok')
    elif cmd == 'frames':
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/later16_video.mp4'],
                             stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for b in pool.imap(frame, range(int(TOTAL * FPS)), chunksize=4): p.stdin.write(b)
        p.stdin.close(); p.wait(); print('video ok')
    elif cmd == 'audio':
        audio(); print('audio ok')
    elif cmd == 'final':
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/later16_video.mp4', '-i', f'{OUT}/later16_audio.wav',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{OUT}/glow16.mp4'], check=True); print('final ok')
