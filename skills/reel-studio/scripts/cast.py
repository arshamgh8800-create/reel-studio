"""THE CAST - 4 fixed characters, TWO looks: cast.STYLE = 'line' (A LINE, cast5.py, default) or 'pixel'.
(old docstring:) 4 fixed pixel characters for every reel / Short / long video (card: skills/rules-animation/references/cast.md).
Mo = Motivation (orange), Dee = Discipline (blue), Ob = Obsession (red), Lu = Lust / cheap dopamine (purple).
Guests (Ego, Rage, Tal, Rich) only when a topic needs them.

Look (v2, 8 Dec, user's reference): tall "people" sprites ~2.5 heads high, 18x38 grid, eyes with whites + pupils,
brows, real clothes (hoodie / jacket / tank / shirt / suit), coloured (not black) outlines, light-left/dark-right shading.

    import cast
    cast.draw(frame, 'dee', x, y_feet, t, pose='walk', scale=6, label=True)
    cast.card('lu', dark=True)            -> RGBA "character card" for place()
    python3 cast.py sheet out.png         -> preview of everyone in every pose

Poses: idle, walk, run, cheer (arms up), tired (slumped, sweat), down (sat on the floor = quit).
scale = screen pixels per sprite pixel (6 -> ~240 px tall; 4 small crowd; 9-10 hero close-up).
"""
import sys, math, functools
from PIL import Image, ImageDraw
import ui

GW, GH = 18, 38
SKIN = (240, 190, 150)
WHITE, BLACK = (250, 250, 250), (22, 22, 28)

def dk(c, f=0.75): return tuple(int(v * f) for v in c[:3])
def lt(c, f=0.25): return tuple(int(v + (255 - v) * f) for v in c[:3])

CAST = {
 'mo': dict(name='Mo', role='MOTIVATION', col=ui.ORANGE, hair='messy', hc=(250, 200, 70), top='hoodie',
            tc=ui.ORANGE, pc=(80, 86, 110), sc=(245, 245, 245), mouth='grin',
            trait="Starts fastest, loudest. Quits the moment the feeling is gone.", line="LET'S GOOO!"),
 'dee': dict(turn=True, name='Dee', role='DISCIPLINE', col=ui.BLUE, hair='cap', hc=(60, 42, 30), cap=(28, 30, 40),
             top='jacket', tc=ui.BLUE, pc=(40, 44, 62), sc=(30, 30, 36), mouth='flat', watch=True,
             trait="Slow, boring, same pace every day. Never stops. Usually wins.", line="Same time tomorrow."),
 'ob': dict(name='Ob', role='OBSESSION', col=ui.RED, hair='band', hc=(40, 26, 24), band=(245, 245, 245),
            top='tank', tc=ui.RED, pc=(34, 34, 40), sc=(200, 40, 40), mouth='teeth', bags=True,
            trait="Doesn't eat, doesn't sleep, can't stop. Wins big or burns out.", line="Again."),
 'lu': dict(name='Lu', role='LUST', col=(175, 82, 222), hair='slick', hc=(70, 30, 90), top='shirt',
            tc=(175, 82, 222), pc=(36, 30, 50), sc=(20, 20, 24), mouth='smirk', eye=(255, 80, 150), phone=True,
            chain=True, trait="Cheap dopamine. Always one scroll away. Tempts the others off the road.",
            line="Just one more..."),
 # guests
 'ego': dict(name='Ego', role='EGO', col=(255, 214, 10), hair='crown', hc=(80, 50, 30), top='suit',
             tc=(36, 36, 44), tie=(255, 214, 10), pc=(36, 36, 44), sc=(20, 20, 24), mouth='smirk', guest=True,
             trait="Needs to look good. Quits when nobody watches.", line="Watch me."),
 'anger': dict(name='Rage', role='ANGER', col=(200, 30, 30), hair='spiky', hc=(30, 14, 14), top='tshirt',
               tc=(200, 30, 30), pc=(40, 30, 30), sc=(30, 30, 30), mouth='teeth', angry=True, guest=True,
               trait="Explodes fast, burns out faster.", line="ARGH!"),
 'talent': dict(name='Tal', role='TALENT', col=ui.GREEN, hair='short', hc=(90, 60, 36), top='tshirt',
                tc=ui.GREEN, pc=(60, 70, 100), sc=(245, 245, 245), mouth='flat', guest=True,
                trait="Gifted. Skips practice. Gets passed.", line="Easy."),
 'rich': dict(name='Rich', role='BORN RICH', col=(230, 190, 90), hair='swept', hc=(245, 215, 130), top='suit',
              tc=(225, 205, 160), tie=(150, 30, 40), pc=(225, 205, 160), sc=(120, 70, 40), mouth='smirk',
              shades=True, guest=True, trait="Started at the finish line. The joke ending.", line="Oh, a race?"),
}
ORDER = ['mo', 'dee', 'ob', 'lu']
# EXTRAS (user 10 Dec): family, coworkers, crowd. Never named, never leads - the 4 above stay fixed forever.
_X = dict(guest=True, extra=True, trait='', line='', role='')
CAST.update({
 'x_mom': dict(_X, name='Mom', col=(220, 120, 140), hair='long', hc=(90, 55, 40), top='tshirt', tc=(220, 120, 140), pc=(70, 80, 110), sc=(240, 240, 240), mouth='flat'),
 'x_dad': dict(_X, name='Dad', col=(90, 140, 110), hair='short', hc=(60, 50, 45), top='tshirt', tc=(90, 140, 110), pc=(60, 60, 70), sc=(80, 60, 50), mouth='flat'),
 'x_sis': dict(_X, name='Sis', col=(250, 190, 80), hair='long', hc=(40, 30, 30), top='hoodie', tc=(250, 190, 80), pc=(60, 70, 100), sc=(245, 245, 245), mouth='grin'),
 'x_grandpa': dict(_X, name='Grandpa', col=(150, 140, 130), hair='swept', hc=(225, 225, 225), top='shirt', tc=(150, 140, 130), pc=(90, 80, 70), sc=(60, 45, 35), mouth='flat'),
 'x_boss': dict(_X, name='Boss', col=(60, 64, 80), hair='short', hc=(40, 36, 34), top='suit', tc=(60, 64, 80), tie=(180, 40, 50), pc=(60, 64, 80), sc=(30, 30, 34), mouth='flat'),
 'x_coworker': dict(_X, name='Coworker', col=(120, 160, 200), hair='long', hc=(150, 90, 50), top='shirt', tc=(120, 160, 200), pc=(50, 55, 70), sc=(40, 40, 46), mouth='flat'),
 'x_friend': dict(_X, name='Friend', col=(110, 200, 190), hair='spiky', hc=(30, 30, 34), top='tshirt', tc=(110, 200, 190), pc=(60, 60, 80), sc=(240, 240, 240), mouth='grin'),
 'x_stranger1': dict(_X, name='', col=(160, 160, 170), hair='short', hc=(70, 50, 40), top='hoodie', tc=(150, 155, 165), pc=(70, 70, 80), sc=(60, 60, 66), mouth='flat'),
 'x_stranger2': dict(_X, name='', col=(190, 150, 120), hair='long', hc=(200, 160, 90), top='tshirt', tc=(190, 150, 120), pc=(80, 70, 90), sc=(240, 240, 240), mouth='flat'),
})
EXTRAS = [k for k in CAST if k.startswith('x_')]
# SAM = second character (rule 5.2): hand-inked look, parts sheet assets/characters/sam_parts.png (ink='sam' -> sam.py)
CAST['sam'] = dict(name='Sam', role='SECOND CHARACTER', ink='sam', col=(63, 107, 115), hair='sam', hc=(90, 61, 49),
                   skin=(213, 156, 112), tc=(63, 107, 115), sleeve=(74, 124, 133), pc=(38, 52, 90), sc=(74, 47, 37),
                   top='sam', mouth='flat', trait='', line='')

class G:
    def __init__(s): s.p = {}
    def px(s, x, y, c):
        if 0 <= x < GW and 0 <= y < GH: s.p[(x, y)] = c
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.px(x, y, c)

def _hair(g, c, oy):
    h, H2 = c['hc'], lt(c['hc'], 0.2)
    st = c['hair']
    if st == 'messy':
        g.rect(4, 2 + oy, 13, 5 + oy, h)
        for x in (4, 7, 10, 13): g.px(x, 1 + oy, h)
        for x in (5, 8, 11): g.px(x, 0 + oy, H2); g.px(x, 1 + oy, H2)
        for x in (4, 5, 6, 10, 11, 13): g.px(x, 6 + oy, h)
        g.px(4, 7 + oy, h); g.px(13, 7 + oy, h)
    elif st == 'cap':
        cap = c['cap']
        g.rect(4, 4 + oy, 13, 7 + oy, h); g.rect(5, 1 + oy, 12, 4 + oy, cap); g.rect(4, 2 + oy, 13, 4 + oy, cap)
        g.rect(3, 5 + oy, 14, 5 + oy, dk(cap, 0.7)); g.px(8, 2 + oy, lt(cap, 0.3)); g.px(9, 2 + oy, lt(cap, 0.3))
        g.rect(5, 6 + oy, 12, 6 + oy, SKIN)
    elif st == 'band':
        g.rect(4, 1 + oy, 13, 4 + oy, h)
        for x in (5, 9, 12): g.px(x, 0 + oy, h)
        g.rect(3, 5 + oy, 4, 11 + oy, h); g.rect(13, 5 + oy, 14, 11 + oy, h)
        g.rect(4, 5 + oy, 13, 5 + oy, c['band'])
    elif st == 'slick':
        g.rect(4, 2 + oy, 13, 5 + oy, h); g.rect(6, 1 + oy, 13, 1 + oy, h)
        g.px(5, 6 + oy, h); g.px(6, 6 + oy, h); g.px(4, 6 + oy, h); g.px(4, 7 + oy, h); g.px(13, 6 + oy, h)
        g.rect(7, 2 + oy, 11, 2 + oy, lt(h, 0.35))
    elif st == 'crown':
        g.rect(4, 3 + oy, 13, 5 + oy, h); g.px(4, 6 + oy, h); g.px(13, 6 + oy, h)
        gold = (255, 214, 10)
        g.rect(5, 1 + oy, 12, 2 + oy, gold)
        for x in (5, 8, 9, 12): g.px(x, 0 + oy, gold)
        g.px(8, 1 + oy, (232, 60, 60)); g.px(9, 1 + oy, (232, 60, 60))
    elif st == 'spiky':
        g.rect(4, 2 + oy, 13, 5 + oy, h)
        for x in range(3, 15, 2): g.px(x, 1 + oy, h)
        for x in (4, 8, 12): g.px(x, 0 + oy, h)
        g.px(3, 4 + oy, h); g.px(14, 4 + oy, h); g.px(4, 6 + oy, h); g.px(13, 6 + oy, h)
    elif st == 'short':
        g.rect(4, 2 + oy, 13, 5 + oy, h); g.rect(5, 1 + oy, 12, 1 + oy, h)
        for x in (5, 6, 7): g.px(x, 6 + oy, h)
        g.px(4, 6 + oy, h); g.px(13, 6 + oy, h)
    elif st == 'swept':
        g.rect(4, 2 + oy, 13, 5 + oy, h); g.rect(7, 1 + oy, 14, 2 + oy, h); g.px(14, 3 + oy, h)
        g.px(4, 6 + oy, h); g.px(13, 6 + oy, h); g.rect(8, 1 + oy, 12, 1 + oy, lt(h, 0.35))

PX_MOODS = ('happy', 'sad', 'angry', 'shock', 'determined', 'smirk', 'scared', 'calm', 'think', 'sleep', 'zombie')

def _mood_face(g, c, oy, mood, gaze):
    """Pixel mood faces (user 11 Dec: back to pixel cast, but emotions must still read)."""
    br = dk(c['hc'], 0.8) if c['hair'] != 'band' else c['hc']
    eye, lip, sh = c.get('eye', BLACK), (160, 60, 60), dk(SKIN, 0.55)
    gx = {'r': 1, 'dr': 1, 'l': -1, 'dl': -1}.get(gaze, 0)
    def eyes(kind):
        for x0 in (6, 10):
            if kind == 'open' or kind == 'up':
                g.rect(x0, 8 + oy, x0 + 1, 9 + oy, WHITE); pxx = (x0 + 1 if x0 == 6 else x0) + gx
                pxx = min(max(pxx, x0), x0 + 1); g.px(pxx, (8 if kind == 'up' or gaze == 'u' else 9) + oy, eye)
                if gaze not in ('u',) and kind != 'up': g.px(pxx, 8 + oy, eye)
            elif kind == 'wide':
                g.rect(x0, 7 + oy, x0 + 1, 9 + oy, WHITE); g.px(x0 + (1 if x0 == 6 else 0), 8 + oy, eye)
            elif kind == 'happy':
                g.px(x0, 9 + oy, sh); g.px(x0 + 1, 9 + oy, sh); g.px(x0, 8 + oy, SKIN); g.rect(x0, 8 + oy, x0 + 1, 8 + oy, sh); g.px(x0, 9 + oy, SKIN); g.px(x0 + 1, 9 + oy, SKIN)
                g.px(x0 - 0, 9 + oy, sh); g.px(x0 + 1, 9 + oy, sh); g.rect(x0, 8 + oy, x0 + 1, 8 + oy, SKIN); g.px(x0, 8 + oy, sh) if False else None
            elif kind == 'closed':
                g.rect(x0, 9 + oy, x0 + 1, 9 + oy, sh)
            elif kind == 'half':
                g.rect(x0, 9 + oy, x0 + 1, 9 + oy, WHITE); g.px(x0 + (1 if x0 == 6 else 0) + gx if 0 <= gx + (1 if x0 == 6 else 0) <= 1 else x0, 9 + oy, eye)
                g.rect(x0, 8 + oy, x0 + 1, 8 + oy, dk(SKIN, 0.78))
    def brows(kind):
        if kind == 'flat': g.rect(6, 7 + oy, 7, 7 + oy, br); g.rect(10, 7 + oy, 11, 7 + oy, br)
        elif kind == 'angry': g.px(6, 6 + oy, br); g.px(7, 7 + oy, br); g.px(11, 6 + oy, br); g.px(10, 7 + oy, br)
        elif kind == 'sad': g.px(6, 7 + oy, br); g.px(7, 6 + oy, br); g.px(11, 7 + oy, br); g.px(10, 6 + oy, br)
        elif kind == 'raised': g.rect(6, 5 + oy, 7, 5 + oy, br); g.rect(10, 5 + oy, 11, 5 + oy, br)
        elif kind == 'smirk': g.rect(6, 7 + oy, 7, 7 + oy, br); g.rect(10, 6 + oy, 11, 6 + oy, br)
    def mouth(kind):
        if kind == 'flat': g.rect(8, 12 + oy, 9, 12 + oy, lip)
        elif kind == 'grin': g.rect(7, 11 + oy, 10, 12 + oy, lip); g.rect(7, 11 + oy, 10, 11 + oy, WHITE)
        elif kind == 'smile': g.rect(8, 12 + oy, 9, 12 + oy, lip); g.px(7, 11 + oy, lip); g.px(10, 11 + oy, lip)
        elif kind == 'frown': g.rect(8, 11 + oy, 9, 11 + oy, lip); g.px(7, 12 + oy, lip); g.px(10, 12 + oy, lip)
        elif kind == 'o': g.rect(8, 11 + oy, 9, 13 + oy, lip); g.px(8, 12 + oy, (90, 30, 30)); g.px(9, 12 + oy, (90, 30, 30))
        elif kind == 'teeth': g.rect(7, 11 + oy, 10, 12 + oy, WHITE); g.rect(6, 11 + oy, 6, 12 + oy, lip); g.rect(11, 11 + oy, 11, 12 + oy, lip); g.rect(7, 12 + oy, 10, 12 + oy, (200, 200, 200))
        elif kind == 'smirk': g.rect(8, 12 + oy, 10, 12 + oy, lip); g.px(11, 11 + oy, lip)
        elif kind == 'wobble': g.px(7, 12 + oy, lip); g.px(8, 11 + oy, lip); g.px(9, 12 + oy, lip); g.px(10, 11 + oy, lip)
    E, B, M = {'happy': ('closed', 'flat', 'grin'), 'sad': ('open', 'sad', 'frown'), 'angry': ('open', 'angry', 'teeth'),
               'shock': ('wide', 'raised', 'o'), 'determined': ('open', 'angry', 'flat'), 'smirk': ('half', 'smirk', 'smirk'),
               'scared': ('wide', 'sad', 'wobble'), 'calm': ('half', 'flat', 'smile'), 'think': ('up', 'smirk', 'flat'),
               'sleep': ('closed', 'flat', 'smile'), 'zombie': ('half', 'flat', 'flat')}[mood]
    if mood == 'happy':     # ^ ^ eyes
        for x0 in (6, 10): g.px(x0, 9 + oy, sh); g.px(x0 + 1, 8 + oy, sh) if x0 == 6 else g.px(x0 + 1, 9 + oy, sh); g.px(x0 + (1 if x0 == 6 else 0), 8 + oy, sh) if False else None
        for x0 in (6, 10): g.rect(x0, 8 + oy, x0 + 1, 9 + oy, SKIN); g.px(x0, 9 + oy, sh); g.px(x0 + 1, 9 + oy, sh); g.rect(x0, 8 + oy, x0 + 1, 8 + oy, sh) if False else None
        for x0 in (6, 10): g.rect(x0, 8 + oy, x0 + 1, 8 + oy, sh)
    else: eyes(E)
    brows(B); mouth(M)
    if mood in ('zombie',) or c.get('bags'): g.rect(6, 10 + oy, 7, 10 + oy, dk(SKIN, 0.82)); g.rect(10, 10 + oy, 11, 10 + oy, dk(SKIN, 0.82))
    if mood == 'scared': g.px(14, 5 + oy, (140, 210, 255)); g.px(14, 6 + oy, (140, 210, 255))
    if mood == 'angry': g.px(4, 10 + oy, (235, 120, 110)); g.px(13, 10 + oy, (235, 120, 110))

def _head(g, c, oy, pose, gaze=''):
    g.rect(5, 3 + oy, 12, 13 + oy, SKIN); g.rect(4, 5 + oy, 13, 11 + oy, SKIN)
    g.px(3, 8 + oy, SKIN); g.px(14, 8 + oy, SKIN); g.px(3, 9 + oy, dk(SKIN, 0.9)); g.px(14, 9 + oy, dk(SKIN, 0.9))
    if HD: return                                            # face is drawn later on the 2x grid (_hd_face)
    if pose in PX_MOODS and not c.get('shades'):
        _mood_face(g, c, oy, pose, gaze); g.px(9, 10 + oy, dk(SKIN, 0.85)); return
    br = dk(c['hc'], 0.8) if c['hair'] != 'band' else c['hc']
    eye = c.get('eye', BLACK)
    if pose == 'down':                                     # eyes shut
        g.rect(6, 9 + oy, 7, 9 + oy, dk(SKIN, 0.55)); g.rect(10, 9 + oy, 11, 9 + oy, dk(SKIN, 0.55))
    elif c.get('shades'):
        g.rect(5, 8 + oy, 12, 9 + oy, BLACK); g.px(6, 8 + oy, (120, 120, 130)); g.px(10, 8 + oy, (120, 120, 130))
    else:
        low = 1 if pose == 'tired' else 0
        for ex, px_ in ((6, 7), (11, 10)):
            g.px(ex, 8 + oy + low, WHITE); g.px(ex, 9 + oy, WHITE)
            g.px(px_, 8 + oy + low, eye); g.px(px_, 9 + oy, eye)
        if low: g.rect(6, 8 + oy, 7, 8 + oy, dk(SKIN, 0.8)); g.rect(10, 8 + oy, 11, 8 + oy, dk(SKIN, 0.8))
    if c.get('angry'):
        g.px(6, 6 + oy, br); g.px(7, 7 + oy, br); g.px(11, 6 + oy, br); g.px(10, 7 + oy, br)
    elif not c.get('shades'):
        g.rect(6, 7 + oy, 7, 7 + oy, br); g.rect(10, 7 + oy, 11, 7 + oy, br)
    if c.get('bags') and pose != 'down':
        g.rect(6, 10 + oy, 7, 10 + oy, dk(SKIN, 0.82)); g.rect(10, 10 + oy, 11, 10 + oy, dk(SKIN, 0.82))
    g.px(9, 10 + oy, dk(SKIN, 0.85))                        # nose
    m, lip = c['mouth'], (160, 60, 60)
    if pose == 'cheer':
        g.rect(7, 11 + oy, 10, 12 + oy, lip); g.rect(8, 11 + oy, 9, 11 + oy, WHITE)
    elif pose in ('down', 'tired'):
        g.rect(8, 12 + oy, 9, 12 + oy, lip); g.px(7, 13 + oy, dk(SKIN, 0.8)); g.px(10, 13 + oy, dk(SKIN, 0.8))
    elif m == 'grin':
        g.rect(7, 11 + oy, 10, 12 + oy, lip); g.rect(7, 11 + oy, 10, 11 + oy, WHITE)
    elif m == 'teeth':
        g.rect(7, 12 + oy, 10, 12 + oy, WHITE); g.px(6, 12 + oy, lip); g.px(11, 12 + oy, lip)
    elif m == 'smirk':
        g.rect(8, 12 + oy, 10, 12 + oy, lip); g.px(11, 11 + oy, lip)
    else:
        g.rect(8, 12 + oy, 9, 12 + oy, lip)
    if pose == 'tired': g.px(14, 5 + oy, (140, 210, 255)); g.px(14, 6 + oy, (140, 210, 255))

def _body(g, c, oy, pose, arm_l=0, arm_r=0):
    tc, top = c['tc'], c['top']
    g.rect(7, 14 + oy, 10, 14 + oy, dk(SKIN, 0.85))       # neck
    g.rect(4, 15 + oy, 13, 26 + oy, tc); g.rect(5, 14 + oy, 12, 15 + oy, tc)
    sleeve = SKIN if top == 'tank' else tc
    if pose == 'cheer':
        for x0, x1 in ((2, 3), (14, 15)):
            g.rect(x0, 5 + oy, x1, 15 + oy, SKIN if top in ('tshirt', 'tank') else sleeve)
            g.rect(x0, 3 + oy, x1, 4 + oy, SKIN)
            if top == 'tshirt': g.rect(x0, 13 + oy, x1, 15 + oy, tc)
    else:
        for x0, x1, d in ((2, 3, arm_l), (14, 15, arm_r)):
            g.rect(x0, 15 + oy + d, x1, 24 + oy + d, sleeve)
            if top == 'tshirt': g.rect(x0, 19 + oy + d, x1, 24 + oy + d, SKIN)
            g.rect(x0, 25 + oy + d, x1, 26 + oy + d, SKIN)
        if c.get('watch'): g.rect(2, 24 + oy + arm_l, 3, 24 + oy + arm_l, (230, 230, 235))
        if c.get('phone') and pose != 'down':
            ph = 25 + oy + arm_r
            g.rect(15, ph - 3, 16, ph + 1, BLACK); g.rect(16, ph - 2, 16, ph, (120, 230, 255))
    if top == 'hoodie':
        g.rect(5, 14 + oy, 12, 15 + oy, dk(tc, 0.8))
        for x in (7, 10): g.rect(x, 16 + oy, x, 19 + oy, WHITE)
        g.rect(6, 21 + oy, 11, 24 + oy, dk(tc, 0.88))
    elif top == 'jacket':
        g.rect(9, 15 + oy, 9, 26 + oy, lt(tc, 0.45)); g.rect(6, 14 + oy, 11, 14 + oy, dk(tc, 0.75))
        g.px(6, 20 + oy, dk(tc, 0.7)); g.px(12, 20 + oy, dk(tc, 0.7))
    elif top == 'tank':
        g.rect(4, 15 + oy, 5, 17 + oy, SKIN); g.rect(12, 15 + oy, 13, 17 + oy, SKIN); g.rect(7, 15 + oy, 10, 16 + oy, SKIN)
    elif top == 'tshirt':
        g.rect(7, 15 + oy, 10, 15 + oy, dk(tc, 0.8))
    elif top == 'shirt':
        g.rect(8, 15 + oy, 9, 17 + oy, SKIN); g.px(7, 15 + oy, lt(tc, 0.4)); g.px(10, 15 + oy, lt(tc, 0.4))
        for y in (19, 22, 25): g.px(9, y + oy, dk(tc, 0.7))
        if c.get('chain'): g.px(8, 17 + oy, (255, 214, 10)); g.px(9, 18 + oy, (255, 214, 10))
    elif top == 'suit':
        g.rect(7, 15 + oy, 10, 20 + oy, WHITE); g.rect(8, 16 + oy, 9, 21 + oy, c['tie'])
        g.px(6, 16 + oy, dk(tc, 0.7)); g.px(11, 16 + oy, dk(tc, 0.7))
        for y in (22, 24): g.px(9, y + oy, lt(tc, 0.5))

def _legs(g, c, pose):
    pc, sc = c['pc'], c['sc']
    sole = dk(sc, 0.65) if sum(sc) > 200 else lt(sc, 0.25)
    if pose == 'down':
        g.rect(3, 30, 14, 33, pc); g.rect(3, 30, 14, 30, dk(pc, 0.8))
        g.rect(1, 31, 3, 34, sc); g.rect(14, 31, 16, 34, sc); g.rect(1, 34, 3, 34, sole); g.rect(14, 34, 16, 34, sole)
        return
    g.rect(5, 27, 12, 28, pc); g.rect(5, 27, 12, 27, dk(pc, 0.7))
    lift = {'w1': (1, 0), 'w2': (0, 1)}.get(pose, (0, 0))
    for (x0, x1), up in (((5, 8), lift[0]), ((9, 12), lift[1])):
        g.rect(x0, 29, x1, 34 - up, pc)
        sx0, sx1 = x0 - (1 if x0 == 5 else 0), x1 + (1 if x1 == 12 else 0)
        g.rect(sx0, 35 - up, sx1, 36 - up, sc); g.rect(sx0, 36 - up, sx1, 36 - up, sole)
    g.rect(9, 30, 9, 34, dk(pc, 0.75))

def _shade(img):
    """Volume: light left / dark right edge of colour runs, then a coloured outline (darker shade of the edge)."""
    px = img.load(); w, h = img.size
    sp = img.copy().load()
    for y in range(h):
        x = 0
        while x < w:
            c = sp[x, y]
            if c[3] == 0: x += 1; continue
            x2 = x
            while x2 + 1 < w and sp[x2 + 1, y] == c: x2 += 1
            if x2 - x >= 2 and c[:3] not in (WHITE, BLACK):
                px[x2, y] = dk(c, 0.84) + (255,); px[x, y] = lt(c, 0.10) + (255,)
            x = x2 + 1
    out = Image.new('RGBA', (w + 2, h + 2), (0, 0, 0, 0)); out.alpha_composite(img, (1, 1))
    op = out.load(); bp = out.copy().load()
    for y in range(h + 2):
        for x in range(w + 2):
            if bp[x, y][3]: continue
            nb = [bp[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < w + 2 and 0 <= y + dy < h + 2 and bp[x + dx, y + dy][3]]
            if nb: op[x, y] = dk(nb[0], 0.38) + (255,)
    return out


HD = True   # user 11 Dec: keep the pixel cast but sharper: body on the 18x38 grid, FACE on a 2x grid (36x76) -> clear eyes,
            # pupils with highlight, lashes, brows, mouths; sprite resampled smoothly to any scale (no uneven pixels)
HD_FACE = {  # mood -> (eyes, brows, mouth)
    'idle': ('open', 'flat', None), 'happy': ('happy', 'flat', 'grin'), 'sad': ('open', 'sad', 'frown'), 'angry': ('open', 'angry', 'teeth'),
    'shock': ('wide', 'raised', 'o'), 'determined': ('open', 'angry', 'flat'), 'smirk': ('half', 'smirk', 'smirk'),
    'scared': ('wide', 'sad', 'wobble'), 'calm': ('half', 'flat', 'smile'), 'think': ('up', 'smirk', 'flat'),
    'sleep': ('closed', 'flat', 'smile'), 'zombie': ('half', 'flat', 'flat'), 'cheer': ('happy', 'raised', 'grin'),
    'down': ('closed', 'sad', 'frown'), 'tired': ('half', 'sad', 'frown')}

def _hd_face(g, c, oy, pose, gaze):
    """Face on the 36x76 grid. oy in HD pixels."""
    E, B, M = HD_FACE.get(pose, HD_FACE['idle'])
    if M is None: M = {'grin': 'smile', 'teeth': 'flat', 'smirk': 'smirk'}.get(c.get('mouth'), 'flat')
    if c.get('angry') and B == 'flat': B = 'angry'
    br = dk(c['hc'], 0.62) if c['hair'] != 'band' else c['hc']
    eye, lip, lash, sk2 = c.get('eye', BLACK), (170, 62, 62), (60, 40, 40), dk(SKIN, 0.78)
    gx = {'r': 1, 'dr': 1, 'l': -1, 'dl': -1}.get(gaze, 0); gy = {'d': 1, 'dr': 1, 'dl': 1, 'u': -1}.get(gaze, 0)
    if E == 'up': gy = -1
    P = lambda x, y, col: g.px(x, y + oy, col)
    R = lambda x0, y0, x1, y1, col: g.rect(x0, y0 + oy, x1, y1 + oy, col)
    for x0 in (12, 20):                                     # eye boxes 4 x 4 at y 16..19
        if c.get('shades'):
            R(x0 - 1, 15, x0 + 4, 19, BLACK); P(x0, 16, (130, 130, 140)); continue
        if E in ('open', 'up'):
            R(x0, 16, x0 + 3, 19, WHITE); R(x0, 15, x0 + 3, 15, lash)
            px_ = x0 + 1 + gx; py = 17 + gy
            R(px_, py, px_ + 1, py + 2 if py + 2 <= 19 else 19, eye); P(px_, py, WHITE)
        elif E == 'wide':
            R(x0 - 1, 15, x0 + 4, 20, WHITE); R(x0, 14, x0 + 3, 14, lash)
            R(x0 + 1, 17, x0 + 2, 18, eye)
        elif E == 'half':
            R(x0, 18, x0 + 3, 19, WHITE); R(x0, 16, x0 + 3, 17, sk2); R(x0, 17, x0 + 3, 17, lash)
            px_ = x0 + 1 + gx; R(px_, 18, px_ + 1, 19, eye)
        elif E == 'closed':
            R(x0, 18, x0 + 3, 18, lash); P(x0 - 1 if x0 == 12 else x0 + 4, 17, lash)
        elif E == 'happy':
            P(x0, 18, lash); P(x0 + 1, 17, lash); P(x0 + 2, 17, lash); P(x0 + 3, 18, lash)
    if not c.get('shades'):
        L = {'flat': ((12, 13), (13, 13), (14, 13), (15, 13)), 'angry': ((12, 12), (13, 12), (14, 13), (15, 14)),
             'sad': ((12, 14), (13, 13), (14, 12), (15, 12)), 'raised': ((12, 12), (13, 11), (14, 11), (15, 12)),
             'smirk': ((12, 13), (13, 13), (14, 13), (15, 13))}[B]
        Rb = {'smirk': ((20, 12), (21, 11), (22, 11), (23, 12))}.get(B, tuple((35 - x, y) for x, y in L))
        for x, y in L + Rb: P(x, y, br)
    P(17, 21, dk(SKIN, 0.82)); P(18, 22, dk(SKIN, 0.82))   # nose
    if M == 'flat': R(16, 25, 19, 25, lip)
    elif M == 'smile': R(16, 25, 19, 25, lip); P(15, 24, lip); P(20, 24, lip)
    elif M == 'frown': R(16, 24, 19, 24, lip); P(15, 25, lip); P(20, 25, lip)
    elif M == 'grin': R(15, 23, 20, 25, lip); R(16, 23, 19, 23, WHITE); R(16, 25, 19, 25, (210, 110, 110)); P(15, 23, SKIN); P(20, 23, SKIN)
    elif M == 'o': R(16, 23, 19, 26, lip); R(17, 24, 18, 25, (80, 25, 25))
    elif M == 'teeth': R(14, 23, 21, 25, lip); R(15, 24, 20, 24, WHITE); P(17, 24, (200, 200, 200)); P(18, 24, (200, 200, 200))
    elif M == 'smirk': R(16, 25, 19, 25, lip); P(20, 24, lip); P(21, 23, lip)
    elif M == 'wobble':
        for i, x in enumerate(range(15, 21)): P(x, 24 + (i % 2), lip)
    if pose in ('happy', 'cheer', 'angry'):
        blush = (240, 140, 130) if pose != 'angry' else (230, 100, 90)
        R(10, 21, 11, 21, blush); R(24, 21, 25, 21, blush)
    if pose in ('zombie', 'tired') or (c.get('bags') and E not in ('closed', 'happy')):
        R(12, 21, 15, 21, sk2); R(20, 21, 23, 21, sk2)
    if pose in ('scared', 'tired'): R(28, 9, 28, 12, (140, 210, 255)); P(27, 11, (140, 210, 255)); P(29, 11, (140, 210, 255))
    if pose == 'angry': R(26, 7, 26, 9, (230, 60, 60)); R(25, 8, 27, 8, (230, 60, 60))

STYLE = 'line'     # TWO cast groups only (user 11 Dec): 'line' = A LINE (cast5.py, DEFAULT) | 'pixel' = pixel sprites (HD faces)

# pixel-style pose names -> A LINE (body pose, mood). Any cast5 pose can also be asked directly as 'body/mood' (e.g. 'wave/happy').
LINE_MAP = {'idle': ('idle', 'idle'), 'w1': ('walk', 'idle'), 'w2': ('walk2', 'idle'), 'walk': ('walk', 'idle'), 'run': ('run', 'determined'),
            'cheer': ('cheer', 'happy'), 'tired': ('sad', 'tired'), 'down': ('sad', 'sad'),
            'happy': ('idle', 'happy'), 'sad': ('sad', 'sad'), 'angry': ('hips', 'angry'), 'shock': ('shock', 'shock'),
            'determined': ('cross', 'determined'), 'smirk': ('hip', 'smirk'), 'scared': ('shrug', 'scared'), 'calm': ('idle', 'calm'),
            'think': ('think', 'think'), 'sleep': ('idle', 'sleep'), 'zombie': ('sad', 'zombie')}
LINE_H, LINE_FEET = 700, 846       # cast5 figure: standing height (px) and feet bottom on its 860 canvas

def sprite(key, pose='idle', scale=6):
    """Character image, feet at the bottom (minus 2*scale), height ~40*scale for both groups."""
    if STYLE == 'line': return line_sprite(key, pose, scale)
    return pixel_sprite(key, pose, scale)

@functools.lru_cache(512)
def line_sprite(key, pose='idle', scale=6):
    import cast5
    pose, _, g = pose.partition(':')
    if '/' in pose: body, mood = pose.split('/', 1)
    else: body, mood = LINE_MAP.get(pose, ('idle', pose if pose in cast5.FACE else 'idle'))
    if body not in cast5.POSES: body = 'idle'
    im = cast5.figure(key, body, mood + (':' + g if g else ''))
    k = 40 * scale / LINE_H
    im = im.resize((max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))), Image.LANCZOS)
    return im.crop((0, 0, im.size[0], int(LINE_FEET * k) + 2 * scale))

@functools.lru_cache(8)
def chair_sprite(scale=6):
    """Empty chair (A LINE sit poses) at the same size/feet line as line_sprite()."""
    import cast5
    im = cast5.chair(); k = 40 * scale / LINE_H
    im = im.resize((max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))), Image.LANCZOS)
    return im.crop((0, 0, im.size[0], int(LINE_FEET * k) + 2 * scale))

@functools.lru_cache(None)
def pixel_sprite(key, pose='idle', scale=6):
    c = CAST[key]; g = G(); pose, _, gaze = pose.partition(':')
    oy = {'down': 6, 'tired': 1}.get(pose, 0)
    arm = {'w1': (1, -1), 'w2': (-1, 1)}.get(pose, (0, 0))
    _body(g, c, oy, pose, *arm)
    _legs(g, c, pose)
    ho = oy + (1 if pose == 'tired' else 0)
    _head(g, c, ho, pose, gaze)
    _hair(g, c, ho)
    im = Image.new('RGBA', (GW, GH), (0, 0, 0, 0)); p = im.load()
    for (x, y), col in g.p.items(): p[x, y] = col + (255,)
    im = _shade(im)
    if not HD: return im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
    im = im.resize((GW * 2, GH * 2), Image.NEAREST); p = im.load()
    f = G(); f.p = {}
    import builtins
    gw, gh = GW * 2, GH * 2
    class F:
        def px(s, x, y, col):
            if 0 <= x < gw and 0 <= y < gh: p[x, y] = col + (255,)
        def rect(s, x0, y0, x1, y1, col):
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1): s.px(xx, yy, col)
    _hd_face(F(), c, ho * 2, pose, gaze)
    big = im.resize((gw * scale, gh * scale), Image.NEAREST)          # crisp 2x pixels...
    return big.resize((GW * scale, GH * scale), Image.LANCZOS)        # ...resampled smoothly to the exact size

def tag(key, size=30, dark=True):
    c = CAST[key]
    return ui.pill(c['name'].upper(), dark=dark, dot=c['col'], size=size)

def draw(frame, key, x, y, t, pose='idle', scale=6, k=1.0, label=False, dark=True, flip=False, shadow=True):
    """x, y = feet centre. 'walk'/'run' animate legs + arms; others breathe."""
    if k <= 0: return
    if pose in ('walk', 'run'):
        fr = ['w1', 'idle', 'w2', 'idle'][int(t * (8 if pose == 'walk' else 14)) % 4]; bob = 0
    else:
        fr = pose; bob = int(round(scale * 0.4 * math.sin(t * (3 if pose != 'tired' else 1.5))))
    im = sprite(key, fr, scale)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if pose == 'cheer': bob = -abs(int(scale * 3 * math.sin(t * 7)))
    if shadow:
        d = ImageDraw.Draw(frame); sw = im.size[0] * 0.42 if STYLE != 'line' else scale * 8
        d.ellipse([x - sw, y - scale, x + sw, y + scale], fill=(0, 0, 0, 80))
    a = im if k >= 1 else im.copy()
    if k < 1: a.putalpha(a.getchannel('A').point(lambda v: int(v * k)))
    top = int(y - im.size[1] + bob + 30 * (1 - k) + scale * 2)
    frame.alpha_composite(a, (int(x - im.size[0] / 2), top))
    if label:
        ui.place(frame, tag(key, max(22, int(scale * 4.5)), dark), x, top - scale * 6, k)

def card(key, dark=True, w=760, h=300):
    """Character intro card: sprite left, NAME / ROLE / trait right."""
    c = CAST[key]; cd = ui.Card(w, h, dark)
    sp = sprite(key, 'idle', 6)
    cd.rect(24, 24, 24 + 230, h - 24, fill=ui.lerp(c['col'], (255, 255, 255) if not dark else (0, 0, 0), 0.75), r=24)
    cd.paste(sp, 24 + 115 - sp.size[0] / 2, h - 30 - sp.size[1] + 6)
    cd.text(290, 40, c['name'], 'x', 72)
    cd.text(292, 128, c['role'], 's', 30, fill=c['col'])
    words, line, y = c['trait'].split(), '', 180
    for wd in words:
        if ui.font('r', 28).getlength(line + ' ' + wd) > w - 320:
            cd.text(292, y, line.strip(), 'r', 28, fill=ui.MUTED_D if dark else ui.MUTED_L); y += 36; line = ''
        line += ' ' + wd
    cd.text(292, y, line.strip(), 'r', 28, fill=ui.MUTED_D if dark else ui.MUTED_L)
    return cd.im

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'sheet':
    fr = ui.background('dark')
    ui.place(fr, ui.pill("THE CAST", dark=True, dot=ui.BLUE, size=44), ui.W / 2, 110, 1)
    poses = ['idle', 'w1', 'cheer', 'tired', 'down']
    for i, key in enumerate(ORDER):
        y = 300 + i * 330
        for j, p in enumerate(poses):
            draw(fr, key, 130 + j * 205, y + 250, 0.0, p, scale=6, label=(j == 0))
    for i, key in enumerate(['ego', 'anger', 'talent', 'rich']):
        draw(fr, key, 150 + i * 260, 1860, 0.0, 'idle', scale=5, label=True)
    fr2 = ui.background('light')
    for i, key in enumerate(ORDER):
        ui.place(fr2, card(key, False), ui.W / 2, 330 + i * 400, 1)
    sheet = Image.new('RGB', (ui.W * 2, ui.H)); sheet.paste(fr.convert('RGB'), (0, 0)); sheet.paste(fr2.convert('RGB'), (ui.W, 0))
    sheet.save(sys.argv[2])
