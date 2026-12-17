#!/usr/bin/env python3
"""beats.py - READY ACTING BEATS for rig.py (rule 5.9, user 17 Dec: "write the moves yourself, one line per move").
Each beat = a short, believable piece of acting built from animation body mechanics (anticipation, overlap, hesitation,
follow-through, eyes lead the hand). Every beat returns the time it ENDS, so beats chain:

    import beats
    t = beats.offer_cig(ob, dee, 3.0)            # Ob: pack out, tap one out, lean in, offer. Dee: look, hesitate, take
    t = beats.light_up(dee, t)                   # cig to lips, lighter, flame, first drag
    t = beats.cough(dee, t + 0.2)                # 3 coughs, smoke bursts, bends forward
    t = beats.tempt(sh, dee, 2.0, 6.0)           # the shadow: rise, lean to his ear, whisper, hand on his shoulder

Timing follows each character's profile (Lu slower, Ob snappier). Everything is checked by body_gate.py.
"""
import math
import rig

def _k(a):
    """time scale of a character (Dee = 1.0, Ob ~0.6, Mo ~0.8, Lu ~1.5)"""
    return min(1.6, max(0.6, a.pf['dur'] / 0.42))

def _gaze(a, other, t):
    """mood gaze suffix so a looks AT other (canvas side flips with the body)"""
    ox = other if isinstance(other, (int, float)) else other.x.at(t)
    right = ox > a.x.at(t); flip = a.flip.at(t)
    return ':r' if right != flip else ':l'

def _mood(a, t):
    return a.mood.at(t).split(':')[0].split('@')[0].lstrip('~')

def look(a, t, other, mood=None):
    a.face(t, (mood or _mood(a, t)) + _gaze(a, other, t)); return t

def _toward(a, other, t):
    """+1 if other is on a's facing side (lean sign toward other)"""
    return 1 if (other.x.at(t) > a.x.at(t)) else -1

def _front_point(a, side, t, out=0.9, up=0.0):
    """a point in front of a's chest on the given hand side, in screen px"""
    sh = a.joint(t, 'shoulder_' + side); sc = a.sc.at(t); sgn = 1 if (side == 'r') != a.flip.at(t) else -1
    return lambda tt: (a.joint(tt, 'shoulder_' + side)[0] + sgn * 40 * sc * out, a.joint(tt, 'shoulder_' + side)[1] + (95 - 80 * up) * sc)

# ---------------- cigarettes ----------------
def offer_cig(giver, taker, t, side='r', taker_side='r', hesitate=True, pack=True):
    """giver takes a cigarette out of the pack and offers it; taker looks, hesitates, takes it. -> end time"""
    k = _k(giver); kt = _k(taker); other = 'l' if side == 'r' else 'r'
    look(giver, t, taker, 'smirk')
    if pack:
        giver.hold(t, other, 'pack')
        giver.reach(t, t + 0.9 * k, other, _front_point(giver, other, t, 0.6, 0.2))            # pack up in front
        fp = _front_point(giver, other, t, 0.6, 0.2); sc = giver.sc.at(t)
        giver.reach(t + 0.35 * k, t + 0.6 * k, side, lambda tt: (fp(tt)[0], fp(tt)[1] - 0.75 * rig.HL * sc))   # pull one out of the pack top
        giver.hold(t + 0.6 * k, side, 'cig', lit=False)
        giver.hold(t + 1.0 * k, other, None)                                                     # pack back in the pocket
    t1 = t + (1.1 * k if pack else 0.2)
    giver.lean(t1, 3.0 * _toward(giver, taker, t1), 0.35 * k)                                   # leans in
    look(taker, t1 - 0.1, giver, 'scared' if hesitate else 'idle')                              # eyes lead: he looks first
    t2 = t1 + 0.4 * k
    if hesitate:
        taker.lean(t1 + 0.1, -2.5 * _toward(taker, giver, t1), 0.3 * kt)                        # small pull back
        half = lambda tt: _lerp(taker.joint(tt, 'hand_' + taker_side), giver.joint(tt, 'hand_' + side), 0.45)
        taker.reach(t2, t2 + 0.55 * kt, taker_side, half, ramp=0.45 * kt)                        # reaches... stops half way
        taker.face(t2 + 0.5 * kt, 'think' + _gaze(taker, giver, t2))
        t2 += 0.9 * kt
    giver.give(t2 + 0.5, side, taker, taker_side, dur=0.6)                                      # hands meet, it is his now
    giver.lean(t2 + 0.9, 0.0, 0.5 * k); taker.lean(t2 + 0.9, 0.0, 0.5 * kt)
    giver.face(t2 + 0.6, 'smirk' + _gaze(giver, taker, t2)); taker.face(t2 + 0.6, 'idle:d')
    return t2 + 1.2

def light_up(a, t, side='r', lighter_side=None):
    """cig to the lips, lighter in the other hand to the tip, flame, first drag. -> end time"""
    k = _k(a); ls = lighter_side or ('l' if side == 'r' else 'r')
    a.reach(t, t + 2.6 * k, side, 'mouth')
    a.hold(t + 0.2, ls, 'lighter')
    def tip(tt):                                                   # where the cigarette tip is while the filter is at his lips
        m = a.joint(tt, 'mouth'); sc = a.sc.at(tt); L = rig.PROPS['cig']['len'] * rig.HL * sc
        s_ = 1 if (side == 'r') != a.flip.at(tt) else -1; return (m[0] + s_ * 0.86 * L, m[1] + 0.51 * L)
    a.reach(t + 0.5 * k, t + 1.6 * k, ls, tip, ramp=0.4 * k)
    a.flame(t + 0.9 * k, t + 1.6 * k, ls); a.face(t + 0.7 * k, 'determined:d')
    a.drag(t + 1.2 * k, t + 2.2 * k)
    a.hold(t + 2.1 * k, ls, None)
    a.puff(t + 2.9 * k, 'exhale', 0.8); a.face(t + 2.7 * k, 'calm')
    return t + 3.4 * k

def drag(a, t, side='r', deep=False):
    """hand to the lips, pull (ember glows), hand down, exhale. -> end time"""
    k = _k(a); d = 1.4 if deep else 0.8
    a.reach(t, t + (0.5 + d) * k, side, 'mouth'); a.drag(t + 0.35 * k, t + (0.35 + d) * k)
    a.face(t + 0.3 * k, 'calm'); a.lean(t + 0.3 * k, -1.5, 0.4 * k); a.lean(t + (0.6 + d) * k, 0.0, 0.5 * k)
    a.puff(t + (0.9 + d) * k, 'exhale', 1.2 if deep else 0.9)
    return t + (1.9 + d) * k

def exhale(a, t, size=1.0):
    k = _k(a); a.lean(t, -1.5, 0.3 * k); a.puff(t + 0.1, 'exhale', size); a.lean(t + 0.8 * k, 0.0, 0.5 * k); return t + 1.6 * k

def cough(a, t, n=3, side_free=None, gap=None):
    """n coughs: body jerks forward, eyes shut, free fist to the mouth, smoke bursts. -> end time"""
    k = max(0.8, _k(a) * 0.8); f = side_free or ('l' if a.props['l'].at(t) is None else 'r')
    a.hold(t, f, None) if a.props[f].at(t) else None
    a.key(t, None, hand_l='fist' if f == 'l' else a.hands['l'].at(t), hand_r='fist' if f == 'r' else a.hands['r'].at(t), dur=0.1)
    a.reach(t, t + n * (gap or 0.45 * k), f, 'mouth', ramp=0.25)
    a.face(t, 'tired'); a.puff(t + 0.15, 'cough', 0.9)
    for i in range(n):
        ti = t + 0.15 + i * (gap or 0.42 * k)
        fw = -1 if a.flip.at(t) else 1                             # bends toward where he faces
        a.lean(ti, 6.0 * fw, 0.08); a.key(ti, None, tilt=9 * fw, dur=0.08)
        a.lean(ti + 0.16, 1.0 * fw, 0.2); a.key(ti + 0.16, None, tilt=2 * fw, dur=0.2)
    end = t + 0.3 + n * (gap or 0.42 * k)
    a.lean(end, 0.0, 0.4); a.key(end, None, tilt=0, dur=0.4); a.face(end, 'sad')
    return end + 0.5

def refuse(a, t, offerer=None, side='r'):
    """says no: leans back, palm up toward the offer, head shakes twice. -> end time"""
    k = _k(a)
    if offerer: look(a, t, offerer, 'determined'); a.lean(t, -3.0 * _toward(a, offerer, t), 0.3 * k)
    tgt = (lambda tt: _lerp(a.joint(tt, 'shoulder_' + side), offerer.joint(tt, 'head'), 0.35)) if offerer else _front_point(a, side, t, 1.2, 0.5)
    a.key(t, None, **{'hand_' + side: 'open'}, dur=0.15)
    a.reach(t + 0.1, t + 1.3 * k, side, tgt, ramp=0.3 * k)
    for i, d in enumerate((9, -9, 7, -5, 0)): a.key(t + 0.25 * k + i * 0.17 * k, None, tilt=d, dur=0.15 * k)
    a.lean(t + 1.5 * k, 0.0, 0.5 * k); a.key(t + 1.6 * k, None, **{'hand_' + side: 'relax'}, dur=0.2)
    return t + 2.0 * k

# ---------------- everyday ----------------
def scroll_phone(a, t, dur, side='r'):
    """phone held up to read, head down, thumb flicks (small wrist taps), zombie face"""
    a.hold(t, side, 'phone'); a.reach(t, t + dur, side, 'look'); a.face(t + 0.3, 'zombie:d')
    a.key(t, None, tilt=6, dur=0.5)
    i = 0; tt = t + 0.8
    while tt < t + dur - 0.4:
        a.lean(tt, 0.6 * (1 if i % 2 else -1), 0.12); tt += 0.9 + 0.35 * math.sin(i * 1.7); i += 1
    a.key(t + dur, None, tilt=0, dur=0.4); a.lean(t + dur, 0.0, 0.3)
    return t + dur + 0.5

def sigh(a, t):
    """breath in (rise, lean back), long breath out (shoulders drop, head down), tired face"""
    k = _k(a)
    a.lean(t, -1.5, 0.5 * k); a.key(t, None, tilt=-4, dur=0.5 * k)
    a.key(t + 0.6 * k, 'sad', mood='tired:d', dur=0.9 * k); a.lean(t + 0.6 * k, 1.0, 0.9 * k); a.puff(t + 0.7 * k, 'sigh', 0.5)
    a.key(t + 2.2 * k, 'idle', dur=0.7 * k); a.lean(t + 2.2 * k, 0.0, 0.7 * k)
    return t + 3.0 * k

def shrug(a, t, mood='smirk'):
    k = _k(a); a.key(t, 'shrug', mood=mood, dur=0.3 * k); a.key(t + 0.9 * k, 'idle', dur=0.4 * k); return t + 1.4 * k

def nod(a, t, n=2):
    k = _k(a)
    fw = -1 if a.flip.at(t) else 1
    for i in range(n): a.lean(t + i * 0.36 * k, 1.5 * fw, 0.14 * k); a.lean(t + i * 0.36 * k + 0.18 * k, 0.0, 0.14 * k)
    return t + n * 0.36 * k + 0.2

def shake_head(a, t, n=2):
    k = _k(a)
    for i in range(n * 2): a.key(t + i * 0.17 * k, None, tilt=(8 if i % 2 == 0 else -8) * (1 - i / (n * 2 + 1)), dur=0.15 * k)
    a.key(t + n * 0.34 * k, None, tilt=0, dur=0.2); return t + n * 0.34 * k + 0.25

def laugh(a, t, dur=1.4):
    k = _k(a); a.face(t, 'happy'); a.lean(t, -3.0, 0.2 * k)
    i = 0
    while i * 0.16 < dur: a.key(t + i * 0.16, None, tilt=4 if i % 2 else -1, dur=0.08); i += 1
    a.lean(t + dur, 0.0, 0.4); a.key(t + dur, None, tilt=0, dur=0.3); return t + dur + 0.4

def wave(a, t, other=None, side='r'):
    k = _k(a)
    if other: look(a, t, other, 'happy')
    a.key(t, 'wave', dur=0.3 * k)
    for i in range(4): a.key(t + 0.3 * k + i * 0.18, None, ra=(140, 178 + (14 if i % 2 else -14)), dur=0.16)
    a.key(t + 1.2 * k, 'idle', dur=0.4 * k); return t + 1.7 * k

def drink(a, t, side='r', sips=1):
    """cup / bottle (already in hand) to the mouth, it tips, swallow nod, back down"""
    k = _k(a); d = 0.9 * sips
    a.reach(t, t + (0.4 + d) * k, side, 'mouth'); a.face(t + 0.3 * k, 'calm'); a.key(t + 0.4 * k, None, tilt=-5, dur=0.3)
    a.key(t + (0.5 + d) * k, None, tilt=0, dur=0.3); return t + (1.3 + d) * k

def collapse_sit(a, t):
    """gives up: shoulders drop, knees bend, sits down heavily (no chair: floor squat)"""
    k = _k(a)
    a.key(t, 'sad', mood='tired:d', dur=0.6 * k)
    a.key(t + 0.6 * k, None, ll=(70, -40), rl=(-70, 40), dur=0.5 * k)
    return t + 1.4 * k

def reach_halfway(a, t0, t1, other, side='r', other_side='r', k=0.35):
    """hesitation: the hand goes part of the way to other's hand and stops (keep a visible gap). -> t1"""
    a.reach(t0, t1, side, lambda tt: _lerp(a.joint(tt, 'shoulder_' + side), other.joint(tt, 'hand_' + other_side), 1 - k), ramp=0.8)
    return t1

def dizzy(a, t, side_free='l'):
    """sways 1.6 s with a hand on the head, legs giving way. -> end time (add stars / wobble in the shot)"""
    a.reach(t, t + 2.1, side_free, 'head', ramp=0.4)
    for dt, deg in ((0.0, -6), (0.35, 12), (0.85, -18), (1.35, -4)):
        a.lean(t + dt, deg, 0.45); a.key(t + dt, None, tilt=deg, ll=(-4 - deg * 0.8, 0), rl=(4 - deg * 0.5, 0), dur=0.45)
    return t + 1.6

# ---------------- the shadow ----------------
def tempt(sh, a, t0, t1, whisper=True, touch=False):
    """rise behind him, head beside his ear, whisper, slow retreat at t1 (no arms, user 17 Dec)"""
    sh.emerge(t0, t0 + 1.2); sh.lean_to(t0 + 0.8, t1, a, 'ear_l' if sh.cx.at(t0) < a.x.at(t0) else 'ear_r')
    if whisper: sh.whisper(t0 + 1.4, min(t1, t0 + 3.2))
    if touch: sh.touch(t0 + 2.0, t1 - 1.2, 'auto', a, 'shoulder_l' if sh.cx.at(t0) < a.x.at(t0) else 'shoulder_r')   # hand lets go first
    sh.retreat(t1 + 0.4, t1 + 1.4)                                                                                    # then it sinks away
    look(a, t0 + 1.6, sh.cx.at(t0), 'scared'); return t1 + 1.4

def gloat(sh, t, dur=1.2):
    sh.laugh(t, t + dur); sh.set(t, 0.4, glow=1.15); sh.set(t + dur, 0.6, glow=0.95); return t + dur

def _lerp(a, b, k): return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)

BEATS = ['offer_cig', 'light_up', 'drag', 'exhale', 'cough', 'refuse', 'scroll_phone', 'sigh', 'shrug', 'nod', 'shake_head',
         'laugh', 'wave', 'drink', 'collapse_sit', 'reach_halfway', 'dizzy', 'look', 'tempt', 'gloat']

if __name__ == '__main__':
    print(__doc__); print('beats:', ', '.join(BEATS))
