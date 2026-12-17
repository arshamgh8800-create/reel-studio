#!/usr/bin/env python3
"""acts.py - READY MOVES for any rig actor (Sam, Dee...). One line per move, returns the END time so moves chain:
    import acts
    t = acts.run(sam, 0.0, to_x=800); t = acts.fall_forward(sam, t); t = acts.get_up(sam, t)
Full list: ACTS (bottom). Catalog + body check of every move: python3 scripts/acts_catalog.py OUT_DIR
Sizes follow the actor's sc; sides are screen sides of an unflipped actor (facing right).
"""
import math
import rig, beats

def _fw(a, t): return -1 if a.flip.at(t) else 1
def _stand(a, t, dur=0.4, mood='idle'):
    a.key(t, 'idle', mood=mood, dur=dur); a.lean(t, 0.0, dur); return t + dur
def _sh(a, t, side='r'): return a.joint(t, 'shoulder_' + side)

# ---------------- moving ----------------
def walk(a, t, to_x, dur=2.0):
    a.walk(t, t + dur, to_x); return t + dur

def run(a, t, to_x, dur=1.4):
    """arms pump, legs scissor, body leans into it, small air time on each step"""
    x0 = a.x.at(t); d = 1 if to_x > x0 else -1
    a.turn(t, d < 0); a.face(t, 'determined:R'); a.lean(t, 9.0 * d, 0.2)
    A = dict(la=(40, 120), ra=(-46, -10), ll=(-48, -5), rl=(34, 78)); B = dict(la=(46, 10), ra=(-40, -120), ll=(-34, -78), rl=(48, 5))
    n = max(2, int(dur / 0.2)); st = dur / n
    for i in range(n):
        a.key(t + i * st, None, dur=st, hand_l='fist', hand_r='fist', **(A if i % 2 == 0 else B))
        a.key(t + i * st, None, jump=26, dur=st * 0.5); a.key(t + i * st + st * 0.5, None, jump=4, dur=st * 0.5)
    a.slide(t, t + dur, x=to_x)
    a.key(t + dur, None, jump=0, dur=0.15)
    return _stand(a, t + dur, 0.35)

def jump(a, t, height=150):
    """crouch (anticipation), spring up with arms, land soft"""
    crouch = dict(ll=(-34, 30), rl=(34, -30))
    a.key(t, None, la=(30, 60), ra=(-30, -60), dur=0.25, **crouch)
    a.key(t + 0.28, 'cheer', mood='excited', dur=0.26); a.key(t + 0.28, None, jump=height, dur=0.28)
    a.key(t + 0.6, None, jump=0, dur=0.26)
    a.key(t + 0.86, None, la=(-40, -30), ra=(40, 30), dur=0.12, **crouch)
    return _stand(a, t + 1.05, 0.3, 'happy')

def _fall(a, t, deg, mood, arms):
    x, feet, sc = a.x.at(t), a.feet.at(t), a.sc.at(t); d = deg * _fw(a, t); a.idle_on = True
    a.face(t, 'shock'); a.key(t, None, hand_l='open', hand_r='open', dur=0.15, **arms)
    a.lean(t, -d * 0.08, 0.2)                                                   # tiny opposite move first
    a.lean(t + 0.22, d, 0.45)
    a.slide(t + 0.22, t + 0.67, x=x - (1 if d > 0 else -1) * 260 * sc, feet=feet - 62 * sc)   # feet stay near, body lands on the floor line
    a.key(t + 0.68, None, ll=(-26, -8), rl=(20, 4), dur=0.1); a.key(t + 0.8, None, ll=(-6, 0), rl=(8, 0), dur=0.2)
    a.face(t + 0.68, mood)
    return t + 1.4

def fall_back(a, t): return _fall(a, t, -86, 'tired', dict(la=(-110, -150), ra=(110, 150)))
def fall_forward(a, t): return _fall(a, t, 86, 'regret', dict(la=(70, 100), ra=(95, 120)))

def get_up(a, t):
    """pushes up from the floor and stands"""
    sc = a.sc.at(t); lean = a.leanT.at(t); d = 1 if lean > 0 else -1
    a.face(t, 'tired'); a.lean(t, lean * 0.55, 0.45); a.lean(t + 0.5, 0.0, 0.55)
    a.key(t, None, ll=(-55, 30), rl=(55, -30), dur=0.45)
    a.slide(t + 0.1, t + 1.0, x=a.x.at(t) + d * 260 * sc, feet=a.feet.at(t) + 62 * sc)
    return _stand(a, t + 1.0, 0.45, 'calm')

def sit(a, t): a.key(t, 'sit', mood='calm', dur=0.6); return t + 0.9
def stand_up(a, t):
    a.lean(t, 8.0 * _fw(a, t), 0.25); return _stand(a, t + 0.25, 0.55)

# ---------------- feelings ----------------
def smile(a, t): a.face(t, 'soft'); a.key(t + 0.25, None, tilt=-5, dur=0.3); a.key(t + 1.3, None, tilt=0, dur=0.3); return t + 1.6

def laugh(a, t, dur=1.6):
    a.face(t, 'laugh'); a.key(t, None, la=(30, 90), ra=(-30, -90), dur=0.3); a.key(t, None, ll=(-6, 0), rl=(6, 0), dur=0.3)
    end = beats.laugh(a, t + 0.1, dur); return _stand(a, end, 0.3, 'happy')

def excited(a, t):
    """two little hops, fists up"""
    a.face(t, 'excited'); a.key(t, None, la=(-70, -160), ra=(70, 160), hand_l='fist', hand_r='fist', dur=0.25)
    for i in range(3):
        ti = t + 0.3 + i * 0.42
        a.key(ti, None, jump=55, la=(-110, -170), ra=(110, 170), dur=0.18)
        a.key(ti + 0.2, None, jump=0, la=(-70, -150), ra=(70, 150), dur=0.18)
    return _stand(a, t + 1.7, 0.35, 'happy')

def sly(a, t):
    """side-eye, one brow up, rubs hands, leans in"""
    a.face(t, 'sly:r'); a.key(t, None, tilt=8 * _fw(a, t), dur=0.4); a.lean(t, 4.0 * _fw(a, t), 0.5)
    a.key(t + 0.2, None, la=(30, 100), ra=(-30, -100), dur=0.35)
    for i in range(4): a.key(t + 0.6 + i * 0.22, None, la=(30, 108 if i % 2 else 92), ra=(-30, -92 if i % 2 else -108), dur=0.2)
    a.face(t + 1.3, 'sly:l'); return _stand(a, t + 2.0, 0.35, 'sly')

def sad(a, t):
    a.key(t, 'sad', mood='sad:d', dur=0.9); a.lean(t, 2.0 * _fw(a, t), 0.9); return t + 1.9

def cry(a, t, dur=2.0):
    """hands to the face, shoulders shaking, tears"""
    a.face(t, 'sad'); a.key(t, 'sad', dur=0.4); a.face(t + 0.3, 'cry')
    for sd, dx in (('l', -34), ('r', 34)):                                     # fists rubbing the eyes, in front of the face
        a.reach(t + 0.3, t + dur + 0.3, sd, lambda tt, dx=dx: (a.joint(tt, 'eye')[0] + dx * a.sc.at(tt), a.joint(tt, 'eye')[1] + 34 * a.sc.at(tt)), ramp=0.35)
    a.key(t + 0.3, None, hand_l='fist', hand_r='fist', dur=0.2)
    for i in range(int(dur / 0.22)): a.key(t + 0.6 + i * 0.22, None, tilt=15 if i % 2 else 11, dur=0.11)
    return t + dur + 0.7

def scared(a, t):
    """jolts back, hands up, trembles"""
    d = _fw(a, t); a.face(t, 'scared'); a.lean(t, -9.0 * d, 0.15)
    a.key(t, None, la=(-30, -150), ra=(30, 150), hand_l='open', hand_r='open', ll=(-12, 2), rl=(12, -2), dur=0.2)
    for i in range(10): a.lean(t + 0.35 + i * 0.1, (-8.0 if i % 2 else -6.0) * d, 0.08)
    return t + 1.8

def surprised(a, t):
    d = _fw(a, t); a.face(t, 'shock'); a.key(t, 'shock', dur=0.22); a.lean(t, -5.0 * d, 0.18); a.key(t, None, jump=30, dur=0.12); a.key(t + 0.14, None, jump=0, dur=0.12)
    return _stand(a, t + 1.2, 0.4, 'shock')

def angry(a, t):
    d = _fw(a, t); a.face(t, 'angry'); a.key(t, None, la=(-30, 20), ra=(30, -20), hand_l='fist', hand_r='fist', ll=(-12, 0), rl=(12, 0), dur=0.3)
    a.lean(t, 6.0 * d, 0.3)
    for i in range(8): a.key(t + 0.4 + i * 0.1, None, tilt=3 if i % 2 else -3, dur=0.08)
    return t + 1.5

def regret(a, t):
    """shakes his head, hand over the forehead, shoulders down"""
    a.face(t, 'regret:d'); end = beats.shake_head(a, t, 2)
    a.key(end, None, tilt=10, dur=0.5); a.reach(end, end + 1.3, 'r', 'eye'); a.key(end, None, hand_r='open', dur=0.2); a.lean(end, 3.0 * _fw(a, t), 0.6); a.key(end + 1.4, None, tilt=0, dur=0.3); return end + 1.8

def think(a, t, dur=2.0):
    a.key(t, 'think', mood='think:u', dur=0.5); a.face(t + dur * 0.55, 'think:r'); a.key(t + dur * 0.55, None, tilt=8, dur=0.5)
    return t + dur

def talk(a, t, text='You can start again today.'):
    """lip sync (from the text until there is a voice file) + hand gestures"""
    a.face(t, 'idle'); L = max(1.2, len(text.split()) / 2.6); a.say(t, None, text)
    i = 0; tt = t
    while tt < t + L - 0.3:
        a.key(tt, None, ra=((30, 70), (45, 100), (24, 55))[i % 3], la=((-12, -4), (-24, -40))[i % 2], hand_r='open', dur=0.35); tt += 0.55; i += 1
    return _stand(a, t + L, 0.35)

def shout(a, t, text='No! Not again!'):
    d = _fw(a, t); a.face(t, 'shout'); a.lean(t, -4.0 * d, 0.2); a.lean(t + 0.25, 10.0 * d, 0.18)
    a.key(t + 0.2, None, la=(-60, -40), ra=(60, 40), hand_l='fist', hand_r='fist', dur=0.2)
    for i in range(10): a.key(t + 0.45 + i * 0.09, None, tilt=4 if i % 2 else -4, dur=0.07)
    return _stand(a, t + 1.5, 0.4, 'angry')

def look_back(a, t):
    """head (Sam: full side view) turns over the shoulder, holds, comes back"""
    a.face(t, 'think:l'); a.lean(t, -2.0 * _fw(a, t), 0.25)
    a.face(t + 0.2, 'scared:L'); a.key(t + 0.2, None, tilt=-7 * _fw(a, t), dur=0.25)
    a.face(t + 1.3, 'think:l'); a.face(t + 1.5, 'idle'); a.key(t + 1.4, None, tilt=0, dur=0.3); a.lean(t + 1.4, 0.0, 0.3)
    return t + 1.9

# ---------------- hands and things ----------------
def wave(a, t): return beats.wave(a, t)
def nod(a, t): a.face(t, 'soft'); return beats.nod(a, t, 3)
def shake_head(a, t): a.face(t, 'regret'); return beats.shake_head(a, t, 3)
def shrug(a, t): return beats.shrug(a, t)
def point(a, t): a.key(t, 'point', mood='determined:r', dur=0.3); return _stand(a, t + 1.3, 0.35)
def phone(a, t, dur=2.0): end = beats.scroll_phone(a, t, dur); a.hold(end, 'r', None); return _stand(a, end, 0.3)
def drink(a, t):
    a.hold(t, 'r', 'bottle'); end = beats.drink(a, t + 0.2); a.hold(end, 'r', None); return _stand(a, end, 0.3)
def read(a, t, dur=2.0):
    a.hold(t, 'r', 'book'); a.reach(t, t + dur, 'r', 'look'); a.face(t + 0.3, 'calm:d'); a.hold(t + dur + 0.4, 'r', None); return t + dur + 0.5

def yawn(a, t):
    a.face(t, 'tired'); a.key(t, 'stretch', mood='yawn', dur=0.6); a.lean(t, -3.0 * _fw(a, t), 0.6); return _stand(a, t + 1.6, 0.7, 'tired')

def sleep(a, t, dur=2.0):
    """nods off standing: head drops, small catch, drops again"""
    a.face(t, 'tired'); a.key(t, 'sad', dur=0.8); a.face(t + 0.5, 'sleep'); a.key(t + 0.8, None, tilt=20, dur=0.6)
    a.key(t + 1.5, None, tilt=6, dur=0.12); a.key(t + 1.7, None, tilt=22, dur=0.6); return t + dur + 0.6

def cheer(a, t): a.key(t, 'cheer', mood='excited', dur=0.3); a.key(t + 0.5, None, jump=0, dur=0.3); return _stand(a, t + 1.4, 0.4, 'happy')

# ---------------- set pieces (stage.py) ----------------
def _use(a, t, side, target, at):
    a.key(t, None, **{'hand_' + side: 'point' if at == 'switch' else 'fist'}, dur=0.15)
    a.reach(t, t + 0.9, side, target, ramp=0.4)

def open_door(a, t, door):
    """hand to the handle, door swings, looks in"""
    a.face(t, 'idle:r'); _use(a, t, 'r', door.handle(), 'door'); door.open(t + 0.6, 0.8); a.face(t + 1.3, 'think:r'); return t + 2.0

def close_door(a, t, door):
    hx, hy = door.handle(); a.face(t, 'idle:r'); door.close(t + 0.55, 0.7)
    _use(a, t, 'r', (hx, hy), 'door'); return t + 1.9

def light_off(a, t, light): a.face(t, 'idle:r'); _use(a, t, 'r', (light.x - 6, light.y), 'switch'); light.off(t + 0.6); return t + 1.8
def light_on(a, t, light): a.face(t, 'idle:r'); _use(a, t, 'r', (light.x - 6, light.y), 'switch'); light.on(t + 0.6); return t + 1.8

ACTS = ['walk', 'run', 'jump', 'fall_back', 'fall_forward', 'get_up', 'sit', 'stand_up', 'look_back', 'smile', 'laugh', 'excited',
        'sly', 'sad', 'cry', 'scared', 'surprised', 'angry', 'regret', 'think', 'talk', 'shout', 'wave', 'nod', 'shake_head',
        'shrug', 'point', 'phone', 'read', 'drink', 'yawn', 'sleep', 'cheer', 'open_door', 'close_door', 'light_off', 'light_on']
