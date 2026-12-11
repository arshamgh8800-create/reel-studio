"""BACKDROP LIBRARY (user 10 Dec: "why always the same scene? room, kitchen, office, street, park, beach, forest,
morning/day/night, alone/crowd, family dinner... 50 states"). Flat 2D places that match the A LINE cast (cast5.py).

    backdrop(place, time='day', seed=0) -> RGBA 1080x1920 (cached). Ground line GROUND = 1700 (feet of people).
    PLACES x TIMES = 20 x 4 = 80 combinations; crowd / family / coworkers = extras (cast.EXTRAS), never new leads.
    python3 scenes.py sheet OUT.png   -> every place at its default time + 4 times of one place.

Add a new place = one function _p_<name>(d, im, T, rnd) + an entry in PLACES. Keep people ~340 px tall (cast scale 9).
"""
import math, random, functools
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920; GROUND = 1700
TIMES = {   # sky top, sky bottom, ambient multiplier, light colour (windows/lamps on?), name
    'morning': dict(top=(255, 196, 150), bot=(255, 236, 200), amb=0.92, lamps=False, sun=(255, 220, 140), stars=False),
    'day':     dict(top=(110, 170, 235), bot=(200, 228, 250), amb=1.0, lamps=False, sun=(255, 245, 200), stars=False),
    'sunset':  dict(top=(90, 70, 150), bot=(255, 140, 90), amb=0.78, lamps=True, sun=(255, 120, 70), stars=False),
    'night':   dict(top=(10, 14, 32), bot=(30, 38, 70), amb=0.42, lamps=True, sun=(235, 235, 255), stars=True),
}
def mix(a, b, k): return tuple(int(x + (y - x) * k) for x, y in zip(a, b))
def shade(c, T, k=None): return mix((8, 10, 22), c, T['amb'] if k is None else k)

def sky(d, T, y1=GROUND, rnd=None):
    for y in range(0, y1, 6):
        d.rectangle([0, y, W, y + 6], fill=mix(T['top'], T['bot'], y / y1))
    if T['stars'] and rnd:
        for _ in range(90):
            x, y = rnd.randrange(W), rnd.randrange(int(y1 * 0.6)); r = rnd.choice((1, 2, 2, 3))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 255))
def celestial(d, T, x=820, y=330, r=70):
    if T['stars']: d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 240, 255)); d.ellipse([x - r + 30, y - r - 10, x + r + 30, y + r - 10], fill=T['top'])
    else: d.ellipse([x - r, y - r, x + r, y + r], fill=T['sun'])
def glow(im, box, col, a=90, blur=60):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(box, fill=col + (a,)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
def floor(d, T, col, y=GROUND):
    d.rectangle([0, y - 20, W, H], fill=shade(col, T)); d.line([(0, y - 20), (W, y - 20)], fill=shade(mix(col, (0, 0, 0), 0.25), T), width=6)
def wall(d, T, col, y=GROUND): d.rectangle([0, 0, W, y - 20], fill=shade(col, T))
def window(d, im, T, x0, y0, x1, y1, rnd):
    d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], fill=shade((230, 225, 215), T))
    for y in range(y0, y1, 4): d.rectangle([x0, y, x1, y + 4], fill=mix(T['top'], T['bot'], (y - y0) / (y1 - y0)))
    if T['stars']:
        for _ in range(8): x, y = rnd.randrange(x0, x1), rnd.randrange(y0, y1); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(230, 230, 255))
    d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=shade((230, 225, 215), T), width=10)
    d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=shade((230, 225, 215), T), width=10)
def lamp_on(im, T, x, y, r=260):
    if T['lamps']: glow(im, [x - r, y - r, x + r, y + r], (255, 200, 120), 110, 70)
def plant(d, T, x, y, s=1.0):
    d.rectangle([x - 34 * s, y - 70 * s, x + 34 * s, y], fill=shade((190, 110, 70), T))
    for dx, dy, r in ((-30, -110, 40), (25, -125, 44), (0, -160, 46), (-10, -95, 36)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=shade((70, 150, 90), T))
def tree(d, T, x, y, s=1.0, col=(70, 150, 90), pine=False):
    d.rectangle([x - 16 * s, y - 180 * s, x + 16 * s, y], fill=shade((110, 80, 55), T))
    if pine:
        for k in range(3): d.polygon([(x - (120 - 25 * k) * s, y - (120 + 90 * k) * s), (x + (120 - 25 * k) * s, y - (120 + 90 * k) * s), (x, y - (300 + 90 * k) * s)], fill=shade(mix(col, (0, 40, 20), 0.2 * k), T))
    else:
        for dx, dy, r in ((-70, -230, 90), (70, -240, 95), (0, -310, 110), (0, -200, 90)):
            d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=shade(col, T))
def building(d, T, x0, x1, top, col, rnd, y1=GROUND - 160):
    d.rectangle([x0, top, x1, y1], fill=shade(col, T))
    for wy in range(top + 40, y1 - 60, 90):
        for wx in range(x0 + 30, x1 - 50, 80):
            lit = T['lamps'] and rnd.random() < 0.55
            d.rectangle([wx, wy, wx + 44, wy + 56], fill=(255, 214, 130) if lit else shade(mix(col, (180, 200, 230), 0.5), T))
def table(d, T, x0, x1, y, col=(150, 105, 70), h=150):
    d.rectangle([x0, y - h, x1, y - h + 26], fill=shade(col, T)); d.rectangle([x0 + 20, y - h + 26, x0 + 44, y], fill=shade(mix(col, (0, 0, 0), 0.3), T))
    d.rectangle([x1 - 44, y - h + 26, x1 - 20, y], fill=shade(mix(col, (0, 0, 0), 0.3), T))

# ---------------- places: _p_name(d, im, T, rnd) ----------------
def _p_bedroom(d, im, T, rnd):
    wall(d, T, (120, 130, 170)); floor(d, T, (150, 115, 85)); window(d, im, T, 600, 420, 960, 820, rnd)
    d.rounded_rectangle([60, 1380, 560, 1560], 30, fill=shade((235, 235, 240), T)); d.rectangle([40, 1240, 80, 1680], fill=shade((140, 95, 65), T))
    d.rectangle([60, 1500, 560, 1680], fill=shade((140, 95, 65), T)); d.rounded_rectangle([90, 1340, 250, 1420], 30, fill=shade((250, 250, 255), T))
    d.rounded_rectangle([200, 1400, 560, 1520], 20, fill=shade((90, 120, 200), T))
    d.rectangle([640, 1500, 760, 1680], fill=shade((140, 95, 65), T)); d.polygon([(660, 1400), (740, 1400), (720, 1340), (680, 1340)], fill=(255, 210, 140) if T['lamps'] else shade((230, 200, 150), T))
    lamp_on(im, T, 700, 1400); d.rectangle([180, 600, 420, 900], fill=shade((240, 180, 90), T))
def _p_kitchen(d, im, T, rnd):
    wall(d, T, (210, 210, 200)); floor(d, T, (200, 200, 205)); window(d, im, T, 380, 520, 700, 840, rnd)
    for x in range(40, 1040, 200): d.rectangle([x, 360, x + 180, 500], fill=shade((240, 240, 235), T), outline=shade((180, 180, 175), T), width=4)
    d.rectangle([0, 1440, W, 1480], fill=shade((160, 160, 170), T)); d.rectangle([0, 1480, W, 1680], fill=shade((90, 110, 140), T))
    for x in range(20, W, 210): d.rectangle([x, 1500, x + 190, 1660], outline=shade((70, 90, 120), T), width=5)
    d.rounded_rectangle([860, 880, 1060, 1680], 16, fill=shade((235, 238, 242), T)); d.line([(880, 1200), (1040, 1200)], fill=shade((190, 195, 200), T), width=5)
    d.ellipse([140, 1380, 240, 1440], fill=shade((60, 60, 70), T))
def _p_office(d, im, T, rnd):
    wall(d, T, (220, 225, 230)); floor(d, T, (120, 125, 135))
    for x in range(60, 1040, 330): window(d, im, T, x, 300, x + 260, 820, rnd)
    for x0 in (40, 560):
        table(d, T, x0, x0 + 480, 1680, (200, 200, 205), 330); d.rectangle([x0 + 150, 1180, x0 + 330, 1330], fill=shade((40, 44, 56), T))
        d.rectangle([x0 + 160, 1190, x0 + 320, 1320], fill=(120, 180, 255) if True else None); d.rectangle([x0 + 225, 1330, x0 + 255, 1350], fill=shade((60, 60, 70), T))
    plant(d, T, 1010, 1680, 1.1)
def _p_study(d, im, T, rnd):
    wall(d, T, (90, 80, 100)); floor(d, T, (110, 85, 65))
    d.rectangle([60, 360, 400, 1300], fill=shade((120, 85, 60), T))
    for y in range(400, 1260, 150):
        for x in range(80, 380, 26): d.rectangle([x, y, x + 20, y + 120], fill=shade(rnd.choice([(200, 70, 60), (60, 120, 200), (230, 190, 80), (80, 160, 110)]), T))
        d.rectangle([60, y + 120, 400, y + 134], fill=shade((90, 60, 40), T))
    table(d, T, 420, 1040, 1680, (140, 100, 70), 320); d.rectangle([640, 1240, 860, 1360], fill=shade((60, 62, 72), T))
    d.polygon([(960, 1300), (1020, 1300), (1000, 1240), (980, 1240)], fill=(255, 210, 140)); lamp_on(im, T, 990, 1300, 300)
    window(d, im, T, 560, 460, 900, 880, rnd)
def _p_living(d, im, T, rnd):
    wall(d, T, (200, 180, 160)); floor(d, T, (150, 110, 80)); window(d, im, T, 80, 420, 420, 860, rnd)
    d.rounded_rectangle([480, 1340, 1040, 1600], 40, fill=shade((90, 110, 160), T)); d.rounded_rectangle([480, 1260, 1040, 1380], 40, fill=shade((80, 98, 145), T))
    d.rectangle([500, 1600, 530, 1680], fill=shade((60, 45, 35), T)); d.rectangle([990, 1600, 1020, 1680], fill=shade((60, 45, 35), T))
    d.rectangle([560, 520, 960, 760], fill=shade((30, 30, 36), T)); glow(im, [560, 520, 960, 760], (120, 180, 255), 60 if T['lamps'] else 0, 40)
    d.ellipse([140, 1640, 940, 1740], fill=shade((170, 60, 60), T)); plant(d, T, 120, 1680)
def _p_dining(d, im, T, rnd):
    wall(d, T, (230, 205, 170)); floor(d, T, (140, 100, 70)); window(d, im, T, 360, 380, 720, 760, rnd)
    d.ellipse([440, 260, 640, 330], fill=(255, 220, 150)); d.line([(540, 0), (540, 270)], fill=(60, 60, 60), width=4); lamp_on(im, T, 540, 600, 380)
    table(d, T, 120, 960, 1680, (160, 110, 70), 230); d.rectangle([120, 1440, 960, 1470], fill=shade((245, 245, 240), T))
    for x in (230, 420, 610, 800): d.ellipse([x - 55, 1420, x + 55, 1452], fill=shade((250, 250, 250), T)); d.ellipse([x - 30, 1424, x + 30, 1444], fill=shade((200, 120, 70), T))
def _p_bathroom(d, im, T, rnd):
    wall(d, T, (190, 220, 225)); floor(d, T, (220, 225, 230))
    for y in range(0, GROUND, 90): d.line([(0, y), (W, y)], fill=shade((170, 200, 205), T), width=3)
    d.rounded_rectangle([300, 500, 780, 1120], 30, fill=shade((230, 240, 245), T)); d.rounded_rectangle([330, 530, 750, 1090], 24, fill=shade((170, 200, 215), T))
    d.rectangle([280, 1300, 800, 1380], fill=shade((245, 245, 248), T)); d.rectangle([340, 1380, 740, 1680], fill=shade((200, 205, 215), T))
def _p_gym(d, im, T, rnd):
    wall(d, T, (60, 62, 70)); floor(d, T, (40, 40, 46))
    d.rectangle([0, 300, W, 1100], fill=shade((140, 160, 190), T)); d.rectangle([60, 1120, 300, 1680], outline=shade((150, 150, 160), T), width=14)
    d.rectangle([20, 1300, 340, 1320], fill=shade((200, 200, 210), T)); d.ellipse([0, 1250, 60, 1370], fill=shade((30, 30, 34), T)); d.ellipse([300, 1250, 360, 1370], fill=shade((30, 30, 34), T))
    for x in range(620, 1040, 90): d.rectangle([x, 1560, x + 60, 1680], fill=shade((30, 30, 34), T))
    d.rectangle([600, 1540, 1060, 1560], fill=shade((150, 150, 160), T))
def _p_library(d, im, T, rnd):
    wall(d, T, (170, 140, 110)); floor(d, T, (120, 90, 65))
    for x0 in (20, 560):
        d.rectangle([x0, 260, x0 + 500, 1500], fill=shade((110, 75, 50), T))
        for y in range(300, 1440, 160):
            for x in range(x0 + 20, x0 + 480, 24): d.rectangle([x, y, x + 18, y + 130], fill=shade(rnd.choice([(170, 60, 50), (50, 90, 150), (200, 170, 70), (60, 120, 80), (120, 80, 140)]), T))
    table(d, T, 200, 880, 1680, (150, 110, 75), 220)
def _p_cafe(d, im, T, rnd):
    wall(d, T, (110, 80, 60)); floor(d, T, (80, 60, 45)); window(d, im, T, 600, 360, 1020, 900, rnd)
    d.rectangle([60, 360, 520, 700], fill=shade((30, 32, 30), T))
    for i, y in enumerate(range(420, 660, 60)): d.line([(100, y), (360 - i * 30, y)], fill=(235, 235, 220), width=8)
    d.rectangle([0, 1300, 560, 1680], fill=shade((150, 100, 70), T)); d.rectangle([0, 1280, 580, 1310], fill=shade((60, 45, 35), T))
    for x in (720, 960): d.ellipse([x - 90, 1400, x + 90, 1430], fill=shade((60, 45, 35), T)); d.rectangle([x - 10, 1420, x + 10, 1680], fill=shade((60, 45, 35), T))
    for x in (100, 260, 420): lamp_on(im, T, x, 300, 120); d.ellipse([x - 26, 270, x + 26, 320], fill=(255, 220, 150))
def _p_bus(d, im, T, rnd):
    wall(d, T, (200, 205, 210)); floor(d, T, (90, 95, 105))
    for x in range(40, 1040, 250): window(d, im, T, x, 420, x + 210, 820, rnd)
    for x in (160, 540, 920): d.line([(x, 0), (x, 1680)], fill=shade((230, 200, 60), T), width=14)
    for x in range(40, 1040, 250): d.rounded_rectangle([x, 1300, x + 210, 1560], 30, fill=shade((60, 90, 170), T))
def _p_street(d, im, T, rnd):
    sky(d, T, rnd=rnd); celestial(d, T)
    xs = 0
    while xs < W:
        w = rnd.randrange(180, 300); building(d, T, xs, xs + w, rnd.randrange(500, 900), rnd.choice([(170, 120, 100), (120, 130, 150), (190, 170, 140), (100, 110, 120)]), rnd); xs += w + 10
    d.rectangle([0, GROUND - 160, W, GROUND - 20], fill=shade((170, 170, 175), T)); floor(d, T, (70, 72, 80)); d.rectangle([0, 1780, W, 1800], fill=(230, 230, 230))
    for x in (120, 760):
        d.rectangle([x, 1000, x + 14, GROUND - 20], fill=shade((60, 60, 70), T)); d.ellipse([x - 26, 980, x + 40, 1020], fill=(255, 220, 140) if T['lamps'] else shade((200, 200, 200), T)); lamp_on(im, T, x + 7, 1000, 200)
def _p_park(d, im, T, rnd):
    sky(d, T, rnd=rnd); celestial(d, T, 260, 320)
    for x, s in ((80, 1.0), (360, 1.3), (900, 1.15), (640, 0.9)): tree(d, T, x, GROUND - 60, s)
    floor(d, T, (110, 170, 90)); d.polygon([(380, GROUND - 20), (700, GROUND - 20), (900, H), (180, H)], fill=shade((210, 190, 150), T))
    d.rectangle([600, 1500, 960, 1530], fill=shade((140, 95, 60), T)); d.rectangle([600, 1430, 960, 1460], fill=shade((140, 95, 60), T))
    d.rectangle([620, 1530, 640, 1680], fill=shade((50, 50, 55), T)); d.rectangle([920, 1530, 940, 1680], fill=shade((50, 50, 55), T))
def _p_beach(d, im, T, rnd):
    sky(d, T, 1200, rnd); celestial(d, T, 540, 1100, 110)
    for y in range(1200, 1500, 6): d.rectangle([0, y, W, y + 6], fill=shade(mix((40, 120, 180), (90, 170, 210), (y - 1200) / 300), T))
    for y in range(1230, 1480, 50):
        x0 = rnd.randrange(-100, 700); d.arc([x0, y, x0 + rnd.randrange(200, 500), y + 30], 200, 340, fill=shade((220, 240, 250), T), width=4)
    d.rectangle([0, 1500, W, H], fill=shade((235, 210, 160), T)); d.polygon([(0, 1500), (W, 1500), (W, 1530), (0, 1560)], fill=shade((210, 235, 240), T))
def _p_forest(d, im, T, rnd):
    sky(d, T, rnd=rnd)
    for layer, (col, s, y) in enumerate((((60, 110, 80), 1.3, GROUND - 300), ((50, 100, 70), 1.6, GROUND - 150), ((40, 85, 60), 2.0, GROUND))):
        for x in range(-60, W + 120, 170 + layer * 40): tree(d, T, x + rnd.randrange(-40, 40), y, s, col, pine=True)
    floor(d, T, (70, 100, 60)); d.polygon([(460, GROUND - 20), (620, GROUND - 20), (800, H), (280, H)], fill=shade((140, 110, 80), T))
def _p_mountain(d, im, T, rnd):
    sky(d, T, rnd=rnd); celestial(d, T, 820, 260)
    d.polygon([(-200, 1500), (300, 620), (700, 1500)], fill=shade((110, 110, 140), T)); d.polygon([(300, 620), (380, 760), (220, 760)], fill=shade((245, 245, 250), T))
    d.polygon([(300, 1500), (820, 500), (1300, 1500)], fill=shade((90, 95, 125), T)); d.polygon([(820, 500), (920, 690), (720, 690)], fill=shade((245, 245, 250), T))
    floor(d, T, (120, 150, 100), GROUND); d.polygon([(0, 1520), (W, 1460), (W, GROUND), (0, GROUND)], fill=shade((100, 140, 90), T))
def _p_rooftop(d, im, T, rnd):
    sky(d, T, rnd=rnd); celestial(d, T, 260, 300)
    xs = 0
    while xs < W:
        w = rnd.randrange(90, 170); building(d, T, xs, xs + w, rnd.randrange(800, 1200), rnd.choice([(80, 90, 120), (100, 110, 140), (70, 80, 100)]), rnd, 1500); xs += w + 6
    floor(d, T, (120, 120, 128)); d.rectangle([0, 1500, W, 1560], fill=shade((150, 150, 158), T))
def _p_track(d, im, T, rnd):
    sky(d, T, 1300, rnd); celestial(d, T)
    d.rectangle([0, 1100, W, 1300], fill=shade((140, 150, 170), T))
    for x in range(0, W, 40):
        for y in range(1120, 1290, 34): d.ellipse([x + 8, y, x + 28, y + 20], fill=shade(rnd.choice([(200, 80, 70), (70, 110, 180), (230, 200, 90), (240, 240, 240)]), T))
    d.rectangle([0, 1300, W, H], fill=shade((200, 90, 70), T))
    for y in (1420, 1560, 1700, 1840): d.line([(0, y), (W, y)], fill=(245, 245, 245), width=6)
def _p_classroom(d, im, T, rnd):
    wall(d, T, (225, 215, 190)); floor(d, T, (150, 120, 90))
    d.rectangle([140, 380, 940, 900], fill=shade((40, 70, 60), T)); d.rectangle([120, 360, 960, 380], fill=shade((140, 100, 70), T))
    for i in range(3): d.line([(200, 480 + i * 110), (300 + rnd.randrange(300, 600), 480 + i * 110)], fill=(220, 230, 220), width=8)
    for x in (80, 420, 760): table(d, T, x, x + 260, 1680, (180, 140, 100), 200)
def _p_bed(d, im, T, rnd):
    """Close-up of a big bed (for in-bed skits): window + curtains right, picture left, nightstand, headboard."""
    wall(d, T, (150, 160, 190), y=1560); floor(d, T, (165, 120, 85), y=1560)
    window(d, im, T, 660, 200, 1010, 720, rnd)
    for cx in (620, 1050): d.rounded_rectangle([cx - 50, 150, cx + 50, 800], 30, fill=shade((70, 95, 160), T))
    d.rectangle([570, 140, 1080, 160], fill=shade((90, 80, 70), T))
    d.rectangle([90, 230, 360, 450], fill=shade((150, 100, 60), T)); d.rectangle([112, 252, 338, 428], fill=shade((200, 225, 245), T))
    d.polygon([(112, 428), (190, 320), (250, 380), (300, 330), (338, 428)], fill=shade((110, 150, 120), T))
    d.ellipse([280, 270, 320, 310], fill=shade((255, 220, 140), T))
    # headboard + bed
    hb = shade((180, 110, 60), T); hd = shade((130, 75, 40), T)
    d.rounded_rectangle([170, 840, 1060, 1080], 90, fill=hb, outline=hd, width=8)
    for x in (170, 1040): d.rectangle([x - 10, 820, x + 30, 1480], fill=hd); d.ellipse([x - 16, 790, x + 36, 842], fill=hb, outline=hd, width=5)
    d.rectangle([180, 1060, 1070, 1430], fill=shade((95, 120, 190), T))
    d.rectangle([180, 1400, 1070, 1480], fill=hb); d.line([(180, 1400), (1070, 1400)], fill=hd, width=6)
    d.rounded_rectangle([185, 980, 540, 1110], 55, fill=shade((205, 225, 230), T), outline=shade((150, 175, 185), T), width=5)
    # nightstand
    d.rectangle([0, 1170, 205, 1540], fill=shade((235, 210, 170), T)); d.rectangle([0, 1170, 215, 1196], fill=shade((200, 150, 100), T))
    for y in (1240, 1390): d.rectangle([18, y, 190, y + 120], outline=shade((190, 160, 120), T), width=5); d.rectangle([90, y + 50, 120, y + 62], fill=shade((150, 110, 80), T))
    d.polygon([(260, 1560), (900, 1560), (1000, 1700), (160, 1700)], fill=shade((120, 150, 200), T))
def _p_bedroom_dark(d, im, T, rnd): _p_bedroom(d, im, TIMES['night'], rnd)

PLACES = {   # name: (fn, default time, label)
    'bedroom': (_p_bedroom, 'night', 'Bedroom'), 'bed': (_p_bed, 'night', 'In bed (close-up)'), 'kitchen': (_p_kitchen, 'morning', 'Kitchen'), 'office': (_p_office, 'day', 'Office'),
    'study': (_p_study, 'night', 'Study desk'), 'living': (_p_living, 'sunset', 'Living room'), 'dining': (_p_dining, 'night', 'Family dinner'),
    'bathroom': (_p_bathroom, 'morning', 'Bathroom mirror'), 'gym': (_p_gym, 'day', 'Gym'), 'library': (_p_library, 'day', 'Library'),
    'cafe': (_p_cafe, 'day', 'Cafe'), 'bus': (_p_bus, 'morning', 'Bus / metro'), 'street': (_p_street, 'night', 'City street'),
    'park': (_p_park, 'day', 'Park'), 'beach': (_p_beach, 'sunset', 'Beach'), 'forest': (_p_forest, 'morning', 'Forest'),
    'mountain': (_p_mountain, 'morning', 'Mountain'), 'rooftop': (_p_rooftop, 'night', 'Rooftop'), 'track': (_p_track, 'day', 'Running track'),
    'classroom': (_p_classroom, 'day', 'Classroom'),
}

@functools.lru_cache(48)
def backdrop(place, time=None, seed=1):
    fn, t0, _ = PLACES[place]; T = TIMES[time or t0]; rnd = random.Random(seed)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); fn(d, im, T, rnd)
    return im

# 50 ready vertical scenes (user 11 Dec): every place at its default time + the 30 most useful other times. Use in YAML as
# block `place` with place/time (`place: kitchen, time: night`). Catalogue image: `python3 scenes.py fifty OUT.png`.
FIFTY = [(p, PLACES[p][1]) for p in PLACES] + [
    ('bedroom', 'morning'), ('bedroom', 'day'), ('bed', 'morning'), ('bed', 'day'), ('kitchen', 'night'), ('kitchen', 'day'),
    ('office', 'night'), ('office', 'sunset'), ('study', 'day'), ('study', 'morning'), ('living', 'night'), ('living', 'day'),
    ('dining', 'day'), ('bathroom', 'night'), ('gym', 'night'), ('gym', 'morning'), ('cafe', 'sunset'), ('cafe', 'night'),
    ('bus', 'night'), ('street', 'day'), ('street', 'morning'), ('park', 'morning'), ('park', 'sunset'), ('park', 'night'),
    ('beach', 'day'), ('forest', 'night'), ('mountain', 'sunset'), ('rooftop', 'sunset'), ('track', 'morning'), ('classroom', 'morning')]

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == 'fifty':
        from ui import font
        cols, tw, th = 10, 216, 384
        sh = Image.new('RGB', (cols * tw, 90 + 5 * (th + 40)), (20, 20, 26)); d = ImageDraw.Draw(sh)
        d.text((24, 45), '50 READY SCENES (vertical 1080x1920) - YAML: place: <name>, time: <time>', font=font('x', 34), fill=(255, 255, 255), anchor='lm')
        for k, (n, t) in enumerate(FIFTY):
            x, y = (k % cols) * tw, 90 + (k // cols) * (th + 40)
            sh.paste(backdrop(n, t).convert('RGB').resize((tw - 8, th - 8)), (x + 4, y + 4))
            d.text((x + tw // 2, y + th + 16), f'{k + 1}. {n} / {t}', font=font('s', 19), fill=(220, 220, 230), anchor='mm')
        sh.save(sys.argv[2]); print(sys.argv[2], len(FIFTY)); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == 'sheet':
        from ui import font, pill
        names = list(PLACES); extra = [('park', t) for t in ('morning', 'day', 'sunset', 'night')]
        items = [(n, None) for n in names] + extra; cols = 6; tw, th = 270, 480
        sh = Image.new('RGB', (cols * tw, math.ceil(len(items) / cols) * th), (0, 0, 0))
        for k, (n, t) in enumerate(items):
            im = backdrop(n, t).convert('RGB').resize((tw, th)); sh.paste(im, ((k % cols) * tw, (k // cols) * th))
            ImageDraw.Draw(sh).text(((k % cols) * tw + 8, (k // cols) * th + 8), f"{n} / {t or PLACES[n][1]}", font=font('b', 20), fill=(255, 60, 60))
        sh.save(sys.argv[2]); print(sys.argv[2])
