"""CAST v2 - smooth 2D look (user 10 Dec: pixel faces were too small, emotions did not read).
Same 4 characters, colours and outfits as cast.py, but drawn as clean vector shapes with a big head (~42% of the
height), big eyes, eyebrows and mouths that carry the emotion. Same footprint as the pixel sprite (18 x 38 * scale),
so every block and layout keeps working. cast.sprite() calls render() when cast.STYLE == 'smooth'.

Poses: idle w1 w2 cheer tired down  +  moods: happy sad angry shock determined smirk scared calm think
"""
import math, functools
from PIL import Image, ImageDraw, ImageFilter

SKIN = (246, 200, 165); SKIN_D = (214, 160, 125); INK = (30, 28, 36); WHITE = (255, 255, 255)
def dk(c, f=0.72): return tuple(int(v * f) for v in c[:3])
def lt(c, f=0.3): return tuple(int(v + (255 - v) * f) for v in c[:3])

# face per pose: (eyes, brows, mouth)
#   eyes: open / half / closed / wide / happy (^ ^) / narrow
#   brows: flat / up (worried) / down (angry) / raised (surprised) / one (smirk)
#   mouth: flat / smile / grin / open / frown / teeth / smirk / o / wobble
FACE = {
    'idle': None, 'w1': None, 'w2': None, 'walk': None, 'run': None,
    'cheer': ('happy', 'raised', 'open'), 'tired': ('half', 'up', 'wobble'), 'down': ('closed', 'up', 'frown'),
    'happy': ('happy', 'flat', 'grin'), 'sad': ('open', 'up', 'frown'), 'angry': ('narrow', 'down', 'teeth'),
    'shock': ('wide', 'raised', 'o'), 'determined': ('narrow', 'down', 'flat'), 'smirk': ('open', 'one', 'smirk'),
    'scared': ('wide', 'up', 'wobble'), 'calm': ('half', 'flat', 'smile'), 'think': ('open', 'one', 'flat'),
    'sleep': ('closed', 'flat', 'smile'), 'zombie': ('half', 'up', 'flat'),
}
DEFAULT_FACE = {'grin': ('open', 'flat', 'grin'), 'flat': ('open', 'flat', 'flat'), 'teeth': ('open', 'down', 'teeth'),
                'smirk': ('open', 'one', 'smirk')}

class P:
    """Pen in a 180 x 380 unit box (feet at y=380), supersampled."""
    def __init__(s, scale, ss=3):
        s.u = scale / 10 * ss; s.W, s.H = int(180 * s.u), int(380 * s.u)
        s.im = Image.new('RGBA', (s.W, s.H), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.ow = max(2, int(4.5 * s.u))
    def b(s, box): return [v * s.u for v in box]
    def rr(s, box, r, fill, line=True):
        s.d.rounded_rectangle(s.b(box), r * s.u, fill=fill, outline=dk(fill, 0.55) if line else None, width=s.ow if line else 0)
    def el(s, box, fill, line=True, lc=None):
        s.d.ellipse(s.b(box), fill=fill, outline=(lc or dk(fill, 0.55)) if line else None, width=s.ow if line else 0)
    def poly(s, pts, fill, line=True):
        s.d.polygon([(x * s.u, y * s.u) for x, y in pts], fill=fill, outline=dk(fill, 0.55) if line else None, width=s.ow if line else 0)
    def ln(s, pts, fill, w):
        s.d.line([(x * s.u, y * s.u) for x, y in pts], fill=fill, width=max(1, int(w * s.u)), joint='curve')
    def arc(s, box, a0, a1, fill, w):
        s.d.arc(s.b(box), a0, a1, fill=fill, width=max(1, int(w * s.u)))

def _legs(p, c, pose):
    pc, sc = c['pc'], c['sc']
    if pose == 'down':   # sitting on the floor, legs forward
        p.rr((30, 318, 150, 352), 16, pc); p.el((14, 338, 56, 372), sc); p.el((124, 338, 166, 372), sc); return
    lift = {'w1': (14, 0), 'w2': (0, 14)}.get(pose, (0, 0)); sw = {'w1': (-8, 8), 'w2': (8, -8)}.get(pose, (0, 0))
    for (x0, x1), up, dx in (((58, 86), lift[0], sw[0]), ((94, 122), lift[1], sw[1])):
        p.rr((x0 + dx, 292, x1 + dx, 364 - up), 10, pc)
        p.el((x0 + dx - 8, 352 - up, x1 + dx + 8, 380 - up), sc)

def _body(p, c, pose):
    tc, top = c['tc'], c['top']; oy = {'down': 40, 'tired': 6}.get(pose, 0)
    sleeve = SKIN if top == 'tank' else tc
    # arms
    if pose == 'cheer':
        for x0 in (8, 140):
            p.rr((x0, 110 + oy, x0 + 32, 230 + oy), 16, sleeve); p.el((x0 - 2, 92 + oy, x0 + 34, 126 + oy), SKIN)
    else:
        sw = {'w1': (-10, 10), 'w2': (10, -10), 'tired': (6, 6), 'down': (10, 10)}.get(pose, (0, 0))
        for x0, d in ((20, sw[0]), (128, sw[1])):
            p.rr((x0, 200 + oy + d, x0 + 32, 290 + oy + d), 16, sleeve); p.el((x0 - 1, 276 + oy + d, x0 + 33, 308 + oy + d), SKIN)
        if c.get('phone') and pose not in ('down',):
            p.rr((150, 262 + oy + sw[1], 176, 306 + oy + sw[1]), 5, INK); p.rr((154, 267 + oy + sw[1], 172, 300 + oy + sw[1]), 3, (120, 230, 255), line=False)
        if c.get('watch'): p.rr((20, 266 + oy + sw[0], 52, 276 + oy + sw[0]), 3, (230, 230, 235))
    # torso
    p.rr((42, 190 + oy, 138, 304 + oy), 30, tc)
    if top == 'hoodie':
        p.el((58, 186 + oy, 122, 214 + oy), dk(tc, 0.85)); p.ln([(78, 210 + oy), (76, 240 + oy)], WHITE, 4); p.ln([(102, 210 + oy), (104, 240 + oy)], WHITE, 4)
        p.rr((62, 256 + oy, 118, 290 + oy), 10, dk(tc, 0.9))
    elif top == 'jacket':
        p.ln([(90, 196 + oy), (90, 300 + oy)], lt(tc, 0.5), 5); p.poly([(68, 192 + oy), (90, 222 + oy), (112, 192 + oy)], lt(tc, 0.35))
    elif top == 'tank':
        p.el((70, 184 + oy, 110, 214 + oy), SKIN, line=False)
    elif top == 'shirt':
        p.poly([(74, 192 + oy), (90, 226 + oy), (106, 192 + oy)], SKIN, line=False)
        if c.get('chain'): p.arc((74, 196 + oy, 106, 236 + oy), 20, 160, (255, 214, 10), 4)
        for y in (240, 262, 284): p.el((87, y + oy, 93, y + 6 + oy), dk(tc, 0.6), line=False)
    elif top == 'suit':
        p.poly([(70, 192 + oy), (90, 250 + oy), (110, 192 + oy)], WHITE); p.poly([(86, 200 + oy), (94, 200 + oy), (96, 252 + oy), (90, 262 + oy), (84, 252 + oy)], c['tie'])
    elif top == 'tshirt':
        p.arc((70, 180 + oy, 110, 214 + oy), 20, 160, dk(tc, 0.7), 4)

def _hair_back(p, c, oy):
    h = c['hc']; st = c['hair']
    if st == 'slick': p.el((14, 44 + oy, 166, 150 + oy), h)
    if st == 'band': p.el((16, 40 + oy, 164, 150 + oy), h)
    if st == 'long': p.rr((8, 50 + oy, 172, 250 + oy), 60, h)

def _head(p, c, pose, face):
    oy = {'down': 40, 'tired': 10}.get(pose, 0)
    _hair_back(p, c, oy)
    p.el((10, 34 + oy, 170, 196 + oy), SKIN, lc=SKIN_D)        # head (big)
    p.el((4, 112 + oy, 24, 140 + oy), SKIN, lc=SKIN_D); p.el((156, 112 + oy, 176, 140 + oy), SKIN, lc=SKIN_D)   # ears
    eyes, brows, mouth = face
    ey = 120 + oy; L, R = 62, 118; eye = c.get('eye', INK)
    for cx in (L, R):
        if eyes in ('open', 'wide', 'narrow'):
            rx, ry = {'open': (17, 21), 'wide': (20, 25), 'narrow': (18, 11)}[eyes]
            p.el((cx - rx, ey - ry, cx + rx, ey + ry), WHITE, lc=dk(SKIN_D, 0.7))
            pr = 11 if eyes != 'wide' else 8; gx, gy = GAZE
            p.el((cx - pr + 2 + gx, ey - pr + 2 + gy, cx + pr + 2 + gx, ey + pr + 2 + gy), eye, line=False)
            p.el((cx + 1 + gx, ey - 3 + gy, cx + 6 + gx, ey + 2 + gy), WHITE, line=False)
        elif eyes == 'half':
            p.el((cx - 15, ey - 10, cx + 15, ey + 14), WHITE, lc=dk(SKIN_D, 0.7)); p.el((cx - 7, ey - 2, cx + 9, ey + 12), eye, line=False)
            p.d.chord(p.b((cx - 16, ey - 20, cx + 16, ey + 12)), 180, 360, fill=SKIN_D)   # heavy lid
        elif eyes == 'closed':
            p.arc((cx - 14, ey - 8, cx + 14, ey + 12), 20, 160, INK, 5)
        elif eyes == 'happy':
            p.arc((cx - 14, ey - 4, cx + 14, ey + 20), 200, 340, INK, 6)
    by = ey - 30
    for cx, side in ((L, -1), (R, 1)):
        if brows == 'flat': pts = [(cx - 16, by), (cx + 16, by)]
        elif brows == 'up': pts = [(cx - 16, by + (6 if side < 0 else -6)), (cx + 16, by + (-6 if side < 0 else 6))]
        elif brows == 'down': pts = [(cx - 16, by + (-8 if side < 0 else 10)), (cx + 16, by + (10 if side < 0 else -8))]
        elif brows == 'raised': pts = [(cx - 16, by - 8), (cx, by - 14), (cx + 16, by - 8)]
        else: pts = [(cx - 16, by - (10 if side > 0 else 0)), (cx + 16, by - (14 if side > 0 else 0))]
        p.ln(pts, dk(c['hc'], 0.7) if c['hair'] != 'band' else dk(c['hc'], 0.9), 7)
    my = 166 + oy; lip = (150, 60, 60)
    if mouth == 'flat': p.ln([(78, my), (102, my)], lip, 5)
    elif mouth == 'smile': p.arc((72, my - 16, 108, my + 6), 20, 160, lip, 5)
    elif mouth == 'grin':
        p.d.chord(p.b((68, my - 14, 112, my + 14)), 0, 180, fill=lip); p.d.chord(p.b((72, my - 12, 108, my + 2)), 0, 180, fill=WHITE)
    elif mouth == 'open': p.el((74, my - 10, 106, my + 18), lip); p.el((80, my + 6, 100, my + 16), (230, 120, 120), line=False)
    elif mouth == 'frown': p.arc((74, my - 2, 106, my + 20), 200, 340, lip, 5)
    elif mouth == 'teeth': p.rr((70, my - 8, 110, my + 10), 6, WHITE); p.ln([(70, my + 1), (110, my + 1)], (200, 200, 200), 2)
    elif mouth == 'smirk': p.ln([(78, my + 2), (98, my + 2), (108, my - 6)], lip, 5)
    elif mouth == 'o': p.el((80, my - 10, 100, my + 14), lip)
    elif mouth == 'wobble': p.ln([(74, my + 4), (82, my), (90, my + 4), (98, my), (106, my + 4)], lip, 4)
    if pose == 'tired' or mouth == 'wobble': p.el((150, 70 + oy, 162, 90 + oy), (140, 210, 255))   # sweat drop
    if c.get('bags') and eyes not in ('closed', 'happy'):
        for cx in (L, R): p.arc((cx - 14, ey + 10, cx + 14, ey + 26), 20, 160, SKIN_D, 4)
    _hair_front(p, c, oy)

def _hair_front(p, c, oy):
    h = c['hc']; st = c['hair']
    if st == 'cap':        # Dee: cap with brim
        p.d.chord(p.b((14, 22 + oy, 166, 150 + oy)), 180, 360, fill=c['cap'], outline=dk(c['cap'], 0.5), width=p.ow)
        p.rr((90, 78 + oy, 186, 96 + oy), 9, c['cap']); p.el((84, 40 + oy, 96, 52 + oy), lt(c['cap'], 0.3), line=False)
    elif st == 'messy':    # Mo: spiky blond
        # soft messy fringe (no upward spikes: they read as a crown)
        p.d.chord(p.b((12, 24 + oy, 168, 156 + oy)), 180, 360, fill=h, outline=dk(h, 0.6), width=p.ow)
        for x0, y0, x1, y1 in ((10, 58, 66, 104), (44, 52, 104, 98), (88, 54, 146, 100), (124, 60, 172, 108)):
            p.el((x0, y0 + oy, x1, y1 + oy), h, line=False)
        p.poly([(x, y + oy) for x, y in [(70, 30), (88, 6), (96, 34)]], h, line=False)              # one small cowlick
        p.arc((36, 38 + oy, 120, 96 + oy), 200, 300, lt(h, 0.4), 5)
    elif st == 'band':     # Ob: dark hair + white band
        p.d.chord(p.b((12, 28 + oy, 168, 160 + oy)), 180, 360, fill=h, outline=dk(h, 0.5), width=p.ow)
        p.rr((10, 72 + oy, 170, 92 + oy), 8, c['band'])
    elif st == 'slick':    # Lu: slicked back, purple
        p.d.chord(p.b((12, 26 + oy, 168, 156 + oy)), 175, 365, fill=h, outline=dk(h, 0.5), width=p.ow)
        p.poly([(x, y + oy) for x, y in [(60, 40), (150, 60), (166, 96), (128, 74), (96, 78), (70, 66)]], h)
        p.arc((40, 40 + oy, 150, 110 + oy), 200, 320, lt(h, 0.35), 5)
    elif st == 'crown':
        p.d.chord(p.b((14, 30 + oy, 166, 150 + oy)), 180, 360, fill=h); p.poly([(44, 40 + oy), (60, 4 + oy), (76, 30 + oy), (90, 0 + oy), (104, 30 + oy), (120, 4 + oy), (136, 40 + oy)], (255, 214, 10))
    elif st == 'spiky':
        p.poly([(x, y + oy) for x, y in [(14, 96), (24, 40), (50, 54), (64, 12), (90, 44), (110, 10), (126, 48), (156, 34), (166, 96)]], h)
    elif st == 'long':
        p.d.chord(p.b((10, 24 + oy, 170, 150 + oy)), 180, 360, fill=h, outline=dk(h, 0.5), width=p.ow)
        p.poly([(x, y + oy) for x, y in [(30, 80), (90, 60), (150, 80), (160, 110), (110, 76), (60, 84), (22, 112)]], h, line=False)
    elif st in ('short', 'swept'):
        p.d.chord(p.b((14, 26 + oy, 166, 150 + oy)), 180, 360, fill=h, outline=dk(h, 0.5), width=p.ow)
    if c.get('shades'):
        for cx in (62, 118): p.rr((cx - 22, 104 + oy, cx + 22, 132 + oy), 8, INK)
        p.ln([(84, 112 + oy), (96, 112 + oy)], INK, 4)

GAZE = (0, 0)
GAZES = {'r': (7, 1), 'l': (-7, 1), 'dr': (6, 7), 'dl': (-6, 7), 'd': (0, 8), 'u': (0, -7)}

@functools.lru_cache(512)
def render(key, pose='idle', scale=6):
    """pose may end in ':r' ':l' ':dr' ':dl' ':d' ':u' = where the pupils look (e.g. 'think:dr' = eyes on the phone)."""
    global GAZE
    import cast
    pose, _, g = pose.partition(':'); GAZE = GAZES.get(g, (0, 0))
    c = cast.CAST[key]
    if pose == 'zombie': c = dict(c, bags=True)
    face = FACE.get(pose) or DEFAULT_FACE.get(c['mouth'], ('open', 'flat', 'flat'))
    if c.get('angry') and pose in ('idle', 'w1', 'w2', 'walk', 'run'): face = ('narrow', 'down', 'teeth')
    body_pose = pose if pose in ('w1', 'w2', 'cheer', 'tired', 'down') else 'idle'
    p = P(scale)
    _legs(p, c, body_pose); _body(p, c, body_pose); _head(p, c, body_pose, face)
    return p.im.resize((18 * scale, 38 * scale), Image.LANCZOS)
