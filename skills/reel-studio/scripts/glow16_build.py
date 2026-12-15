"""Short #16 'The Glow' - full build (silent story, 9:16, 52 s, 24 fps). Scenario: skills/library/scenarios/shorts/glow16.md
Look engine: glow.py. Music: media/shorts/glow16/audio/music_b.mp3 (ElevenLabs Music, quiet -> turn ~26-28 s -> beat -> calm).
Run: python3 glow16_build.py [frames|still T|audio|final]"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import glow as G
from glow import W, H, SS, C, S, shape, rrect, ell, wobble, stroke, dee, glow_char, glow_layer, finish, text, meter, FONT

ROOT = G.ROOT; OUT = os.path.join(ROOT, 'media/shorts/glow16'); AUD = os.path.join(OUT, 'audio')
FPS, TOTAL = 24, 52.0
WHISPER = (170, 200, 255)
F = lambda sz: ImageFont.truetype(FONT, int(sz * SS))
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 3


def canvas(col): return Image.new('RGB', (W * SS, H * SS), col)


def dee_mask(pose, x, y, sc, **kw):
    """Dee's silhouette at final res, to keep him IN FRONT of the Glow."""
    m = Image.new('L', (W * SS, H * SS), 0); dee(ImageDraw.Draw(m), pose, x, y, sc, col=255, **kw)
    return np.asarray(m.resize((W, H), Image.LANCZOS), np.float32)[..., None][..., 0] / 255


# the Glow's lines: (voice start, bubble from, bubble to, text). Its voice is heard AND its words sit in a black smoke
# cloud with RED text, tail pointing at the Glow (user 15 Dec). Laughs/sighs are heard when a face shows them.
LINES = [(1.7, 1.6, 3.5, 'Just one look.'), (5.1, 5.0, 9.4, 'Monday. Properly.'), (10.1, 10.0, 17.8, 'It has to be perfect first.'),
         (19.2, 19.0, 25.4, 'Rest. Plans can wait.'), (30.2, 30.0, 35.6, 'Just check once.'), (38.4, 38.3, 40.2, 'You earned a day off.')]
LAUGHS = [(13.4, 0.9), (22.4, 1.0), (31.8, 0.8)]          # the Glow chuckles (start, length) - its grin shows
TAILS = [(0, 3.5, (330, 700)), (3.5, 9.5, (210, 1250)), (9.5, 13.0, (60, 1960)), (13.0, 15.5, (330, 700)), (15.5, 18.0, (60, 1960)),
         (18.0, 26.0, (700, 960)), (29.5, 33.0, (330, 1120)), (33.0, 36.0, (560, 1500)), (36.0, 42.0, (220, 1220))]
RED = (232, 52, 44)
VDUR = {'Just one look.': 1.5, 'Monday. Properly.': 1.9, 'It has to be perfect first.': 2.0, 'Rest. Plans can wait.': 2.1,
        'Just check once.': 1.3, 'You earned a day off.': 1.3}
# the Glow's voice (ElevenLabs v4, voice 'Grav - Deep, Dark & Sinister', whispering) cut into lines + laughs + a growl when it loses;
# Dee's worried sigh when he curls up (his face shows it)
VOICE = [('v1', 1.7, 1.0), ('v2', 5.1, 1.0), ('v3', 10.1, 1.0), ('laugh1', 13.4, 0.9), ('sigh', 18.3, 0.9), ('v4', 19.2, 1.0),
         ('laugh2', 22.4, 0.9), ('v5', 30.2, 1.0), ('laugh3', 31.8, 0.9), ('v6', 38.4, 1.0), ('growl', 45.7, 0.8)]


def grin_at(t):
    """how open the Glow's red grin is: while it speaks and while it laughs."""
    g = 0.0
    for v, a, b, s in LINES:
        dur = VDUR[s]
        if v <= t <= v + dur: g = max(g, 0.45 + 0.35 * abs(math.sin((t - v) * 11)))
    for a, ln in LAUGHS:
        if a <= t <= a + ln: g = max(g, 0.7 + 0.3 * abs(math.sin((t - a) * 16)))
    return g


def cloud(img, s, y, t, t0, t1, size=76):
    """black smoke speech cloud, red words, puff-tail toward the Glow."""
    from PIL import ImageFilter
    a = max(0, min(1, (t - t0) / 0.25, (t1 - t) / 0.3)); pop = 0.86 + 0.14 * ease((t - t0) / 0.3)
    ft = ImageFont.truetype(FONT, size); tw = ImageDraw.Draw(img).textlength(s, font=ft)
    cx, cy = W / 2, y + size * 0.55; rx, ry = (tw / 2 + 80) * pop, (size * 0.95 + 30) * pop
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m); rng = np.random.default_rng(int(t * 8) % 3 + 5)
    md.ellipse([cx - rx * 0.92, cy - ry * 0.8, cx + rx * 0.92, cy + ry * 0.8], fill=255)
    n = 14
    for i in range(n):            # puffs around the rim
        an = 2 * math.pi * i / n; pr = ry * (0.55 + 0.12 * rng.random())
        px, py = cx + rx * 0.86 * math.cos(an), cy + ry * 0.78 * math.sin(an)
        md.ellipse([px - pr, py - pr, px + pr, py + pr], fill=255)
    tgt = next((p for a_, b_, p in TAILS if a_ <= t < b_), None)
    if tgt:                       # 3 shrinking puffs toward the Glow
        dx, dy = tgt[0] - cx, tgt[1] - cy; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
        ex = cx + ux * rx * 0.95 + 0; ey = cy + uy * ry * 1.05
        for j, (f, r) in enumerate([(0.0, 30), (0.18, 20), (0.33, 12)]):
            d0 = min(L * 0.5, 420) * f + 34 * j
            px, py = ex + ux * d0, ey + uy * d0
            md.ellipse([px - r * pop, py - r * pop, px + r * pop, py + r * pop], fill=255)
    soft = m.filter(ImageFilter.GaussianBlur(22)); core = m.filter(ImageFilter.GaussianBlur(3))
    al = np.maximum(np.asarray(core, np.float32) / 255 * 0.93, np.asarray(soft, np.float32) / 255 * 0.55) * a
    f = np.asarray(img, np.float32)
    f = f * (1 - al[..., None]) + np.array((10, 8, 12), np.float32) * al[..., None]
    out = Image.fromarray(f.clip(0, 255).astype(np.uint8))
    # red words with a red glow
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).text((cx - tw / 2, y), s, font=ft, fill=255)
    gb = np.asarray(g.filter(ImageFilter.GaussianBlur(12)), np.float32) / 255 * 0.6 * a
    gt = np.asarray(g.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 * a
    f = np.asarray(out, np.float32)
    f = 255 - (255 - f) * (1 - gb[..., None] * np.array(RED, np.float32)[None, None] / 255)
    f = f * (1 - gt[..., None]) + np.array(RED, np.float32) * gt[..., None]
    return Image.fromarray(f.clip(0, 255).astype(np.uint8))


def fade_text(img, s, y, t, t0, t1, size=68, col=None, glow=True):
    if not (t0 <= t <= t1): return img
    if col is None: return cloud(img, s, y, t, t0, t1, max(size, 76))        # the Glow speaks
    a = min(1, (t - t0) / 0.3, (t1 - t) / 0.3)
    return Image.blend(img, text(img.copy(), s, y, size, col=col, glow=glow), max(0, a))


def push(img, k, z=0.035):
    """slow camera push-in over the shot (k = 0..1)."""
    z = 1 + z * k; w, h = int(W / z), int(H / z)
    return img.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.LANCZOS)


def pov_hand(d, tip):
    tx, ty = tip
    stroke(d, [S(tx + 150, ty + 250), S(tx + 420, ty + 560), S(tx + 700, ty + 1100)], C['hood'], 140, 301)
    d.ellipse([*S(tx + 40, ty + 100), *S(tx + 170, ty + 220)], fill=C['skin'], outline=C['ink'], width=int(3 * SS))
    d.line(wobble([S(tx, ty), S(tx + 150, ty + 250)], 302, 0.5), fill=(52, 54, 62), width=int(22 * SS))
    d.line([S(tx, ty), S(tx + 14, ty + 22)], fill=C['ink'], width=int(10 * SS))


def write(d, lines, frac, col=C['ink']):
    """reveal lines char by char; returns the pen tip position."""
    total = sum(len(l[0]) for l in lines); k = int(total * frac); tip = None
    for s, x, y, sz in lines:
        n = min(len(s), max(0, k)); k -= len(s)
        if n <= 0: break
        ft = F(sz); d.text(S(x, y), s[:n], font=ft, fill=col)
        tip = (x + d.textlength(s[:n], font=ft) / SS, y + sz * 0.75)
    return tip


# ---------------- shots ----------------
def sh_night(t, k, rise_from=None):
    rise = 1.0 if rise_from is None else 0.05 + 0.95 * ease((t - rise_from) / 2.2)
    return G.scene_night_bed(t=t, rise=rise, whisper=None, size=0.35 + 0.65 * rise, grin=grin_at(t))


PLAN = [('5-YEAR PLAN', 200, 470, 96), ('- a house', 220, 610, 76), ('- a new city', 220, 710, 76), ('- my own thing', 220, 810, 76),
        ('START: MONDAY', 200, 960, 84)]


def sticky_bg():
    im = canvas((150, 112, 80)); d = ImageDraw.Draw(im)
    for i in range(14): d.line(wobble([S(0, 140 * i + 40), S(W, 140 * i + 60)], 200 + i, 3), fill=(136, 100, 70), width=int(4 * SS))
    return im, d


def sh_plan(t, k):
    im, d = sticky_bg()
    shape(d, rrect(*S(150, 380), *S(930, 1120), 10 * SS), (244, 214, 104), 310, 3.4)
    fr = min(1, (t - 3.6) / 3.6); tip = write(d, PLAN, fr)
    if t > 7.6:      # circle around START
        c = min(1, (t - 7.6) / 0.7); pts = ell(520, 1000, 330, 70, -60, -60 + 360 * c, 40)
        if len(pts) > 2: d.line(wobble([S(x, y) for x, y in pts], 320, 1.4), fill=C['red'], width=int(7 * SS))
        tip = pts[-1]
    # the phone face-down at the edge, a thin wisp of the Glow on it
    shape(d, rrect(*S(60, 1330), *S(250, 1420), 14 * SS), (24, 26, 34), 330, 3)
    if tip: pov_hand(d, tip)
    gl, ga = glow_layer((150, 1330), (200, 1180), t=t, size=0.35, spread=0.7, eye=0.9, look=(0.6, 0.3))
    out = finish(im, light=gl, glow_alpha=ga, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.3)
    return fade_text(push(out, k), 'Monday. Properly.', 1520, t, 5.0, 9.4)


def calendar(d, month, starts, erased, tag_days, new_tag=None):
    shape(d, rrect(*S(70, 330), *S(1010, 1230), 14 * SS), (250, 246, 236), 400, 3.6)
    shape(d, rrect(*S(70, 330), *S(1010, 460), 14 * SS), (63, 95, 143), 401, 3.6)
    d.text(S(110, 346), month, font=F(84), fill=(250, 246, 236))
    for i, w in enumerate('MTWTFSS'): d.text(S(110 + i * 130, 470), w, font=F(42), fill=(120, 110, 100))
    for r in range(5):
        for c in range(7):
            d.rectangle([*S(90 + c * 130, 530 + r * 136), *S(90 + c * 130 + 128, 530 + r * 136 + 134)], outline=(200, 190, 175), width=int(2 * SS))
            d.text(S(98 + c * 130, 534 + r * 136), str(r * 7 + c + 1), font=F(30), fill=(150, 140, 128))
    for i, r in enumerate(starts):
        x, y = 96, 580 + r * 136
        d.text(S(x, y), 'START', font=F(40), fill=(63, 95, 143))
        if i < len(erased) and erased[i] > 0:
            e = erased[i]
            for j in range(int(9 * e)):
                d.line(wobble([S(x - 4, y + 8 + j * 5), S(x + 118, y + 4 + j * 6)], 410 + j + r * 20, 2.5), fill=C['ink'], width=int(5 * SS))
    shape(d, rrect(*S(250, 1270), *S(830, 1360), 10 * SS), (250, 246, 236), 420, 3)
    d.text(S(285, 1282), f'last video: {tag_days} days ago', font=F(54), fill=C['red'])


def sh_calendar(t, k):
    im, d = sticky_bg()
    # START on Monday row 0 -> erased at 10.4 -> row 1 -> erased at 11.9 -> row 2 -> erased 12.8
    e = lambda a: min(1, max(0, (t - a) / 0.4))
    starts = [0] + ([1] if t > 10.8 else []) + ([2] if t > 12.2 else [])
    tag = 1 + int(max(0, t - 9.5) / 3.5 * 20)
    calendar(d, 'JULY', starts, [e(10.3), e(11.8), e(12.7)], tag)
    out = finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.2)
    return fade_text(push(out, k), 'It has to be perfect first.', 1520, t, 10.0, 17.8)


MONTHS = ['AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER']


def sh_months(t, k):
    i = min(4, int((t - 15.5) / 0.5)); im, d = sticky_bg()
    tag = [43, 74, 104, 135, 146][i]
    calendar(d, MONTHS[i], [0, 1, 2, 3][: 2 + i % 3], [1, 1, 1, 1], tag)
    out = finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.2)
    return fade_text(out, 'It has to be perfect first.', 1520, t, 10.0, 17.8)


def night_room(col_top=(36, 38, 64), col_bot=(52, 54, 86), floor=1300):
    im = canvas(col_top); d = ImageDraw.Draw(im)
    for yy in range(0, H * SS, 8):
        q = yy / (H * SS); d.rectangle([0, yy, W * SS, yy + 8], fill=tuple(int(a + (b - a) * q) for a, b in zip(col_top, col_bot)))
    d.rectangle([0, floor * SS, W * SS, H * SS], fill=(30, 32, 48))
    d.line(wobble([S(0, floor), S(W, floor)], 2, 1.2), fill=C['ink'], width=int(3 * SS))
    return im, d


def sh_low(t, k):
    im, d = night_room()
    # laptop on the floor (right), screen to us: his channel, last upload 146 days ago
    shape(d, rrect(*S(640, 980), *S(1010, 1220), 10 * SS), (30, 32, 40), 500, 3.2)
    shape(d, rrect(*S(662, 1000), *S(988, 1200), 6 * SS), (210, 222, 240), 501, 2.4)
    d.text(S(684, 1020), 'my channel', font=F(40), fill=(60, 70, 90))
    d.text(S(684, 1080), 'last upload:', font=F(40), fill=(60, 70, 90))
    d.text(S(684, 1130), '146 days ago', font=F(46), fill=C['red'])
    shape(d, [S(610, 1300), S(1040, 1300), S(1010, 1220), S(640, 1220)], (44, 46, 56), 502, 3)
    hip = (300, 1300)
    J = dee(d, 'hug', hip[0], hip[1], 1.3, face='closed', seed=510)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    scr = np.exp(-((xx - 820) ** 2 / (2 * 260 ** 2) + (yy - 1120) ** 2 / (2 * 200 ** 2)))[..., None] * np.array([0.35, 0.45, 0.7], np.float32)
    # the Glow sits behind him and wraps its arm over him, from the phone on the floor
    wrap = ease((t - 18.4) / 2.5)
    gl, ga, _ = glow_char((hip[0] - 90 + 50 * wrap, hip[1] - 150 - 10 * wrap), src=(140, 1296), sc=1.35, flip=False, t=t, rot=14 + 16 * wrap, grin=grin_at(t))
    dm = dee_mask('hug', hip[0], hip[1], 1.3, face='closed', seed=510); ga = ga * (1 - dm); gl = gl * (1 - dm[..., None] * 0.8)
    shape(d, rrect(*S(100, 1278), *S(190, 1300), 6 * SS), (22, 24, 32), 520, 2)
    out = finish(im, light=scr + gl, glow_alpha=ga, grade=(0.7, 0.72, 0.92), paper=0.5, vign=0.75, bloom=0.5)
    return fade_text(push(out, k, 0.05), 'Rest. Plans can wait.', 1520, t, 19.0, 25.4)


def sh_turn(t, k):
    if t < 26.4: return Image.new('RGB', (W, H), (6, 6, 8))
    im, d = sticky_bg()
    if t < 27.4:      # the 5-year sticky rips in two, halves fly apart
        q = ease((t - 26.4) / 0.8); off = 260 * q
        shape(d, [S(150 - off, 380 + off * 0.3), S(520 - off, 380 + off * 0.3), S(490 - off, 1120 + off * 0.5), S(150 - off, 1120 + off * 0.5)], (244, 214, 104), 610, 3.4)
        shape(d, [S(540 + off, 380 - off * 0.2), S(930 + off, 380 - off * 0.2), S(930 + off, 1120 + off * 0.4), S(510 + off, 1120 + off * 0.4)], (244, 214, 104), 611, 3.4)
        d.text(S(200 - off, 470 + off * 0.3), '5-YEAR', font=F(96), fill=C['ink'])
        d.text(S(560 + off, 470 - off * 0.2), 'PLAN', font=F(96), fill=C['ink'])
        tip = None
    else:             # a new small sticky: TODAY: 90 MIN
        shape(d, rrect(*S(190, 560), *S(890, 1060), 10 * SS), (244, 214, 104), 620, 3.4)
        tip = write(d, [('TODAY:', 260, 640, 120), ('90 MIN.', 260, 800, 150)], min(1, (t - 27.5) / 1.6))
        if tip: pov_hand(d, tip)
    out = finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.3)
    if t >= 29.0: out = meter(out, 1)
    return out


def day_room(floor=1320, wall=C['paper']):
    im = canvas(wall); d = ImageDraw.Draw(im)
    d.rectangle([0, floor * SS, W * SS, H * SS], fill=(196, 176, 146))
    d.line(wobble([S(0, floor), S(W, floor)], 2, 1.2), fill=C['ink'], width=int(3 * SS))
    return im, d


def sh_walk(t, k):
    im, d = day_room()
    shape(d, rrect(*S(800, 520), *S(1060, 1322), 6 * SS), (150, 112, 80), 700, 3.4)      # door to the other room (open)
    shape(d, rrect(*S(830, 560), *S(1030, 1322), 4 * SS), (60, 56, 64), 701, 2.6)
    q = (t - 29.5) / 3.5; x = 180 + 520 * q
    pose = 'walkA' if int(t * 4) % 2 == 0 else 'walkB'
    J = dee(d, pose, x, 1170 - 6 * abs(math.sin(t * 12.5)), 1.25, face='focus', seed=720)
    ph = J['phone']
    gl, ga, _ = glow_char((x - 300, 1010), src=ph, sc=1.1, flip=False, t=t, rot=26, melt=1.3, grin=grin_at(t))
    dm = dee_mask(pose, x, 1170 - 6 * abs(math.sin(t * 12.5)), 1.25, face='focus', seed=720); ga = ga * (1 - dm); gl = gl * (1 - dm[..., None] * 0.8)
    out = finish(im, light=gl, glow_alpha=ga, grade=(1, 0.97, 0.92), paper=1, vign=0.45, bloom=0.3)
    return meter(fade_text(out, 'Just check once.', 1520, t, 30.0, 35.6), 1)


def sh_door(t, k):
    im, d = day_room(1500)
    shape(d, rrect(*S(220, 180), *S(860, 1502), 8 * SS), (150, 112, 80), 800, 3.6)
    shape(d, rrect(*S(270, 240), *S(810, 1470), 6 * SS), (166, 126, 92), 801, 2.8)
    d.ellipse([*S(760, 860), *S(800, 900)], fill=C['ink'])
    d.rectangle([*S(230, 1484), *S(850, 1502)], fill=(14, 16, 26))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    leak = np.exp(-((xx - 540) ** 2 / (2 * 300 ** 2) + (yy - 1510) ** 2 / (2 * 30 ** 2)))[..., None] * np.array([0.25, 0.45, 0.95], np.float32)
    gl, ga = glow_layer((420, 1500), (600, 1494), t=t, size=0.3, spread=0.4, eye=1.0, look=(0.3, 0.1))
    out = finish(im, light=leak + gl, glow_alpha=ga, grade=(1, 0.97, 0.92), paper=1, vign=0.5, bloom=0.4)
    return meter(fade_text(push(out, k, 0.06), 'Just check once.', 1620, t, 30.0, 35.6), 1)


STICKIES = [(36.0, 1, ['DAY 1', '+ phone in', 'another room']), (38.0, 2, ['DAY 2', '+ washing machine', 'broke. 90 min', 'anyway.']),
            (40.2, 3, ['DAY 3', '+ a line for', 'every urge'])]


def desk(t, day, sticky, glow_size, timer='90:00', eye=1.0, face='focus'):
    im, d = day_room()
    shape(d, rrect(*S(40, 520), *S(300, 1322), 6 * SS), (150, 112, 80), 50, 3.4)
    shape(d, rrect(*S(70, 560), *S(270, 1300), 4 * SS), (166, 126, 92), 51, 2.6)
    d.ellipse([*S(240, 920), *S(262, 942)], fill=C['ink'])
    d.rectangle([*S(60, 1306), *S(282, 1322)], fill=(16, 18, 30))
    shape(d, rrect(*S(540, 1000), *S(1060, 1032), 6 * SS), C['wood'], 52, 3.2)
    shape(d, rrect(*S(580, 1032), *S(606, 1322), 4 * SS), C['wood'], 53, 3.0)
    shape(d, rrect(*S(1000, 1032), *S(1026, 1322), 4 * SS), C['wood'], 54, 3.0)
    d.line(wobble([S(960, 1000), S(930, 820), S(870, 770)], 55), fill=C['ink'], width=int(8 * SS))
    shape(d, [S(820, 740), S(900, 730), S(910, 800), S(810, 812)], (70, 70, 74), 56, 3.0)
    shape(d, [S(700, 986), S(860, 978), S(866, 998), S(694, 1002)], (246, 242, 230), 58, 2.6)
    shape(d, rrect(*S(880, 940), *S(990, 1000), 8 * SS), (40, 40, 46), 59, 2.6)
    d.text(S(890, 942), timer, font=F(44), fill=C['red'])
    shape(d, rrect(*S(372, 1080), *S(540, 1104), 6 * SS), (92, 66, 48), 60, 3.0)
    shape(d, rrect(*S(372, 860), *S(394, 1322), 6 * SS), (92, 66, 48), 61, 3.0)
    shape(d, rrect(*S(516, 1104), *S(536, 1322), 4 * SS), (92, 66, 48), 62, 3.0)
    dee(d, 'sit_write', 450, 1078, 1.0, face=face, seed=70)
    if sticky:
        shape(d, rrect(*S(560, 300), *S(980, 300 + 84 * len(sticky) + 60), 8 * SS), (244, 214, 104), 900, 3.2)
        for i, s in enumerate(sticky):
            d.text(S(596, 322 + i * 84), s, font=F(70 if i == 0 else 60), fill=C['red'] if i == 0 else C['ink'])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-((xx - 850) ** 2 / (2 * 220 ** 2) + (yy - 960) ** 2 / (2 * 160 ** 2)))[..., None] * np.array([0.55, 0.36, 0.12], np.float32)
    leak = np.exp(-((xx - 170) ** 2 / (2 * 140 ** 2) + (yy - 1330) ** 2 / (2 * 26 ** 2)))[..., None] * np.array([0.25, 0.45, 0.95], np.float32) * (0.4 + glow_size)
    gl, ga = glow_layer((90, 1316), (90 + 260 * glow_size, 1316 - 160 * glow_size), t=t, size=0.12 + 0.35 * glow_size, eye=eye, spread=0.6, look=(0.4, 0.2))
    out = finish(im, light=lamp + leak + gl, glow_alpha=ga, grade=(1, 0.97, 0.92), paper=1, vign=0.45, bloom=0.35)
    return meter(out, day)


def sh_days(t, k):
    st = [s for s in STICKIES if t >= s[0]][-1]
    gsize = 0.55 if st[1] == 2 else 0.25 if st[1] == 1 else 0.15
    out = desk(t, st[1], st[2], gsize, timer=['90:00', '47:12', '12:30'][st[1] - 1])
    return fade_text(out, 'You earned a day off.', 1520, t, 38.3, 40.2)


def sh_tally(t, k):
    n = sum(t >= a for a in (42.6, 43.5, 44.4))
    out = G.scene_notebook(day=3, tallies=n, tick=False)
    # the pen hand over the page, at the next tally
    return push(out, k, 0.05)


def sh_payoff(t, k):
    dim = max(0.15, 1 - (t - 45.5) / 2.5)
    out = desk(t, 3, None, 0.06, timer='00:00', eye=dim)
    return fade_text(out, 'It still whispers. I just stopped answering.', 1500, t, 46.3, 50.0, size=58, col=(48, 40, 36), glow=False)


def sh_end(t, k):
    im, d = night_room(floor=1250)
    shape(d, rrect(*S(440, 1200), *S(640, 1250), 10 * SS), (22, 24, 32), 950, 3)
    on = t > 50.2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lt = np.exp(-((xx - 540) ** 2 + (yy - 1200) ** 2) / (2 * 130 ** 2))[..., None] * np.array([0.3, 0.5, 0.95], np.float32) * on
    gl, ga = glow_layer((520, 1210), (560, 1150), t=t, size=0.25, spread=0.6, eye=ease((t - 50.5) / 0.6), look=(0.3, 0.2))
    out = finish(im, light=lt + gl * on, glow_alpha=ga * on, grade=(0.7, 0.72, 0.92), paper=0.5, vign=0.75, bloom=0.5)
    return meter(out, 3)


SHOTS = [(0.0, 3.5, lambda t, k: fade_text(sh_night(t, k, rise_from=0.0), 'Just one look.', 1520, t, 1.6, 3.5)),
         (3.5, 9.5, sh_plan), (9.5, 13.0, sh_calendar),
         (13.0, 15.5, lambda t, k: fade_text(push(sh_night(t, k), k), 'It has to be perfect first.', 1520, t, 10.0, 17.8)),
         (15.5, 18.0, sh_months), (18.0, 26.0, sh_low), (26.0, 29.5, sh_turn), (29.5, 33.0, sh_walk), (33.0, 36.0, sh_door),
         (36.0, 42.0, sh_days), (42.0, 45.5, sh_tally), (45.5, 50.0, sh_payoff), (50.0, 52.0, sh_end)]


def frame(i):
    t = i / FPS; G.BOIL = (i // 3) % 3
    for a, b, fn in SHOTS:
        if a <= t < b or (b == TOTAL and t >= a):
            return np.asarray(fn(t, (t - a) / (b - a)).convert('RGB'), np.uint8).tobytes()


SFX = [('buzz', 0.1, 0.9), ('pen', 3.7, 0.8), ('pen', 5.6, 0.6), ('tick', 7.7, 0.9), ('erase', 10.3, 0.9), ('erase', 11.8, 0.9),
       ('erase', 12.7, 0.8), ('buzz', 13.1, 0.6), ('flip', 15.5, 0.8), ('flip', 16.0, 0.7), ('flip', 16.5, 0.7), ('flip', 17.0, 0.7),
       ('flip', 17.5, 0.7), ('rip', 26.4, 1.0), ('pen', 27.5, 0.9), ('door', 33.1, 1.0), ('tick', 36.1, 0.7), ('tick', 38.1, 0.7),
       ('tick', 40.3, 0.7), ('tick', 42.6, 1.0), ('tick', 43.5, 1.0), ('tick', 44.4, 1.0), ('beep', 45.6, 0.8), ('buzz', 50.2, 0.9)]


def audio():
    """music (ducked under the Glow's voice, silent at the black frame 26.0-26.4) + voice + real SFX + night room tone."""
    duck = '+'.join(f'between(t,{at - 0.1:.2f},{at + 2.3:.2f})' for n, at, v in VOICE)
    inp = ['-i', f'{AUD}/music_b.mp3', '-stream_loop', '-1', '-i', f'{AUD}/room.mp3']; fl = []
    fl.append(f"[0:a]volume='if(between(t,26.0,26.45),0.15,if({duck},0.5,1))':eval=frame,volume=0.9[m]")
    fl.append("[1:a]atrim=0:52,volume='if(lt(t,26),0.5,if(gt(t,50),0.5,0))':eval=frame[r]")
    mix = ['[m]', '[r]']
    for j, (n, at, v) in enumerate(SFX + [(n, at, v * 1.9) for n, at, v in VOICE]):
        inp += ['-i', f'{AUD}/{n}.mp3']; idx = j + 2
        fl.append(f'[{idx}:a]volume={v * 1.6},adelay={int(at * 1000)}|{int(at * 1000)}[s{j}]'); mix.append(f'[s{j}]')
    fl.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 1.2}:d=1.2,'
              'loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000',
                    f'{OUT}/glow16_audio.wav'], check=True)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'frames'
    if cmd == 'still':
        t = float(sys.argv[2]); i = int(t * FPS)
        Image.frombytes('RGB', (W, H), frame(i)).save(f'{OUT}/test/still_{t:05.1f}.png'); print('ok')
    elif cmd == 'frames':
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/glow16_video.mp4'],
                             stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for b in pool.imap(frame, range(int(TOTAL * FPS)), chunksize=4): p.stdin.write(b)
        p.stdin.close(); p.wait(); print('video ok')
    elif cmd == 'audio':
        audio(); print('audio ok')
    elif cmd == 'final':
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/glow16_video.mp4', '-i', f'{OUT}/glow16_audio.wav',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{OUT}/glow16.mp4'], check=True); print('final ok')
