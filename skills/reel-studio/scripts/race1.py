"""MINDSET RACE EP 1 - The Treasure (scenario: skills/library/scenarios/shorts/race1.md). UI-explainer engine + THE CAST."""
import sys, os, json, math, random, functools, subprocess
from PIL import Image, ImageDraw, ImageFilter
import ui, cast
from ui import (W, H, FPS, Card, place, pill, caption, section_flash, k_in, ease, lerp, font,
                WHITE, INK, BLUE, RED, GREEN, ORANGE, YELLOW, MUTED_D, MUTED_L)

TM = json.load(open('race1_timing.json'))
GOLD = (255, 196, 40)

# keep "one" as a word after "scary" / "the" (engine turns other "one" into 1)
_disp = ui.disp
def disp(w, prev=None):
    if w.lower().rstrip('.,?!') == 'one' and prev and prev.lower() in ('scary', 'the'):
        return w.rstrip('.')
    return _disp(w, prev)
ui.disp = disp

def at(sc, word, n=0):
    hits = [t for w, t in sc['words'] if w.lower().rstrip('.,:?!').startswith(word.lower())]
    return hits[min(n, len(hits) - 1)] if hits else 0.0

# ---------------- dig site ----------------
GY, PPM = 800, 8.9                       # ground line, pixels per metre (100 m -> y 1690)
LANES = {'mo': 190, 'dee': 420, 'ob': 660, 'lu': 890}
SOIL = [(196, 150, 104), (178, 132, 90), (160, 116, 78), (142, 100, 66)]

def dy(m): return GY + m * PPM

@functools.lru_cache(4)
def soil_layer():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, c in enumerate(SOIL):
        d.rectangle([40, GY + i * 230, W - 40, GY + (i + 1) * 230], fill=c)
    d.rectangle([40, GY - 14, W - 40, GY + 4], fill=(96, 178, 84))
    rnd = random.Random(3)
    for _ in range(140):
        x, y = rnd.randrange(50, W - 50), rnd.randrange(GY + 20, 1770)
        r = rnd.randrange(4, 12); d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(120, 86, 58))
    # treasure layer at 100 m
    d.rectangle([40, dy(100), W - 40, dy(100) + 46], fill=(214, 160, 40))
    for _ in range(40):
        x = rnd.randrange(50, W - 50); y = rnd.randrange(int(dy(100)) + 6, int(dy(100)) + 40)
        d.rectangle([x, y, x + 6, y + 6], fill=(255, 236, 140))
    d.rectangle([40, dy(100) + 46, W - 40, 1780], fill=SOIL[-1])
    # depth ruler
    for m in (0, 25, 50, 75, 100):
        y = dy(m); d.line([(40, y), (70, y)], fill=(90, 62, 40), width=4)
        d.text((76, y), f"{m}m", font=font('s', 22), fill=(90, 62, 40), anchor='lm')
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([40, GY - 14, W - 40, 1780], 30, fill=255)
    im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', (W, H), 0), m))
    return im

def chest(fr, x, y, t, open_=0.0, glow=1.0, size=1.0):
    if size != 1.0:
        lay = Image.new('RGBA', (800, 800), (0, 0, 0, 0)); chest(lay, 400, 500, t, open_, glow)
        lay = lay.resize((int(800 * size), int(800 * size)), Image.BILINEAR)
        fr.alpha_composite(lay, (int(x - 400 * size), int(y - 500 * size))); return
    d = ImageDraw.Draw(fr)
    if glow > 0:
        g = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        r = 150 + 18 * math.sin(t * 5)
        gd.ellipse([210 - r, 210 - r, 210 + r, 210 + r], fill=(255, 220, 90, int(120 * glow)))
        g = g.filter(ImageFilter.GaussianBlur(40)); fr.alpha_composite(g, (int(x - 210), int(y - 210)))
    d.rounded_rectangle([x - 70, y - 30, x + 70, y + 40], 10, fill=(150, 92, 40), outline=(90, 52, 20), width=5)
    d.rectangle([x - 70, y - 2, x + 70, y + 8], fill=GOLD)
    lid = y - 30 - 50 * open_
    d.rounded_rectangle([x - 76, lid - 34, x + 76, lid + 4], 14, fill=(170, 106, 48), outline=(90, 52, 20), width=5)
    d.rectangle([x - 12, y - 14, x + 12, y + 14], fill=GOLD, outline=(150, 100, 0), width=3)
    if open_ > 0:
        for i in range(10):
            a = -math.pi / 2 + (i - 4.5) * 0.22
            L = 120 + 260 * open_
            d.line([(x, y - 30), (x + L * math.cos(a), y - 30 + L * math.sin(a))], fill=(255, 230, 120), width=6)

def shovel(fr, x, y, t, speed=10, k=1.0, broken=False):
    if k <= 0: return
    d = ImageDraw.Draw(fr); a = 0.6 + 0.5 * math.sin(t * speed)
    hx, hy = x + 40, y - 70
    ex, ey = hx + 90 * math.cos(a), hy + 90 * math.sin(a)
    if broken:
        d.line([(x + 30, y - 6), (x + 90, y - 20)], fill=(120, 80, 40), width=8)
        d.polygon([(x + 100, y - 4), (x + 130, y - 10), (x + 128, y + 6)], fill=(150, 150, 160)); return
    d.line([(hx, hy), (ex, ey)], fill=(120, 80, 40), width=8)
    d.polygon([(ex - 14, ey - 4), (ex + 14, ey - 4), (ex + 18, ey + 26), (ex - 18, ey + 26)], fill=(170, 170, 180), outline=(90, 90, 100))

def hole(fr, x, m, dark=False, w=110):
    if m <= 0: return
    d = ImageDraw.Draw(fr)
    d.rectangle([x - w / 2, GY - 4, x + w / 2, dy(m)], fill=(40, 28, 22) if dark else (92, 62, 42))
    d.rectangle([x - w / 2, GY - 4, x - w / 2 + 6, dy(m)], fill=(70, 48, 32))

def site(fr, t, depth, poses=None, show=('mo', 'dee', 'ob', 'lu'), labels=False, dark_holes=(), dig=(), xs=None, ks=None):
    fr.alpha_composite(soil_layer())
    chest(fr, W / 2, dy(100) + 20, t, glow=0.8)
    poses = poses or {}; xs = xs or {}; ks = ks or {}
    for key in ('mo', 'dee', 'ob', 'lu'):
        hole(fr, LANES[key], depth.get(key, 0), key in dark_holes)
    for key in ('mo', 'dee', 'ob', 'lu'):
        if key not in show: continue
        x = xs.get(key, LANES[key]); m = depth.get(key, 0)
        y = dy(m) if m > 0 else GY - 6
        cast.draw(fr, key, x, y, t + LANES[key] * 0.01, poses.get(key, 'idle'), scale=5, label=labels, dark=False, k=ks.get(key, 1.0))
        if key in dig: shovel(fr, x, y, t + LANES[key] * 0.01, k=ks.get(key, 1.0))

def depth_tag(fr, x, m, txt=None, col=None, k=1.0, dark=False):
    place(fr, pill(txt or f"{int(m)} m", dark=dark, dot=col or BLUE, size=26), x, dy(m) + 36 if m > 0 else GY + 40, k)

def ep_pill(fr, dark):
    place(fr, pill("MINDSET RACE  ·  EP 1", dark=dark, dot=GOLD, size=28), 300, 160, 1)

def bubble(fr, text, x, y, k, dark=False, size=40):
    if k <= 0: return
    f = font('x', size); tw = f.getlength(text)
    c = Card(int(tw + 60), int(size * 2), dark, radius=30)
    c.text((tw + 60) / 2, size, text, 'x', size, anchor='mm')
    place(fr, c.im, x, y, k)

def zoom(fr, cx, cy, z, bg='light', top=560):
    """Zoom the picture but keep a clean background band at the top for the caption."""
    if z <= 1.001: return fr
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    out = fr.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BILINEAR)
    band = ui.background(bg).crop((0, 0, W, top))
    m = Image.new('L', (W, top), 255); ImageDraw.Draw(m).rectangle([0, top - 40, W, top], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(14)); out.paste(band, (0, 0), m)
    return out

def rain(fr, t, k=1.0):
    d = ImageDraw.Draw(fr); rnd = random.Random(7)
    for _ in range(90):
        x0 = rnd.randrange(-100, W); sp = rnd.uniform(900, 1400); y0 = (rnd.random() * 2000 + t * sp) % 2000 - 100
        d.line([(x0, y0), (x0 + 12, y0 + 46)], fill=(90, 140, 220, int(200 * k)), width=4)

def silhouette(key, scale, pose='idle'):
    sp = cast.sprite(key, pose, scale).copy()
    a = sp.getchannel('A'); s = Image.new('RGBA', sp.size, (20, 20, 24, 255)); s.putalpha(a); return s

# ---------------- scenes ----------------
def s0(fr, t, sc):
    # first frame readable with sound off: all four + glowing gold at once
    site(fr, t, {}, labels=True)
    th = at(sc, '100')
    k = ease((t - th) / 1.0) if t > th else 0
    if k > 0:
        d = ImageDraw.Draw(fr); y1 = GY + (dy(100) - GY) * k
        for y in range(GY + 10, int(y1), 34): d.line([(W / 2, y), (W / 2, y + 18)], fill=(255, 255, 255), width=6)
        place(fr, pill(f"{int(100 * k)} m DOWN", False, dot=GOLD, size=40), W / 2, y1 - 70, 1)
    # critic fix: open close on the 4 faces, snap back at "treasure" to reveal the gold (movement + reveal in 1.5 s)
    tt = at(sc, 'treasure')
    z = 1.2 - 0.2 * ease(min(1, max(0, (t - (tt - 0.15)) / 0.45)))
    out = zoom(fr, W / 2, GY - 120 + (dy(55) - GY + 120) * (1.2 - z) / 0.2, z, top=0); fr.paste(out)
    place(fr, pill("4 DIGGERS  ·  1 TREASURE", False, dot=RED, size=40), W / 2, 480, 1)
    ep_pill(fr, False)

def s1(fr, t, sc):
    tn = at(sc, 'never')
    site(fr, t, {}, show=('mo', 'dee', 'ob') if t >= tn else ('mo', 'dee', 'ob', 'lu'))
    if t >= tn:   # one of them becomes a shadow with a question mark
        s = silhouette('lu', 4); fr.alpha_composite(s, (int(LANES['lu'] - s.size[0] / 2), int(GY - 6 - s.size[1] + 8)))
        bubble(fr, "?", LANES['lu'], GY - 230, k_in(t, tn), size=56)
    z = 1 + 0.5 * ease(min(1, max(0, (t - 0.1) / 1.2))) - 0.5 * ease(min(1, max(0, (t - (tn - 0.6)) / 0.5)))
    out = zoom(fr, W / 2, dy(100), z); fr.paste(out)
    place(fr, pill("ONLY 1 GETS IT", False, dot=GOLD, size=44), W / 2, 640, k_in(t, at(sc, 'only')) * (1 if t < tn - 0.6 else 0))
    ep_pill(fr, False)

def s2(fr, t, sc):
    td, t2, tg = at(sc, 'digs'), at(sc, 'two'), at(sc, 'goes')
    md = 10 * ease(min(1, max(0, (t - td) / 1.6)))
    if t >= tg:
        k = min(1, (t - tg) / 1.2)
        site(fr, t, {'mo': 10, 'dee': 1, 'ob': 3}, poses={'mo': 'walk', 'dee': 'walk', 'ob': 'run'}, dig=('dee', 'ob'),
             xs={'mo': LANES['mo'] - 260 * k}, show=('dee', 'ob', 'lu', 'mo'))
        place(fr, pill("MO: QUIT", False, dot=(150, 150, 150), size=34), LANES['mo'] + 40, 1010, k_in(t, tg))
    else:
        site(fr, t, {'mo': md, 'dee': 1 * min(1, t / 3), 'ob': 3 * min(1, t / 3)},
             poses={'mo': 'cheer' if t < td + 1.8 else ('tired' if t > t2 else 'run'), 'dee': 'walk', 'ob': 'run'},
             dig=('mo', 'dee', 'ob') if t < t2 else ('dee', 'ob'))
    depth_tag(fr, LANES['mo'], 10 if t >= td else 0, col=(150, 150, 150) if t > t2 else ORANGE)
    if td < t < td + 2.0: bubble(fr, "LET'S GOOO!", LANES['mo'] + 120, GY - 260, k_in(t, td))
    place(fr, pill("DAY 2" if t >= t2 - 0.1 else "DAY 1", False, dot=BLUE, size=40), W / 2, 640, 1)
    if t >= t2: rain(fr, t, min(1, (t - t2) / 0.3))
    ep_pill(fr, False)

def s3(fr, t, sc):
    tl = at(sc, 'leader')
    rows = [('lu', "LU", 40, "1ST"), ('ob', "OB", 30, ""), ('mo', "MO", 10, "QUIT"), ('dee', "DEE", 3, "")]
    c = Card(900, 640, True)
    c.text(40, 36, "DAY 3  ·  LEADERBOARD", 's', 30, fill=MUTED_D)
    for i, (key, nm, m, note) in enumerate(rows):
        y = 110 + i * 128; k = ease(min(1, max(0, (t - (0.1 + i * 0.12)) / 0.3)))
        col = cast.CAST[key]['col'] if key != 'mo' else (110, 110, 118)
        hi = key == 'lu' and t >= tl
        if hi: c.rect(20, y - 14, 880, y + 104, (60, 40, 80), r=24)
        c.paste(cast.sprite(key, 'idle', 2), 40, y - 6)
        c.text(120, y + 44, nm, 'b', 44, anchor='lm')
        c.rect(260, y + 22, 260 + 360 * (m / 40) * k, y + 66, col, r=22)
        c.text(640, y + 44, f"{m} m", 'b', 40, anchor='lm')
        if note: c.text(860, y + 44, note, 's', 26, fill=GOLD if note == '1ST' else MUTED_D, anchor='rm')
    place(fr, c.im, W / 2, 900, k_in(t, 0.0, 0.25))
    cast.draw(fr, 'lu', W / 2, 1640, t, 'cheer' if t >= tl else 'idle', scale=7, k=k_in(t, tl - 0.2))
    if t >= tl + 0.6: bubble(fr, "?!", W / 2 + 190, 1300, k_in(t, tl + 0.6), dark=True)
    ep_pill(fr, True)

def shaft(fr, t, m, x=W / 2, w=420, top=560, bottom=1760, dark=False):
    """Close-up vertical shaft. Soil stripes scroll with depth m (feels like falling)."""
    d = ImageDraw.Draw(fr)
    off = (m * 40) % 120
    for y in range(top - 120, bottom, 60):
        yy = y - off + 120
        c = SOIL[int((y + m * 40) // 60) % 4]
        d.rectangle([60, yy, x - w / 2, yy + 60], fill=c); d.rectangle([x + w / 2, yy, W - 60, yy + 60], fill=c)
    d.rectangle([x - w / 2, top, x + w / 2, bottom], fill=(40, 28, 22) if dark else (92, 62, 42))
    d.rectangle([0, 0, W, top], fill=ui.DARK_BG if dark else ui.LIGHT_BG)
    d.rectangle([0, bottom, W, H], fill=ui.DARK_BG if dark else ui.LIGHT_BG)

def phone_card(t, swipes):
    c = Card(300, 520, True, radius=46)
    c.rect(18, 18, 282, 502, (14, 14, 18), r=34)
    for i in range(4):
        y = 40 + i * 150 - (swipes % 1) * 150
        cols = [(255, 90, 160), (175, 82, 222), (80, 130, 255), (255, 149, 0)]
        if 30 < y < 470: c.rect(34, y, 266, y + 130, cols[(i + int(swipes)) % 4], r=20)
    return c.im

def s4(fr, t, sc):
    te = at(sc, 'every')
    m = 40 + (40 * min(1, max(0, (t - te) / (sc['dur'] - te - 0.2))) if t > te else 0)
    sw = (t - te) * 2.2 if t > te else t * 0.4
    shaft(fr, t, m)
    cast.draw(fr, 'lu', W / 2 - 60, 1700, t, 'idle', scale=9)
    place(fr, phone_card(t, sw), 840, 1180, k_in(t, at(sc, 'scrolls') - 0.2))
    place(fr, pill(f"{int(m)} m", False, dot=(175, 82, 222), size=56), W / 2, 680, 1)
    if t > at(sc, 'dig') and t < at(sc, 'scrolls'):
        bubble(fr, "dig? nah.", W / 2 - 60, 1130, k_in(t, at(sc, 'dig')))
    ep_pill(fr, False)

def s5(fr, t, sc):
    tc, ts = at(sc, 'climb'), at(sc, 'stairs')
    d = ImageDraw.Draw(fr)
    # deep shaft seen from the bottom: tiny light far away
    d.rectangle([340, 540, 740, 1800], fill=(34, 24, 18))
    for i in range(14):
        y = 540 + i * 90; d.line([(340, y), (360, y + 40)], fill=(60, 42, 30), width=6); d.line([(740, y + 30), (720, y + 70)], fill=(60, 42, 30), width=6)
    g = Image.new('RGBA', (400, 200), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([100, 40, 300, 140], fill=(255, 250, 220, 160))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)), (340, 470))
    jump = 0
    if tc < t < ts:
        ph = (t - tc) % 0.7; jump = -int(90 * math.sin(math.pi * ph / 0.7))
    cast.draw(fr, 'lu', W / 2, 1760 + jump, t, 'tired' if t >= ts else ('cheer' if jump < -20 else 'idle'), scale=8)
    # battery
    b = Card(240, 110, True, radius=30); lvl = max(0, 1 - max(0, t - 0.3) / max(0.1, ts - 0.3))
    b.rect(30, 30, 190, 80, (60, 60, 66), r=10); b.rect(194, 44, 206, 66, (60, 60, 66), r=4)
    b.rect(36, 36, 36 + 148 * lvl, 74, RED if lvl < 0.3 else GREEN, r=8)
    place(fr, b.im, 880, 680, 1)
    if t >= ts - 0.3:
        c = Card(860, 200, False)
        c.text(430, 70, "EASY TO FALL.", 'x', 64, fill=INK, anchor='mm')
        c.text(430, 145, "HARD TO CLIMB.", 'x', 64, fill=RED, anchor='mm')
        place(fr, c.im, W / 2, 1180, k_in(t, ts - 0.3, 0.25))
    ep_pill(fr, True)

def s6(fr, t, sc):
    t9, td = at(sc, '97'), at(sc, 'days')
    night = int(t * 6) % 2 == 1 and t > t9 - 0.3
    if night: fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 30, 120)))
    k = min(1, max(0, (t - (t9 - 0.6)) / (td - t9 + 0.6))) if t > t9 - 0.6 else 0
    day = 1 + int(19 * k); m = int(97 * ease(k))
    cast.draw(fr, 'ob', 420, 1660, t, 'run', scale=10)
    shovel(fr, 470, 1660, t, speed=22)
    # depth bar
    c = Card(200, 900, True); c.rect(70, 40, 130, 840, (40, 41, 48), r=30)
    c.rect(70, 40, 130, 40 + 800 * m / 100, RED, r=30); c.rect(60, 838, 140, 860, GOLD, r=8)
    c.text(100, 880, "GOLD", 's', 24, fill=GOLD, anchor='mm')
    place(fr, c.im, 880, 1240, 1)
    place(fr, pill(f"DAY {day}  ·  {m} m", True, dot=RED, size=46), 420, 700, k_in(t, 0.05))
    d = ImageDraw.Draw(fr); cx, cy = 420, 880
    if night: d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(230, 230, 255)); d.ellipse([cx - 20, cy - 50, cx + 50, cy + 30], fill=ui.DARK_BG)
    else: d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=YELLOW)
    ep_pill(fr, True)

def s7(fr, t, sc):
    ts, tf, t3, th = at(sc, 'sleep'), at(sc, 'food'), at(sc, 'three'), at(sc, 'hands')
    pose = 'down' if t >= th else 'tired'
    site(fr, t, {'mo': 10, 'dee': 30, 'ob': 97, 'lu': 85}, poses={'ob': pose, 'lu': 'tired', 'dee': 'walk'},
         dark_holes=('lu',), show=('dee', 'ob', 'lu'), dig=('dee',))
    if t >= th: shovel(fr, LANES['ob'], dy(97), t, broken=True)
    for i, (txt, t0) in enumerate([("NO SLEEP", ts), ("NO FOOD", tf)]):
        place(fr, pill(txt, False, dot=RED, size=36), W / 2 + (i * 2 - 1) * 210, 640, k_in(t, t0 - 0.1))
    if t >= t3:
        d = ImageDraw.Draw(fr); x = LANES['ob'] + 90; y0, y1 = dy(97) - 40, dy(100) + 6
        pul = 1 + 0.08 * math.sin(t * 10)
        d.line([(x, y0 + 40), (x, y1)], fill=RED, width=8); d.line([(x - 16, y0 + 40), (x + 16, y0 + 40)], fill=RED, width=8)
        d.line([(x - 16, y1), (x + 16, y1)], fill=RED, width=8)
        place(fr, pill("3 m", False, dot=RED, size=int(40 * pul)), x + 110, (y0 + y1) / 2 + 20, k_in(t, t3))
    out = zoom(fr, LANES['ob'], dy(80), 1 + 0.6 * ease(min(1, max(0, (t - t3 + 0.3) / 0.8))))
    fr.paste(out); ep_pill(fr, False)

def s8(fr, t, sc):
    tD, t1 = at(sc, 'dee'), at(sc, 'one')
    k = ease(min(1, max(0, (t - tD) / 1.0)))
    tick = max(0, t - t1); day = 30 + min(30, int(tick * 12)); m = day
    site(fr, t, {'mo': 10, 'ob': 97, 'lu': 85, 'dee': m if t > t1 else 30}, poses={'ob': 'down', 'lu': 'tired', 'dee': 'walk'},
         dark_holes=('lu',), dig=('dee',) if t > t1 else (), show=('dee', 'ob', 'lu'), ks={'dee': k})
    # critic fix: 3 wide shots in a row -> close-up that follows Dee down his hole
    dm = m if t > t1 else 30
    out = zoom(fr, LANES['dee'] + 120, dy(dm) - 60, 1.7); fr.paste(out)
    c = Card(330, 120, False, radius=40); c.text(165, 60, "06:00", 'x', 64, anchor='mm')
    place(fr, c.im, 300, 650, k_in(t, tD))
    place(fr, pill(f"DAY {day}", False, dot=BLUE, size=44), 760, 650, k_in(t, t1 - 0.1))
    if t > t1: place(fr, pill(f"{m} m", False, dot=BLUE, size=44), 230, 1250, 1)
    if tD - 0.1 < t < tD + 1.6: bubble(fr, "Same time tomorrow.", W / 2 + 120, 860, k_in(t, tD))
    ep_pill(fr, False)

def s9(fr, t, sc):
    tsk, tb, tz = at(sc, 'sick'), at(sc, 'bad'), at(sc, 'zero')
    c = Card(900, 760, False)
    c.text(40, 36, "DEE'S DAYS", 's', 30, fill=MUTED_L)
    for i in range(60):
        r, q = divmod(i, 10); x, y = 40 + q * 84, 100 + r * 100
        on = t > 0.1 + i * 0.06
        special = (i == 23 and t >= tsk) or (i == 41 and t >= tb)
        col = YELLOW if special else (GREEN if on else (238, 235, 226))
        c.rect(x, y, x + 72, y + 80, col, r=16)
        if special: c.text(x + 36, y + 40, "10cm", 'b', 20, fill=INK, anchor='mm')
    place(fr, c.im, W / 2, 1000, k_in(t, 0.0, 0.2))
    for txt, t0, yy in (("SICK", tsk, 0), ("BAD DAY", tb, 1)):
        if t >= t0: place(fr, pill(txt, False, dot=YELLOW, size=34), 250 + yy * 560, 600, k_in(t, t0))
    if t >= tz - 0.1:
        z = Card(700, 150, True); z.text(350, 75, "ZERO DAYS: 0", 'x', 72, fill=GREEN, anchor='mm')
        place(fr, z.im, W / 2, 1520, k_in(t, tz - 0.1))
    cast.draw(fr, 'dee', 140 + (t * 120) % 800, 1780, t, 'walk', scale=5)
    ep_pill(fr, False)

def s10(fr, t, sc):
    te = at(sc, 'exact')
    m = 60 + 37 * ease(min(1, t / 1.6))
    site(fr, t, {'mo': 10, 'ob': 97, 'lu': 85, 'dee': m}, poses={'ob': 'down', 'lu': 'tired', 'dee': 'walk' if t < 1.6 else 'tired'},
         dark_holes=('lu',), dig=('dee',) if t < 1.6 else (), show=('dee', 'ob', 'lu'))
    if t >= te - 0.2:
        d = ImageDraw.Draw(fr); y = dy(97) + 4; kk = ease(min(1, (t - te + 0.2) / 0.5))
        for x in range(60, int(60 + (W - 120) * kk), 40): d.line([(x, y), (x + 22, y)], fill=RED, width=6)
        place(fr, pill("OB QUIT HERE", False, dot=RED, size=34), W / 2 + 10, y - 260, k_in(t, te))
    place(fr, pill("DAY 97", False, dot=BLUE, size=44), W / 2, 640, 1)
    out = zoom(fr, 540, dy(88), 1 + 0.55 * ease(min(1, t / 1.2))); fr.paste(out)
    ep_pill(fr, False)

def s11(fr, t, sc):
    tc = at(sc, 'clink')
    day = 98 + min(2, int(t / 0.45))
    op = ease(min(1, max(0, (t - tc) / 0.35)))
    chest(fr, W / 2, 1380, t, open_=op, glow=0.6 + 0.8 * op, size=1.8)
    cast.draw(fr, 'dee', W / 2 - 250, 1720, t, 'cheer' if t >= tc else 'walk', scale=9)
    if t < tc: shovel(fr, W / 2 - 250, 1720, t, speed=12)
    place(fr, pill(f"DAY {day}", True, dot=BLUE, size=60), W / 2, 680, 1)
    if t >= tc:
        f = 1 - min(1, (t - tc) / 0.4)
        if f > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 240, 200, int(170 * f))))
        place(fr, pill("DEE WINS", True, dot=GOLD, size=56), W / 2, 900, k_in(t, tc + 0.1))
    ep_pill(fr, True)

def s12(fr, t, sc):
    tw = at(sc, 'whose')
    keys = ['mo', 'dee', 'ob', 'lu']
    for i, key in enumerate(keys):
        on = t >= tw + i * 0.35
        x = 150 + i * 260
        cast.draw(fr, key, x, 1120, t, 'cheer' if (on and key == 'dee') else 'idle', scale=6, label=True,
                  k=1.0 if on else 0.35)
    place(fr, pill("comment yours  ↓", True, dot=GOLD, size=36), W / 2, 680, k_in(t, tw + 1.5))
    place(fr, ui.channel_card("Mo · Dee · Ob · Lu ?"), W / 2, 1520, k_in(t, at(sc, 'now') + 0.4))
    ep_pill(fr, True)

LINES = [
    (s0, 'light', {'treasure', '100'}, [(0.05, 'pop'), (1.3, 'pop'), (1.2, 'riser'), (2.2, 'whoosh'), (2.25, 'impact'), (3.3, 'ding')]),
    (s1, 'light', {'one', 'never'}, [(0.1, 'whoosh'), (2.1, 'thud')]),
    (s2, 'light', {'ten', 'rains', 'home'}, [(0.4, 'pop'), (1.0, 'tick'), (1.4, 'tick'), (2.7, 'whoosh'), (4.7, 'thud')]),
    (s3, 'dark', {'leader', 'never'}, [(0.1, 'pop'), (0.22, 'pop'), (0.34, 'pop'), (0.46, 'pop'), (1.4, 'ding')]),
    (s4, 'light', {'scrolls', 'swipe'}, [(0.1, 'pop'), (3.2, 'swipe'), (3.65, 'swipe'), (4.1, 'swipe'), (4.55, 'glitch')]),
    (s5, 'dark', {'climb', 'stairs'}, [(0.8, 'thud'), (1.5, 'thud'), (2.6, 'pop')]),
    (s6, 'dark', {'scary', '97'}, [(0.1, 'whoosh'), (2.2, 'tick'), (2.6, 'tick'), (3.0, 'tick'), (3.4, 'tick'), (3.8, 'ding')]),
    (s7, 'light', {'sleep', 'food', 'quit'}, [(0.3, 'pop'), (1.3, 'pop'), (2.2, 'whoosh'), (4.3, 'impact')]),
    (s8, 'light', {'dee', 'every'}, [(0.3, 'pop'), (2.7, 'tick'), (3.0, 'tick'), (3.3, 'tick'), (3.6, 'tick'), (4.4, 'tick')]),
    (s9, 'light', {'sick', 'bad', 'zero'}, [(0.1, 'pop'), (0.15, 'ding'), (1.75, 'ding'), (4.0, 'thud')]),
    (s10, 'light', {'exact', 'quit'}, [(0.1, 'whip'), (2.1, 'impact')]),
    (s11, 'dark', {'clink'}, [(0.4, 'riser'), (0.05, 'tick'), (0.5, 'tick'), (0.95, 'tick'), (1.44, 'impact'), (1.44, 'cash'), (1.5, 'whoosh')]),
    (s12, 'dark', {'whose', 'now'}, [(0.05, 'pop'), (1.1, 'pop'), (1.45, 'pop'), (1.8, 'pop'), (2.15, 'pop')]),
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
            n, tt = spec.split('@'); frame(scenes[int(n)], float(tt)).save(f'st_{int(n):02d}_{tt}.png')
    elif mode == 'scene':
        sc = scenes[int(sys.argv[2])]
        tmp = f'tmp_{sc["i"]:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
        for f in range(nf):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'scene_{sc["i"]:02d}.mp4')
        else: sys.exit(1)
    elif mode == 'audio':
        sections = {i for i, s in enumerate(scenes) if s['section']}
        ui.build_audio(total, TM['starts'], sections, {i: l[3] for i, l in enumerate(LINES)}, 'race1_bg.wav',
                       bright_from=TM['starts'][11])
