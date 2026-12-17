"""EP1 v5 "Days 2-3" (17 Dec 2026) - script v4.2 (approved), STYLE E landscape 1920x1080, built with rig.py + beats.py.
100 % animation (rule 5.6b), NO subtitles (4.1), day = bright rooms / morning = sun in the window (5.3),
pace: a change every 1.5-2.5 s (cuts + camera moves), shadow voice = Grav one take (3.1), export 1K (5.1).
Gate:   python3 ../scripts/body_gate.py ep1_v5_e.py
Render: python3 ../scripts/style_e.py ep1_v5_e.py WORK     (WORK/vo/shadow1-8 + dee1-6 .wav + lines.json)
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import numpy as np, cv2
from style_e import *
import kit_v4 as K
import rig, beats

TOT = 202.0
F = FLOOR                                     # 905
INKC = (60, 50, 50)

# ---------------- helpers (motion graphics + camera) ----------------
def cam(fr, cx, cy, z):
    """camera: zoom z around (cx, cy), that point moves toward the frame centre (a close-up without re-staging)"""
    if z <= 1.001: return fr
    tx = W / 2 - cx * z; ty = H / 2 - cy * z
    tx = min(0, max(W - W * z, tx)); ty = min(0, max(H - H * z, ty))
    M = np.float32([[z, 0, tx], [0, z, ty]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def push(u, d, a=1.0, b=1.08): return a + (b - a) * seg(u, 0, d)

def monitor(fr, s, glow=True, x0=1032, y0=442, x1=1388, y1=638):
    rrect(fr, x0, y0, x1, y1, (120, 150, 170), 4)
    if glow: rrect(fr, x0 + 10, y0 + 10, x1 - 10, y1 - 10, (150, 175, 190), 4)
    text(fr, s, (x0 + x1) / 2, (y0 + y1) / 2, 70, weight='Bold', col=(250, 250, 250))

def mmss(sec): sec = max(0, int(sec)); return f'{sec // 60:02d}:{sec % 60:02d}'

def door_light(fr, k=1.0, col=(235, 120, 200)):
    g = np.zeros_like(fr); cv2.rectangle(g, (1366, F - 10), (1544, F), col, -1)
    cv2.ellipse(g, (1455, F + 10), (260, 40), 0, 180, 360, col, -1, cv2.LINE_AA)
    fr += cv2.GaussianBlur(g, (0, 0), 18) * 0.9 * k

def desk_note(fr, x, y, labels, w=150, h=105):
    for i, s in enumerate(labels):
        x0 = x + i * (w + 6)
        cv2.fillPoly(fr, [np.array([[x0 + 14, y - h], [x0 + w + 14, y - h], [x0 + w, y], [x0, y]], np.int32)], (196, 226, 240), cv2.LINE_AA)
        if s: paste(fr, text_img(s, 30, handw=True, col=K.INK), x0 + w / 2 + 6, y - h + 28)

def note(lines, reveal=1.0, hand=True, size=None):
    fr = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(fr, lines, reveal=reveal, hand=hand) if size is None else K.notebook_pov(fr, lines, reveal=reveal, hand=hand, size=size)
    return fr

def fade(fr, k): fr *= (1 - k); return fr

def room(name, k_dark=1.0): return bg_of(name).copy() * k_dark

RULE = ('RULE: 90 MIN A DAY - PHONE IN ANOTHER ROOM', 52, None)

# ======================= ACT 1: NOT TODAY =======================
# P1 0-4  POV notebook: the rule, then DAY 2 / 66
def p1a(t, u, d, c): return finish(note([RULE, ('DAY 2 / 66', 120, None)], reveal=0.2 + 0.5 * seg(u, 0, d)), t, push(u, d, 1.0, 1.04), beat=False)
def p1b(t, u, d, c):
    fr = note([RULE, ('DAY 2 / 66', 120, None)], reveal=0.7 + 0.3 * seg(u, 0, d * 0.8))
    return finish(cam(fr, 560, 330, 1.35 + 0.08 * u / d), t, beat=False)

# P2 4-8  the DREAM: bright sunny desk, timer running, no shadow
deeDream = rig.Actor('dee', x=900, feet=F, sc=1.0, name='deeDream').key(-1, 'sitreach', mood='calm')
for i in range(3): deeDream.key(4.4 + i * 1.2, None, ra=(-55 + 8 * (i % 2), -80), dur=0.35)
def dream_desk(t, timer):
    fr = room('deskday'); monitor(fr, timer); deeDream.draw(fr, t); return K.dream(fr, 1.0)
def p2a(t, u, d, c): return finish(dream_desk(t, mmss(3492 - u)), t, push(u, d, 1.0, 1.05), beat=False)
def p2b(t, u, d, c): return finish(cam(dream_desk(t, mmss(3490 - u)), 1210, 540, 1.7), t, beat=False)

# P3 8-15  hall: dead washing machine, puddle; the shadow rises behind him, hand on his shoulder
dee3 = rig.Actor('dee', x=1250, feet=F, sc=1.0, name='dee3').key(-1, 'walk', mood='idle')
dee3.walk(8.0, 9.6, 820); dee3.key(9.7, 'idle', mood='shock'); dee3.face(10.4, 'shock:l')
sh3 = rig.Shadow(cx=560, base=F + 40, h=760, name='sh3')
sh3.set(-1e8, 0.0, alpha=0.0, eyes=0.0); sh3.emerge(10.0, 11.2).lean_to(10.8, 15.0, dee3, 'ear_l').whisper(10.6, 13.6)
sh3.say(10.6, 'shadow1', "We can't work like this. Not today.")
def hall_wash(t):
    fr = room('hallday'); K.washer(fr, 170); K.puddle(fr, 420, 930); return fr
def p3_draw(t):
    fr = hall_wash(t); sh3.draw(fr, t); dee3.draw(fr, t); sh3.draw_front(fr, t); return fr
def p3a(t, u, d, c): return finish(p3_draw(t), t, beat=False)
def p3b(t, u, d, c): return finish(cam(p3_draw(t), 720, 480, 1.25 + 0.1 * u / d), t, beat=False)
def p3c(t, u, d, c): return finish(cam(p3_draw(t), 780, 380, 1.9), t, beat=False)

# P4 15-26  fast montage: new box, clock to 12, timer only 00:30, hand drifts 3x, FOCUS 3/10
dee4 = rig.Actor('dee', x=1500, feet=F, sc=1.0, name='dee4').key(-1, 'reach', mood='determined')
dee4.walk(15.0, 16.9, 1150)
def p4a(t, u, d, c):
    fr = room('hallday'); K.washer(fr, 170); bx = 1500 - 350 * seg(u, 0, d) - 180; K.box(fr, int(bx)); dee4.draw(fr, t)
    return finish(fr, t, push(u, d, 1.0, 1.05), beat=False)
def p4b(t, u, d, c):
    fr = room('deskday'); clock(fr, 960, 470, 230, int(9 + 3 * seg(u, 0, d)) % 12, int(720 * seg(u, 0, d)) % 60)
    return finish(fr, t, push(u, d, 1.05, 1.12), beat=False)
dee4b = rig.Actor('dee', x=900, feet=F, sc=1.0, name='dee4b').key(-1, 'sitreach', mood='tired').key(19.6, 'sitthink', mood='tired:d')
def p4c(t, u, d, c):
    fr = room('deskday'); monitor(fr, mmss(30 - 0) if u < 1.0 else '00:30'); dee4b.draw(fr, t)
    return finish(cam(fr, 1000, 520, 1.15 + 0.08 * u / d), t, beat=False)
dee4d = rig.Actor('dee', x=900, feet=F, sc=1.0, name='dee4d').key(-1, 'sitreach', mood='tired:r')
for i in range(3): dee4d.reach(20.7 + i * 0.8, 21.2 + i * 0.8, 'l', (700, 690), ramp=0.25)
def p4d(t, u, d, c):
    fr = room('deskday'); monitor(fr, '00:30', glow=False); dee4d.draw(fr, t)
    return finish(cam(fr, 760, 620, 1.6), t, beat=False)
def p4e(t, u, d, c):
    n = 1 + min(2, int(u / 0.9)); fr = note([('URGES:  ' + '  '.join(['|'] * n), 110, None), ('FOCUS 3 / 10', 120, None)], reveal=0.55 + 0.45 * seg(u, 0.8, d), hand=True)
    return finish(fr, t, push(u, d, 1.0, 1.05), beat=False)

# P5 26-36  night: DAY 2 page empty; the shadow's long arm closes the notebook gently
dee5 = rig.Actor('dee', x=820, feet=F, sc=1.0, name='dee5').key(-1, 'sitthink', mood='tired')
dee5.face(30.5, 'sad:d'); dee5.key(33.6, 'sit', mood='sleep', dur=0.8)
sh5 = rig.Shadow(cx=1180, base=F, h=820, name='sh5')
sh5.set(-1e8, 0.0, alpha=0.0, eyes=0.0); sh5.emerge(26.6, 28.2).lean_to(27.6, 33.5, dee5, 'ear_r').whisper(28.2, 32.6)
sh5.say(28.2, 'shadow2', "Leave the page. Nobody's counting but you, and you're tired.")
def eve(t, closed=0.0):
    fr = room('deskeve') * (1 - 0.5 * closed); w = 150 * (1 - 0.92 * closed)
    desk_note(fr, 1060, 700, ['DAY 2', ''] if closed < 0.5 else ['', ''], w=max(12, w))
    sh5.draw(fr, t); dee5.draw(fr, t); sh5.draw_front(fr, t); return fr
ARM5 = lambda u: [(1260, 470), (1230 - 30 * u, 560 + 60 * u), (1150, 640 + 40 * u)]
def p5a(t, u, d, c): return finish(K.grade(eve(t), 0.85, cold=0.4), t, push(u, d, 1.0, 1.05), beat=False)
def p5b(t, u, d, c): return finish(cam(K.grade(eve(t), 0.85, cold=0.4), 860, 420, 1.8), t, beat=False)
def p5c(t, u, d, c):
    k = seg(u, 0.3, d - 0.4); fr = eve(t, closed=k)
    sl, sr = K.shoulders(1180, F, 820, -120); K.shadow_arm(fr, t, sr, ARM5(k), 820)
    return finish(cam(K.grade(fr, 0.85, cold=0.4), 1150, 620, 1.7), t, beat=False)
def p5d(t, u, d, c): return finish(fade(K.grade(eve(t, 1.0), 0.8, cold=0.5), 0.8 * seg(u, 0.5, d)), t, push(u, d, 1.05, 1.0), beat=False)

# ======================= ACT 2: PLAY IT AGAIN =======================
# P6 36-41  morning, sun in the window, DAY 3 sticky; phone dark in his hand; red scribble = the fight
dee6 = rig.Actor('dee', x=840, feet=F, sc=1.0, name='dee6').key(-1, 'bedphone', mood='sad:d')
dee6.face(38.8, 'sad'); dee6.lean(39.0, 4, 0.6)
def morning(t, k=1.0):
    fr = room('bedmorning'); K.sticky(fr, 1140, 420, 'DAY 3', 140, 5); clock(fr, 1650, 230, 44, 8, int(10 + (t - 36) * 0.5) % 60); return fr
def p6a(t, u, d, c):
    fr = morning(t); dee6.draw(fr, t); return finish(fr, t, push(u, d, 1.0, 1.04), beat=False)
def p6b(t, u, d, c):
    fr = morning(t); dee6.draw(fr, t)
    if (u * 6) % 1 < 0.75: K.scribble(fr, t, 880, 250, 90, 42, alpha=seg(u, 0.2, 0.6))
    return finish(cam(fr, 860, 380, 1.7), t, beat=False)

# P7 41-48  the red thread leaves his head and loops the room; the shadow at his ear
dee7 = rig.Actor('dee', x=840, feet=F, sc=1.0, name='dee7').key(-1, 'bedphone', mood='sad:d')
sh7 = rig.Shadow(cx=470, base=F, h=860, name='sh7')
sh7.set(-1e8, 0.0, alpha=0.0, eyes=0.0); sh7.emerge(41.0, 42.0).lean_to(41.6, 48.0, dee7, 'ear_l').whisper(42.4, 46.0)
sh7.say(42.4, 'shadow3', 'Play it again. Just once more, then we let it go.')
LOOP7 = [(850, 250), (1100, 160), (1500, 300), (1700, 600), (1300, 820), (700, 700), (500, 400), (860, 230)]
def p7_draw(t, rev):
    fr = morning(t); sh7.draw(fr, t); dee7.draw(fr, t); sh7.draw_front(fr, t)
    K.threads(fr, [LOOP7], 5, 1.0, reveal=rev); return fr
def p7a(t, u, d, c): return finish(cam(p7_draw(t, seg(u, 0.5, d)), 760, 420, 1.3), t, beat=False)
def p7b(t, u, d, c): return finish(p7_draw(t, 1.0), t, push(u, d, 1.0, 1.06), beat=False)

# P8 48-58  the loop: faster each time, one hour gone, tired face
def loop_room(t, n, cold=0.4):
    fr = room('bedday') * 0.75
    paths = [K.thread_path(s, (700, 420), (60, 120, 1860, 960), 9) for s in range(n)]
    K.threads(fr, paths, 4, 0.9); return K.grade(fr, 0.9, cold=cold)
def p8_clock(t, u, d, c):
    fr = loop_room(t, 5); ang = 360 * seg(t, 48, 58)
    clock(fr, 960, 520, 240, int(9 + ang / 360) % 12, int(ang / 6) % 60)
    return finish(fr, t, push(u, d, 1.0, 1.06), beat=False)
def p8_face(t, u, d, c):
    fr = loop_room(t, int(4 + (t - 48) * 0.8)); K.closeup(fr, 'tired', 1150, 560, 330)
    return finish(fr, t, push(u, d, 1.0, 1.05), beat=False)
def p8_wide(t, u, d, c):
    fr = loop_room(t, int(6 + (t - 48) * 1.0)); dee8.draw(fr, t)
    return finish(fr, t, 1.0, beat=False)
dee8 = rig.Actor('dee', x=840, feet=F, sc=1.0, name='dee8').key(-1, 'bedphone', mood='tired:d')

# P9 58-66  two empty pages; the shadow sits in HIS chair
sh9 = rig.Shadow(cx=1350, base=F, h=700, name='sh9')
sh9.say(60.4, 'shadow4', "Wait. Your head isn't quiet yet.")
dee9 = rig.Actor('dee', x=470, feet=F, sc=1.0, name='dee9').key(-1, 'sad', mood='sad:r')
dee9.walk(58.0, 59.0, 470); dee9.lean(62.0, 3, 0.6)
def desk9(t):
    fr = room('deskday') * 0.8; K.chair(fr, 1350); sh9.draw(fr, t)
    desk_note(fr, 800, 700, ['DAY 2', 'DAY 3'], 170, 115); dee9.draw(fr, t); return K.grade(fr, 0.85, cold=0.5)
def p9a(t, u, d, c): return finish(cam(desk9(t), 960, 640, 2.1 - 0.2 * u / d), t, beat=False)
def p9b(t, u, d, c): return finish(desk9(t), t, push(u, d, 1.0, 1.05), beat=False)
def p9c(t, u, d, c): return finish(cam(desk9(t), 520, 420, 1.8), t, beat=False)

# P10 66-80  THE LOW: darkest frame, buried in red thread, the shadow at its biggest wraps him
dee10 = rig.Actor('dee', x=760, feet=F, sc=1.0, name='dee10').key(-1, 'bedsit', mood='sad:d', tilt=12)
sh10 = rig.Shadow(cx=820, base=F + 60, h=1000, name='sh10')
sh10.set(-1e8, 0.0, alpha=0.0, eyes=0.0); sh10.emerge(66.2, 68.0).touch(68.4, 80.0, 'l', dee10, 'shoulder_l').touch(68.8, 80.0, 'r', dee10, 'shoulder_r').whisper(69.0, 73.0)
sh10.say(69.0, 'shadow5', "Shh. We can't work like this. Rest today.")
PATH10 = [K.thread_path(s + 40, (760, 600), (200, 300, 1500, 980), 8) for s in range(16)]
def low(t):
    fr = room('bednight') * 0.55; K.threads(fr, PATH10, 4, 0.75, glow=0.6)
    sh10.draw(fr, t); dee10.draw(fr, t); sh10.draw_front(fr, t); return K.grade(fr, 0.75, cold=1.0)
def p10a(t, u, d, c): return finish(low(t), t, push(u, d, 1.0, 1.06), beat=False)
def p10b(t, u, d, c): return finish(cam(low(t), 780, 480, 1.6 + 0.1 * u / d), t, beat=False)
def p10c(t, u, d, c): return finish(fade(low(t), 0.55 * seg(u, 0, d)), t, push(u, d, 1.06, 1.0), beat=False)

# P11 80-84  study card
def p11(t, u, d, c):
    fr = np.zeros((H, W, 3), np.float32)
    K.card(fr, 'People wrote down their worries for 10 days.\nAbout 91% never came true.', 74); fr *= seg(u, 0, 0.6)
    paste(fr, text_img('LaFreniere & Newman, 2020', 34, 'SemiBold', (150, 150, 155)), W / 2, 820, alpha=seg(u, 1.0, 1.6))
    return finish(fr, t, 1.0, beat=False)

# ======================= ACT 3: DID IT HAPPEN? =======================
# P12 84-92  he pulls ONE thread out and looks at it; writes the question
dee12 = rig.Actor('dee', x=860, feet=F, sc=1.0, name='dee12').key(-1, 'idle', mood='think').key(84.6, 'reach', mood='think:r')
dee12.say(86.2, 'dee1', 'Did this happen?')
def p12_room(t, k):
    fr = room('bedday') * (0.6 + 0.2 * k); K.threads(fr, [K.thread_path(s + 40, (760, 600), (200, 300, 1500, 980), 8) for s in range(10)], 4, 0.6)
    dee12.draw(fr, t); K.threads(fr, [[(1000, 560), (1080, 520), (1160, 560), (1220, 500)]], 7, 1.0, glow=1.4); return fr
def p12a(t, u, d, c): return finish(p12_room(t, 0), t, push(u, d, 1.0, 1.05), beat=False)
def p12b(t, u, d, c): return finish(cam(p12_room(t, 0.2), 1020, 440, 1.8), t, beat=False)
def p12c(t, u, d, c):
    return finish(note([('DID IT HAPPEN,', 74, None), ('OR IS IT ONLY IN MY HEAD?', 74, None)], reveal=0.15 + 0.85 * seg(u, 0, d - 0.4)), t, beat=False)

# P13 92-99  "No." the threads snap one by one, the room clears, the shadow shrinks
dee13 = rig.Actor('dee', x=1000, feet=F, sc=1.0, name='dee13').key(-1, 'idle', mood='determined')
dee13.say(93.4, 'dee2', 'No.'); dee13.key(93.4, None, tilt=-4, dur=0.3)
sh13 = rig.Shadow(cx=380, base=F, h=620, name='sh13'); sh13.loom(94.0, 99.0, 300)
def clear(t):
    k = seg(t, 93.6, 98.5); fr = room('bedday') * (0.6 + 0.4 * k)
    n = int(10 * (1 - k)); K.threads(fr, [K.thread_path(s + 40, (760, 600), (200, 300, 1500, 980), 6) for s in range(n)], 4, 0.5)
    for s in range(int(8 * (1 - k))):
        r = np.random.default_rng(s); x, y = r.uniform(300, 1600), r.uniform(250, 800) + 200 * k
        K.threads(fr, [[(x, y), (x + 50, y + 25), (x + 90, y + 10)]], 4, 0.5 * (1 - k))
    sh13.draw(fr, t); dee13.draw(fr, t); return fr
def p13a(t, u, d, c): return finish(cam(clear(t), 1000, 380, 1.9), t, beat=False)
def p13b(t, u, d, c): return finish(clear(t), t, push(u, d, 1.0, 1.04), beat=False)
def p13c(t, u, d, c): return finish(cam(clear(t), 640, 540, 1.35), t, beat=False)

# P14 99-106  "Move." he carries the phone past the shadow in the doorway
dee14 = rig.Actor('dee', x=500, feet=F, sc=1.0, name='dee14').key(-1, 'walk', mood='determined').hold(-1, 'r', 'phone')
dee14.walk(99.0, 101.2, 1150); dee14.key(101.3, 'idle', mood='determined:r'); dee14.say(102.0, 'dee3', 'Move.')
dee14.walk(103.6, 105.6, 1560)
sh14 = rig.Shadow(cx=1455, base=F, h=700, name='sh14'); sh14.loom(103.4, 105.0, 380).set(103.4, 1.2, cx=1680)
def hall14(t): fr = room('hallday'); sh14.draw(fr, t); dee14.draw(fr, t); return fr
def p14a(t, u, d, c): return finish(hall14(t), t, push(u, d, 1.0, 1.04), beat=False)
def p14b(t, u, d, c): return finish(cam(hall14(t), 1250, 420, 1.8), t, beat=False)
def p14c(t, u, d, c): return finish(hall14(t), t, push(u, d, 1.04, 1.0), beat=False)

# ======================= ACT 4: ONE LOOK =======================
# P15 106-112  timer 90:00 starts, DAY 3 / URGES:
dee15 = rig.Actor('dee', x=900, feet=F, sc=1.0, name='dee15').key(-1, 'sitreach', mood='determined')
for i in range(4): dee15.key(108.0 + i * 0.9, None, ra=(-55 + 8 * (i % 2), -80), dur=0.3)
def p15a(t, u, d, c):
    fr = room('deskday'); monitor(fr, mmss(5400 - u)); return finish(cam(fr, 1210, 540, 2.0), t, beat=False)
def p15b(t, u, d, c):
    fr = room('deskday'); monitor(fr, mmss(5398 - u)); dee15.draw(fr, t); return finish(fr, t, push(u, d, 1.0, 1.05), beat=False)
def p15c(t, u, d, c): return finish(note([('DAY 3 / 66', 100, None), ('URGES:', 100, None)], reveal=0.2 + 0.8 * seg(u, 0, d - 0.3)), t, beat=False)

# P16 112-120  match cut: the dream desk becomes real (bright, solid). The shadow at knee height.
dee16 = rig.Actor('dee', x=900, feet=F, sc=1.0, name='dee16').key(-1, 'sitreach', mood='calm')
for i in range(6): dee16.key(112.3 + i * 1.2, None, ra=(-55 + 8 * (i % 2), -80), dur=0.3)
deeD16 = rig.Actor('dee', x=900, feet=F, sc=1.0, name='deeD16').key(-1, 'sitreach', mood='calm')
sh16 = rig.Shadow(cx=1300, base=F, h=300, name='sh16')
def real_desk(t, timer):
    fr = room('deskday'); monitor(fr, timer); sh16.draw(fr, t); dee16.draw(fr, t); return K.grade(fr, 1.05, warm=0.5)
def p16a(t, u, d, c):
    if u < 1.3:                                          # the dream... then a flash cut: it is real now
        fr = room('deskday'); monitor(fr, '58:12'); deeD16.draw(fr, t); return finish(K.dream(fr, 1.0), t, push(u, d, 1.0, 1.04), beat=False)
    fr = real_desk(t, '41:07'); fr += 120 * (1 - seg(u, 1.3, 1.7))
    return finish(fr, t, push(u, d, 1.0, 1.04), beat=False)
def p16b(t, u, d, c): return finish(cam(real_desk(t, mmss(2467 - u)), 1050, 600, 1.7), t, beat=False)
def p16c(t, u, d, c): return finish(cam(real_desk(t, mmss(2464 - u)), 1250, 760, 1.6), t, beat=False)

# P17 120-130  phone light under the other room's door; the shadow grows back; "Not today."
dee17 = rig.Actor('dee', x=520, feet=F, sc=1.0, name='dee17').key(-1, 'think', mood='tired:r')
dee17.key(126.6, 'idle', mood='determined:r'); dee17.say(127.0, 'dee4', 'Not today.')
sh17 = rig.Shadow(cx=1455, base=F, h=380, name='sh17'); sh17.loom(120.6, 122.4, 860).set(120.6, 1.6, cx=780).lean_to(122.0, 126.8, dee17, 'ear_r').whisper(122.2, 126.4)
sh17.say(122.2, 'shadow6', 'One look. Just one, and then we get back to work. Promise.')
sh17.loom(127.4, 129.4, 320)
def hall17(t):
    fr = room('hallday') * 0.9; door_light(fr, 0.6 + 0.4 * abs(math.sin(t * 3)) if t < 127 else 0.3)
    sh17.draw(fr, t); dee17.draw(fr, t); sh17.draw_front(fr, t); return fr
def p17a(t, u, d, c): return finish(cam(hall17(t), 1455, 820, 2.0 - 0.6 * seg(u, 0, d)), t, beat=False)
def p17b(t, u, d, c): return finish(hall17(t), t, push(u, d, 1.0, 1.05), beat=False)
def p17c(t, u, d, c): return finish(cam(hall17(t), 620, 420, 1.8), t, beat=False)
def p17d(t, u, d, c): return finish(hall17(t), t, push(u, d, 1.05, 1.0), beat=False)

# P18 130-138  his hand goes toward the door, stops, comes back; one more line
dee18 = rig.Actor('dee', x=1000, feet=F, sc=1.0, name='dee18').key(-1, 'idle', mood='determined:r')
dee18.reach(130.6, 132.4, 'r', (1290, 580), ramp=0.6); dee18.face(132.0, 'determined')
sh18 = rig.Shadow(cx=1470, base=F, h=420, name='sh18'); sh18.loom(132.6, 134.0, 300)
def hall18(t): fr = room('hallday'); door_light(fr, 0.4); sh18.draw(fr, t); dee18.draw(fr, t); return fr
def p18a(t, u, d, c): return finish(cam(hall18(t), 1180, 520, 1.35), t, beat=False)
def p18b(t, u, d, c): return finish(cam(hall18(t), 1150, 470, 1.6), t, beat=False)
def p18c(t, u, d, c): return finish(note([('DAY 3 / 66', 100, None), ('URGES:  |  |', 100, None)], reveal=0.75 + 0.25 * seg(u, 0, d - 0.6)), t, beat=False)

# P19 138-150  00:00; the page; tiny shadow; "Yes."
def p19a(t, u, d, c):
    fr = room('deskday'); fl = (u * 4) % 1 < 0.6; monitor(fr, '00:00', glow=fl); return finish(cam(fr, 1210, 540, 1.9), t, beat=False)
sh19 = rig.Shadow(cx=1560, base=830, h=330, name='sh19')
sh19.say(141.0, 'shadow7', 'Three out of ten. Was it really worth all that?')
def page19(t, circ):
    fr = note([('DAY 3 / 66', 90, None), ('120 MIN   URGES 2', 90, None), ('FOCUS 3 / 10', 90, None)], hand=False)
    if circ > 0: cv2.ellipse(fr, (405, 385), (95, 58), -3, 0, 340 * circ, (60, 50, 50), 5, cv2.LINE_AA)
    sh19.draw(fr, t); return fr
def p19b(t, u, d, c): return finish(page19(t, 0), t, push(u, d, 1.0, 1.05), beat=False)
def p19c(t, u, d, c): return finish(cam(page19(t, seg(u, 0.3, d - 0.3)), 420, 400, 1.6), t, beat=False)
dee19 = rig.Actor('dee', x=900, feet=F, sc=1.0, name='dee19').key(-1, 'sitthink', mood='determined').key(146.6, 'sit', mood='determined')
dee19.say(146.9, 'dee5', 'Yes.')
def p19d(t, u, d, c):
    fr = room('deskday'); monitor(fr, '00:00', glow=False); dee19.draw(fr, t); return finish(cam(fr, 900, 400, 1.7), t, beat=False)

# P20 150-157  he fills the empty DAY 2 page: written a day late
def p20a(t, u, d, c):
    return finish(note([('DAY 2 / 66', 100, None), ('90 MIN', 90, None), ('written a day late', 80, (150, 40, 40))], reveal=0.15 + 0.85 * seg(u, 0, d * 0.75)), t, push(u, d, 1.0, 1.04), beat=False)

# ======================= ACT 5: I JUST DID =======================
# P21 157-169  day: he picks up the phone, smiling; the sunny desk is real; one red thread rolled into his pocket
dee21 = rig.Actor('dee', x=1250, feet=F, sc=1.0, name='dee21').key(-1, 'reach', mood='happy:r')
dee21.hold(158.4, 'r', 'phone'); dee21.key(158.6, 'idle', mood='happy'); dee21.walk(159.0, 160.0, 900)
def p21a(t, u, d, c): fr = room('hallday'); dee21.draw(fr, t); return finish(K.grade(fr, 1.08, warm=0.6), t, push(u, d, 1.0, 1.05), beat=False)
dee21b = rig.Actor('dee', x=900, feet=F, sc=1.0, name='dee21b').key(-1, 'idle', mood='happy').key(164.0, 'reach', mood='calm:r')
def desk21(t, roll):
    fr = room('deskday'); monitor(fr, '00:00', glow=False); dee21b.draw(fr, t)
    if roll < 1:
        hx, hy = dee21b.joint(t, 'hand_r')
        for i in range(3): cv2.circle(fr, (int(hx), int(hy)), int((14 + i * 7) * (1 - roll)) + 1, (36, 36, 226), 3, cv2.LINE_AA)
    return K.grade(fr, 1.12, warm=0.8)
def p21b(t, u, d, c): return finish(desk21(t, 0), t, push(u, d, 1.0, 1.05), beat=False)
def p21c(t, u, d, c): return finish(cam(desk21(t, seg(u, 0.5, d - 0.3)), 980, 470, 1.6), t, beat=False)
def p21d(t, u, d, c): return finish(desk21(t, 1.0), t, push(u, d, 1.05, 1.0), beat=False)

# P22 169-181  night: the shadow cat-sized, sleepy. "I just did." Light off.
dee22 = rig.Actor('dee', x=840, feet=F, sc=1.0, name='dee22').key(-1, 'bedsit', mood='calm')
dee22.face(174.6, 'determined:l'); dee22.say(175.0, 'dee6', 'I just did.'); dee22.reach(177.0, 179.0, 'r', (1130, 640), ramp=0.6)
sh22 = rig.Shadow(cx=380, base=790, h=230, name='sh22'); sh22.set(171.0, 0.5, eyes=0.45)
sh22.say(171.2, 'shadow8', "Tomorrow... we can't work like this.")
def night22(t, off):
    fr = room('bednight') * 0.85; clock(fr, 1650, 230, 44, 23, 30)
    cv2.line(fr, (1130, 640), (1130, 745), (60, 60, 66), 6); cv2.ellipse(fr, (1130, 630), (50, 26), 0, 0, 360, (90, 140, 190), -1, cv2.LINE_AA)
    sh22.draw(fr, t); dee22.draw(fr, t); return fade(fr, 0.85 * off)
def p22a(t, u, d, c): return finish(night22(t, 0), t, push(u, d, 1.0, 1.04), beat=False)
def p22b(t, u, d, c): return finish(cam(night22(t, 0), 400, 720, 2.0), t, beat=False)
def p22c(t, u, d, c): return finish(cam(night22(t, 0), 860, 420, 1.7), t, beat=False)
def p22d(t, u, d, c): return finish(night22(t, seg(u, 0.8, 1.2)), t, beat=False)

# P23 181-187  the question card; P24 187-202 logo only
def p23(t, u, d, c):
    fr = np.zeros((H, W, 3), np.float32); K.card(fr, 'DID IT HAPPEN,\nOR IS IT ONLY IN YOUR HEAD?', 92); fr *= seg(u, 0, 0.8) * (1 - seg(u, d - 0.5, d))
    return finish(fr, t, push(u, d, 1.0, 1.12), beat=False)
_LOGO = None
def p24(t, u, d, c):
    global _LOGO
    fr = np.zeros((H, W, 3), np.float32) + 14
    if _LOGO is None:
        lg = cv2.imread(os.path.join(HERE, '..', '..', '..', 'media', 'channel', 'logo.png')).astype(np.float32); lg = cv2.resize(lg, (420, 420))
        m = np.zeros((420, 420), np.float32); cv2.circle(m, (210, 210), 205, 1, -1, cv2.LINE_AA); _LOGO = (lg, m[..., None])
    lg, m = _LOGO; a = seg(u, 0, 1.0); y0 = 330
    sub = fr[y0:y0 + 420, 750:1170]; sub[:] = sub * (1 - m * a) + lg * m * a
    return finish(fr, t, 1.0, grain=False, beat=False)

# ---------------- timeline (a change every ~1.5-3 s; P10 + P22 the only holds) ----------------
SHOTS = [
    (0.0, 2.0, p1a), (2.0, 4.0, p1b),
    (4.0, 6.2, p2a), (6.2, 8.0, p2b),
    (8.0, 10.2, p3a), (10.2, 12.8, p3b), (12.8, 15.0, p3c),
    (15.0, 17.0, p4a), (17.0, 18.5, p4b), (18.5, 20.5, p4c), (20.5, 23.0, p4d), (23.0, 26.0, p4e),
    (26.0, 28.5, p5a), (28.5, 31.0, p5b), (31.0, 33.6, p5c), (33.6, 36.0, p5d),
    (36.0, 38.5, p6a), (38.5, 41.0, p6b),
    (41.0, 44.5, p7a), (44.5, 48.0, p7b),
    (48.0, 49.8, p8_wide), (49.8, 51.4, p8_clock), (51.4, 52.8, p8_face), (52.8, 54.0, p8_wide), (54.0, 55.0, p8_clock), (55.0, 56.0, p8_face), (56.0, 58.0, p8_wide),
    (58.0, 60.2, p9a), (60.2, 63.2, p9b), (63.2, 66.0, p9c),
    (66.0, 69.5, p10a), (69.5, 73.5, p10b), (73.5, 76.5, p10a), (76.5, 80.0, p10c),
    (80.0, 84.0, p11),
    (84.0, 86.0, p12a), (86.0, 88.6, p12b), (88.6, 92.0, p12c),
    (92.0, 94.6, p13a), (94.6, 97.0, p13b), (97.0, 99.0, p13c),
    (99.0, 101.4, p14a), (101.4, 103.4, p14b), (103.4, 106.0, p14c),
    (106.0, 108.0, p15a), (108.0, 110.0, p15b), (110.0, 112.0, p15c),
    (112.0, 114.6, p16a), (114.6, 117.2, p16b), (117.2, 120.0, p16c),
    (120.0, 122.2, p17a), (122.2, 124.6, p17b), (124.6, 126.8, p17c), (126.8, 130.0, p17d),
    (130.0, 132.4, p18a), (132.4, 134.6, p18b), (134.6, 138.0, p18c),
    (138.0, 140.4, p19a), (140.4, 143.0, p19b), (143.0, 146.4, p19c), (146.4, 150.0, p19d),
    (150.0, 157.0, p20a),
    (157.0, 160.4, p21a), (160.4, 163.0, p21b), (163.0, 166.0, p21c), (166.0, 169.0, p21d),
    (169.0, 171.0, p22a), (171.0, 174.4, p22b), (174.4, 177.0, p22c), (177.0, 181.0, p22d),
    (181.0, 187.0, p23), (187.0, TOT, p24),
]

VO = [(10.6, 'shadow1', "We can't work like this. Not today."), (28.2, 'shadow2', "Leave the page. Nobody's counting but you, and you're tired."),
      (42.4, 'shadow3', 'Play it again. Just once more, then we let it go.'), (60.4, 'shadow4', "Wait. Your head isn't quiet yet."),
      (69.0, 'shadow5', "Shh. We can't work like this. Rest today."), (86.2, 'dee1', 'Did this happen?'), (93.4, 'dee2', 'No.'),
      (102.0, 'dee3', 'Move.'), (122.2, 'shadow6', 'One look. Just one, and then we get back to work. Promise.'), (127.0, 'dee4', 'Not today.'),
      (141.0, 'shadow7', 'Three out of ten. Was it really worth all that?'), (146.9, 'dee5', 'Yes.'),
      (171.2, 'shadow8', "Tomorrow... we can't work like this."), (175.0, 'dee6', 'I just did.')]

SFX = [(0.2, 'pen'), (2.1, 'pen'), (4.0, 'whoosh_soft'), (6.2, 'click'), (8.0, 'whoosh_low'), (9.7, 'heartbeat'), (10.2, 'boom'),
       (15.0, 'thud'), (17.0, 'tick'), (18.5, 'click'), (20.7, 'pop'), (21.5, 'pop'), (22.3, 'pop'), (23.1, 'pen'), (26.0, 'whoosh_low'),
       (27.0, 'riser'), (32.6, 'paper'), (33.4, 'thud'), (36.0, 'whoosh_soft'), (38.6, 'heartbeat'), (41.0, 'riser'), (48.0, 'whoosh_low'),
       (49.8, 'tick'), (51.4, 'heartbeat'), (52.8, 'whoosh_soft'), (54.0, 'tick'), (55.0, 'heartbeat'), (56.0, 'whoosh_low'), (58.0, 'paper'),
       (66.0, 'boom'), (67.0, 'heartbeat'), (80.0, 'ding'), (84.0, 'whoosh_soft'), (85.6, 'snap'), (88.7, 'pen'), (93.7, 'snap'), (94.5, 'snap'),
       (95.3, 'snap'), (96.1, 'snap'), (99.0, 'whoosh_soft'), (105.6, 'thud'), (106.1, 'click'), (110.1, 'pen'), (112.0, 'whoosh_soft'),
       (113.3, 'ding'), (120.3, 'vibrate'), (121.4, 'vibrate'), (122.0, 'riser'), (127.6, 'whoosh_low'), (130.4, 'heartbeat'), (134.7, 'pen'),
       (138.2, 'beep'), (140.4, 'paper'), (143.4, 'pen'), (150.1, 'paper'), (150.6, 'pen'), (157.0, 'whoosh_soft'), (158.4, 'click'),
       (163.4, 'snap'), (169.0, 'whoosh_low'), (178.6, 'click'), (181.0, 'boom'), (187.4, 'chime')]
SFX_GAIN = {'boom': 0.28, 'thud': 0.3, 'tick': 0.25, 'pop': 0.2, 'pen': 0.22, 'paper': 0.3, 'whoosh_soft': 0.22, 'whoosh_low': 0.3, 'click': 0.25,
            'heartbeat': 0.4, 'snap': 0.22, 'riser': 0.22, 'vibrate': 0.35, 'beep': 0.2, 'ding': 0.25, 'chime': 0.35}
CUES = [(0.0, 66.5, 'dark_tense_pulse', 0.28), (66.0, 84.0, 'dark_tense_pulse', 0.12), (84.0, 169.5, 'hopeful_felt_piano', 0.30),
        (169.0, 187.0, 'resolve_piano_strings', 0.30)]
QUIET = [(187.0, TOT)]
MUSIC = []
