"""EPKIT - one YAML file per long video / 66-day episode (16:9). Same idea as reelkit for Shorts:
a new episode = a new `episodes/<name>.yaml`, never a new Python file (token saving, user 15 Dec).
Guide + every element: `references/epkit.md`. Full example: `episodes/ep0.yaml` (EP0 ported from ep0_full.py).

usage (from scripts/):  EP_CLIPS=/path/to/raw/clips python3 epkit.py ../episodes/<name>.yaml CMD [args]
  check            -> validate the spec (missing clips / cards / poses), print scene list + length
  stills WORK      -> ONE contact sheet WORK/<name>_sheet.jpg (one frame per scene) - the only image to look at
  still WORK T     -> one frame at time T (WORK/still_T.png), to check one fixed scene
  chunk WORK I N   -> render part I of N
  final WORK       -> join parts, upscale to 2560x1440, score + SFX + mix -> WORK/<name>.mp4
  render WORK [N]  -> chunks in parallel (default 4) + final
Times in the spec: a number = seconds on the voice clock; "word", "word#2", "word+0.3" = that word in the words json
(searched from the scene start)."""
import sys, os, re, json, math, subprocess, wave
from collections import OrderedDict
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter
import ui, cast5

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30
ui.W, ui.H = W, H
F = ui.font
INK = (20, 20, 24); GOLD = (255, 196, 60)
COL = {'ink': INK, 'white': (250, 250, 250), 'cream': (240, 236, 226), 'blue': ui.BLUE, 'red': ui.RED, 'green': ui.GREEN,
       'gold': GOLD, 'yellow': (255, 214, 10), 'gray': (150, 150, 160), 'light': (220, 220, 230), 'soft': (200, 200, 210),
       'dim': (120, 120, 130), 'dark': (40, 40, 44), 'slate': (80, 80, 90)}
# pill styles: name -> (bg rgba, fg)
PILL = {'white': ((255, 255, 255, 235), INK), 'blue': (ui.BLUE + (255,), None), 'red': (ui.RED + (255,), None),
        'green': (ui.GREEN + (255,), None), 'gold': (GOLD + (255,), INK), 'dark': ((40, 40, 44, 255), None),
        'slate': ((80, 80, 90, 255), None), 'glass': ((255, 255, 255, 34), None)}
GW, GH = 900, 506          # glass window size (~42% of the frame width)

def col(c, default=(250, 250, 250)):
    if c is None: return default
    if isinstance(c, str): return COL[c]
    return tuple(c)

# ---------- captions: the EP0 critic fixes (14 Dec), default for every long ----------
_disp = ui.disp
def _disp_long(w, prev=None):   # "first" / "every one" stay words, numbers stay digits
    if w.rstrip('.,:?!;').lower() in ('first', 'second', 'third'): return w.replace('.', '')
    if w.rstrip('.,:?!;').lower() == 'one' and prev and prev.rstrip('.,:?!;').lower() in ('favorite', 'every', 'each', 'being'):
        return w.replace('.', '')
    return _disp(w, prev)
ui.disp = _disp_long
def _phrases_long(words, maxw=6):   # a phrase never carries a word over a sentence end, and fits ONE line (<= 38 chars)
    out, sent = [], []
    def flush(sent):
        n = len(sent); k_ = max(1, -(-n // maxw))
        while True:
            size = -(-n // k_); ch = [sent[i:i + size] for i in range(0, n, size)]
            if size == 1 or all(len(' '.join(w for w, _ in c)) <= 38 for c in ch): break
            k_ += 1
        out.extend(ch)
    for w, t in words:
        sent.append((w, t))
        if w.endswith(('.', '?', '!')) and not w.endswith('...'): flush(sent); sent = []
    if sent: flush(sent)
    return out
ui.phrases = _phrases_long

# ---------- drawing helpers ----------
def k(t, t0, d=0.4): return ui.ease((t - t0) / d)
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
    d.text((x, h / 2), s, font=f, fill=fg or (255, 255, 255), anchor='lm'); return im

def shadow_of(im, blur=24, a=110, off=14):
    s = Image.new('RGBA', (im.width + 120, im.height + 120), (0, 0, 0, 0))
    m = im.split()[3].point(lambda v: int(v * a / 255))
    blk = Image.new('RGBA', im.size, (0, 0, 0, 255)); blk.putalpha(m)
    s.alpha_composite(blk, (60, 60 + off)); return s.filter(ImageFilter.GaussianBlur(blur))

def card(w, h, fill=(252, 251, 247), r=36):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); rr(ImageDraw.Draw(im), (0, 0, w - 1, h - 1), r, fill=fill); return im

def put_card(fr, im, cx, cy, a=1.0, sc=1.0):
    paste_a(fr, shadow_of(im), cx, cy, a * 0.9, sc); paste_a(fr, im, cx, cy, a, sc)

_spr = {}
def spr(spec, h):
    key = (spec, h)
    if key not in _spr:
        who, pose, mood = 'dee', spec, 'idle'
        if '/' in spec: pose, mood = spec.split('/', 1)
        if ':' in pose: who, pose = pose.split(':', 1)
        im = cast5.figure(who, pose, mood); im = im.crop(im.getbbox())
        _spr[key] = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return _spr[key]

# ---------- rooms (backgrounds) ----------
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

_bg = {}
def background(name):
    if name not in _bg:
        _bg[name] = {'grid': lambda: ui.background('dark').copy(), 'bed': bedroom, 'bed_dim': lambda: bedroom(0.65),
                     'desk': desk_room, 'desk_dim': lambda: desk_room(0.45), 'street': street,
                     'black': lambda: Image.new('RGBA', (W, H), (0, 0, 0, 255))}[name]()
    return _bg[name]

# ---------- cards (named in the spec's `cards:`, reused by any scene) ----------
def c_source(tag='STUDY', title='', lines=(), cite='', w=1400):
    f = F('m', 42); h = 170 + 58 * len(lines) + 100
    c = card(w, h); d = ImageDraw.Draw(c)
    rr(d, (44, 40, 44 + F('s', 24).getlength(tag) + 40, 84), 22, fill=ui.BLUE if tag == 'STUDY' else (40, 40, 44))
    d.text((64, 62), tag, font=F('s', 24), fill=(255, 255, 255), anchor='lm')
    d.text((44, 140), title, font=F('x', 56), fill=INK, anchor='lm')
    for i, s in enumerate(lines): d.text((44, 215 + 58 * i), s, font=f, fill=(60, 60, 66), anchor='lm')
    d.text((44, h - 52), cite, font=F('r', 30), fill=(140, 136, 126), anchor='lm')
    return c

def c_stat(label='', value='', color='dark'):
    c = card(560, 330); d = ImageDraw.Draw(c)
    d.text((280, 70), label, font=F('s', 34), fill=(130, 126, 116), anchor='mm')
    d.text((280, 200), value, font=F('x', 150 if len(value) < 4 else 76), fill=col(color), anchor='mm'); return c

def c_wall(label=''):
    c = card(420, 560, (70, 74, 90), 18); d = ImageDraw.Draw(c)
    for r in range(0, 560, 70):
        d.line([(0, r), (420, r)], fill=(54, 57, 70), width=5)
        for x in range(0 if (r // 70) % 2 else 70, 420, 140): d.line([(x, r), (x, r + 70)], fill=(54, 57, 70), width=5)
    rr(d, (30, 230, 390, 330), 20, fill=(250, 250, 250))
    for i, s in enumerate(label.split('\n')): d.text((210, 262 + 40 * i), s, font=F('x', 34), fill=INK, anchor='mm')
    return c

def c_banner(text='', w=1100, h=120, size=38):    # light card with one bold line (a quote from the source video, etc.)
    c = card(w, h, (252, 251, 247), 26); ImageDraw.Draw(c).text((w / 2, h / 2), text, font=F('b', size), fill=INK, anchor='mm'); return c

def c_panel(title='', sub='', w=760, h=300):      # dark card: big line + grey second line
    c = card(w, h, (40, 42, 50)); d = ImageDraw.Draw(c)
    d.text((w / 2, h * 0.3), title, font=F('x', 56), fill=(240, 240, 245), anchor='mm')
    if sub: d.text((w / 2, h * 0.63), sub, font=F('s', 40), fill=(170, 170, 180), anchor='mm')
    return c

CARD_TYPES = {'source': c_source, 'stat': c_stat, 'wall': c_wall, 'banner': c_banner, 'panel': c_panel}

def system_card(t, lit=1, check_at=None, new=None, wave_at=None, total=8):
    """MY SYSTEM card (the growing card of the series). lit = pieces already earned. new = {break, fix, add}: the next
    piece goes REAL LIFE (red) -> FIX (gold) -> +1 NEW PIECE (blue). wave_at = the empty slots light up one by one."""
    c = card(1100, 560, (24, 25, 30)); d = ImageDraw.Draw(c)
    d.text((50, 70), "MY SYSTEM", font=F('x', 52), fill=(250, 250, 250), anchor='lm')
    d.text((1050, 70), "DAY 66", font=F('s', 30), fill=(140, 140, 150), anchor='rm')
    for i in range(total):
        x, y = 50 + (i % 4) * 255, 150 + (i // 4) * 190; box = (x, y, x + 235, y + 170); cx_, cy_ = x + 117, y + 85
        if i < lit:
            rr(d, box, 22, fill=ui.BLUE); d.text((cx_, y + 62), "90 MIN" if i == 0 else f"PIECE {i + 1}", font=F('x', 40), fill=(255, 255, 255), anchor='mm')
            d.text((cx_, y + 112), "FOCUS" if i == 0 else "", font=F('s', 28), fill=(220, 230, 255), anchor='mm')
            if i == lit - 1 and check_at is not None and t > check_at: d.ellipse((x + 190, y + 10, x + 225, y + 45), fill=ui.GREEN)
        elif i == lit and new and t > new['break']:
            if t < new['fix']: rr(d, box, 22, outline=ui.RED, width=6, fill=(60, 30, 32)); d.text((cx_, cy_ - 14), "!", font=F('x', 70), fill=ui.RED, anchor='mm'); d.text((cx_, y + 140), "REAL LIFE", font=F('s', 24), fill=(240, 170, 170), anchor='mm')
            elif t < new['add']: rr(d, box, 22, outline=GOLD, width=6, fill=(60, 52, 30)); d.text((cx_, cy_), "FIX", font=F('x', 52), fill=GOLD, anchor='mm')
            else: rr(d, box, 22, fill=ui.BLUE); d.text((cx_, cy_ - 12), "+1", font=F('x', 56), fill=(255, 255, 255), anchor='mm'); d.text((cx_, y + 135), "NEW PIECE", font=F('s', 24), fill=(220, 230, 255), anchor='mm')
        else:
            j = i - lit - (1 if new else 0)
            on = wave_at is not None and t > wave_at + j * 0.45
            g = 52; rr(d, box, 22, outline=(ui.BLUE if on else (g + 20, g + 20, g + 30)), width=4, fill=((40, 56, 100) if on else (g, g, g + 8)))
            d.text((cx_, cy_), "?", font=F('x', 60), fill=((200, 215, 255) if on else (110, 110, 120)), anchor='mm')
    return c

# ---------- spec ----------
class Ep:
    def __init__(self, path):
        self.path = os.path.abspath(path); base = os.path.dirname(self.path)
        S = self.S = yaml.safe_load(open(path))
        self.name = S['name']
        rel = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))
        self.voice = rel(S['voice']); self.words = json.load(open(rel(S['words']))) if S.get('words') else []
        self.clipdir = os.environ.get('EP_CLIPS', os.environ.get('EP0_CLIPS', S.get('clips_dir', '')))
        self.sp = [tuple(x) for x in S.get('splices', [])]   # re-recorded lines: [old_start, old_end, new_len]
        self.scenes = sorted(S['scenes'], key=lambda s: float(s['at']))
        last_word = self.t_old(self.words[-1][1] + 0.6) if self.words else self.scenes[-1]['at'] + 5
        self.end = float(S.get('end', last_word))             # last scene time (scene clock)
        self.end0 = self.end + 0.26 + 1.80                    # logo page starts (voice clock)
        self.total = round(self.end0 + float(S.get('end_hold', 15.0)), 2)
        self.cards = {n: CARD_TYPES[c.get('type', 'source')](**{a: b for a, b in c.items() if a != 'type'})
                      for n, c in (S.get('cards') or {}).items()}
        self.clips = S.get('clips') or {}
        self.chapters = [(float(a), s) for a, s in S.get('chapters', [])]
        self.pops = []
        for sc in self.scenes:              # resolve every time once (words -> seconds)
            sc['at'] = float(sc['at']); sc['_items'] = [self.prep(it, sc['at']) for it in sc.get('items', [])]
            bg = sc.get('bg', 'grid'); sc['_bg'] = [(sc['at'], bg)] if isinstance(bg, str) else [(self.tv(a, sc['at']), b) for a, b in bg]
        self.cuts = [s['at'] for s in self.scenes[1:]]
        self.punch = [self.tv(p, 0) for p in S.get('punch', [])]
        self.risers = [self.tv(p, 0) for p in S.get('risers', [])]
        dy = S.get('day', 0); self.day = [(0.0, dy)] if not isinstance(dy, list) else [(self.tv(a, 0), b) for a, b in dy]

    # voice splices (only when lines were re-recorded after the scenes were timed)
    def t_old(self, tn):
        for a, b, ln in self.sp:
            if tn < a: return tn
            if tn < a + ln: return a + (tn - a) * (b - a) / ln
            tn -= ln - (b - a)
        return tn
    def t_new(self, to):
        add = 0.0
        for a, b, ln in self.sp:
            if to < a: return to + add
            if to < b: return a + add + (to - a) * ln / (b - a)
            add += ln - (b - a)
        return to + add

    def tv(self, v, t0):
        """number -> seconds (scene clock); 'word', 'word#2', 'word+0.3' -> that word in the words json from t0 on."""
        if v is None: return None
        if isinstance(v, (int, float)): return float(v)
        m = re.match(r"^(.+?)(?:#(\d+))?([+-]\d*\.?\d+)?$", str(v).strip())
        w, n, off = m.group(1).lower(), int(m.group(2) or 1), float(m.group(3) or 0)
        norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
        start = self.t_new(t0) - 0.05; c = 0
        for word, wt in self.words:
            if wt >= start and norm(word) == norm(w):
                c += 1
                if c == n: return self.t_old(wt) + off
        raise SystemExit(f'word "{v}" not found after {t0:.1f} s')

    def prep(self, it, t0):
        it = dict(it)
        for key in ('at', 'from', 'until', 'out', 'strike', 'dim', 'start', 'end', 'check_at', 'wave_at', 'fade_at'):
            if key in it: it[key] = self.tv(it[key], t0)
        if 'move' in it: it['move'] = dict(it['move'], at=self.tv(it['move']['at'], t0))
        if 'new' in it: it['new'] = {a: self.tv(b, t0) for a, b in it['new'].items()}
        if 'steps' in it: it['steps'] = [[self.tv(s[0], t0)] + list(s[1:]) for s in it['steps']]
        if 'swap' in it: it['swap'] = [[self.tv(s[0], t0), s[1]] for s in it['swap']]
        if 'items' in it: it['items'] = [[self.tv(s[0], t0)] + list(s[1:]) for s in it['items']]
        if 'at' in it: self.pops.append(it['at'])          # an element with its own time pops in (with a pop SFX)
        else: it['at'] = t0; it.setdefault('fade', 0)      # no time = there from the scene start, no fade
        if 'strike' in it: self.pops.append(it['strike'])
        for s in it.get('steps', []) + it.get('items', []): self.pops.append(s[0])
        if 'move' in it: self.pops.append(it['move']['at'])
        return it

    # ---------- real clips (lazy, small LRU so 4 parallel renders fit in memory) ----------
    _cache = OrderedDict()
    def clip(self, key):
        c = self._cache
        if key in c: c.move_to_end(key); return c[key]
        spec = self.clips[key]; f = spec['file']
        path = f if f.startswith('/') else os.path.join(self.clipdir, f)
        if not os.path.exists(path): c[key] = None; return None
        g = spec.get('grade', 'day')
        NIGHT = "hqdn3d=5:4:6:6,colorbalance=rs=-0.22:gs=0.02:bs=0.15:rm=-0.15:bm=0.08:rh=0.03,eq=contrast=1.15:gamma={g}:saturation=1.0," \
                "curves=all='0/0 0.08/0.04 0.5/0.56 1/1',unsharp=7:7:1.0,vignette=PI/6"
        DAY = "hqdn3d=3:3:5:5,eq=contrast=1.08:saturation=1.08:gamma=1.02,curves=all='0/0 0.06/0.04 0.5/0.52 1/1',unsharp=5:5:0.8"
        grade = NIGHT.format(g=spec.get('gamma', 1.4)) if g == 'night' else DAY if g == 'day' else 'null'
        crop = spec.get('crop')
        vf = (f"crop={crop}," if crop else "") + f"scale={GW}:{GH}:force_original_aspect_ratio=increase,crop={GW}:{GH}," \
             f"{grade},setpts=PTS/{spec.get('speed', 1.0)},fps={FPS}"
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(spec.get('start', 0)), '-i', path, '-t', str(spec.get('dur', 6)),
                              '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        c[key] = np.frombuffer(raw, np.uint8).reshape(-1, GH, GW, 3)
        while len(c) > 2: c.popitem(last=False)
        return c[key]

    def glass(self, key, t, label):
        """Frosted-glass window with the real clip at clip time t (holds the last frame). Pill: ● REAL · DAY n · what."""
        frames = self.clip(key)
        mask = Image.new('L', (GW, GH), 0); rr(ImageDraw.Draw(mask), (0, 0, GW - 1, GH - 1), 34, fill=255)
        out = Image.new('RGBA', (GW + 8, GH + 8), (0, 0, 0, 0))
        if frames is None: g = Image.new('RGBA', (GW, GH), (60, 60, 70, 255))
        else: g = Image.fromarray(frames[min(len(frames) - 1, max(0, int(t * FPS)))]).convert('RGBA')
        gg = Image.new('RGBA', (GW, GH)); gg.paste(g, (0, 0), mask)
        rr(ImageDraw.Draw(out), (0, 0, GW + 7, GH + 7), 38, outline=(255, 255, 255, 150), width=3)
        out.alpha_composite(gg, (4, 4))
        hl = Image.new('RGBA', (GW, GH), (0, 0, 0, 0)); rr(ImageDraw.Draw(hl), (2, 2, GW - 3, GH // 4), 32, fill=(255, 255, 255, 14))
        out.alpha_composite(hl, (4, 4))
        if label: out.alpha_composite(pill(label, bg=(14, 14, 18, 200), dot=ui.RED, size=24), (24, 24))
        return out

    # ---------- one element ----------
    def draw(self, fr, it, t):
        if 'from' in it and t < it['from']: return
        if 'until' in it and t >= it['until']: return
        at = it['at']
        if t < at: return
        fd = it.get('fade', 0.3); a = k(t, at, fd) if fd else 1.0
        if 'out' in it: a = min(a, 1 - k(t, it['out'], 0.3))
        a *= it.get('alpha', 1.0)
        x, y = it.get('x', W / 2), it.get('y', H / 2)
        if 'bob' in it: amp, fq = (it['bob'] + [1.4])[:2] if isinstance(it['bob'], list) else (it['bob'], 1.4); y += math.sin(t * fq) * amp
        if 'sway' in it: x += it['sway'] * math.sin(t)
        if 'rise' in it and not isinstance(it['rise'], bool): y -= it['rise'] * k(t, at, 0.4)
        sc = it.get('scale', 1.0)
        if it.get('pop'): z = k(t, at, 0.25); sc *= 0.8 + 0.2 * z if it['pop'] is True else 1 - it['pop'] + it['pop'] * z
        if 'grow' in it: g_amt, g_d = (it['grow'] + [1.2])[:2]; sc *= 1.0 + g_amt * k(t, at, g_d)
        if 'move' in it:
            m = k(t, it['move']['at'], 0.4); x += it['move'].get('dx', 0) * m; y += it['move'].get('dy', 0) * m
            sc *= 1 + (it['move'].get('scale', 1.0) - 1) * m
        if 'dee' in it:
            spec = it['dee']
            if it.get('walk'): spec = spec.replace('walk', 'walk' if int(t * 2.5) % 2 == 0 else 'walk2')
            for t_, s_ in it.get('swap', []):
                if t >= t_: spec = s_
            paste_a(fr, spr(spec, it.get('h', 470)), x, y, a, sc)
        elif 'win' in it:
            r = 30 * (1 - k(t, at, 0.5)) if it.get('rise', True) is True else 0
            put_card(fr, self.glass(it['win'], t - at, it.get('label', '')), x, y + r, k(t, it.get('fade_at', at), it.get('fade') or 0.5) * it.get('alpha', 1.0), sc)
        elif 'pill' in it:
            bg, fg = PILL[it.get('style', 'white')]
            paste_a(fr, pill(it['pill'], bg=bg, fg=col(it['fg']) if 'fg' in it else fg, size=it.get('size', 36)), x, y, a, sc)
        elif 'text' in it:
            c = col(it.get('color', 'white'))
            if 'dim' in it and t > it['dim']: c = col(it.get('dim_color', 'dim'))
            im = text_im(it['text'], it.get('font', 'x'), it.get('size', 80), c)
            if 'strike' in it and t > it['strike']:
                d = ImageDraw.Draw(im); sk = k(t, it['strike'], 0.3)
                d.line([(10, im.height / 2), (10 + (im.width - 20) * sk, im.height / 2)], fill=ui.RED, width=it.get('strike_w', max(8, it.get('size', 80) // 10)))
            paste_a(fr, im, x, y, a, sc)
        elif 'card' in it:
            name = it['card']
            for t_, s_ in it.get('swap', []):
                if t >= t_: name = s_
            put_card(fr, self.cards[name], x, y, a, sc)
        elif 'system' in it:
            s = it['system'] or {}
            put_card(fr, system_card(t, s.get('lit', 1), it.get('check_at'), it.get('new'), it.get('wave_at')), x, y, a, sc)
        elif 'counter' in it:
            c = it['counter']; u = ui.ease((t - it.get('start', at)) / max(0.1, it.get('end', at + 2) - it.get('start', at)))
            n = int(round(c['from'] + (c['to'] - c['from']) * u))
            done = n == c['to']
            paste_a(fr, text_im(f"{n:,}{c.get('suffix', '')}", it.get('font', 'x'), it.get('size', 120),
                                col(c.get('color_end', 'green')) if done else col(c.get('color', 'white'))), x, y, a, sc)
        elif 'steps' in it:      # pills in a row joined by arrows: [[t, text, style], ...]
            dx = it.get('dx', 400)
            for i, (t0, s_, st) in enumerate(it['steps']):
                if t > t0:
                    bg, fg = PILL[st]; paste_a(fr, pill(s_, bg=bg, fg=fg, size=it.get('size', 40)), x + i * dx, y, k(t, t0, 0.25))
                    if i and it.get('arrows', True): paste_a(fr, text_im("→", 'b', 60, (200, 200, 210)), x + i * dx - dx / 2, y, k(t, t0, 0.25))
        elif 'pills' in it:      # a group of pills: items [[t, text, style, x, y], ...]
            for t0, s_, st, px, py in it['items']:
                if t > t0:
                    bg, fg = PILL[st]; rz = it.get('rise', 0) if not isinstance(it.get('rise', 0), bool) else 0
                    paste_a(fr, pill(s_, bg=bg, fg=fg, size=it.get('size', 36)), px, py - rz * k(t, t0, 0.4), k(t, t0, 0.3) * it.get('alpha', 1.0))
        elif 'ticker' in it:     # scrolling years: {from, to, hi, speed}
            tk = it['ticker']; d = ImageDraw.Draw(fr); x0 = it.get('x0', 1700) - (t - at) * tk.get('speed', 420)
            for i, yr in enumerate(range(tk.get('from', 2016), tk.get('to', 2040))):
                xx = x0 + i * 260
                if -100 < xx < W + 100: d.text((xx, y), str(yr), font=F('x', 44), fill=(255, 255, 255, 200 if yr == tk.get('hi') else 60), anchor='mm')
        elif 'glow' in it:       # soft pulsing light (phone glow in the dark): {w, h, color, pulse}
            gl = it['glow']; c = tuple(gl.get('color', [110, 185, 255])); w2, h2 = gl.get('w', 300) / 2, gl.get('h', 260) / 2
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(g).ellipse((x - w2, y - h2, x + w2, y + h2), fill=c + (int(60 + 20 * math.sin(t * gl.get('pulse', 3))),))
            fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(50)))
        elif 'logo' in it:
            paste_a(fr, ui.avatar(it.get('size', 360)), x, y, k(t, at, 0.6))

    def bg_at(self, sc, t):
        name = sc['_bg'][0][1]
        for t_, b in sc['_bg']:
            if t >= t_: name = b
        return name

    def frame(self, tn):
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        if tn >= self.end0:                       # end screen: only the logo (he places the cards in YouTube Studio)
            fr.alpha_composite(background('grid')); paste_a(fr, ui.avatar(360), W / 2, H / 2, k(tn, self.end0, 0.6))
            return fr.convert('RGB')
        t = self.t_old(tn)
        i = max(j for j, s in enumerate(self.scenes) if t >= s['at']); sc = self.scenes[i]; s0 = sc['at']
        s1 = self.scenes[i + 1]['at'] if i + 1 < len(self.scenes) else self.end
        fr.alpha_composite(background(self.bg_at(sc, t)))
        for it in sc['_items']: self.draw(fr, it, t)
        fr = ui.ken_burns(fr, t - s0, s1 - s0, 1.0, 1.03)                          # slow push: no frame is ever fully still
        day = self.day[0][1]
        for t_, d_ in self.day:
            if t >= t_: day = d_
        self.meter(fr, day)
        self.chapter_tag(fr, t)
        if self.words: ui.karaoke(fr, tn, self.words, True, y=985, size=44, maxw=7)
        lt = t - s0
        if i > 0 and lt < 0.25: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.6 * (1 - lt / 0.25))   # soft dip cut
        for p_ in self.punch:
            if p_ - 0.05 <= t < p_ + 0.6: fr = ui.punch_zoom(fr, t, p_, amt=0.05, d=0.35)
        if t > self.end - 0.6: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), min(1, (t - (self.end - 0.6)) / 0.6) * 0.6)
        return fr.convert('RGB')

    def meter(self, fr, day):
        p = pill(f"DAY {day} / 66", bg=(255, 255, 255, 34), size=26); fr.alpha_composite(p, (W - p.width - 48, 40))
        d = ImageDraw.Draw(fr); x0, x1, y = W - 360, W - 48, 40 + p.height + 14
        d.rounded_rectangle((x0, y, x1, y + 8), 4, fill=(255, 255, 255, 40))
        if day: d.rounded_rectangle((x0, y, x0 + max(8, (x1 - x0) * day / 66), y + 8), 4, fill=ui.GREEN)

    def chapter_tag(self, fr, t):
        for t0, s in self.chapters:
            if t0 <= t < t0 + 3.2:
                a = min(k(t, t0, 0.35), 1 - k(t, t0 + 2.8, 0.4)); p = pill(s, bg=(255, 255, 255, 235), fg=INK, size=28)
                paste_a(fr, p, 48 + p.width / 2, 40 + p.height / 2, a)

    # ---------- audio: calm score + SFX track ----------
    def sfx_track(self, path):
        SR = 44100; N = int(self.total * SR); fx = np.zeros(N); rng = np.random.default_rng(7); tn = self.t_new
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
        for c in self.cuts: add(tn(c) - 0.2, whoosh(), 0.55)
        last = -9
        for p_ in sorted({round(p, 2) for p in self.pops}):     # a pop on every element that appears
            if p_ - last < 0.3 or any(abs(p_ - c) < 0.25 for c in self.cuts + [0.0]): continue
            last = p_; add(tn(p_), sine(1300, 0.06) * env(int(0.06 * SR), 0.015), 0.5); add(tn(p_), rng.uniform(-1, 1, 400) * env(400, 0.002), 0.25)
        for p_ in self.punch:
            add(tn(p_), kick(), 1.0); add(tn(p_), rng.uniform(-1, 1, int(0.5 * SR)) * env(int(0.5 * SR), 0.12), 0.18)
        for r_ in self.risers:   # riser 1 s before big reveals
            n = int(SR); x = np.arange(n) / SR
            add(tn(r_), (np.convolve(rng.uniform(-1, 1, n), np.ones(6) / 6, 'same') + 0.4 * np.sin(2 * np.pi * (200 + 900 * x ** 2) * x)) * x ** 2, 0.3)
        add(self.end0 + 0.1, (sine(1047, 1.2) + 0.5 * sine(1568, 1.2)) * env(int(1.2 * SR), 0.35), 0.18)
        a = (np.clip(np.tanh(fx * 1.1) * 0.9, -1, 1) * 32767).astype(np.int16)
        with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

    def score(self, path):
        SR = 44100; TOTAL = self.total; N = int(TOTAL * SR); out = np.zeros(N); tt = np.arange(N) / SR
        bright = float(self.S.get('bright_from', 1e9))
        mf = lambda m: 440 * 2 ** ((m - 69) / 12)
        prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G, 4 s each
        for b in range(int(TOTAL / 4) + 1):
            i0, i1 = int(b * 4 * SR), min(N, int((b + 1) * 4 * SR) + SR // 2)
            if i0 >= N: break
            seg = tt[i0:i1] - b * 4; e = np.minimum(1, seg / 1.2) * np.exp(-np.maximum(0, seg - 3.6) * 3)
            lift = 1.25 if b * 4 >= bright else 1.0      # last chapter: a little brighter
            for m in prog[b % 4]:
                f = mf(m - 12); out[i0:i1] += 0.05 * e * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2.003 * f * seg))
            f = mf(prog[b % 4][0] + 12); pe = np.exp(-seg * 2.5); out[i0:i1] += 0.06 * lift * pe * np.sin(2 * np.pi * f * seg)
            if b * 4 >= bright:
                f = mf(prog[b % 4][2] + 24); out[i0 + SR * 2:i1] += 0.025 * np.exp(-(seg[SR * 2:] - 2) * 3) * np.sin(2 * np.pi * f * (seg[SR * 2:] - 2))
        out *= np.minimum(1, tt / 2) * np.minimum(1, np.maximum(0, TOTAL - tt) / 2.5)
        out = np.convolve(out, np.ones(6) / 6, 'same')
        a = (np.clip(out, -1, 1) * 32767).astype(np.int16)
        with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

    def check(self):
        bad = []
        for sc in self.scenes:
            for it in sc['_items']:
                if 'win' in it and it['win'] not in self.clips: bad.append(f"scene {sc['at']}: clip '{it['win']}' not in clips")
                if 'card' in it:
                    for n in [it['card']] + [s for _, s in it.get('swap', [])]:
                        if n not in self.cards: bad.append(f"scene {sc['at']}: card '{n}' not in cards")
                if 'dee' in it:
                    for s in [it['dee']] + [s for _, s in it.get('swap', [])]:
                        try: spr(s, 100)
                        except Exception as e: bad.append(f"scene {sc['at']}: pose '{s}' ({e})")
                if 'pill' in it and it.get('style', 'white') not in PILL: bad.append(f"scene {sc['at']}: pill style '{it['style']}'")
        for key, c in self.clips.items():
            f = c['file']; p = f if f.startswith('/') else os.path.join(self.clipdir, f)
            if not os.path.exists(p): print(f"  (clip '{key}' file not here: {p} -> grey box in stills)")
        for i, sc in enumerate(self.scenes): print(f"{i:2d}  {sc['at']:7.1f}  {sc.get('name', '')}")
        print(f"{self.name}: {len(self.scenes)} scenes, {self.total:.1f} s incl. {self.total - self.end0:.0f} s end screen")
        print('\n'.join(bad) if bad else 'CHECK OK'); return not bad

def contact_sheet(paths, out, cols=6):
    ims = [Image.open(p).convert('RGB').resize((480, 270)) for p in paths]
    rows = -(-len(ims) // cols); sheet = Image.new('RGB', (cols * 480, rows * 270), (0, 0, 0)); d = ImageDraw.Draw(sheet)
    for i, (im, p) in enumerate(zip(ims, paths)):
        x, y = (i % cols) * 480, (i // cols) * 270; sheet.paste(im, (x, y))
        d.rectangle((x, y, x + 90, y + 28), fill=(0, 0, 0)); d.text((x + 6, y + 4), os.path.basename(p)[2:-4], fill=(255, 220, 0))
    sheet.save(out, quality=82); return out

if __name__ == '__main__':
    ep = Ep(sys.argv[1]); cmd = sys.argv[2] if len(sys.argv) > 2 else 'check'
    if cmd == 'check': sys.exit(0 if ep.check() else 1)
    out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    if cmd == 'stills':
        ts = [ep.t_new(min(s['at'] + 2.2, (ep.scenes[i + 1]['at'] if i + 1 < len(ep.scenes) else ep.end) - 0.2)) for i, s in enumerate(ep.scenes)]
        ts += [ep.end0 + 3]
        paths = []
        for t in ts: p = f'{out}/s_{t:06.1f}.png'; ep.frame(t).save(p); paths.append(p)
        print('ONE sheet to check:', contact_sheet(paths, f'{out}/{ep.name}_sheet.jpg')); sys.exit()
    if cmd == 'still':
        t = float(sys.argv[4]); p = f'{out}/still_{t:06.1f}.png'; ep.frame(t).save(p); print(p); sys.exit()
    if cmd == 'chunk':
        I, N = int(sys.argv[4]), int(sys.argv[5]); n = int(ep.total * FPS); a, b = n * I // N, n * (I + 1) // N
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                              f'{out}/part_{I}.mp4'], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(ep.frame(i / FPS).tobytes())
            if (i - a) % 300 == 0: print(f'part {I}: {i - a}/{b - a}', flush=True)
        p.stdin.close(); p.wait(); print('part done', I); sys.exit()
    if cmd == 'render':
        N = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1], 'chunk', out, str(i), str(N)]) for i in range(N)]
        if any(p.wait() for p in ps): sys.exit('a chunk failed')
        cmd = 'final'
    if cmd == 'final':
        parts = sorted(f for f in os.listdir(out) if f.startswith('part_'))
        open(f'{out}/parts.txt', 'w').write(''.join(f"file '{out}/{f}'\n" for f in parts))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{out}/parts.txt', '-c', 'copy', f'{out}/v.mp4'], check=True)
        ep.score(f'{out}/bg.wav'); ep.sfx_track(f'{out}/sfx.wav')
        subprocess.run(['bash', os.path.join(HERE, 'mix.sh'), f'{out}/v.mp4', ep.voice, f'{out}/bg.wav', f'{out}/{ep.name}.mp4', str(ep.total), f'{out}/sfx.wav'],
                       cwd=out, check=True, env=dict(os.environ, BGVOL=str(ep.S.get('bgvol', 3.2))))
        print('done', f'{out}/{ep.name}.mp4')
