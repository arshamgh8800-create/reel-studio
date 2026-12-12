"""EP0 1-minute sample (66-day series, 16:9). No real footage yet: frosted-glass placeholders show where his clips go.
usage (from scripts/): python3 ep0_sample.py OUT_DIR   -> OUT_DIR/ep0_sample.mp4 (+ frames piped to ffmpeg)
Voice: media/longs/ep0/sample_voice.mp3 + sample_words.json (Declan Sage, eleven_v4). Final episodes use 2560x1440."""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ui, cast5

W, H, FPS = 1920, 1080, 30
ui.W, ui.H = W, H
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
WORDS = json.load(open(os.path.join(ROOT, 'media/longs/ep0/sample_words.json')))
VOICE = os.path.join(ROOT, 'media/longs/ep0/sample_voice.mp3')
TOTAL = 52.0
F = ui.font
INK = (20, 20, 24); CREAM = (240, 236, 226); BLUE = ui.BLUE; RED = ui.RED

# ---------- helpers ----------
def k(t, t0, d=0.4): return ui.ease((t - t0) / d)

def spr(key, pose, mood, h):
    im = cast5.figure(key, pose, mood)
    bb = im.getbbox(); im = im.crop(bb)
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def rr(d, box, r, **kw): d.rounded_rectangle(box, r, **kw)

def paste_a(fr, im, x, y, a=1.0, sc=1.0):
    if a <= 0: return
    if sc != 1.0: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def text_im(s, kind, size, fill, pad=8):
    f = F(kind, size); w = int(f.getlength(s)) + 2 * pad; h = int(size * 1.4) + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad, h / 2), s, font=f, fill=fill, anchor='lm'); return im

def pill(s, bg=(30, 31, 38, 235), fg=(250, 250, 250), dot=None, size=30):
    f = F('s', size); tw = f.getlength(s); h = int(size * 1.9); w = int(tw + h * (1.3 if dot else 0.9))
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w - 1, h - 1), h // 2, fill=bg)
    x = h * 0.45
    if dot: d.ellipse((x - 8, h / 2 - 8, x + 8, h / 2 + 8), fill=dot); x += 22
    d.text((x, h / 2), s, font=f, fill=fg, anchor='lm'); return im

def shadow_of(im, blur=24, a=110, off=14):
    s = Image.new('RGBA', (im.width + 120, im.height + 120), (0, 0, 0, 0))
    m = im.split()[3].point(lambda v: int(v * a / 255))
    blk = Image.new('RGBA', im.size, (0, 0, 0, 255)); blk.putalpha(m)
    s.alpha_composite(blk, (60, 60 + off)); return s.filter(ImageFilter.GaussianBlur(blur))

def card(w, h, fill=(252, 251, 247), r=36):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); rr(ImageDraw.Draw(im), (0, 0, w - 1, h - 1), r, fill=fill); return im

def put_card(fr, im, cx, cy, a=1.0, sc=1.0):
    paste_a(fr, shadow_of(im), cx, cy, a * 0.9, sc); paste_a(fr, im, cx, cy, a, sc)

# ---------- glass window (where his real clip will play) ----------
def glass(bg, box, label, pilltxt, warm=False):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    reg = bg.crop(box).filter(ImageFilter.GaussianBlur(22)).convert('RGBA')
    tint = Image.new('RGBA', (w, h), (255, 220, 170, 38) if warm else (190, 210, 255, 34)); reg.alpha_composite(tint)
    d = ImageDraw.Draw(reg)
    for i in range(-h, w, 46): d.line([(i, h), (i + h, 0)], fill=(255, 255, 255, 14), width=14)   # "no footage yet" stripes
    d.text((w / 2, h / 2 - 22), "YOUR CLIP", font=F('b', 44), fill=(255, 255, 255, 215), anchor='mm')
    d.text((w / 2, h / 2 + 30), label, font=F('m', 28), fill=(255, 255, 255, 160), anchor='mm')
    m = Image.new('L', (w, h), 0); rr(ImageDraw.Draw(m), (0, 0, w - 1, h - 1), 34, fill=255)
    out = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); g = Image.new('RGBA', (w, h)); g.paste(reg, (0, 0), m)
    rr(ImageDraw.Draw(out), (0, 0, w + 7, h + 7), 38, outline=(255, 255, 255, 120), width=3)
    out.alpha_composite(g, (4, 4))
    hl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); rr(ImageDraw.Draw(hl), (2, 2, w - 3, h // 3), 32, fill=(255, 255, 255, 18))
    out.alpha_composite(hl, (4, 4))
    p = pill(pilltxt, bg=(14, 14, 18, 200), dot=RED, size=24); out.alpha_composite(p, (24, 24))
    return out

# ---------- his REAL clips inside the glass window (12 Dec: first footage; raw files stay outside the repo) ----------
CLIPDIR = os.environ.get('EP0_CLIPS', '')
def load_clip(name, w, h, crop=None, speed=1.0, dur=8.0):
    """Decode one clip to frames (w x h, 30 fps): crop 'cw:ch:x:y', light grade, optional slow-down. None if missing."""
    path = os.path.join(CLIPDIR, name)
    if not CLIPDIR or not os.path.exists(path): return None
    vf = (f"crop={crop}," if crop else "") + f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}," \
         f"hqdn3d=2:2:4:4,eq=contrast=1.05:saturation=0.92:gamma=0.97,setpts=PTS/{speed},fps={FPS}"
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-t', str(dur / speed if speed < 1 else dur), '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

def real_glass(frames, t, pilltxt, w, h):
    """Frosted-glass window with the real clip at clip time t (holds the last frame)."""
    f = Image.fromarray(frames[min(len(frames) - 1, max(0, int(t * FPS)))]).convert('RGBA')
    m = Image.new('L', (w, h), 0); rr(ImageDraw.Draw(m), (0, 0, w - 1, h - 1), 34, fill=255)
    out = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); g = Image.new('RGBA', (w, h)); g.paste(f, (0, 0), m)
    rr(ImageDraw.Draw(out), (0, 0, w + 7, h + 7), 38, outline=(255, 255, 255, 150), width=3)
    out.alpha_composite(g, (4, 4))
    hl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); rr(ImageDraw.Draw(hl), (2, 2, w - 3, h // 4), 32, fill=(255, 255, 255, 14))
    out.alpha_composite(hl, (4, 4))
    out.alpha_composite(pill(pilltxt, bg=(14, 14, 18, 200), dot=RED, size=24), (24, 24))
    return out

# ---------- rooms ----------
def bedroom(dim=1.0):
    im = Image.new('RGBA', (W, H), (16, 18, 34, 255)); d = ImageDraw.Draw(im)
    for y in range(H):   # wall gradient
        c = int(14 + 14 * y / H); d.line([(0, y), (W, y)], fill=(c, c + 2, c + 16))
    d.rectangle((0, 800, W, H), fill=(26, 24, 34))
    # window + moon
    d.rectangle((180, 150, 560, 520), fill=(30, 40, 80)); d.ellipse((410, 200, 480, 270), fill=(235, 232, 210))
    for x in (370,): d.line([(x, 150), (x, 520)], fill=(14, 16, 30), width=12)
    d.line([(180, 335), (560, 335)], fill=(14, 16, 30), width=12); d.rectangle((168, 138, 572, 532), outline=(48, 50, 72), width=14)
    for sx, sy in [(230, 190), (300, 260), (250, 430), (520, 460), (330, 470)]: d.ellipse((sx, sy, sx + 5, sy + 5), fill=(220, 220, 240))
    # bed
    d.rounded_rectangle((120, 640, 1020, 860), 30, fill=(60, 70, 120)); d.rounded_rectangle((140, 600, 380, 690), 40, fill=(210, 210, 225))
    d.rounded_rectangle((420, 660, 1000, 780), 26, fill=(90, 110, 180)); d.rectangle((120, 840, 1020, 900), fill=(40, 36, 50))
    if dim < 1: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 1 - dim)
    return im

def desk_room():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(H):
        c = int(30 + 10 * y / H); d.line([(0, y), (W, y)], fill=(c + 6, c + 2, c + 18))
    d.rectangle((0, 830, W, H), fill=(34, 30, 40))
    d.rectangle((120, 600, 1000, 640), fill=(150, 105, 70)); d.rectangle((150, 640, 180, 830), fill=(110, 76, 50)); d.rectangle((940, 640, 970, 830), fill=(110, 76, 50))
    # lamp glow
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((560, 260, 1120, 760), fill=(255, 200, 120, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    d = ImageDraw.Draw(im); d.line([(880, 600), (900, 430), (840, 380)], fill=(60, 60, 70), width=10); d.polygon([(790, 360), (880, 350), (860, 410)], fill=(240, 200, 90))
    return im

def grid_bg(dark=True): return ui.background('dark' if dark else 'light').copy()

# ---------- layers ----------
print('building layers...', flush=True)
DEE_PHONE = spr('dee', 'sitphone', 'zombie', 430)
DEE_THINK = spr('dee', 'think', 'think', 470)
DEE_SIT = spr('dee', 'sit', 'determined', 440)
DEE_SAD = spr('dee', 'sad', 'tired', 470)
DEE_SHRUG = spr('dee', 'shrug', 'sad', 470)
BED = bedroom(); BED_DIM = bedroom(0.7); DESK = desk_room(); GRID = grid_bg(True)
GL1 = glass(BED, (1080, 170, 1800, 600), "EP0_1 · night scroll in bed", "REAL · DAY 0 · 01:12:40")
GL6 = glass(BED_DIM, (1080, 170, 1800, 600), "EP0_2 · phone face-down", "REAL · DAY 0 · 02:03:15", warm=True)

def meter(fr, day=0):
    p = pill(f"DAY {day} / 66", bg=(255, 255, 255, 30), size=26); fr.alpha_composite(p, (W - p.width - 48, 40))
    d = ImageDraw.Draw(fr); x0, x1, y = W - 360, W - 48, 40 + p.height + 16
    d.rounded_rectangle((x0, y, x1, y + 8), 4, fill=(255, 255, 255, 40))

def yt_tile():
    c = card(820, 600, (24, 25, 30)); d = ImageDraw.Draw(c)
    rr(d, (30, 30, 790, 457), 22, fill=(52, 44, 40))
    d.text((410, 220), "?!", font=F('x', 150), fill=(255, 196, 60), anchor='mm')   # no real thumbnail, just a mood
    rr(d, (360, 330, 460, 400), 18, fill=(232, 40, 40)); d.polygon([(398, 348), (398, 382), (428, 365)], fill=(255, 255, 255))
    d.text((40, 500), "How not to be a monkey!", font=F('b', 40), fill=(250, 250, 250), anchor='lm')
    d.text((40, 552), "Khashayar Talks  ·  the video that started it", font=F('r', 26), fill=(150, 150, 160), anchor='lm')
    return c

def plan_card(n):
    c = card(700, 560); d = ImageDraw.Draw(c)
    d.text((44, 70), "5-YEAR PLAN", font=F('x', 54), fill=INK, anchor='lm')
    d.text((44, 120), "draft #" + str(n), font=F('m', 28), fill=(140, 136, 126), anchor='lm')
    return c
PLAN_ITEMS = [(26.45, "The house I wanted"), (27.65, "The place I'd be living"), (28.4, "The car, the income, the...")]

def calendar(nx):
    c = card(760, 600); d = ImageDraw.Draw(c)
    d.text((44, 64), "EVERY NEW PLAN", font=F('x', 44), fill=INK, anchor='lm')
    for i in range(28):
        x, y = 44 + (i % 7) * 96, 130 + (i // 7) * 108
        rr(d, (x, y, x + 84, y + 92), 14, fill=(236, 232, 222)); d.text((x + 42, y + 46), str(i + 1), font=F('s', 32), fill=(110, 106, 98), anchor='mm')
    return c

def stat_card(label, val, col):
    c = card(560, 330); d = ImageDraw.Draw(c)
    d.text((280, 70), label, font=F('s', 34), fill=(130, 126, 116), anchor='mm')
    d.text((280, 200), val, font=F('x', 150 if len(val) < 4 else 76), fill=col, anchor='mm'); return c

# ---------- scenes (voice-timed) ----------
def sc_open(fr, t):          # 0 - 7.0  bed, phone glow, 66 / 90
    fr.alpha_composite(BED)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((470, 520, 770, 780), fill=(110, 185, 255, int(60 + 20 * math.sin(t * 3))))
    fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    paste_a(fr, DEE_PHONE, 1180 - 560, 660 + math.sin(t * 1.4) * 3)
    gk = k(t, 0.3, 0.6); paste_a(fr, GL1, 1440, 385 + 30 * (1 - gk), gk)
    if t > 3.5:
        p = pill("66 DAYS", bg=(255, 255, 255, 235), fg=INK, size=44); paste_a(fr, p, 1300, 720, k(t, 3.55, 0.3), 0.8 + 0.2 * k(t, 3.55, 0.3))
    if t > 5.2:
        p = pill("90 MIN / DAY", bg=BLUE + (255,), size=44); paste_a(fr, p, 1600, 720, k(t, 5.2, 0.3), 0.8 + 0.2 * k(t, 5.2, 0.3))

def sc_video(fr, t):         # 7.0 - 11.2  the video
    fr.alpha_composite(GRID)
    a = k(t, 7.0, 0.4); put_card(fr, YT, 1150, 470 + 40 * (1 - a), a)
    paste_a(fr, DEE_THINK, 400, 600, k(t, 7.2, 0.4))
    if t > 8.6:  # cursor glides to play + click
        u = k(t, 8.6, 0.9); x = 1550 + (1150 - 1550) * u; y = 820 + (420 - 820) * u
        ui.cursor(fr, x, y, click=max(0, 1 - abs(t - 9.7) / 0.15) if t > 9.5 else 0)
    if t > 10.25:
        q = text_im("?", 'x', 120, (255, 214, 10)); paste_a(fr, q, 470, 270 - 10 * math.sin(t * 4), k(t, 10.3, 0.2))

def sc_day0(fr, t):          # 11.2 - 19.3  DAY 0 title + promise
    fr.alpha_composite(GRID)
    a = k(t, 11.2, 0.5)
    paste_a(fr, text_im("DAY 0", 'x', 220, (250, 250, 250)), W / 2, 380, a, 0.9 + 0.1 * a)
    paste_a(fr, text_im("no speech.", 'i', 70, (180, 180, 190)), W / 2, 560, k(t, 12.8, 0.4))
    items = [(13.9, "what actually happened", (255, 255, 255, 235), INK), (16.3, "the one rule", BLUE + (255,), (255, 255, 255))]
    for i, (t0, s, bg, fg) in enumerate(items):
        if t > t0: paste_a(fr, pill(s, bg=bg, fg=fg, size=40), W / 2 - 260 + i * 520, 700, k(t, t0, 0.3))
    if t > 17.9:
        z = k(t, 17.9, 0.25); paste_a(fr, pill("no way out", bg=RED + (255,), size=30), W / 2 + 260, 790, z, 0.7 + 0.3 * z)

def sc_plan(fr, t):          # 19.3 - 29.0  writing plans
    fr.alpha_composite(DESK)
    paste_a(fr, DEE_SIT, 520, 590 + math.sin(t * 6) * 2)
    n = 1 + int(max(0, t - 20.3) / 0.45) if t < 23.4 else 7
    for i in range(min(n, 7)):  # pile of drafts on the desk
        rnd = random.Random(i); paste_a(fr, PAPER, 860 + rnd.randint(-40, 40), 590 - i * 7, 1.0)
    a = k(t, 19.6, 0.5)
    if CL_PLAN is not None:
        gw = real_glass(CL_PLAN, t - 19.6, "REAL · DAY 0 · 5-YEAR PLAN", 860, 516)
        if t > 24.8: pk = k(t, 24.8, 0.25); paste_a(gw, pill("BIG", bg=RED + (255,), size=30), 780, 60, pk)
        put_card(fr, gw, 1420, 500 + 40 * (1 - a), a)
    else:
        c = plan_card(n).copy(); d = ImageDraw.Draw(c)
        for j, (t0, s_) in enumerate(PLAN_ITEMS):
            if t > t0:
                kk = k(t, t0, 0.3); y = 200 + j * 100
                d.rounded_rectangle((44, y - 30, 104, y + 30), 12, outline=(200, 196, 186), width=4)
                d.text((130, y), s_, font=F('s', 38), fill=(30, 30, 34, int(255 * kk)), anchor='lm')
        put_card(fr, c, 1420, 520 + 40 * (1 - a), a)
    if 21.8 < t < 23.4:
        paste_a(fr, text_im("again", 'i', 64, (255, 214, 10)), 1180, 175, k(t, 21.8, 0.2))
    if t > 22.6 and t < 23.4: paste_a(fr, text_im("and again", 'i', 64, (255, 214, 10)), 1560, 175, k(t, 22.6, 0.2))

def sc_cal(fr, t):           # 29.0 - 33.0  two weeks
    fr.alpha_composite(GRID)
    c = CAL.copy(); d = ImageDraw.Draw(c)
    n = int(min(14, max(0, (t - 29.6) / 0.17)))
    for i in range(n):
        x, y = 44 + (i % 7) * 96, 130 + (i // 7) * 108
        d.line([(x + 14, y + 14), (x + 70, y + 78)], fill=RED, width=9); d.line([(x + 70, y + 14), (x + 14, y + 78)], fill=RED, width=9)
    if t > 32.1:
        for i in range(14, 28):
            x, y = 44 + (i % 7) * 96, 130 + (i // 7) * 108
            rr(d, (x, y, x + 84, y + 92), 14, fill=(200, 198, 192))
    put_card(fr, c, W / 2, 500, k(t, 29.0, 0.4))
    if t > 32.1:
        z = k(t, 32.1, 0.2); paste_a(fr, pill("~ 2 WEEKS. THEN NOTHING.", bg=RED + (255,), size=40), W / 2, 870, z, 0.8 + 0.2 * z)

def sc_same(fr, t):          # 33.0 - 38.3  same day
    fr.alpha_composite(BED_DIM)
    paste_a(fr, DEE_PHONE, 620, 660)
    paste_a(fr, GL6, 1440, 385, k(t, 33.2, 0.5))
    for i, (t0, s) in enumerate([(35.36, "Same phone."), (36.44, "Same bed."), (37.4, "Same scroll.")]):
        if t > t0: paste_a(fr, pill(s, bg=(255, 255, 255, 235), fg=INK, size=40), 1180 + i * 260, 720 + i * 70, k(t, t0, 0.2))

def sc_count(fr, t):         # 38.3 - 43.1  plans kept 0
    fr.alpha_composite(GRID)
    put_card(fr, ST_MADE, 640, 520, k(t, 38.5, 0.35))
    if t > 41.2:
        put_card(fr, ST_KEPT if t > 42.4 else ST_KEPT_Q, 1280, 520, k(t, 41.2, 0.3))

def sc_end(fr, t):           # 43.1 - end  not lazy, tired
    fr.alpha_composite(GRID)
    pose = DEE_SHRUG if t < 46.0 else DEE_SAD
    paste_a(fr, pose, 520, 590)
    if t > 43.8 and not (CL_DESK is not None and t > 46.4):
        im = text_im("lazy", 'x', 120, (150, 150, 160)); d = ImageDraw.Draw(im)
        if t > 44.4: sk = k(t, 44.4, 0.25); d.line([(8, im.height / 2), (8 + (im.width - 16) * sk, im.height / 2)], fill=RED, width=12)
        paste_a(fr, im, 1250, 350, k(t, 43.8, 0.2))
    if t > 45.1 and not (CL_DESK is not None and t > 46.4):
        paste_a(fr, text_im("tired.", 'i', 150, (250, 250, 250)), 1250, 520, k(t, 45.1, 0.3))
    if CL_DESK is not None and t > 46.4:
        a = k(t, 46.4, 0.5); put_card(fr, real_glass(CL_DESK, t - 46.4, "REAL · DAY 0 · MY DESK", 760, 428), 1250, 470 + 30 * (1 - a), a)
    if t > 48.9:
        paste_a(fr, text_im("where do I even start?", 'm', 50, (220, 220, 230)), 1250, 760 if CL_DESK is not None else 720, k(t, 48.9, 0.4))

YT = yt_tile(); CAL = calendar(0)
CL_PLAN = load_clip('IMG_9266.mov', 860, 516, crop='1300:780:250:300', dur=9.7)     # shot 03 (writing the 5-year plan)
CL_DESK = load_clip('EP0_09b.mov', 760, 428, speed=0.7, dur=5.3)                    # shot 09 (pan over unfinished things)
PAPER = card(260, 40, (245, 243, 236), 6)
ST_MADE = stat_card("PLANS MADE THIS YEAR", "lost count", (40, 40, 44))
ST_KEPT_Q = stat_card("PLANS KEPT", "?", (150, 150, 160)); ST_KEPT = stat_card("PLANS KEPT", "0", RED)
SCENES = [(0, sc_open), (7.0, sc_video), (11.2, sc_day0), (19.3, sc_plan), (29.0, sc_cal), (33.0, sc_same), (38.3, sc_count), (43.1, sc_end)]
CUTS = [s for s, _ in SCENES[1:]]

def frame(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    i = max(j for j, (s, _) in enumerate(SCENES) if t >= s); s0, fn = SCENES[i]; fn(fr, t)
    meter(fr, 0)
    ui.karaoke(fr, t, WORDS, True, y=985, size=44, maxw=6)
    lt = t - s0
    if i > 0 and lt < 0.25: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.6 * (1 - lt / 0.25))   # soft dip cut
    if 38.3 <= t: fr = ui.punch_zoom(fr, t, 42.4, amt=0.06, d=0.35)
    if t > TOTAL - 1.6: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, (t - (TOTAL - 1.6)) / 1.2))
    if t < 0.4: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, t / 0.4)
    return fr.convert('RGB')

# ---------- calm score: soft pad + low piano notes + small hits on cuts ----------
def score(path):
    SR = 44100; N = int(TOTAL * SR); out = np.zeros(N); tt = np.arange(N) / SR
    mf = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G, 4 s each
    for b in range(int(TOTAL / 4) + 1):
        i0, i1 = int(b * 4 * SR), min(N, int((b + 1) * 4 * SR) + SR // 2)
        if i0 >= N: break
        seg = tt[i0:i1] - b * 4; e = np.minimum(1, seg / 1.2) * np.exp(-np.maximum(0, seg - 3.6) * 3)
        for m in prog[b % 4]:
            f = mf(m - 12); out[i0:i1] += 0.05 * e * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2.003 * f * seg))
        f = mf(prog[b % 4][0] + 12); pe = np.exp(-seg * 2.5); out[i0:i1] += 0.06 * pe * np.sin(2 * np.pi * f * seg)
    for c in CUTS + [42.4]:
        i0 = int(c * SR); n = int(0.5 * SR); seg = np.arange(n) / SR
        hit = np.sin(2 * np.pi * (60 + 80 * np.exp(-seg * 25)) * seg) * np.exp(-seg * 8) * (0.35 if c == 42.4 else 0.15)
        out[i0:i0 + n] += hit[:max(0, min(n, N - i0))]
    out *= np.minimum(1, tt / 2) * np.minimum(1, np.maximum(0, TOTAL - tt) / 2)
    out = np.convolve(out, np.ones(6) / 6, 'same')
    import wave
    a = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        for t in [2, 6, 9.8, 15, 18.5, 24, 28.6, 32.5, 37.8, 42.8, 46, 50]: frame(t).save(f'{out}/s_{t:05.1f}.png')
        sys.exit()
    vid = f'{out}/v.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print(f'{i}/{n}', flush=True)
    p.stdin.close(); p.wait()
    score(f'{out}/bg.wav')
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run(['bash', os.path.join(here, 'mix.sh'), vid, VOICE, f'{out}/bg.wav', f'{out}/ep0_sample.mp4', str(TOTAL)], cwd=out, check=True,
                   env=dict(os.environ, BGVOL='0.9'))
    print('done', f'{out}/ep0_sample.mp4')
