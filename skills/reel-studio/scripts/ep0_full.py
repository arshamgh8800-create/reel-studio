"""LEGACY (15 Dec): frozen EP0 build. New episodes = episodes/<name>.yaml + epkit.py; do not copy this file.
EP0 full episode (66-day series, 16:9). Built on ep0_sample.py (same look: rooms, Dee, glass windows, karaoke, calm score).
usage (from scripts/):  EP0_CLIPS=/path/to/raw/clips python3 ep0_full.py OUT_DIR [stills|chunk I N|final]
  stills      -> OUT_DIR/s_*.png (one frame per scene, for checking)
  chunk I N   -> render part I of N (parallel), OUT_DIR/part_I.mp4
  final       -> join parts, upscale 1920x1080 -> 2560x1440 (lanczos), mix voice + score -> OUT_DIR/ep0.mp4
Voice: media/longs/ep0/ep0_voice.mp3 + ep0_words.json (7 parts joined, loudnorm, 0.4 s gaps). Raw clips never in the repo."""
import sys, os, json, math, subprocess
from collections import OrderedDict
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ui, cast5

W, H, FPS = 1920, 1080, 30
ui.W, ui.H = W, H
_disp = ui.disp
def _disp_ep0(w, prev=None):   # "my favorite one" / "every one" / "being one" stay words (pronoun), numbers stay digits
    if w.rstrip('.,:?!;').lower() in ('first', 'second', 'third'): return w.replace('.', '')
    if w.rstrip('.,:?!;').lower() == 'one' and prev and prev.rstrip('.,:?!;').lower() in ('favorite', 'every', 'each', 'being'):
        return w.replace('.', '')
    return _disp(w, prev)
ui.disp = _disp_ep0
def _phrases_ep0(words, maxw=6):   # critic 14 Dec: a phrase never carries a word over a sentence end ("year Now I have...")
    out, sent = [], []
    def flush(sent):
        n = len(sent); k_ = max(1, -(-n // maxw))
        while True:   # QA 14 Dec: a phrase must fit ONE caption line (<= 38 chars), never wrap
            size = -(-n // k_); ch = [sent[i:i + size] for i in range(0, n, size)]
            if size == 1 or all(len(' '.join(w for w, _ in c)) <= 38 for c in ch): break
            k_ += 1
        out.extend(ch)
    for w, t in words:
        sent.append((w, t))
        if w.endswith(('.', '?', '!')) and not w.endswith('...'): flush(sent); sent = []
    if sent: flush(sent)
    return out
ui.phrases = _phrases_ep0

# ---------- voice v2 (14 Dec): 2 lines re-recorded and spliced -> map new (video) time <-> old (scene) time ----------
A1, B1, L1N = 11.36, 14.40, 3.30          # "This is day zero. No lecture." replaced "...No speech."
A2, B2, L2N = 213.25, 223.18, 11.73       # monkey line: "anyone living the same day... on repeat"
D1, D2 = L1N - (B1 - A1), L2N - (B2 - A2); A2N = A2 + D1
def t_old(tn):
    if tn < A1: return tn
    if tn < A1 + L1N: return A1 + (tn - A1) * (B1 - A1) / L1N
    if tn < A2N: return tn - D1
    if tn < A2N + L2N: return A2 + (tn - A2N) * (B2 - A2) / L2N
    return tn - D1 - D2
def t_new(to):
    if to < A1: return to
    if to < B1: return A1 + (to - A1) * L1N / (B1 - A1)
    if to < A2: return to + D1
    if to < B2: return A2N + (to - A2) * L2N / (B2 - A2)
    return to + D1 + D2
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
WORDS = json.load(open(os.path.join(ROOT, 'media/longs/ep0/ep0_words.json')))
VOICE = os.path.join(ROOT, 'media/longs/ep0/ep0_voice.mp3')
OLD_END = 246.0            # last scene time (old clock); then a 15 s end-screen hold for YouTube elements
END0 = OLD_END + 0.26 + 1.80
TOTAL = round(END0 + 15.0, 2)
F = ui.font
INK = (20, 20, 24); CREAM = (240, 236, 226); BLUE = ui.BLUE; RED = ui.RED; GREEN = ui.GREEN; GOLD = (255, 196, 60)
GW, GH = 900, 506          # glass window size (~42% of the frame width)

# ---------- helpers (same as sample) ----------
def k(t, t0, d=0.4): return ui.ease((t - t0) / d)

def spr(key, pose, mood, h):
    im = cast5.figure(key, pose, mood); im = im.crop(im.getbbox())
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

# ---------- real clips (lazy, small LRU so 4 parallel renders fit in memory) ----------
CLIPDIR = os.environ.get('EP0_CLIPS', '')
P = '/tmp/claude-0/s/826857750193/scratchpad/clips/'   # the two clips already prepared for Short #14 (suggestions masked)
CLIPS = {   # key: (file, start s, dur s, crop 'w:h:x:y' after auto-rotate, speed)
    'bed':     ('EP0_01d.MOV', 11.0, 8.0, '1080:608:640:160', 1.0),   # 01 hands + phone only (cheek on the left cropped out)
    'bed2':    ('EP0_01.MOV', 2.0, 7.0, '1280:720:520:0', 1.0),       # 01 alt: phone glow, back of head
    'tvfeed':  ('EP0_05-06.MOV', 8.5, 7.0, '1440:810:240:100', 1.0),  # 05 TV: his YouTube, lands on the channel
    'tvplay':  ('EP0_05-06.MOV', 46.0, 5.0, '1440:810:240:100', 1.0), # 06 the video plays (short, inside glass)
    'tvintro': ('EP0_05-06.MOV', 42.0, 4.6, '1440:810:240:100', 1.0), # 06 the monkey intro on his TV (user 14 Dec: show it at 0:07)
    'watch':   ('EP0_07e.MOV', 14.0, 8.0, '1440:810:0:150', 1.0),     # 07 from behind, TV light (right side cut: his profile)
    'plan':    ('EP0_03e.MOV', 0.0, 9.7, '1300:780:250:300', 1.0),    # 03 writes the 5-year plan
    'tear':    ('EP0_03-04.MOV', 17.5, 7.5, '1600:900:160:180', 1.0), # 04 crosses out + tears the page
    'phone':   ('EP0_02a.MOV', 3.8, 6.0, None, 1.0),                   # 02 phone screen goes dark
    'deskpan': ('EP0_09b.MOV', 0.0, 5.3, None, 0.7),                   # 09 pan over unfinished things
    'feet':    ('EP0_08.MOV', 14.0, 6.0, '1080:608:0:700', 1.0),      # 08 POV shoes on the pavement (portrait -> band)
    'street':  ('EP0_08a.MOV', 2.0, 6.0, None, 1.0),                   # 08 people walking away, far, no faces
    'quit':    ('EP0_09c.MOV', 0.0, 6.5, None, 1.0),                   # 09 abandoned things
    'type':    (P + 'p10b.mp4', 0.0, 6.4, None, 1.0),                  # 10 type -> delete (prepared, suggestions masked)
    'publish': ('EP0_11.mp4', 35.0, 8.0, '1280:720:320:120', 1.0),    # 11 cursor on the upload dialog, no click
    'dark':    ('EP0_12.MOV', 8.0, 7.0, None, 1.0),                    # 12 TV off, sits still in the dark
    'channel': (P + 'p13.mp4', 0.0, 8.0, None, 1.0),                   # 13 his old channel page
    'oldvid':  ('EP0_13.mp4', 72.0, 3.5, None, 1.0),                   # 13 his old video plays (anime: 3.5 s max)
    'ai':      ('EP0_14.mp4', 15.0, 7.0, '1080:608:0:1250', 1.0),     # 14 typing a prompt to the AI (portrait -> band)
    'drawer':  ('EP0_15.MOV', 2.3, 3.9, None, 1.0),                    # 15 phone into the drawer
    'timer':   ('EP0_16c.MOV', 6.0, 5.0, '1080:608:0:830', 1.0),      # 16 timer 1:30:00 (portrait -> band)
    'work':    ('EP0_17b.MOV', 11.0, 8.0, None, 1.0),                  # 17 from behind at the desk
    'day1':    ('EP0_18.MOV', 12.0, 7.0, '1080:608:0:600', 1.0),      # 18 writes DAY 1 / 66 (portrait -> band)
    'countdn': ('EP0_19.MOV', 318.5, 8.5, '1440:810:240:250', 1.0),   # QA: crop off the half-cut digits at the top                 # 19 the 90-min countdown runs out
}
# grades (user 14 Dec: 'own clips look flat, colours off, low quality'): night = clean noise, pull the red LED cast,
# lift mids, S-curve, sharpen, soft vignette; day = light clean + clarity. Default before was one weak grade for all.
NIGHT = "hqdn3d=5:4:6:6,colorbalance=rs=-0.22:gs=0.02:bs=0.15:rm=-0.15:bm=0.08:rh=0.03,eq=contrast=1.15:gamma={g}:saturation=1.0," \
        "curves=all='0/0 0.08/0.04 0.5/0.56 1/1',unsharp=7:7:1.0,vignette=PI/6"
DAY = "hqdn3d=3:3:5:5,eq=contrast=1.08:saturation=1.08:gamma=1.02,curves=all='0/0 0.06/0.04 0.5/0.52 1/1',unsharp=5:5:0.8"
GRADE = {'bed': NIGHT.format(g=1.4), 'bed2': NIGHT.format(g=1.4), 'phone': NIGHT.format(g=1.7), 'watch': NIGHT.format(g=1.3),
         'dark': NIGHT.format(g=1.35)}
_cache = OrderedDict()
def clip(key):
    if key in _cache: _cache.move_to_end(key); return _cache[key]
    f, st, dur, crop, speed = CLIPS[key]
    path = f if f.startswith('/') else os.path.join(CLIPDIR, f)
    if not os.path.exists(path): _cache[key] = None; return None
    vf = (f"crop={crop}," if crop else "") + f"scale={GW}:{GH}:force_original_aspect_ratio=increase,crop={GW}:{GH}," \
         f"{GRADE.get(key, DAY)},setpts=PTS/{speed},fps={FPS}"
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(st), '-i', path, '-t', str(dur), '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    _cache[key] = np.frombuffer(raw, np.uint8).reshape(-1, GH, GW, 3)
    while len(_cache) > 2: _cache.popitem(last=False)
    return _cache[key]

MASK = Image.new('L', (GW, GH), 0); rr(ImageDraw.Draw(MASK), (0, 0, GW - 1, GH - 1), 34, fill=255)
def glass(key, t, label):
    """Frosted-glass window with the real clip at clip time t (holds the last frame). Pill: ● REAL · DAY n · what."""
    frames = clip(key)
    out = Image.new('RGBA', (GW + 8, GH + 8), (0, 0, 0, 0))
    if frames is None: g = Image.new('RGBA', (GW, GH), (60, 60, 70, 255))
    else: g = Image.fromarray(frames[min(len(frames) - 1, max(0, int(t * FPS)))]).convert('RGBA')
    gg = Image.new('RGBA', (GW, GH)); gg.paste(g, (0, 0), MASK)
    rr(ImageDraw.Draw(out), (0, 0, GW + 7, GH + 7), 38, outline=(255, 255, 255, 150), width=3)
    out.alpha_composite(gg, (4, 4))
    hl = Image.new('RGBA', (GW, GH), (0, 0, 0, 0)); rr(ImageDraw.Draw(hl), (2, 2, GW - 3, GH // 4), 32, fill=(255, 255, 255, 14))
    out.alpha_composite(hl, (4, 4))
    out.alpha_composite(pill(label, bg=(14, 14, 18, 200), dot=RED, size=24), (24, 24))
    return out

def win(fr, key, t, t0, label, cx=1300, cy=450, rise=True):
    a = k(t, t0, 0.5); put_card(fr, glass(key, t - t0, label), cx, cy + (30 * (1 - a) if rise else 0), a)

# ---------- rooms ----------
def bedroom(dim=1.0):
    im = Image.new('RGBA', (W, H), (16, 18, 34, 255)); d = ImageDraw.Draw(im)
    for y in range(H): c = int(14 + 14 * y / H); d.line([(0, y), (W, y)], fill=(c, c + 2, c + 16))
    d.rectangle((0, 800, W, H), fill=(26, 24, 34))
    d.rectangle((180, 150, 560, 520), fill=(30, 40, 80)); d.ellipse((410, 200, 480, 270), fill=(235, 232, 210))
    d.line([(370, 150), (370, 520)], fill=(14, 16, 30), width=12)
    d.line([(180, 335), (560, 335)], fill=(14, 16, 30), width=12); d.rectangle((168, 138, 572, 532), outline=(48, 50, 72), width=14)
    for sx, sy in [(230, 190), (300, 260), (250, 430), (520, 460), (330, 470)]: d.ellipse((sx, sy, sx + 5, sy + 5), fill=(220, 220, 240))
    d.rounded_rectangle((120, 640, 1020, 860), 30, fill=(60, 70, 120)); d.rounded_rectangle((140, 600, 380, 690), 40, fill=(210, 210, 225))
    d.rounded_rectangle((420, 660, 1000, 780), 26, fill=(90, 110, 180)); d.rectangle((120, 840, 1020, 900), fill=(40, 36, 50))
    if dim < 1: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 1 - dim)
    return im

def desk_room(dim=1.0):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(H): c = int(30 + 10 * y / H); d.line([(0, y), (W, y)], fill=(c + 6, c + 2, c + 18))
    d.rectangle((0, 830, W, H), fill=(34, 30, 40))
    d.rectangle((120, 600, 1000, 640), fill=(150, 105, 70)); d.rectangle((150, 640, 180, 830), fill=(110, 76, 50)); d.rectangle((940, 640, 970, 830), fill=(110, 76, 50))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((560, 260, 1120, 760), fill=(255, 200, 120, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    d = ImageDraw.Draw(im); d.line([(880, 600), (900, 430), (840, 380)], fill=(60, 60, 70), width=10); d.polygon([(790, 360), (880, 350), (860, 410)], fill=(240, 200, 90))
    if dim < 1: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 1 - dim)
    return im

def street():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(H): c = int(150 + 40 * y / H); d.line([(0, y), (W, y)], fill=(c - 40, c - 30, c - 10))
    d.rectangle((0, 760, W, H), fill=(120, 116, 112))
    for i in range(0, W, 160): d.line([(i, 760), (i - 120, H)], fill=(100, 96, 92), width=4)
    for x, hgt in [(60, 420), (380, 520), (700, 380), (1500, 470), (1760, 400)]: d.rectangle((x, 760 - hgt, x + 260, 760), fill=(90, 92, 110))
    return im

# ---------- layers ----------
print('building layers...', flush=True)
DEE_PHONE = spr('dee', 'sitphone', 'zombie', 430); DEE_THINK = spr('dee', 'think', 'think', 470)
DEE_SIT = spr('dee', 'sit', 'determined', 440); DEE_SITT = spr('dee', 'sitthink', 'think', 440)
DEE_SAD = spr('dee', 'sad', 'tired', 470); DEE_SHRUG = spr('dee', 'shrug', 'sad', 470)
DEE_SCARED = spr('dee', 'idle', 'scared', 470); DEE_WALK = [spr('dee', 'walk', 'determined', 470), spr('dee', 'walk2', 'determined', 470)]
DEE_DET = spr('dee', 'hips', 'determined', 480); DEE_SHOCK = spr('dee', 'shock', 'shock', 480); DEE_POINT = spr('dee', 'point', 'smirk', 470)
DEE_CROSS = spr('dee', 'cross', 'calm', 470); DEE_FACEP = spr('dee', 'facepalm', 'sad', 470)
BED = bedroom(); BED_DIM = bedroom(0.65); DESK = desk_room(); DESK_DIM = desk_room(0.45); GRID = ui.background('dark').copy(); STREET = street()

def meter(fr, day):
    p = pill(f"DAY {day} / 66", bg=(255, 255, 255, 34), size=26); fr.alpha_composite(p, (W - p.width - 48, 40))
    d = ImageDraw.Draw(fr); x0, x1, y = W - 360, W - 48, 40 + p.height + 14
    d.rounded_rectangle((x0, y, x1, y + 8), 4, fill=(255, 255, 255, 40))
    if day: d.rounded_rectangle((x0, y, x0 + max(8, (x1 - x0) * day / 66), y + 8), 4, fill=GREEN)

CHAPTERS = [(19.5, "1 · THE PLANNER"), (51.9, "2 · THE VIDEO"), (87.6, "3 · TWO FEARS"), (128.7, "4 · THE PERFECT EXCUSE"),
            (153.8, "5 · THE OLD CHANNEL"), (177.9, "6 · THE RULE")]
def chapter_tag(fr, t):
    for t0, s in CHAPTERS:
        if t0 <= t < t0 + 3.2:
            a = min(k(t, t0, 0.35), 1 - k(t, t0 + 2.8, 0.4)); p = pill(s, bg=(255, 255, 255, 235), fg=INK, size=28)
            paste_a(fr, p, 48 + p.width / 2, 40 + p.height / 2, a)

def source_card(tag, title, lines, cite, w=1400):
    f = F('m', 42); h = 170 + 58 * len(lines) + 100
    c = card(w, h); d = ImageDraw.Draw(c)
    rr(d, (44, 40, 44 + F('s', 24).getlength(tag) + 40, 84), 22, fill=BLUE if tag == 'STUDY' else (40, 40, 44))
    d.text((64, 62), tag, font=F('s', 24), fill=(255, 255, 255), anchor='lm')
    d.text((44, 140), title, font=F('x', 56), fill=INK, anchor='lm')
    for i, s in enumerate(lines): d.text((44, 215 + 58 * i), s, font=f, fill=(60, 60, 66), anchor='lm')
    d.text((44, h - 52), cite, font=F('r', 30), fill=(140, 136, 126), anchor='lm')
    return c

def yt_tile():
    c = card(820, 600, (24, 25, 30)); d = ImageDraw.Draw(c)
    rr(d, (30, 30, 790, 457), 22, fill=(52, 44, 40))
    d.text((410, 220), "?!", font=F('x', 150), fill=GOLD, anchor='mm')   # no real thumbnail, just a mood
    rr(d, (360, 330, 460, 400), 18, fill=(232, 40, 40)); d.polygon([(398, 348), (398, 382), (428, 365)], fill=(255, 255, 255))
    d.text((40, 500), "How not to be a monkey!", font=F('b', 40), fill=(250, 250, 250), anchor='lm')
    d.text((40, 552), "Khashayar Talks  ·  the video that started it", font=F('r', 26), fill=(150, 150, 160), anchor='lm')
    return c

def stat_card(label, val, col):
    c = card(560, 330); d = ImageDraw.Draw(c)
    d.text((280, 70), label, font=F('s', 34), fill=(130, 126, 116), anchor='mm')
    d.text((280, 200), val, font=F('x', 150 if len(val) < 4 else 76), fill=col, anchor='mm'); return c

def wall(label):
    c = card(420, 560, (70, 74, 90), 18); d = ImageDraw.Draw(c)
    for r in range(0, 560, 70):
        d.line([(0, r), (420, r)], fill=(54, 57, 70), width=5)
        for x in range(0 if (r // 70) % 2 else 70, 420, 140): d.line([(x, r), (x, r + 70)], fill=(54, 57, 70), width=5)
    rr(d, (30, 230, 390, 330), 20, fill=(250, 250, 250));
    for i, s in enumerate(label.split('\n')): d.text((210, 262 + 40 * i), s, font=F('x', 34), fill=INK, anchor='mm')
    return c

def system_card(n_lit, glow=0.0):
    c = card(1100, 560, (24, 25, 30)); d = ImageDraw.Draw(c)
    d.text((50, 70), "MY SYSTEM", font=F('x', 52), fill=(250, 250, 250), anchor='lm')
    d.text((1050, 70), "DAY 66", font=F('s', 30), fill=(140, 140, 150), anchor='rm')
    for i in range(8):
        x, y = 50 + (i % 4) * 255, 150 + (i // 4) * 190
        if i < n_lit:
            rr(d, (x, y, x + 235, y + 170), 22, fill=BLUE)
            d.text((x + 117, y + 62), "90 MIN", font=F('x', 40), fill=(255, 255, 255), anchor='mm')
            d.text((x + 117, y + 112), "FOCUS", font=F('s', 28), fill=(220, 230, 255), anchor='mm')
        else:
            g = int(52 + 40 * glow); rr(d, (x, y, x + 235, y + 170), 22, outline=(g + 20, g + 20, g + 30), width=4, fill=(g, g, g + 8))
            d.text((x + 117, y + 85), "?", font=F('x', 60), fill=(110 + int(80 * glow), 110 + int(80 * glow), 120 + int(80 * glow)), anchor='mm')
    return c

def system_card2(t):
    c = card(1100, 560, (24, 25, 30)); d = ImageDraw.Draw(c)
    d.text((50, 70), "MY SYSTEM", font=F('x', 52), fill=(250, 250, 250), anchor='lm')
    d.text((1050, 70), "DAY 66", font=F('s', 30), fill=(140, 140, 150), anchor='rm')
    for i in range(8):
        x, y = 50 + (i % 4) * 255, 150 + (i // 4) * 190; box = (x, y, x + 235, y + 170); cx_, cy_ = x + 117, y + 85
        if i == 0:
            rr(d, box, 22, fill=BLUE); d.text((cx_, y + 62), "90 MIN", font=F('x', 40), fill=(255, 255, 255), anchor='mm')
            d.text((cx_, y + 112), "FOCUS", font=F('s', 28), fill=(220, 230, 255), anchor='mm')
            if t > 199.0: d.ellipse((x + 190, y + 10, x + 225, y + 45), fill=GREEN)
        elif i == 1 and t > 200.0:
            if t < 202.3: rr(d, box, 22, outline=RED, width=6, fill=(60, 30, 32)); d.text((cx_, cy_ - 14), "!", font=F('x', 70), fill=RED, anchor='mm'); d.text((cx_, y + 140), "REAL LIFE", font=F('s', 24), fill=(240, 170, 170), anchor='mm')
            elif t < 204.3: rr(d, box, 22, outline=GOLD, width=6, fill=(60, 52, 30)); d.text((cx_, cy_), "FIX", font=F('x', 52), fill=GOLD, anchor='mm')
            else: rr(d, box, 22, fill=BLUE); d.text((cx_, cy_ - 12), "+1", font=F('x', 56), fill=(255, 255, 255), anchor='mm'); d.text((cx_, y + 135), "NEW PIECE", font=F('s', 24), fill=(220, 230, 255), anchor='mm')
        else:
            lit = t > 207.7 + (i - 2) * 0.45
            g = 52; rr(d, box, 22, outline=(BLUE if lit else (g + 20, g + 20, g + 30)), width=4, fill=((40, 56, 100) if lit else (g, g, g + 8)))
            d.text((cx_, cy_), "?", font=F('x', 60), fill=((200, 215, 255) if lit else (110, 110, 120)), anchor='mm')
    return c

YT = yt_tile()
ST_MADE = stat_card("PLANS MADE THIS YEAR", "lost count", (40, 40, 44))
ST_KEPT_Q = stat_card("PLANS KEPT", "?", (150, 150, 160)); ST_KEPT = stat_card("PLANS KEPT", "0", RED)
SRC_G = source_card('STUDY', 'A plan for "when and where" works', ["94 studies, about 8,000 people:", "people with a concrete when-and-where plan", "reached their goals far more often."],
                    "Gollwitzer & Sheeran, 2006 · Advances in Experimental Social Psychology")
SRC_S = source_card('STUDY', 'The spotlight effect', ["People wearing an embarrassing T-shirt guessed", "about HALF the room noticed it.", "In reality: about a QUARTER did."],
                    "Gilovich, Medvec & Savitsky, 2000 · J. of Personality and Social Psychology")
SRC_P = source_card('STUDY', '"I must not get it wrong"', ["A review of dozens of studies: this kind of", "perfectionism goes with MORE procrastination,", "not less."],
                    "Sirois, Molnar & Hirsch, 2017 · European Journal of Personality")
SRC_L = source_card('STUDY', 'How long a new habit takes', ["Average: 66 days.", "Anywhere from 18 to 254 days."], "Lally et al., 2009 · European Journal of Social Psychology")
WALL_R, WALL_J = wall("FEAR OF\nRISK"), wall("FEAR OF\nBEING JUDGED")
WALL_Q = wall("?")   # QA 14 Dec: walls shown hidden first = visual open loop (no empty frame)

# ---------- scenes (voice-timed, see script.md + ep0_words.json) ----------
def sc_open(fr, t):          # 0 - 7.0  bed: night scroll
    fr.alpha_composite(BED)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((470, 520, 770, 780), fill=(110, 185, 255, int(60 + 20 * math.sin(t * 3))))
    fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    paste_a(fr, DEE_PHONE, 560, 660 + math.sin(t * 1.4) * 3)
    win(fr, 'bed', t, 0.5, "REAL · DAY 0 · NIGHT SCROLL", 1330, 420)
    if t > 3.6: paste_a(fr, pill("66 DAYS", bg=(255, 255, 255, 235), fg=INK, size=40), 1130, 770, k(t, 3.6, 0.3))
    if t > 5.2: paste_a(fr, pill("90 MIN / DAY", bg=BLUE + (255,), size=40), 1480, 770, k(t, 5.2, 0.3))

def sc_video(fr, t):         # 7.0 - 11.4  the video: his REAL TV playing the monkey intro (user 14 Dec: not an empty tile)
    fr.alpha_composite(GRID)
    win(fr, 'tvintro', t, 7.0, "REAL · THE VIDEO THAT STARTED IT", 1250, 430)
    paste_a(fr, DEE_THINK, 400, 600, k(t, 7.2, 0.4))
    if t > 7.8: paste_a(fr, pill('"How not to be a monkey!"  ·  Khashayar Talks', bg=(255, 255, 255, 235), fg=INK, size=34), 1250, 830, k(t, 7.8, 0.3))
    if t > 10.2: paste_a(fr, text_im("?", 'x', 120, (255, 214, 10)), 470, 270 - 10 * math.sin(t * 4), k(t, 10.2, 0.2))

def sc_day0(fr, t):          # 11.4 - 19.5  DAY 0 title -> montage of what is coming (real clips)
    fr.alpha_composite(GRID)
    if t < 14.5:
        a = k(t, 11.4, 0.5); paste_a(fr, text_im("DAY 0", 'x', 220, (250, 250, 250)), W / 2, 400, a, 0.9 + 0.1 * a)
        paste_a(fr, text_im("no lecture.", 'i', 70, (180, 180, 190)), W / 2, 580, k(t, 13.1, 0.4))
        return
    m = k(t, 14.5, 0.4); paste_a(fr, text_im("DAY 0", 'x', 220, (250, 250, 250)), W / 2 - 610 * m, 400 - 250 * m, 1.0, 1 - 0.5 * m)
    for t0, t1, key, lab in [(14.5, 16.1, 'tear', "REAL · THE PLAN I TORE"), (16.1, 17.6, 'drawer', "REAL · DAY 1 · PHONE AWAY"), (17.6, 19.6, 'timer', "REAL · DAY 1 · 1:30:00")]:
        if t0 <= t < t1: put_card(fr, glass(key, t - t0, lab), W / 2 + 120, 470, k(t, 14.5, 0.3), 0.96 + 0.04 * k(t, t0, 0.3))
    for i, (t0, s_, bg, fg) in enumerate([(14.8, "what actually happened", (255, 255, 255, 235), INK), (16.9, "the one rule", BLUE + (255,), (255, 255, 255))]):
        if t > t0: paste_a(fr, pill(s_, bg=bg, fg=fg, size=38), W / 2 - 140 + i * 520, 830, k(t, t0, 0.3))

def sc_plan(fr, t):          # 19.5 - 30.0  writing 5-year plans (real)
    fr.alpha_composite(DESK)
    paste_a(fr, DEE_SIT, 420, 590 + math.sin(t * 6) * 2)
    win(fr, 'plan', t, 19.8, "REAL · 5-YEAR PLAN", 1250, 430)
    if 21.6 < t < 24.0: paste_a(fr, text_im("again", 'i', 60, (255, 214, 10)), 1000, 760, k(t, 21.6, 0.2))
    if 22.6 < t < 24.0: paste_a(fr, text_im("and again", 'i', 60, (255, 214, 10)), 1400, 760, k(t, 22.6, 0.2))
    for i, (t0, s) in enumerate([(25.5, "5-YEAR PLANS"), (27.1, "the house"), (28.4, "the place")]):
        if t > t0: paste_a(fr, pill(s, bg=(255, 255, 255, 235) if i else RED + (255,), fg=INK if i else (255, 255, 255), size=34), 900 + i * 330, 760, k(t, t0, 0.25))

def sc_tear(fr, t):          # 30.0 - 33.9  ~2 weeks, page torn (real)
    fr.alpha_composite(GRID)
    win(fr, 'tear', t, 30.0, "REAL · THE SAME PLAN", W / 2, 430)
    if t > 31.7: z = k(t, 31.7, 0.2); paste_a(fr, pill("~ 2 WEEKS. THEN NOTHING.", bg=RED + (255,), size=40), W / 2, 790, z, 0.8 + 0.2 * z)

def sc_same(fr, t):          # 33.9 - 39.8  same day
    fr.alpha_composite(BED_DIM)
    paste_a(fr, DEE_PHONE, 520, 660)
    win(fr, 'bed2', t, 34.0, "REAL · SAME NIGHT", 1330, 420)
    for i, (t0, s) in enumerate([(36.3, "Same phone."), (37.4, "Same bed."), (38.3, "Same scroll.")]):
        if t > t0: paste_a(fr, pill(s, bg=(255, 255, 255, 235), fg=INK, size=38), 1010 + i * 320, 770, k(t, t0, 0.2))

def sc_count(fr, t):         # 39.8 - 44.6  plans kept 0
    fr.alpha_composite(GRID)
    put_card(fr, ST_MADE, 640, 500, k(t, 39.9, 0.35))
    if t > 42.4: put_card(fr, ST_KEPT if t > 43.55 else ST_KEPT_Q, 1280, 500, k(t, 42.4, 0.3))

def sc_tired(fr, t):         # 44.6 - 51.9  not lazy, tired -> where do I start (real desk)
    fr.alpha_composite(GRID)
    paste_a(fr, DEE_SHRUG if t < 46.0 else DEE_SAD, 460, 590)
    if t < 47.4:
        im = text_im("lazy", 'x', 120, (150, 150, 160)); d = ImageDraw.Draw(im)
        if t > 45.3: sk = k(t, 45.3, 0.25); d.line([(8, im.height / 2), (8 + (im.width - 16) * sk, im.height / 2)], fill=RED, width=12)
        paste_a(fr, im, 1250, 360, k(t, 44.7, 0.2))
        if t > 46.0: paste_a(fr, text_im("tired.", 'i', 150, (250, 250, 250)), 1250, 540, k(t, 46.0, 0.3))
    else:
        win(fr, 'deskpan', t, 47.4, "REAL · DAY 0 · MY DESK", 1250, 420)
        if t > 49.6: paste_a(fr, text_im("where do I even start?", 'm', 46, (220, 220, 230)), 1250, 760, k(t, 49.6, 0.4))

def sc_scroll(fr, t):        # 51.9 - 57.1  scrolling YouTube on the TV (real)
    fr.alpha_composite(BED_DIM)
    paste_a(fr, DEE_PHONE, 480, 660)
    win(fr, 'tvfeed', t, 52.0, "REAL · DAY 0 · ONE NIGHT", 1300, 430)
    if t > 55.4: paste_a(fr, pill("a title stopped me", bg=(255, 255, 255, 235), fg=INK, size=36), 1300, 790, k(t, 55.4, 0.25))

def sc_title(fr, t):         # 57.1 - 64.2  the title on the TV (3 s glimpse) -> who? what monkey? fine, 2 min
    fr.alpha_composite(BED_DIM if t < 59.6 else GRID)
    if t < 59.6:
        paste_a(fr, DEE_PHONE, 480, 660)
        win(fr, 'tvplay', t, 57.1, "REAL · THE TITLE", 1300, 430, rise=False)
        paste_a(fr, pill("\"How not to be a monkey!\"", bg=(255, 255, 255, 235), fg=INK, size=38), 1300, 790, k(t, 57.2, 0.25))
        return
    paste_a(fr, DEE_THINK, 460, 600)
    for i, (t0, s_) in enumerate([(59.6, "Who is this guy?"), (60.8, "What monkey?")]):
        if t > t0: paste_a(fr, text_im(s_, 'x', 84, (250, 250, 250) if t < 62.0 else (120, 120, 130)), 1250, 300 + i * 140, k(t, t0, 0.25))
    if t > 62.0:
        z = k(t, 62.0, 0.25); paste_a(fr, pill("fine.  2:00", bg=BLUE + (255,), size=56), 1250, 640, z, 0.85 + 0.15 * z)

def sc_world(fr, t):         # 64.2 - 72.8  world changing, AI, digital skills... so what?
    fr.alpha_composite(GRID)
    x0 = 1700 - (t - 64.2) * 420; d = ImageDraw.Draw(fr)
    for i, yr in enumerate(range(2016, 2040)):
        x = x0 + i * 260
        if -100 < x < W + 100: d.text((x, 160), str(yr), font=F('x', 44), fill=(255, 255, 255, 60 if yr != 2026 else 200), anchor='mm')
    paste_a(fr, DEE_CROSS if t > 69.5 else DEE_THINK, 460, 600)
    for i, (t0, s, bg) in enumerate([(64.4, "the world is changing fast", (255, 255, 255, 235)), (67.3, "AI", BLUE + (255,)), (68.3, "digital skills", BLUE + (255,))]):
        if t > t0: paste_a(fr, pill(s, bg=bg, fg=INK if i == 0 else (255, 255, 255), size=44), 1250, 300 + i * 130, k(t, t0, 0.25))
    if t > 69.6: paste_a(fr, text_im("\"I know this stuff.\"", 'i', 64, (220, 220, 230)), 1250, 720, k(t, 69.6, 0.3))
    if t > 71.8: z = k(t, 71.8, 0.2); paste_a(fr, text_im("so what?", 'x', 80, (255, 214, 10)), 1250, 830, z, 0.8 + 0.2 * z)

def sc_watch(fr, t):         # 72.8 - 79.9  he said something I wasn't ready for (real, from behind)
    fr.alpha_composite(GRID)
    win(fr, 'watch', t, 72.9, "REAL · DAY 0 · WATCHING", W / 2, 400)
    if t > 75.5:
        a = k(t, 75.5, 0.35); c = card(1100, 120, (252, 251, 247), 26); d = ImageDraw.Draw(c)
        d.text((550, 60), "Long-term plans fail... nothing connects them to TODAY.", font=F('b', 38), fill=INK, anchor='mm')
        put_card(fr, c, W / 2, 790, a)

def sc_short(fr, t):         # 79.9 - 87.6  short plan -> study card -> he's talking about me
    fr.alpha_composite(GRID)
    if t < 84.7:
        steps = [(79.9, "GOAL", (40, 40, 44)), (80.9, "SHORT PLAN", BLUE), (82.1, "THIS WEEK", BLUE), (83.7, "TODAY", GREEN)]
        for i, (t0, s, col) in enumerate(steps):
            if t > t0:
                paste_a(fr, pill(s, bg=col + (255,), size=40), 360 + i * 400, 330, k(t, t0, 0.25))
                if i: paste_a(fr, text_im("→", 'b', 60, (200, 200, 210)), 360 + i * 400 - 200, 330, k(t, t0, 0.25))
        if t > 81.0: put_card(fr, SRC_G, W / 2, 640, k(t, 81.0, 0.4))
    else:
        put_card(fr, SRC_G, W / 2, 640, 1 - k(t, 84.7, 0.3))
        paste_a(fr, DEE_SHOCK, W / 2, 520, k(t, 84.9, 0.3), 1.0 + 0.35 * k(t, 84.9, 1.2))   # QA: punch-in, frame was empty
        if t > 85.9: paste_a(fr, text_im("he's talking about me.", 'i', 84, (250, 250, 250)), W / 2, 880, k(t, 85.9, 0.3))

def sc_walls(fr, t):         # 87.6 - 95.8  two walls
    fr.alpha_composite(GRID)
    for x, wl, t0 in ((640, WALL_R, 92.0), (1280, WALL_J, 94.5)):
        if t < t0 + 0.35: put_card(fr, WALL_Q, x, 470, 0.55 * k(t, 88.6, 0.4))   # hidden walls first
        if t > t0: put_card(fr, wl, x, 470, k(t, t0, 0.35))
    paste_a(fr, DEE_SCARED, W / 2, 600, 1.0, 0.8)
    if t < 90.3: paste_a(fr, text_im("the part that hit hardest", 'i', 72, (235, 235, 240)), W / 2, 120, k(t, 88.0, 0.3))

def sc_judged(fr, t):        # 95.8 - 107.3  100% sure / people would see it (real, outside)
    fr.alpha_composite(STREET if t > 101.3 else GRID)
    if t < 101.3:
        win(fr, 'feet', t, 95.9, "REAL · OUTSIDE", 1250, 420)
        paste_a(fr, DEE_WALK[int(t * 2.5) % 2], 420, 600)
        if t > 99.3: z = k(t, 99.3, 0.2); paste_a(fr, pill("only if 100% sure", bg=RED + (255,), size=38), 1250, 780, z, 0.8 + 0.2 * z)
    else:
        win(fr, 'street', t, 101.3, "REAL · PEOPLE WOULD SEE", 1250, 420)
        paste_a(fr, DEE_SCARED, 420, 600)
        if t > 104.6: paste_a(fr, pill("the guy who failed", bg=(255, 255, 255, 235), fg=INK, size=36), 1250, 780, k(t, 104.6, 0.25))

def sc_spot(fr, t):          # 107.3 - 112.8  100% doesn't exist + spotlight study
    fr.alpha_composite(GRID)
    im = text_im("100%", 'x', 170, (250, 250, 250)); d = ImageDraw.Draw(im)
    if t > 108.6: sk = k(t, 108.6, 0.3); d.line([(10, im.height / 2), (10 + (im.width - 20) * sk, im.height / 2)], fill=RED, width=16)
    paste_a(fr, im, W / 2, 230, k(t, 107.4, 0.3))
    if t > 110.9: paste_a(fr, text_im("only lives in your head", 'i', 50, (220, 220, 230)), W / 2, 380, k(t, 110.9, 0.3))
    put_card(fr, SRC_S, W / 2, 700, k(t, 107.9, 0.4))

def sc_move(fr, t):          # 112.8 - 118.3  failing while you move > standing still
    fr.alpha_composite(GRID)
    a = k(t, 113.0, 0.4)
    paste_a(fr, DEE_WALK[int(t * 2.5) % 2], 620 + 40 * math.sin(t), 560, a)
    paste_a(fr, DEE_SAD, 1300, 560, k(t, 115.8, 0.4))
    paste_a(fr, pill("failing while you move", bg=GREEN + (255,), size=36), 620, 880, k(t, 113.5, 0.3))
    paste_a(fr, pill("standing still", bg=(80, 80, 90, 255), size=36), 1300, 880, k(t, 116.6, 0.3))
    if t > 115.0: paste_a(fr, text_im(">", 'x', 120, (255, 214, 10)), 960, 560, k(t, 115.0, 0.3))

def sc_quit(fr, t):          # 118.3 - 124.9  failed a lot, quit every one (real)
    fr.alpha_composite(DESK_DIM)
    win(fr, 'quit', t, 118.4, "REAL · THINGS I QUIT", 1250, 420)
    paste_a(fr, DEE_FACEP, 420, 600)
    if t > 122.2: paste_a(fr, pill("but I kept the lessons", bg=(255, 255, 255, 235), fg=INK, size=36), 1250, 790, k(t, 122.2, 0.25))

def sc_lesson(fr, t):        # 124.9 - 128.7  the lesson you keep
    fr.alpha_composite(GRID)
    paste_a(fr, text_im("a failure is worth...", 'i', 70, (200, 200, 210)), W / 2, 380, k(t, 125.0, 0.4))
    if t > 127.2: z = k(t, 127.2, 0.3); paste_a(fr, text_im("the lesson you keep.", 'x', 96, (250, 250, 250)), W / 2, 540, z, 0.9 + 0.1 * z)

def sc_perfect(fr, t):       # 128.7 - 137.7  my favorite excuse: perfectionist (Dee, then real typing)
    fr.alpha_composite(GRID if t < 133.9 else DESK)
    if t < 133.9:
        paste_a(fr, DEE_POINT, 600, 600)
        paste_a(fr, text_im("my favorite excuse:", 'i', 60, (200, 200, 210)), 1250, 360, k(t, 128.9, 0.3))
        if t > 132.3: z = k(t, 132.3, 0.25); paste_a(fr, pill("I'M A PERFECTIONIST", bg=GOLD + (255,), fg=INK, size=48), 1250, 500, z, 0.8 + 0.2 * z)
    else:
        paste_a(fr, DEE_SITT, 420, 590)
        win(fr, 'type', t, 134.0, "REAL · TYPE... DELETE", 1250, 420)
        if t > 135.8: paste_a(fr, pill("perfect from day one", bg=(255, 255, 255, 235), fg=INK, size=36), 1250, 790, k(t, 135.8, 0.25))

def sc_never(fr, t):         # 137.7 - 140.8  never started (real: cursor on upload, no click)
    fr.alpha_composite(DESK_DIM)
    win(fr, 'publish', t, 137.8, "REAL · NEVER PRESSED", W / 2, 420)
    if t > 139.0: paste_a(fr, pill("I never started.", bg=RED + (255,), size=40), W / 2, 790, k(t, 139.0, 0.25))

def sc_neg(fr, t):           # 140.8 - 148.1  negative perfectionism + study
    fr.alpha_composite(GRID)
    paste_a(fr, pill("NEGATIVE PERFECTIONISM", bg=RED + (255,), size=44), W / 2, 200, k(t, 140.9, 0.3))
    if t > 143.5:
        paste_a(fr, text_im("\"perfect\"  =  \"not yet\"", 'x', 64, (250, 250, 250)), W / 2, 330, k(t, 143.5, 0.3))
    put_card(fr, SRC_P, W / 2, 660, k(t, 141.6, 0.4))

def sc_moment(fr, t):        # 148.1 - 153.8  waiting for the perfect moment / internet hands out chances
    fr.alpha_composite(GRID)
    paste_a(fr, DEE_SAD, 520, 600)
    paste_a(fr, pill("waiting for the perfect moment...", bg=(80, 80, 90, 255), size=34), 520, 250, k(t, 148.3, 0.3))
    if t > 150.2:
        for i in range(6):
            t0 = 150.4 + i * 0.45
            if t > t0: paste_a(fr, pill(["post", "learn", "build", "start", "share", "try"][i], bg=GREEN + (255,), size=34), 1150 + (i % 3) * 230, 380 + (i // 3) * 140 - 30 * k(t, t0, 0.4), k(t, t0, 0.3))
        paste_a(fr, text_im("chances, every single day", 'i', 46, (220, 220, 230)), 1380, 720, k(t, 151.0, 0.3))

def sc_sat(fr, t):           # 153.8 - 159.3  the video ended, I sat there (real, dark)
    fr.alpha_composite(BED_DIM)
    win(fr, 'dark', t, 153.9, "REAL · DAY 0 · AFTER THE VIDEO", W / 2, 420)
    if t > 157.5: paste_a(fr, text_im("then I remembered something.", 'i', 50, (220, 220, 230)), W / 2, 790, k(t, 157.5, 0.3))

def sc_channel(fr, t):       # 159.3 - 169.0  my old channel (real screen) -> old video (3.5 s)
    fr.alpha_composite(DESK)
    paste_a(fr, DEE_SITT, 400, 590)
    if t < 164.8:
        win(fr, 'channel', t, 159.4, "REAL · MY OLD CHANNEL", 1250, 420)
        if t > 162.4: paste_a(fr, pill("a few animations about discipline", bg=(255, 255, 255, 235), fg=INK, size=32), 1250, 790, k(t, 162.4, 0.25))
    else:
        win(fr, 'oldvid', t, 164.8, "REAL · WATCHED THEM AGAIN", 1250, 420, rise=False)
        if t > 167.3: paste_a(fr, pill("something clicked", bg=GOLD + (255,), fg=INK, size=36), 1250, 790, k(t, 167.3, 0.25))

def sc_whynot(fr, t):        # 169.0 - 170.5  why not this?
    fr.alpha_composite(GRID)
    z = k(t, 169.05, 0.25); paste_a(fr, text_im("Why not this?", 'x', 150, (250, 250, 250)), W / 2, 470, z, 0.85 + 0.15 * z)

def sc_ai(fr, t):            # 170.5 - 177.9  heavy software -> AI (real: typing to the AI)
    fr.alpha_composite(DESK)
    paste_a(fr, DEE_SITT, 420, 590)
    if t < 174.8:
        c = card(760, 300, (40, 42, 50)); d = ImageDraw.Draw(c)
        d.text((380, 90), "heavy software", font=F('x', 56), fill=(240, 240, 245), anchor='mm')
        d.text((380, 190), "+ months of learning", font=F('s', 40), fill=(170, 170, 180), anchor='mm')
        put_card(fr, c, 1250, 420, k(t, 170.6, 0.35))
    else:
        win(fr, 'ai', t, 174.8, "REAL · AI DOES THE HARD PART", 1250, 420)
        if t > 176.8: paste_a(fr, pill("the hard part is gone", bg=GREEN + (255,), size=36), 1250, 790, k(t, 176.8, 0.25))

def sc_window(fr, t):        # 177.9 - 188.9  no 5-year plan, short window, impatient
    fr.alpha_composite(GRID)
    im = text_im("5-YEAR PLAN", 'x', 110, (150, 150, 160)); d = ImageDraw.Draw(im)
    if t > 179.6: sk = k(t, 179.6, 0.3); d.line([(10, im.height / 2), (10 + (im.width - 20) * sk, im.height / 2)], fill=RED, width=14)
    paste_a(fr, im, 1250, 280, k(t, 178.0, 0.3))
    if t > 181.0: z = k(t, 181.0, 0.3); paste_a(fr, pill("TEST IT IN A SHORT WINDOW", bg=BLUE + (255,), size=46), 1250, 460, z, 0.85 + 0.15 * z)
    paste_a(fr, DEE_DET if t > 187.5 else DEE_CROSS, 460, 600)
    if 181.4 < t < 184.5:
        u = ui.ease((t - 181.6) / 2.2); n = int(round(1825 - (1825 - 66) * u))
        paste_a(fr, text_im(f"{n:,} days", 'x', 120, (250, 250, 250) if n > 66 else GREEN), 1250, 640, k(t, 181.4, 0.25))
    if t > 184.5: paste_a(fr, pill("I'm impatient. I want results fast.", bg=(255, 255, 255, 235), fg=INK, size=32), 1250, 620, k(t, 184.5, 0.25))
    if t > 187.5: paste_a(fr, text_im("that fits me.", 'i', 56, (255, 214, 10)), 1250, 740, k(t, 187.5, 0.25))

def sc_rule(fr, t):          # 188.9 - 198.5  2 months, 1 rule (real: phone into drawer, 90-min timer)
    fr.alpha_composite(DESK)
    if t < 193.9:
        win(fr, 'drawer', t, 189.0, "REAL · DAY 1 · PHONE AWAY", 1250, 420)
        for i, (t0, s, bg) in enumerate([(189.0, "2 MONTHS", (255, 255, 255, 235)), (190.1, "1 RULE", RED + (255,))]):
            if t > t0: paste_a(fr, pill(s, bg=bg, fg=INK if i == 0 else (255, 255, 255), size=44), 380, 330 + i * 140, k(t, t0, 0.25))
        if t > 191.2: paste_a(fr, text_im("no excuse left", 'i', 46, (220, 220, 230)), 1250, 790, k(t, 191.2, 0.3))
    else:
        win(fr, 'timer', t, 193.9, "REAL · DAY 1 · 1:30:00", 1250, 420, rise=False)
        rule = [(193.9, "90 MIN / DAY", BLUE), (195.3, "FULL FOCUS", (40, 40, 44)), (196.5, "CONTENT ONLY", (40, 40, 44))]
        for i, (t0, s, col) in enumerate(rule):
            if t > t0: paste_a(fr, pill(s, bg=col + (255,), size=40), 380, 300 + i * 130, k(t, t0, 0.25))

def sc_system(fr, t):        # 198.5 - 212.2  one problem, one new piece -> a system (+ Atomic Habits)
    fr.alpha_composite(GRID)
    put_card(fr, system_card2(t), W / 2, 450, k(t, 198.6, 0.4))
    steps = [(200.0, "real life breaks it", RED), (202.3, "fix it", GOLD), (204.3, "add a piece", BLUE)]
    for i, (t0, s_, col) in enumerate(steps):
        if t > t0: paste_a(fr, pill(s_, bg=col + (255,), fg=INK if col == GOLD else (255, 255, 255), size=34), W / 2 - 400 + i * 400, 830, k(t, t0, 0.25))
    if t > 211.0: z = k(t, 211.0, 0.25); paste_a(fr, pill("A SYSTEM", bg=GREEN + (255,), size=48), W / 2, 150, z, 0.85 + 0.15 * z)

def sc_monkey(fr, t):        # 212.2 - 223.2  the monkey = the normal person; that was me; today I stop
    fr.alpha_composite(GRID if t < 215.6 else BED_DIM)
    if t < 215.6:
        paste_a(fr, text_im("the monkey?", 'x', 120, (250, 250, 250)), W / 2, 330, k(t, 212.4, 0.3))
        if t > 214.0: paste_a(fr, text_im("= the same day, on repeat", 'i', 64, (220, 220, 230)), W / 2, 480, k(t, 214.0, 0.3))
    elif t < 219.8:
        win(fr, 'bed', t, 215.6, "REAL · SAME DAY, FOREVER", 1300, 420)
        paste_a(fr, DEE_PHONE, 480, 660)
        for i, (t0, s) in enumerate([(215.8, "same day"), (216.85, "same habits"), (218.85, "forever")]):
            if t > t0: paste_a(fr, pill(s, bg=(255, 255, 255, 235), fg=INK, size=34), 1010 + i * 300, 790, k(t, t0, 0.2))
    else:
        fr.alpha_composite(DESK)
        win(fr, 'work', t, 219.8, "REAL · DAY 1 · I SIT DOWN", 1300, 420)
        paste_a(fr, DEE_SIT, 420, 590)
        if t > 220.9: paste_a(fr, pill("today I stop being one", bg=GREEN + (255,), size=36), 1300, 790, k(t, 220.9, 0.25))

def sc_66(fr, t):            # 223.2 - 230.2  why 66 (Lally)
    fr.alpha_composite(GRID)
    z = k(t, 223.3, 0.3); paste_a(fr, text_im("66", 'x', 260, (250, 250, 250)), W / 2, 300, z, 0.85 + 0.15 * z)
    put_card(fr, SRC_L, W / 2, 720, k(t, 225.0, 0.4))

def sc_day1(fr, t):          # 230.2 - 240.0  every day, good + bad; Day 1 started Sun 13 Dec (real)
    fr.alpha_composite(DESK)
    if t < 234.4:
        win(fr, 'day1', t, 230.3, "REAL · DAY 1 · 13 DEC", 1250, 420)
        paste_a(fr, DEE_SIT, 420, 590)
        for i, (t0, s, bg) in enumerate([(232.0, "the good days", GREEN + (255,)), (233.2, "the bad ones", RED + (255,))]):
            if t > t0: paste_a(fr, pill(s, bg=bg, size=34), 1080 + i * 340, 790, k(t, t0, 0.2))
    else:
        win(fr, 'countdn', t, 234.4, "REAL · DAY 1 · 90 MIN DONE", 1250, 420, rise=False)
        paste_a(fr, DEE_DET, 420, 600)
        if t > 235.0: paste_a(fr, pill("1:30:00  →  0:00  ✓", bg=GREEN + (255,), size=40), 1250, 600, k(t, 235.0, 0.3))
        if t > 237.4: paste_a(fr, pill("NEXT: DAYS 1-3", bg=(255, 255, 255, 235), fg=INK, size=38), 1250, 790, k(t, 237.4, 0.25))

def sc_ask(fr, t):           # 240.0 - end  do you think I make it?
    fr.alpha_composite(GRID)
    paste_a(fr, text_im("Do I make it to 66?", 'x', 110, (250, 250, 250)), W / 2, 360, k(t, 240.1, 0.3))
    if t > 242.2: paste_a(fr, pill("YES", bg=GREEN + (255,), size=60), W / 2 - 200, 580, k(t, 242.2, 0.25))
    if t > 243.0: paste_a(fr, pill("NO", bg=RED + (255,), size=60), W / 2 + 200, 580, k(t, 243.0, 0.25))
    if t > 243.6: paste_a(fr, text_im("comment below", 'i', 46, (200, 200, 210)), W / 2, 720, k(t, 243.6, 0.3))

def sc_end(fr, tn):          # new clock: END0 - TOTAL. User 14 Dec: ONLY an empty page with the channel logo in the centre;
    # he places the end-screen cards himself in YouTube Studio (no boxes, no text, no meter, no character)
    fr.alpha_composite(GRID)
    paste_a(fr, ui.avatar(360), W / 2, H / 2, k(tn, END0, 0.6))

SCENES = [(0, sc_open), (7.0, sc_video), (11.4, sc_day0), (19.5, sc_plan), (30.0, sc_tear), (33.9, sc_same), (39.8, sc_count),
          (44.6, sc_tired), (51.9, sc_scroll), (57.1, sc_title), (64.2, sc_world), (72.8, sc_watch), (79.9, sc_short),
          (87.6, sc_walls), (95.8, sc_judged), (107.3, sc_spot), (112.8, sc_move), (118.3, sc_quit), (124.9, sc_lesson),
          (128.7, sc_perfect), (137.7, sc_never), (140.8, sc_neg), (148.1, sc_moment), (153.8, sc_sat), (159.3, sc_channel),
          (169.0, sc_whynot), (170.5, sc_ai), (177.9, sc_window), (188.9, sc_rule), (198.5, sc_system), (212.2, sc_monkey),
          (223.2, sc_66), (230.2, sc_day1), (240.0, sc_ask)]
CUTS = [s for s, _ in SCENES[1:]]
PUNCH = [43.55, 108.6, 169.05, 211.0]     # 1 key moment per chapter at most (zero, 100% struck, why not this, it's a system)

def frame(tn):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if tn >= END0:
        sc_end(fr, tn)
        return fr.convert('RGB')
    t = t_old(tn)
    i = max(j for j, (s, _) in enumerate(SCENES) if t >= s); s0, fn = SCENES[i]; fn(fr, t)
    s1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else OLD_END
    fr = ui.ken_burns(fr, t - s0, s1 - s0, 1.0, 1.03)                          # slow push: no frame is ever fully still
    meter(fr, 1 if t >= 234.4 else 0)
    chapter_tag(fr, t)
    ui.karaoke(fr, tn, WORDS, True, y=985, size=44, maxw=7)
    lt = t - s0
    if i > 0 and lt < 0.25: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.6 * (1 - lt / 0.25))   # soft dip cut
    for p_ in PUNCH:
        if p_ - 0.05 <= t < p_ + 0.6: fr = ui.punch_zoom(fr, t, p_, amt=0.05, d=0.35)
    if t > OLD_END - 0.6: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, (t - (OLD_END - 0.6)) / 0.6) * 0.6)
    return fr.convert('RGB')

# ---------- calm score: soft pad + low piano + small hits on cuts ----------
def sfx_track(path):
    # user 14 Dec: "the whole video has no SFX" -> own track (mix.sh 6th arg, never ducked): whoosh on every transition,
    # pop on every pop-in, impact on the 4 punch moments, riser before reveals, soft chime when the logo appears
    SR = 44100; N = int(TOTAL * SR); fx = np.zeros(N); rng = np.random.default_rng(7)
    def add(t0, sig, g):
        i = int(t0 * SR)
        if 0 <= i < N: j = min(N, i + len(sig)); fx[i:j] += sig[:j - i] * g
    def env(n, rel): e = np.exp(-np.arange(n) / (SR * rel)); a_ = min(n, 100); e[:a_] *= np.linspace(0, 1, a_); return e
    def sine(f, d): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x)
    def whoosh(d=0.4):
        n = int(d * SR); w = rng.uniform(-1, 1, n) * np.sin(np.linspace(0, np.pi, n)) ** 2
        return np.convolve(w, np.ones(14) / 14, 'same') + 0.25 * sine(140, d) * np.sin(np.linspace(0, np.pi, n)) ** 2
    def kick():
        n = int(0.4 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * (45 + 110 * np.exp(-x * 30)) * x) * np.exp(-x * 7)
    import re
    for c in CUTS: add(t_new(c) - 0.2, whoosh(), 0.55)
    src = open(os.path.abspath(__file__)).read().split('SCENES = [')[0]
    pops = sorted({round(float(x), 2) for x in re.findall(r"k\(t, (\d{1,3}\.\d+)", src)}); last = -9
    for p_ in pops:
        if p_ - last < 0.3 or any(abs(p_ - c) < 0.25 for c in CUTS): continue
        last = p_; add(t_new(p_), sine(1300, 0.06) * env(int(0.06 * SR), 0.015), 0.5); add(t_new(p_), rng.uniform(-1, 1, 400) * env(400, 0.002), 0.25)
    for p_ in PUNCH:
        add(t_new(p_), kick(), 1.0); add(t_new(p_), rng.uniform(-1, 1, int(0.5 * SR)) * env(int(0.5 * SR), 0.12), 0.18)
    for r_ in (10.4, 210.0):   # riser 1 s before DAY 0 and "a system"
        n = int(SR); x = np.arange(n) / SR
        add(t_new(r_), (np.convolve(rng.uniform(-1, 1, n), np.ones(6) / 6, 'same') + 0.4 * np.sin(2 * np.pi * (200 + 900 * x ** 2) * x)) * x ** 2, 0.3)
    add(END0 + 0.1, (sine(1047, 1.2) + 0.5 * sine(1568, 1.2)) * env(int(1.2 * SR), 0.35), 0.18)
    import wave
    a = (np.clip(np.tanh(fx * 1.1) * 0.9, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

def score(path):
    SR = 44100; N = int(TOTAL * SR); out = np.zeros(N); tt = np.arange(N) / SR
    mf = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G, 4 s each
    for b in range(int(TOTAL / 4) + 1):
        i0, i1 = int(b * 4 * SR), min(N, int((b + 1) * 4 * SR) + SR // 2)
        if i0 >= N: break
        seg = tt[i0:i1] - b * 4; e = np.minimum(1, seg / 1.2) * np.exp(-np.maximum(0, seg - 3.6) * 3)
        lift = 1.25 if b * 4 >= 177.9 else 1.0      # CH6: a little brighter
        for m in prog[b % 4]:
            f = mf(m - 12); out[i0:i1] += 0.05 * e * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2.003 * f * seg))
        f = mf(prog[b % 4][0] + 12); pe = np.exp(-seg * 2.5); out[i0:i1] += 0.06 * lift * pe * np.sin(2 * np.pi * f * seg)
        if b * 4 >= 177.9:
            f = mf(prog[b % 4][2] + 24); out[i0 + SR * 2:i1] += 0.025 * np.exp(-(seg[SR * 2:] - 2) * 3) * np.sin(2 * np.pi * f * (seg[SR * 2:] - 2))
    out *= np.minimum(1, tt / 2) * np.minimum(1, np.maximum(0, TOTAL - tt) / 2.5)
    out = np.convolve(out, np.ones(6) / 6, 'same')
    import wave
    a = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); mode = sys.argv[2] if len(sys.argv) > 2 else 'chunk'
    if mode == 'stills':
        ts = [t_new(s + 2.2) for s, _ in SCENES] + [END0 + 3] + [p + 0.1 for p in PUNCH] + [48.5, 101.0, 104.0, 135.5, 166.0, 175.5, 195.5, 217.0, 221.5, 236.0]
        ts += [t_new(x) for x in (12.5, 15.0, 16.8, 18.5, 58.0, 61.0, 63.0, 66.0, 182.5, 183.5, 200.5, 203.0, 205.0, 209.0, 211.5, 214.5, 236.0)]
        for t in sorted(ts): frame(t).save(f'{out}/s_{t:06.1f}.png')
        sys.exit()
    if mode == 'chunk':
        I, N = int(sys.argv[3]), int(sys.argv[4]); n = int(TOTAL * FPS); a, b = n * I // N, n * (I + 1) // N
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                              f'{out}/part_{I}.mp4'], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(frame(i / FPS).tobytes())
            if (i - a) % 300 == 0: print(f'part {I}: {i - a}/{b - a}', flush=True)
        p.stdin.close(); p.wait(); print('part done', I); sys.exit()
    if mode == 'final':
        parts = sorted(f for f in os.listdir(out) if f.startswith('part_'))
        open(f'{out}/parts.txt', 'w').write(''.join(f"file '{out}/{f}'\n" for f in parts))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{out}/parts.txt', '-c', 'copy', f'{out}/v.mp4'], check=True)
        score(f'{out}/bg.wav'); sfx_track(f'{out}/sfx.wav')
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run(['bash', os.path.join(here, 'mix.sh'), f'{out}/v.mp4', VOICE, f'{out}/bg.wav', f'{out}/ep0.mp4', str(TOTAL), f'{out}/sfx.wav'], cwd=out, check=True,
                       env=dict(os.environ, BGVOL='3.2'))   # user 14 Dec: 1.8 still too quiet -> 3.2 (+5 dB)
        print('done', f'{out}/ep0.mp4')
