"""Long video 1 - 45 s 16:9 SAMPLE (look approval): 7 Days in Monk Mode, intro + start of chapter 1.
2560x1440, engine lui.py (ui.py in landscape). Usage: python3 long1.py stills 0@2 4@3 | scene N | audio"""
import sys, os, json, math, subprocess
from PIL import Image, ImageDraw
import lui
import ui
from lui import W, H, FPS, caption_small, ken_burns, chapter_card
from ui import (Card, place, pill, cursor, mascot, section_flash, k_in, ease, lerp, font,
                WHITE, INK, BLUE, RED, GREEN, ORANGE, YELLOW, MUTED_D, MUTED_L)

TM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'long1_timing.json')))
C_ME = (120, 200, 255)
PURPLE = (150, 110, 255)
CY = 820  # content centre (captions live in the top third)

def at(sc, word, n=0):
    hits = [t for w, t in sc['words'] if w.lower().rstrip('.,:?!').startswith(word.lower())]
    return hits[min(n, len(hits) - 1)] if hits else 0.0

def strike(c, x0, y, x1, k, col=RED, w=10):
    if k > 0: c.line([(x0, y), (x0 + (x1 - x0) * k, y)], col, w)

# ---------------- scenes ----------------
def s0(fr, t, sc):
    """Hook: 7 DAYS + three things crossed out as they are said."""
    td = at(sc, 'days')
    ui.big_number(fr, "7 DAYS", W / 2, 560, size=230, k=k_in(t, 0.0, 0.3))
    items = [("PHONE", at(sc, 'phone')), ("SOCIAL MEDIA", at(sc, 'media')), ("NOISE", at(sc, 'noise'))]
    for i, (lab, t0) in enumerate(items):
        c = Card(640, 220, True, radius=40)
        c.text(320, 110, lab, 'x', 70, anchor='mm', fill=WHITE if t < t0 else MUTED_D)
        fw = font('x', 70).getlength(lab)
        strike(c, 320 - fw / 2 - 30, 112, 320 + fw / 2 + 30, ease((t - t0 - 0.1) / 0.3))
        place(fr, c.im, W / 2 + (i - 1) * 720, 1000, k_in(t, t0 - 0.35, 0.35))
    if t > td: place(fr, pill("MONK MODE", True, dot=RED, size=44), W / 2, 1290, k_in(t, td, 0.3))

def s1(fr, t, sc):
    """Mascot story: one full week, 7 day boxes fill."""
    tw = at(sc, 'week'); tr = at(sc, 'results')
    mascot(fr, 640, 1180, t, C_ME, scale=26)
    c = Card(1300, 520, True)
    c.text(50, 44, "EXPERIMENT  ·  1 WEEK", 's', 38, fill=MUTED_D)
    for i in range(7):
        x = 50 + i * 172
        g = ease((t - (tw - 0.6) - i * 0.12) / 0.3)
        c.rect(x, 140, x + 150, 330, lerp((40, 41, 48), GREEN if i < 6 else YELLOW, g), r=26)
        c.text(x + 75, 235, str(i + 1), 'x', 80, anchor='mm', fill=WHITE)
        c.text(x + 75, 370, "MTWTFSS"[i], 's', 32, anchor='mm', fill=MUTED_D)
    if t > tr: c.text(50, 430, "results:  ???", 'm', 46, fill=lerp((24, 25, 30), WHITE, k_in(t, tr, 0.4)))
    place(fr, c.im, 1560, CY + 40, k_in(t, 0.1, 0.5))

def s2(fr, t, sc):
    """Promise: 2-point agenda, ticked as spoken, cursor clicks."""
    rows = [("What happens to your brain", "day by day", at(sc, 'brain')),
            ("The exact system", "copy it tonight", at(sc, 'system'))]
    c = Card(1500, 560, True)
    c.text(60, 50, "IN THIS VIDEO", 's', 38, fill=MUTED_D)
    for i, (a, b, t0) in enumerate(rows):
        y = 150 + i * 190; on = t > t0 + 0.3
        c.rect(60, y, 160, y + 100, GREEN if on else (40, 41, 48), r=24)
        if on: c.line([(85, y + 52), (105, y + 75), (140, y + 28)], WHITE, 12)
        c.text(210, y + 8, a, 'b', 60); c.text(210, y + 80, b, 'r', 38, fill=MUTED_D)
    place(fr, c.im, W / 2, CY + 60, k_in(t, 0.05, 0.5))
    # cursor travels to the checkbox being said
    tgt = 0 if t < rows[1][2] else 1
    tx, ty = W / 2 - 750 + 110, CY + 60 - 280 + 150 + tgt * 190 + 50
    t0 = rows[tgt][2]
    k = ease((t - (t0 - 0.5)) / 0.5)
    sx, sy = (2000, 1300) if tgt == 0 else (W / 2 - 480, CY + 60 - 280 + 210 + 60)
    cursor(fr, sx + (tx - sx) * k, sy + (ty - sy) * k, click=min(1, max(0, (t - t0 - 0.05) / 0.4)) if t > t0 else 0)

def s3(fr, t, sc):
    chapter_card(fr, t, 1, "The Itch", 5, dark=False)
    mascot(fr, W / 2 + 600, 1290, t, C_ME, scale=12)

def s4(fr, t, sc):
    """Counter 0 -> 96 phone checks per day."""
    tn = at(sc, '96')
    n = int(96 * ease((t - 0.4) / max(0.6, tn + 0.4 - 0.4))) if t > 0.4 else 0
    c = Card(1300, 560, False)
    c.text(60, 50, "PHONE CHECKS  ·  PER DAY", 's', 38, fill=MUTED_L)
    c.text(60, 120, str(n), 'x', 260, fill=RED if n >= 96 else INK)
    for i in range(n):
        x = 600 + (i % 12) * 52; y = 150 + (i // 12) * 44
        c.rect(x, y, x + 36, y + 30, lerp(ORANGE, RED, i / 96), r=7)
    c.text(60, 470, "the average person", 'r', 40, fill=MUTED_L)
    place(fr, c.im, W / 2, CY + 60, k_in(t, 0.05, 0.5))

def s5(fr, t, sc):
    """Timeline of the waking day: a tick every 10 minutes."""
    tt = at(sc, 'ten')
    c = Card(1900, 420, False)
    c.text(60, 50, "YOUR WAKING DAY", 's', 38, fill=MUTED_L)
    x0, x1, y = 60, 1840, 220
    c.rect(x0, y - 8, x1, y + 8, (225, 220, 208), r=8)
    g = ease((t - 0.2) / 2.0)
    for i in range(int(96 * g)):
        x = x0 + (x1 - x0) * i / 95
        c.rect(x - 4, y - 40, x + 4, y + 40, RED, r=3)
    for lab, fx in [("7:00", 0), ("12:00", 5 / 16), ("18:00", 11 / 16), ("23:00", 1)]:
        c.text(x0 + (x1 - x0) * fx, 320, lab, 'm', 36, fill=MUTED_L, anchor='mm')
    place(fr, c.im, W / 2, CY + 20, k_in(t, 0.05, 0.5))
    if t > tt:
        place(fr, pill("1 CHECK  ·  EVERY 10 MIN", False, dot=RED, size=46), W / 2, 1210, k_in(t, tt, 0.3))

def s6(fr, t, sc):
    """Mascot reaches for the empty phone spot; counter climbs to 50."""
    tr, tf = at(sc, 'reached'), at(sc, 'fifty')
    mascot(fr, 560, 1200, t, C_ME, scale=24)
    lay = Image.new('RGBA', (420, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for yy in range(20, 680, 46):
        d.line([(20, yy), (20, yy + 26)], fill=MUTED_D, width=6); d.line([(400, yy), (400, yy + 26)], fill=MUTED_D, width=6)
    for xx in range(20, 400, 46):
        d.line([(xx, 20), (xx + 26, 20)], fill=MUTED_D, width=6); d.line([(xx, 680), (xx + 26, 680)], fill=MUTED_D, width=6)
    d.text((210, 350), "EMPTY", font=font('b', 56), fill=MUTED_D, anchor='mm')
    place(fr, lay, 1130, CY + 60, k_in(t, 0.2, 0.5))
    if t > tr:
        tap = ((t - tr) * 1.6) % 1
        cursor(fr, 1150, CY + 20 - int(50 * math.sin(tap * math.pi)), click=tap if tap > 0.5 else 0)
    n = int(50 * ease((t - tr) / max(0.6, tf + 0.3 - tr))) if t > tr else 0
    c = Card(760, 440, True)
    c.text(50, 44, "DAY 1  ·  REACHES", 's', 38, fill=MUTED_D)
    c.text(50, 110, str(n), 'x', 220, fill=RED if n >= 50 else WHITE)
    c.text(50, 360, "for a phone that wasn't there", 'r', 36, fill=MUTED_D)
    place(fr, c.im, 1900, CY + 60, k_in(t, 0.3, 0.5))

def s7(fr, t, sc):
    """Need vs trained: the habit loop."""
    tn, ttr = at(sc, 'needed'), at(sc, 'trained')
    nodes = [("TRIGGER", "bored · 2 sec", ORANGE), ("REACH", "hand moves", RED), ("REWARD", "tiny hit", PURPLE)]
    for i, (a, b, col) in enumerate(nodes):
        c = Card(560, 300, True)
        c.rect(40, 40, 110, 110, col, r=20)
        c.text(140, 46, a, 'x', 56); c.text(140, 120, b, 'r', 38, fill=MUTED_D)
        c.text(40, 220, ["1", "2", "3"][i] + " / 3", 's', 32, fill=MUTED_D)
        place(fr, c.im, W / 2 + (i - 1) * 720, CY - 30, k_in(t, 0.1 + i * 0.25, 0.4))
    d = ImageDraw.Draw(fr)
    for i in range(2):
        g = ease((t - 0.5 - i * 0.25) / 0.4)
        if g > 0:
            x = W / 2 + (i - 1) * 720 + 300; y = CY - 30
            d.line([(x, y), (x + 120 * g, y)], fill=WHITE, width=8)
            if g >= 1: d.polygon([(x + 120, y - 18), (x + 150, y), (x + 120, y + 18)], fill=WHITE)
    if t > tn:
        place(fr, pill("NEEDED IT", True, dot=RED, size=44), W / 2 - 330, 1170, k_in(t, tn, 0.3))
        c = Card(380, 10, True)
        if t > tn + 0.4:
            k = ease((t - tn - 0.4) / 0.3); dd = ImageDraw.Draw(fr)
            dd.line([(W / 2 - 330 - 200, 1170), (W / 2 - 330 - 200 + 400 * k, 1170)], fill=RED, width=10)
    if t > ttr:
        place(fr, pill("TRAINED TO WANT IT", True, dot=GREEN, size=44), W / 2 + 330, 1170, k_in(t, ttr, 0.3))

def s8(fr, t, sc):
    """Teaser to the next chapter, then the real channel card on screen silently."""
    end = TM['voice_end'] - sc['start']
    mascot(fr, 300 + min(t, 2.2) * 260, 1200, t, C_ME, scale=22, walk=t < 2.2)
    c = Card(1100, 380, True)
    c.text(50, 44, "UP NEXT", 's', 38, fill=MUTED_D)
    c.text(50, 110, "Day 3: The Silence", 'i', 110)
    c.text(50, 270, "what your brain does when the noise stops", 'r', 38, fill=MUTED_D)
    out = ease((t - end) / 0.4) if t > end else 0
    place(fr, c.im, 1620, CY + 40, k_in(t, 0.2, 0.5), out=out)
    if t > end:
        cc = ui.channel_card("subscribe"); cc = cc.resize((int(cc.width * 1.45), int(cc.height * 1.45)), Image.LANCZOS)
        place(fr, cc, 1620, CY + 40, k_in(t, end + 0.2, 0.5))

# scene, bg, caption words shown (key phrase only), key words (blue box), sfx, ken-burns
LINES = [
    (s0, 'dark', {'seven', 'days', 'no', 'phone', 'social', 'media', 'noise'}, {'days'}, [(0.05, 'pop'), (1.6, 'thud'), (2.8, 'thud'), (4.2, 'thud')]),
    (s1, 'dark', {'monk', 'mode', 'one', 'full', 'week', 'surprised', 'me'}, {'monk', 'week'}, [(0.1, 'pop'), (1.6, 'tick'), (3.3, 'ding')]),
    (s2, 'dark', {'your', 'brain', 'exact', 'system', 'copy', 'tonight'}, {'brain', 'system'}, [(0.05, 'pop'), (2.9, 'click'), (5.2, 'click')]),
    (s3, 'light', set(), set(), [(0.6, 'ding')]),
    (s4, 'light', {'average', 'person', '96', 'times', 'a', 'day'}, {'96'}, [(0.05, 'pop'), (0.5, 'tick'), (1.3, 'tick'), (2.6, 'thud')]),
    (s5, 'light', {'once', 'every', 'ten', 'minutes'}, {'ten'}, [(0.05, 'pop'), (0.3, 'tick'), (1.4, 'pop')]),
    (s6, 'dark', {'day', 'one', 'reached', 'wasn\'t', 'there', 'fifty', 'times'}, {'fifty'}, [(0.1, 'pop'), (1.3, 'tick'), (2.5, 'tick'), (3.2, 'thud')]),
    (s7, 'dark', {'needed', 'it', 'trained', 'to', 'want'}, {'needed', 'trained'}, [(0.1, 'pop'), (0.35, 'pop'), (0.6, 'pop'), (0.9, 'thud'), (3.1, 'ding')]),
    (s8, 'dark', {'gets', 'interesting'}, {'interesting'}, [(0.2, 'whoosh'), (2.5, 'pop')]),
]

def scene_list():
    st, total = TM['starts'], TM['total']
    out = []
    for i, (fn, bg, show, keys, _) in enumerate(LINES):
        e = st[i + 1] if i + 1 < len(st) else total
        out.append(dict(i=i, draw=fn, bg=bg, show=show, keys=keys, start=st[i], dur=e - st[i], words=TM['words'][i],
                        section=(i == 0 or LINES[i - 1][1] != bg)))
    return out, total

def frame(sc, t):
    fr = ui.background(sc['bg']).copy()
    sc['draw'](fr, t, sc)
    fr = ken_burns(fr, t, sc['dur'], 1.0, 1.035)
    caption_small(fr, t, sc['words'], sc['show'], sc['keys'], sc['bg'] == 'dark')
    if sc['section'] and sc['i']:
        fr = section_flash(fr, t, 0.4)
    return fr.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1]
    scenes, total = scene_list()
    if mode == 'stills':
        for spec in sys.argv[2:]:
            n, tt = spec.split('@'); frame(scenes[int(n)], float(tt)).save(f'l1_{int(n):02d}_{tt}.png')
    elif mode == 'scene':
        sc = scenes[int(sys.argv[2])]
        tmp = f'tmp_l1_{sc["i"]:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
        for f in range(nf):
            p.stdin.write(frame(sc, f / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, f'l1scene_{sc["i"]:02d}.mp4')
        else: sys.exit(1)
    elif mode == 'audio':
        sections = {i for i, s in enumerate(scenes) if s['section']}
        ui.build_audio(total, TM['starts'], sections, {i: l[4] for i, l in enumerate(LINES)}, 'long1_bg.wav',
                       bright_from=TM['starts'][3])
