#!/usr/bin/env python3
"""rig.py - BODY RIG for the 4 cast + extras + the shadow (user 17 Dec: "motion must be natural, props held for real,
no more 10 rounds of visual fixes"). One rule: nothing is placed by guessed pixels. Everything hangs on a skeleton.

    import rig
    dee = rig.Actor('dee', x=330, feet=1590, sc=1.3)          # personality comes from rig.PROFILES['dee']
    dee.key(0.0, 'idle', mood='idle:r')                        # a pose (cast5 POSES name or dict) reached over the profile's time
    dee.hold(0.0, 'r', 'cig', lit=True)                        # the prop IS in his hand: size from PROPS, never pixels
    dee.reach(2.0, 3.4, 'r', 'mouth')                          # IK: the cigarette's filter goes to HIS mouth (bone lengths fixed)
    dee.walk(4.0, 6.0, to_x=760)                               # feet planted, step length + bob from the leg geometry
    ob.give(1.2, 'r', dee, 'r')                                # hand-to-hand: both hands meet, then the prop changes hands
    sh = rig.Shadow(cx=820, base=1600, h=1150); sh.emerge(0, 1.2); sh.lean_to(1.2, 3.0, dee, 'ear_r'); sh.touch(3, 4.5, 'l', dee, 'shoulder_r')
    # in a shot: sh.draw(fr, t); dee.draw(fr, t); ob.draw(fr, t)       (global time t; draw order = depth)

Every draw logs joints / props / reach misses when rig.LOGGING is on -> body_gate.py checks the episode in TEXT (no images).
Guide + prop table + rules: references/rig.md (rule 5.9).
"""
import math, functools, collections
import numpy as np, cv2
import cast5, cast

# ---------------- personality (rule 5.9): how each character MOVES ----------------
# dur = seconds to reach a new pose | antic = wind-up before a move (0..0.2) | over = overshoot (0 none .. 1.7 bouncy)
# sway = idle weight-shift lean in deg | sway_hz | breath = s per breath | blink = (min, max) s between blinks
# lean = posture in deg (+ = leans toward the side he faces) | fidget = hand jitter deg | cadence = steps / s | bob = walk bob x
PROFILES = {
    'dee': dict(dur=0.42, antic=0.06, over=0.6, sway=0.8, sway_hz=0.20, breath=3.6, blink=(3.2, 5.5), lean=0.0, fidget=0.0, cadence=1.8, bob=1.0, lag=0.004),
    'mo':  dict(dur=0.30, antic=0.14, over=1.5, sway=1.4, sway_hz=0.42, breath=2.9, blink=(2.4, 4.2), lean=-1.0, fidget=0.0, cadence=2.2, bob=1.4, lag=0.008),
    'ob':  dict(dur=0.22, antic=0.04, over=0.3, sway=0.5, sway_hz=0.85, breath=2.4, blink=(1.8, 3.4), lean=2.5, fidget=2.5, cadence=2.0, bob=0.8, lag=0.003),
    'lu':  dict(dur=0.70, antic=0.02, over=0.2, sway=2.0, sway_hz=0.16, breath=4.2, blink=(4.0, 6.5), lean=-2.0, fidget=0.0, cadence=1.5, bob=0.9, lag=0.006),
    'sam': dict(dur=0.45, antic=0.12, over=0.9, sway=1.0, sway_hz=0.24, breath=3.3, blink=(2.8, 5.0), lean=0.0, fidget=0.0, cadence=1.8, bob=1.1, lag=0.006),
    'x_':  dict(dur=0.45, antic=0.05, over=0.5, sway=0.7, sway_hz=0.25, breath=3.4, blink=(3.0, 5.0), lean=0.0, fidget=0.0, cadence=1.8, bob=1.0, lag=0.004),
}
def profile(key): return PROFILES.get(key) or PROFILES['x_']

# ---------------- prop table: size in HAND LENGTHS (hl = 59.5 canvas px), so a prop can never be giant ----------------
# grip: where the hand holds it | use: the point that goes to a target (mouth, ear...) | upright: containers keep gravity
PROPS = {
    'cig':      dict(len=1.10, wid=0.17, grip='pinch', use='filter', upright=False),
    'lighter':  dict(len=0.48, wid=0.30, grip='palm', use='top', upright=True),
    'phone':    dict(len=0.95, wid=0.52, grip='palm', use='center', upright=True),
    'cup':      dict(len=0.66, wid=0.62, grip='palm', use='rim', upright=True),
    'bottle':   dict(len=1.30, wid=0.36, grip='palm', use='rim', upright=True),
    'book':     dict(len=1.25, wid=0.95, grip='palm', use='center', upright=True),
    'notebook': dict(len=1.20, wid=0.90, grip='palm', use='center', upright=True),
    'pen':      dict(len=0.90, wid=0.09, grip='pinch', use='tip', upright=False),
    'dumbbell': dict(len=1.40, wid=0.40, grip='palm', use='center', upright=False),
    'remote':   dict(len=0.90, wid=0.26, grip='palm', use='tip', upright=False),
    'pack':     dict(len=0.80, wid=0.55, grip='palm', use='top', upright=True),
}
HL = 35 * 1.7                         # hand length in canvas px (cast5.hand_points)
UA, FA, TH, SH = cast5.UA, cast5.FA, cast5.TH, cast5.SH
CW, CH, CX, GROUND = cast5.CW, cast5.CH, cast5.CX, cast5.GROUND
ARMS = ('la', 'ra'); LEGS = ('ll', 'rl')
CHAN = ('la1', 'la2', 'ra1', 'ra2', 'll1', 'll2', 'rl1', 'rl2', 'tilt', 'jump')
LOGGING = False; LOG = []; FRAME = {}
SAYS = []                              # every say() (lip sync) -> body_gate checks each voice line has a moving mouth
INKB = (28, 22, 24)                    # BGR ink for screen-space bits

def P(*xy): return tuple(int(round(v)) for v in xy)
def clamp(v, a, b): return a if v < a else b if v > b else v
def smooth(x): x = clamp(x, 0.0, 1.0); return x * x * (3 - 2 * x)
def ang_of(dx, dy): return math.degrees(math.atan2(dx, dy))           # cast5 convention: 0 = down, + = toward screen right
def vec(a, l): return cast5.vec(a, l)

def motion_ease(x, antic=0.0, over=0.0):
    """0..1 -> 0..1 with a wind-up (goes back a little first) and an overshoot that settles (Disney: anticipation, follow-through)."""
    x = clamp(x, 0.0, 1.0)
    if antic > 0 and x < 0.22: return -antic * math.sin(math.pi * x / 0.22)
    y = (x - 0.22) / 0.78 if antic > 0 else x
    if over <= 0: return 1 - (1 - y) ** 3
    c1 = over; c3 = c1 + 1; return 1 + c3 * (y - 1) ** 3 + c1 * (y - 1) ** 2

def noise1(t, seed):
    """smooth value noise -1..1"""
    i = math.floor(t); f = t - i; f = f * f * (3 - 2 * f)
    def h(n): return math.sin(n * 127.1 + seed * 311.7) * 43758.5453 % 1.0 * 2 - 1
    return h(i) * (1 - f) + h(i + 1) * f

def pose_dict(pose):
    d = dict(cast5.POSES[pose]) if isinstance(pose, str) else dict(pose)
    out = {'la1': d['la'][0], 'la2': d['la'][1], 'ra1': d['ra'][0], 'ra2': d['ra'][1], 'll1': d['ll'][0], 'll2': d['ll'][1],
           'rl1': d['rl'][0], 'rl2': d['rl'][1], 'tilt': d.get('tilt', 0), 'jump': d.get('jump', 0)}
    extra = {k: d[k] for k in ('hand_l', 'hand_r', 'chair', 'dy', 'front', 'phone') if k in d}
    return out, extra

# ---------------- arm geometry (same maths as cast5.figure) ----------------
def shoulder_pt(side, dy): return (CX - 70, cast5.SHY + dy + 18) if side == 'l' else (CX + 70, cast5.SHY + dy + 18)

def arm_points(side, a1, a2, dy):
    sh = shoulder_pt(side, dy); e, h = cast5.fk(sh, a1, UA, a2, FA)
    cx_, cy_ = 2 * e[0] - (sh[0] + h[0]) / 2, 2 * e[1] - (sh[1] + h[1]) / 2
    hp = cast5.hand_points(h, math.degrees(math.atan2(h[0] - cx_, h[1] - cy_)), 1 if side == 'l' else -1); hp['side'] = side
    return sh, e, hp

def canvas_joints(pd, dy):
    """all joints in canvas px straight from the numbers (no drawing): same maths as cast5.figure"""
    J = {}; shY, hipY = cast5.SHY + dy, cast5.HIPY + dy
    for sd in 'lr':
        a = 'la' if sd == 'l' else 'ra'; sh, e, hp = arm_points(sd, pd[a + '1'], pd[a + '2'], dy)
        J['shoulder_' + sd], J['elbow_' + sd], J['hand_' + sd] = sh, e, hp
        hip = (CX - 30, hipY - 6) if sd == 'l' else (CX + 30, hipY - 6)
        k, f = cast5.fk(hip, pd[('ll' if sd == 'l' else 'rl') + '1'], TH, pd[('ll' if sd == 'l' else 'rl') + '2'], SH)
        J['hip_' + sd], J['knee_' + sd], J['foot_' + sd] = hip, k, (f[0], f[1] + 14)
    t = pd['tilt']; ca, sa = math.cos(math.radians(t)), math.sin(math.radians(t)); c0 = (CX, shY - 20)
    def rot(x, y): return (c0[0] + (x - c0[0]) * ca - (y - c0[1]) * sa, c0[1] + (x - c0[0]) * sa + (y - c0[1]) * ca)
    hx, hy, r = CX + 4, shY - 116, 112
    J.update(head=rot(hx, hy), head_r=r, mouth=rot(hx + 0.04 * r, hy + 0.52 * r), eye=rot(hx + 4, hy + 6),
             ear_l=rot(hx - 0.98 * r, hy + 15), ear_r=rot(hx + 0.98 * r, hy + 15), neck=(CX, shY - 6), torso=(CX - 84, shY - 26, CX + 84, hipY - 4))
    return J

def ik2(sh, target, side):   # (kept for quick estimates)
    """two-bone IK (fixed UA, FA): wrist to target, elbow OUT and down. -> (a1, a2, miss_px)"""
    dx, dy = target[0] - sh[0], target[1] - sh[1]; d = math.hypot(dx, dy); miss = 0.0
    lo, hi = abs(UA - FA) + 1, UA + FA - 0.5
    if d > hi: miss = d - hi; d = hi
    d = max(d, lo); th = ang_of(dx, dy)
    al = math.degrees(math.acos(clamp((UA * UA + d * d - FA * FA) / (2 * UA * d), -1, 1)))
    best = None
    for s in (1, -1):
        a1 = th + s * al; e = (sh[0] + vec(a1, UA)[0], sh[1] + vec(a1, UA)[1])
        w = (sh[0] + vec(th, d)[0], sh[1] + vec(th, d)[1]); a2 = ang_of(w[0] - e[0], w[1] - e[1])
        score = (e[0] - sh[0]) * (1 if side == 'r' else -1) + 0.6 * (e[1] - sh[1])       # elbow outward + down = natural
        if best is None or score > best[0]: best = (score, a1, a2)
    return best[1], best[2], miss

def prop_use_offset(name, hp):
    """vector wrist -> the prop's USE point (what touches the mouth / ear / table)"""
    if not name: return (hp['tip'][0] - hp['wrist'][0], hp['tip'][1] - hp['wrist'][1])
    g = prop_geom(name, hp); u = g['use']; return (u[0] - hp['wrist'][0], u[1] - hp['wrist'][1])

def wrap(a): return (a + 180) % 360 - 180

def _use_pt(side, a1, a2, dy, prop):
    _, e, hp = arm_points(side, a1, a2, dy); off = prop_use_offset(prop, hp)
    return (hp['wrist'][0] + off[0], hp['wrist'][1] + off[1]), e

def solve_reach(side, target, dy, prop=None, a_now=(0, 0)):
    """IK on the REAL drawn hand (curved arm, prop use point): damped Gauss-Newton from several starts,
    natural elbow (out + down) wins ties. Angles come back near a_now (no 360 deg spins). -> (a1, a2, miss_px)"""
    sh = shoulder_pt(side, dy); seeds = [tuple(a_now)]
    for k in (0.0, 0.6):
        _, _, hp = arm_points(side, *a_now, dy); off = prop_use_offset(prop, hp)
        w = (target[0] - off[0] * k, target[1] - off[1] * k)
        for sg in (1, -1):
            dx, dy_ = w[0] - sh[0], w[1] - sh[1]; d = clamp(math.hypot(dx, dy_), abs(UA - FA) + 1, UA + FA - 0.5); th = ang_of(dx, dy_)
            al = math.degrees(math.acos(clamp((UA * UA + d * d - FA * FA) / (2 * UA * d), -1, 1)))
            a1 = th + sg * al; e = (sh[0] + vec(a1, UA)[0], sh[1] + vec(a1, UA)[1])
            seeds.append((a1, ang_of(sh[0] + vec(th, d)[0] - e[0], sh[1] + vec(th, d)[1] - e[1])))
    best = None
    for a1, a2 in seeds:
        lam = 1e-3
        for _ in range(30):
            p, _e = _use_pt(side, a1, a2, dy, prop); r = (p[0] - target[0], p[1] - target[1])
            if math.hypot(*r) < 0.5: break
            J = []
            for da in ((0.5, 0), (0, 0.5)):
                q, _ = _use_pt(side, a1 + da[0], a2 + da[1], dy, prop); J.append(((q[0] - p[0]) / 0.5, (q[1] - p[1]) / 0.5))
            a, b, c, d_ = J[0][0], J[1][0], J[0][1], J[1][1]                # 2x2 Jacobian columns
            jtj = [[a * a + c * c + lam, a * b + c * d_], [a * b + c * d_, b * b + d_ * d_ + lam]]
            g = (a * r[0] + c * r[1], b * r[0] + d_ * r[1]); det = jtj[0][0] * jtj[1][1] - jtj[0][1] * jtj[1][0]
            if abs(det) < 1e-9: break
            s1 = (jtj[1][1] * g[0] - jtj[0][1] * g[1]) / det; s2 = (-jtj[1][0] * g[0] + jtj[0][0] * g[1]) / det
            n1, n2 = a1 - clamp(s1, -25, 25), a2 - clamp(s2, -25, 25)
            q, _ = _use_pt(side, n1, n2, dy, prop)
            if math.hypot(q[0] - target[0], q[1] - target[1]) < math.hypot(*r): a1, a2, lam = n1, n2, lam * 0.5
            else: lam *= 8
        p, e = _use_pt(side, a1, a2, dy, prop); miss = math.hypot(p[0] - target[0], p[1] - target[1])
        bend = wrap(a2 - a1) * (1 if side == 'r' else -1)                   # elbow bends the human way (inward)
        natural = (e[0] - sh[0]) * (1 if side == 'r' else -1) + 0.6 * (e[1] - sh[1]) - (40 if bend > 8 else 0)
        score = (round(miss / 3), -natural)
        if best is None or score < best[0]: best = (score, a1, a2, miss)
    _, a1, a2, miss = best
    a1 = a_now[0] + wrap(a1 - a_now[0]); a2 = a_now[1] + wrap(a2 - a_now[1])
    return a1, a2, miss

# ---------------- props: geometry (canvas px) + drawing on the cast5 pen ----------------
def _rot(v, deg):
    r = math.radians(deg); c, s = math.cos(r), math.sin(r); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)

def prop_geom(name, hp, tipdeg=0.0):
    """-> dict(seg=(p0, p1) main axis, use, tip, w, upright). tipdeg tilts a container (drinking)."""
    T = PROPS[name]; L, Wd = T['len'] * HL, T['wid'] * HL; d, n = hp['d'], hp['n']
    if name in ('cig', 'pen'):
        sg = 1 if hp.get('side', 'r') == 'r' else -1
        if name == 'cig': u = (sg * 0.86, 0.51)                                 # out + a bit down, away from face and body (gravity)
        else: u = max((_rot(d, 30), _rot(d, -30)), key=lambda v: v[0] * sg)    # pen along the fingers
        g = hp['pinch']
        p0 = (g[0] - u[0] * L * 0.2, g[1] - u[1] * L * 0.2); p1 = (g[0] + u[0] * L * 0.8, g[1] + u[1] * L * 0.8)
        return dict(seg=(p0, p1), use=p0 if name == 'cig' else p1, tip=p1, w=Wd, dir=u)
    g = hp['palm']
    if T['upright']:
        up = _rot((0, -1), tipdeg)
        c = (g[0] + up[0] * L * 0.18, g[1] + up[1] * L * 0.18)
    else:
        up = n if name in ('dumbbell',) else d; c = g
    p0 = (c[0] - up[0] * L / 2, c[1] - up[1] * L / 2); p1 = (c[0] + up[0] * L / 2, c[1] + up[1] * L / 2)
    use = {'center': c, 'rim': p1, 'top': p1, 'tip': p1}[T['use']]
    return dict(seg=(p0, p1), use=use, tip=p1, w=Wd, dir=up, c=c)

def _quad(p0, p1, w):
    d = (p1[0] - p0[0], p1[1] - p0[1]); l = math.hypot(*d) or 1; n = (-d[1] / l * w / 2, d[0] / l * w / 2)
    return [(p0[0] + n[0], p0[1] + n[1]), (p1[0] + n[0], p1[1] + n[1]), (p1[0] - n[0], p1[1] - n[1]), (p0[0] - n[0], p0[1] - n[1])]

def _lerp(a, b, k): return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)

def draw_prop(p, name, hp, opts):
    """draw a held prop in canvas px on the cast5 Pen (under the fingers, so the hand wraps it)"""
    g = prop_geom(name, hp, opts.get('tip', 0.0)); p0, p1 = g['seg']; w = g['w']; ow = 3.2
    if name == 'cig':
        p.poly(_quad(p0, p1, w), (244, 240, 236), ow); p.poly(_quad(p0, _lerp(p0, p1, 0.3), w), (226, 150, 70), 0)     # paper + filter
        if opts.get('lit', True): p.poly(_quad(_lerp(p0, p1, 0.92), p1, w), (120, 116, 112), 0)                         # ash
    elif name == 'pen':
        p.poly(_quad(p0, p1, w * 1.4), (40, 60, 150), ow * 0.8); p.poly(_quad(_lerp(p0, p1, 0.88), p1, w), (230, 230, 230), 0)
    elif name == 'phone':
        p.poly(_quad(p0, p1, w), (40, 40, 48), ow); p.poly(_quad(_lerp(p0, p1, 0.07), _lerp(p0, p1, 0.93), w * 0.76), (255, 105, 180), 0)
    elif name == 'lighter':
        p.poly(_quad(p0, p1, w), (210, 60, 50), ow); p.poly(_quad(_lerp(p0, p1, 0.78), p1, w * 0.9), (190, 190, 196), 0)
    elif name == 'cup':
        c = _lerp(p0, p1, 0.5); r = w / 2; h = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2
        side = 1 if hp.get('side') == 'l' else -1                       # handle on the far side from the fingers
        xa, xb = sorted((c[0] + side * r * 0.75, c[0] + side * r * 1.45)); p.el((xa, c[1] - h * 0.45, xb, c[1] + h * 0.35), None, ow)
        p.poly(_quad(p0, p1, w), (245, 245, 240), ow); p.poly(_quad(_lerp(p0, p1, 0.55), _lerp(p0, p1, 0.75), w * 0.98), (220, 70, 70), 0)
    elif name == 'bottle':
        p.poly(_quad(p0, _lerp(p0, p1, 0.66), w), (70, 140, 90), ow); p.poly(_quad(_lerp(p0, p1, 0.64), p1, w * 0.42), (70, 140, 90), ow)
        p.poly(_quad(_lerp(p0, p1, 0.2), _lerp(p0, p1, 0.45), w * 0.98), (240, 230, 200), 0)
    elif name in ('book', 'notebook'):
        col = (190, 60, 60) if name == 'book' else (245, 235, 200)
        p.poly(_quad(p0, p1, w), col, ow); p.poly(_quad(_lerp(p0, p1, 0.06), _lerp(p0, p1, 0.94), w * 0.12), (60, 40, 40) if name == 'book' else (90, 120, 200), 0)
    elif name == 'dumbbell':
        p.ln([p0, p1], cast5.INK, 9); p.ln([p0, p1], (150, 150, 160), 5)
        for q in (_lerp(p0, p1, 0.08), _lerp(p0, p1, 0.92)): p.poly(_quad(_lerp(q, p0 if q == _lerp(p0, p1, 0.08) else p1, 0.0), q, w), (60, 60, 70), ow) if False else p.el((q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2), (60, 60, 70), ow)
    elif name == 'pack':
        p.poly(_quad(p0, p1, w), (245, 245, 240), ow); p.poly(_quad(_lerp(p0, p1, 0.62), p1, w * 0.98), (200, 40, 45), 0)
        p.poly(_quad(_lerp(p0, p1, 0.98), _lerp(p0, p1, 1.12), w * 0.22), (226, 150, 70), 0)          # one filter sticking out
    elif name == 'remote':
        p.poly(_quad(p0, p1, w), (50, 50, 58), ow); p.el((p1[0] - 5, p1[1] - 5, p1[0] + 5, p1[1] + 5), (220, 60, 60))

# ---------------- timelines ----------------
class Track:
    """keys (t, dur, value, ease) -> value at t; each new key starts from wherever the last move was"""
    def __init__(s): s.k = []
    def add(s, t, v, dur=0.0, ease=None): s.k.append((t, dur, v, ease)); s.k.sort(key=lambda z: z[0])
    def __bool__(s): return bool(s.k)
    def at(s, t, default=0.0):
        if not s.k: return default
        cur = s.k[0][2]
        for i, (t0, dur, v, ease) in enumerate(s.k):
            if t < t0: break
            nxt = s.k[i + 1][0] if i + 1 < len(s.k) else None
            tt = min(t, nxt) if nxt is not None else t
            if dur <= 0 or not isinstance(v, (int, float)): cur = v; continue
            f = (ease or smooth)(clamp((tt - t0) / dur, 0.0, 1.0)); cur = cur + (v - cur) * f
        return cur

class Steps:
    """discrete values switching at times (mood, hand shape, prop in hand)"""
    def __init__(s, v=None): s.k = [(-1e9, v)]
    def add(s, t, v): s.k.append((t, v)); s.k.sort(key=lambda z: z[0])
    def at(s, t):
        v = s.k[0][1]
        for t0, v0 in s.k:
            if t >= t0: v = v0
        return v

# ---------------- the actor ----------------
_SPR = collections.OrderedDict(); SPR_MAX = 260

def _sprite(key, pdict, mood, props, extra):
    k = (key, tuple(sorted(pdict.items())), mood, props, tuple(sorted(extra.items())))
    if k in _SPR: _SPR.move_to_end(k); return _SPR[k]
    pose = {'la': (pdict['la1'], pdict['la2']), 'ra': (pdict['ra1'], pdict['ra2']), 'll': (pdict['ll1'], pdict['ll2']),
            'rl': (pdict['rl1'], pdict['rl2']), 'tilt': pdict['tilt'], 'jump': pdict['jump'], **extra}
    pm = {s_: (n_, dict(o_)) for s_, n_, o_ in props}
    def hook(p, side, hp, layer):
        hp['side'] = side
        if side in pm:
            name, o = pm[side]
            if layer != ('over' if name in ('cig', 'pen') else 'under'): return      # between the fingers = on top; the rest = gripped
            draw_prop(p, name, hp, o); hp['prop'] = name; hp['geom'] = prop_geom(name, hp, o.get('tip', 0.0))
    cast5.PROP_HOOK = hook
    try: im, J = cast5.figure(key, pose, mood=mood, prop=False, joints=True)
    finally: cast5.PROP_HOOK = None
    a = np.asarray(im).astype(np.float32) / 255.0
    rgba = np.dstack([a[..., 2::-1] * a[..., 3:4], a[..., 3:4]]).astype(np.float32)        # BGR premultiplied + alpha
    ys, xs = np.nonzero(a[..., 3] > 0.05); bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, 0, 0)
    _SPR[k] = (rgba, J, bb)
    if len(_SPR) > SPR_MAX: _SPR.popitem(last=False)
    return _SPR[k]

class Actor:
    def __init__(s, key, x=540, feet=1590, sc=1.0, flip=False, profile_key=None, name=None):
        s.key_, s.name = key, name or key
        s.pf = profile(profile_key or key); s.seed = sum(map(ord, s.name)) % 97
        s.ch = {c: Track() for c in CHAN}; s.x, s.feet, s.sc = Track(), Track(), Track(); s.leanT = Track()
        s.x.add(-1e9, x); s.feet.add(-1e9, feet); s.sc.add(-1e9, sc); s.leanT.add(-1e9, 0.0)
        s.flip = Steps(flip); s.mood = Steps('idle'); s.hands = {'l': Steps('relax'), 'r': Steps('relax')}
        s.extra = Steps({}); s.props = {'l': Steps(None), 'r': Steps(None)}; s.mouthprop = Steps(None)
        s.reaches = []; s.walks = []; s.slides = []; s.drags = []; s.events = []
        s.key(-1e9, 'idle')
        s.idle_on = True; s.says = []; s.clips = []; s.flames = []; s.puffs = []

    # --- authoring ---
    def key(s, t, pose=None, mood=None, dur=None, ease=None, **ch):
        """reach a pose at t over dur (profile default). ch: la=(a1,a2) ra ll rl tilt jump; hand_l/hand_r = relax|open|point|fist"""
        d = s.pf['dur'] if dur is None else dur
        e = ease or (lambda x: motion_ease(x, s.pf['antic'], s.pf['over']))
        if pose is not None:
            pd, extra = pose_dict(pose)
            for c, v in pd.items(): s.ch[c].add(t, v, d if t > -1e8 else 0, e)
            for side in 'lr': s.hands[side].add(t + d * 0.5, extra.pop('hand_' + side, 'relax'))
            s.extra.add(t, {k: v for k, v in extra.items() if k in ('chair', 'dy', 'front')})
        for c, v in ch.items():
            if c in ('la', 'ra', 'll', 'rl'): s.ch[c + '1'].add(t, v[0], d, e); s.ch[c + '2'].add(t, v[1], d, e)
            elif c in ('tilt', 'jump'): s.ch[c].add(t, v, d, e)
            elif c in ('hand_l', 'hand_r'): s.hands[c[-1]].add(t + d * 0.5, v)
        if mood: s.mood.add(t, mood)
        return s
    def face(s, t, mood): s.mood.add(t, mood); return s
    def turn(s, t, flip): s.flip.add(t, flip); return s
    def lean(s, t, deg, dur=None): s.leanT.add(t, deg, s.pf['dur'] if dur is None else dur); return s
    def place(s, t, x=None, feet=None, sc=None):
        """a CUT to a new spot (only at a shot start). Moving inside a shot = walk() or slide()."""
        if x is not None: s.x.add(t, x)
        if feet is not None: s.feet.add(t, feet)
        if sc is not None: s.sc.add(t, sc)
        return s
    def slide(s, t0, t1, x=None, feet=None, sc=None):
        """moved by something else (car, camera push, chair): no steps, allowed by the gate"""
        for tr, v in ((s.x, x), (s.feet, feet), (s.sc, sc)):
            if v is not None: tr.add(t0, v, t1 - t0)
        s.slides.append((t0, t1)); return s
    def hold(s, t, side, prop, **opts):
        """prop in hand from t (None = empty). opts: lit (cig), tip (container tilt deg)"""
        if prop and prop not in PROPS: raise KeyError(f'unknown prop {prop}: add it to rig.PROPS (size in hand lengths)')
        s.props[side].add(t, (prop, tuple(sorted(opts.items()))) if prop else None)
        if prop: s.hands[side].add(t, 'relax')
        return s
    def mouth(s, t, prop): s.mouthprop.add(t, prop); return s
    def reach(s, t0, t1, side, target, ramp=None):
        """IK: hand (or its prop's use point) goes to target from t0, stays until t1, then back.
        target = 'mouth' | 'ear_r' ... (own joint) | (actor, joint) | (x, y) screen | callable(t) -> (x, y)"""
        s.reaches.append(dict(t0=t0, t1=t1, side=side, target=target, ramp=ramp or s.pf['dur'] * 1.2)); return s
    def drag(s, t0, t1): s.drags.append((t0, t1)); return s
    def flame(s, t0, t1, side='l'): s.flames.append((t0, t1, side)); return s
    def puff(s, t, kind='exhale', size=1.0):
        """smoke out of the mouth: exhale (a long stream out + up) | cough (short bursts) | sigh (soft cloud)"""
        s.puffs.append((t, kind, size)); return s
    def say(s, t0, key=None, text='', wav=None):
        """LIP SYNC: the mouth follows the voice file (WORK/vo/<key>.wav, loudness -> how open, letters -> shape A E O M S).
        Without the wav (gate, stills before voices) it flaps from the text at ~2.6 words/s. Also small talking nods."""
        L = Speech(t0, key, text, wav); s.says.append(L); SAYS.append((s.name, L)); return s
    def play(s, t0, motion, speed=1.0, parts=('arms', 'head', 'lean'), blend=0.25, mirror=False, amount=1.0):
        """MOCAP: play a motion recorded from a phone video (mocap.py -> motions/<name>.json) from t0.
        parts: arms / legs / head (tilt) / lean. mirror swaps left and right. amount < 1 = calmer copy."""
        m = load_motion(motion); s.clips.append(dict(t0=t0, m=m, speed=speed, parts=set(parts), blend=blend, mirror=mirror, amount=amount))
        return s
    def walk(s, t0, t1, to_x, feet=None, sc=None):
        """walk to to_x between t0 and t1: feet stay planted, stride + cadence from the profile"""
        x0 = s.x.at(t0); s.x.add(t0, to_x, t1 - t0, lambda f: f)
        if feet is not None: s.feet.add(t0, feet, t1 - t0, lambda f: f)
        if sc is not None: s.sc.add(t0, sc, t1 - t0, lambda f: f)
        s.walks.append(dict(t0=t0, t1=t1, x0=x0, x1=to_x)); s.turn(t0, to_x < x0); return s
    def give(s, t, side, other, side2, dur=0.6):
        """hand-to-hand: both reach to the meeting point over dur, prop changes hands at t, both let go after"""
        def m(tt):
            a, b = s.joint(tt, 'shoulder_' + side), other.joint(tt, 'shoulder_' + side2)
            return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.75 * UA * (s.sc.at(tt) + other.sc.at(tt)) / 2)
        s.reach(t - dur, t + 0.05, side, m, ramp=dur * 0.8); other.reach(t - dur, t + dur * 0.6, side2, m, ramp=dur * 0.8)
        pr = s.props[side].at(t)
        if pr:
            s.props[side].add(t, None); other.props[side2].add(t, pr)
        s.events.append(dict(kind='give', t=t, a=s, sa=side, b=other, sb=side2)); return s

    # --- evaluation ---
    def _walk_at(s, t):
        for w in s.walks:
            if w['t0'] <= t <= w['t1'] and w['x1'] != w['x0']: return w
        return None
    def state(s, t, ik=True):
        """all pose numbers at t (canvas angles) + placement. ik=False = the pose before any reach (for other actors' targets)"""
        pd = {c: s.ch[c].at(t) for c in CHAN}
        extra = dict(s.extra.at(t)); x, feet, sc = s.x.at(t), s.feet.at(t), s.sc.at(t); flip = s.flip.at(t)
        lean = s.pf['lean'] * (-1 if flip else 1) + s.leanT.at(t)          # posture leans toward where he faces
        walking = False; w = s._walk_at(t)
        if w:                                                               # planted-feet walk
            walking = True; dist = abs(x - w['x0']) / max(sc, 1e-6); total = abs(w['x1'] - w['x0']) / max(sc, 1e-6)
            dur = w['t1'] - w['t0']; speed = total / max(dur, 1e-6)
            A = clamp(math.degrees(math.asin(clamp(speed / (s.pf['cadence'] * 2 * (TH + SH)) , 0.05, 0.5))), 9, 30)
            phi = _phase(dist, A); sA = math.sin(phi); cA = math.cos(phi); dirx = 1 if w['x1'] > w['x0'] else -1
            if flip: dirx = -dirx                                          # canvas is mirrored when flipped
            th = A * sA; K = 26 * s.pf['bob']
            pd['ll1'] = dirx * th; pd['ll2'] = dirx * th - dirx * K * max(0.0, cA)
            pd['rl1'] = -dirx * th; pd['rl2'] = -dirx * th - dirx * K * max(0.0, -cA)
            hold_l, hold_r = s.props['l'].at(t), s.props['r'].at(t)
            for arm, leg, hold in (('la', 'll1', hold_l), ('ra', 'rl1', hold_r)):    # arm swings against its own leg
                k = 0.3 if hold else 1.0
                pd[arm + '1'] -= pd[leg] * 0.7 * k; pd[arm + '2'] -= pd[leg] * 0.95 * k
        # mocap clips (phone video of him acting): replace the chosen channels, blended in / out
        cw = 0.0
        for c_ in s.clips:
            m = c_['m']; dur = m['n'] / m['fps'] / c_['speed']
            if not (c_['t0'] <= t <= c_['t0'] + dur): continue
            w = smooth((t - c_['t0']) / c_['blend']) * (1 - smooth((t - c_['t0'] - dur + c_['blend']) / c_['blend'])) * c_['amount']
            f = (t - c_['t0']) * c_['speed'] * m['fps']; cw = max(cw, w)
            for ch, part in (('la1', 'arms'), ('la2', 'arms'), ('ra1', 'arms'), ('ra2', 'arms'), ('ll1', 'legs'), ('ll2', 'legs'),
                             ('rl1', 'legs'), ('rl2', 'legs'), ('tilt', 'head')):
                if part not in c_['parts']: continue
                src = ch if not c_['mirror'] else {'la1': 'ra1', 'la2': 'ra2', 'ra1': 'la1', 'ra2': 'la2', 'll1': 'rl1', 'll2': 'rl2', 'rl1': 'll1', 'rl2': 'll2'}.get(ch, ch)
                v = _sample(m['ch'][src], f) * (-1 if c_['mirror'] else 1)
                pd[ch] += (v - pd[ch]) * w
            if 'lean' in c_['parts']: lean += _sample(m['ch']['lean'], f) * (-1 if c_['mirror'] else 1) * w
        # talking: small nods on the loud syllables
        for L in s.says:
            lv = L.level(t)
            if lv is not None: pd['tilt'] += 2.5 * (lv - 0.35) * math.sin(t * 5.3 + s.seed)
        # idle life: weight-shift lean (pivot = feet, so feet never slide), head follow-through, fidget
        if s.idle_on and not walking and cw < 0.5:
            lean += s.pf['sway'] * math.sin(2 * math.pi * s.pf['sway_hz'] * t + s.seed)
            pd['tilt'] += 0.6 * s.pf['sway'] * math.sin(2 * math.pi * s.pf['sway_hz'] * t + s.seed - 0.8)
            if s.pf['fidget']:
                for c in ('la2', 'ra2'): pd[c] += s.pf['fidget'] * noise1(t * 5, s.seed + len(c))
        vx = (s.x.at(t + 0.04) - s.x.at(t - 0.04)) / 0.08
        pd['tilt'] += -s.pf['lag'] * vx * (1 if not flip else -1)
        # IK reaches (weights ramp in/out)
        misses = []; drink = {}
        for r in (s.reaches if ik else ()):
            if not (r['t0'] - 1e-6 <= t <= r['t1'] + r['ramp']): continue
            wgt = smooth((t - r['t0']) / r['ramp']) * (1 - smooth((t - r['t1']) / r['ramp']))
            if wgt <= 0: continue
            tgt = s._target_canvas(r['target'], t, x, feet, sc, flip, lean, pd, extra)
            side = r['side']; cs = 'ra' if side == 'r' else 'la'
            pr = s.props[side].at(t); pname = pr[0] if pr else None
            a1, a2, miss = solve_reach(side, tgt, _plant_dy(pd, extra), pname, (pd[cs + '1'], pd[cs + '2']))
            pd[cs + '1'] += (a1 - pd[cs + '1']) * wgt; pd[cs + '2'] += (a2 - pd[cs + '2']) * wgt
            if wgt > 0.95: misses.append((side, miss * sc))
            if pname in ('cup', 'bottle') and r['target'] == 'mouth': drink[side] = wgt
            extra['front'] = 'over' if r['target'] in ('mouth', 'eye', 'ear_l', 'ear_r', 'head') else extra.get('front') or True
        if not extra.get('chair') and not pd['jump']: extra['dy'] = _plant_dy(pd, extra)
        return dict(pd=pd, extra=extra, x=x, feet=feet, sc=sc, flip=flip, lean=lean, walking=walking, misses=misses, drink=drink)

    def _xf(s, x, feet, sc, flip, lean, br=1.0):
        """2x3 matrix canvas -> screen: mirror, scale, breathe (y), lean around the feet, move"""
        fx = -1.0 if flip else 1.0; r = math.radians(lean); c, sn = math.cos(r), math.sin(r)
        A = np.array([[c, -sn], [sn, c]]) @ np.array([[fx * sc, 0], [0, sc * br]])
        t = np.array([x, feet]) - A @ np.array([CX, GROUND]); return np.hstack([A, t[:, None]])
    def _target_canvas(s, target, t, x, feet, sc, flip, lean, pd, extra):
        if isinstance(target, str):                                         # own joint ('mouth', 'ear_r', 'shoulder_l') or 'look'
            J = canvas_joints(pd, _plant_dy(pd, extra))
            if target == 'look': return (J['head'][0], J['head'][1] + 1.5 * J['head_r'])   # phone / book held up to read
            v = J[target]; return v['palm'] if isinstance(v, dict) else v
        if callable(target): pt = target(t)
        elif isinstance(target, tuple) and len(target) == 2 and isinstance(target[0], (Actor, Shadow)): pt = target[0].joint(t, target[1])
        else: pt = target
        Mi = cv2.invertAffineTransform(s._xf(x, feet, sc, flip, lean).astype(np.float64))
        return tuple(Mi @ np.array([pt[0], pt[1], 1.0]))
    def screen_joints(s, t, ik=False):
        """every joint in SCREEN px, computed (no drawing). ik=False: before reaches (safe as another actor's target)"""
        st = s.state(t, ik); dy = st['extra'].get('dy', 0) - st['pd']['jump']
        return _map_joints(canvas_joints(st['pd'], dy), s._xf(st['x'], st['feet'], st['sc'], st['flip'], st['lean']), st['flip'])
    def joint(s, t, name, ik=False):
        v = s.screen_joints(t, ik)[name]; return v['palm'] if isinstance(v, dict) else v

    def render(s, t):
        st = s.state(t)
        mood = s.mood.at(t); bl = _blink(t, s.pf['blink'], s.seed)
        vis = next((v for v in (L.viseme(t) for L in s.says) if v), None)
        if st['walking'] and (cast.CAST[s.key_].get('ink') == 'sam' or cast.CAST[s.key_].get('turn')): mood = mood.split('@')[0].partition(':')[0] + ':R'   # side head
        if vis and vis != 'x': mood = mood.split('@')[0] + '@' + vis
        if bl and not mood.startswith('~') and not mood.startswith('sleep'): mood = '~' + mood
        props = []
        for side in 'lr':
            pr = s.props[side].at(t)
            if pr:
                o = dict(pr[1])
                if st['drink'].get(side): o['tip'] = round(st['drink'][side] * 40 / 10) * 10 * (-1 if side == 'r' else 1)
                props.append((side, pr[0], tuple(sorted(o.items()))))
        ex = dict(st['extra']); ex['hand_l'] = s.hands['l'].at(t); ex['hand_r'] = s.hands['r'].at(t)
        spr = _sprite(s.key_, _quant(st['pd']), mood, tuple(sorted(props)), _qextra(ex))
        return st, spr

    def draw(s, fr, t, dim=1.0, alpha=1.0):
        """composite onto fr (BGR float32 0..255). Returns the screen joints dict."""
        st, (rgba, J, bb) = s.render(t)
        br = 1 + 0.008 * math.sin(2 * math.pi * t / s.pf['breath'] + s.seed)
        M = s._xf(st['x'], st['feet'], st['sc'], st['flip'], st['lean'], br)
        Hf, Wf = fr.shape[:2]
        o = cv2.warpAffine(rgba, M.astype(np.float32), (Wf, Hf), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        a = o[..., 3:4] * alpha
        fr[:] = fr * (1 - a) + o[..., :3] * 255.0 * dim * alpha
        SJ = _map_joints(J, M, st['flip'])
        hl = HL * st['sc']
        # screen-space bits: ember glow, mouth prop
        for side in 'lr':
            hp = SJ.get('hand_' + side)
            if hp and hp.get('prop') == 'cig':
                pr = s.props[side].at(t); lit = dict(pr[1]).get('lit', True) if pr else False
                if lit: _ember(fr, hp['geom']['tip'], hl, t, 1.0 + 1.4 * _in(t, s.drags))
            if hp and hp.get('prop') == 'cig':
                pr = s.props[side].at(t)
                if pr and dict(pr[1]).get('lit', True): _wisp(fr, hp['geom']['tip'], hl, t, s.seed)
            if hp and hp.get('prop') == 'lighter' and any(a <= t <= b and sd == side for a, b, sd in s.flames):
                _flame(fr, hp['geom']['tip'], hl, t)
        for t0_, kind, size in s.puffs:
            if t0_ <= t <= t0_ + 3.0: _puff(fr, SJ['mouth'], hl, t - t0_, kind, size, -1 if st['flip'] else 1, s.seed)
        if s.mood.at(t).lstrip('~').startswith('cry'):                  # tears fall from both eyes
            k = st['sc']; fx = -1 if st['flip'] else 1
            for sd in (-1, 1):
                for j in range(3):
                    u = (t * 1.3 + j / 3 + (0.17 if sd > 0 else 0)) % 1.0
                    x = SJ['eye'][0] + fx * sd * 38 * k + sd * u * 14 * k; y = SJ['eye'][1] + 14 * k + u * u * 120 * k
                    cv2.circle(fr, P(x, y), max(2, int(8 * k)), INKB, -1, cv2.LINE_AA)
                    cv2.circle(fr, P(x, y), max(1, int(6 * k)), (255, 205, 140), -1, cv2.LINE_AA)
        mp = s.mouthprop.at(t)
        if mp == 'cig':
            m = SJ['mouth']; dirx = -1 if st['flip'] else 1
            p1 = (m[0] + dirx * 1.0 * hl, m[1] + 0.42 * hl)
            _line(fr, m, p1, 0.17 * hl, (236, 240, 244)); _line(fr, m, _lerp(m, p1, 0.28), 0.17 * hl, (70, 150, 226), outline=False)
            _ember(fr, p1, hl, t, 1.0 + 1.4 * _in(t, s.drags)); SJ['mouth_prop'] = dict(prop='cig', seg=(m, p1), tip=p1)
        if LOGGING: _log(s, t, st, SJ, J, M, bb, Wf, Hf)
        s._last = SJ
        return SJ

    def tip(s, t, side='r'):
        """screen point of the held prop's tip (smoke wisps) or of the cigarette in the mouth; None if nothing"""
        st, (rgba, J, bb) = s.render(t)
        SJ = _map_joints(J, s._xf(st['x'], st['feet'], st['sc'], st['flip'], st['lean']), st['flip'])
        if s.mouthprop.at(t) == 'cig':
            m = SJ['mouth']; hl = HL * st['sc']; return (m[0] + (-1 if st['flip'] else 1) * 1.0 * hl, m[1] + 0.42 * hl)
        hp = SJ.get('hand_' + side); return hp['geom']['tip'] if hp and 'geom' in hp else None

# ---------------- helpers ----------------
# sides ('l' / 'r') are the character's OWN body sides as drawn unflipped; flip=True mirrors the whole body (the prop stays
# in the same hand). Joint names: head head_r mouth eye ear_l/r neck shoulder_l/r elbow_l/r hand_l/r hip_l/r knee_l/r foot_l/r torso

def _quant(pd):
    q = {}
    for c, v in pd.items(): q[c] = round(v / 2) * 2 if c not in ('tilt',) else round(v)
    return q

def _qextra(ex):
    out = {}
    for k, v in ex.items():
        if k == 'dy': out[k] = int(round(v / 2) * 2)
        elif k in ('chair', 'front', 'hand_l', 'hand_r'): out[k] = v
    return out

def _plant_dy(pd, extra):
    """dy so the LOWER foot stands exactly on the ground (any pose, any walk phase): no floating, no sinking"""
    if extra.get('chair'): return extra.get('dy', 0)
    best = -1e9
    for a, b in ((pd['ll1'], pd['ll2']), (pd['rl1'], pd['rl2'])):
        best = max(best, cast5.HIPY - 6 + TH * math.cos(math.radians(a)) + SH * math.cos(math.radians(b)))
    return (GROUND - 14) - best

@functools.lru_cache(maxsize=64)
def _phase_table(A):
    ph = np.linspace(0, 40 * math.pi, 40 * 400); f = (TH + SH) * np.sin(np.radians(A * np.sin(ph)))
    g = np.concatenate([[0], np.cumsum(np.abs(np.diff(f)))]); return ph, g

def _phase(dist, A):
    """walk phase from distance: the stance foot moves back exactly as far as the body moves forward (planted feet)"""
    ph, g = _phase_table(round(A, 1)); return float(np.interp(dist % g[-1], g, ph))

def _blink(t, rng, seed):
    r = np.random.default_rng(seed); tt = r.uniform(0, rng[0])
    while tt < t + 1:
        if tt <= t < tt + 0.13: return True
        tt += r.uniform(*rng)
    return False

def _in(t, spans):
    v = 0.0
    for a, b in spans: v = max(v, smooth((t - a) / 0.25) * (1 - smooth((t - b) / 0.25)))
    return v

def _blend_patch(fr, x0, y0, m, col, amax=1.0):
    Hf, Wf = fr.shape[:2]; h, w = m.shape
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(Wf, x0 + w), min(Hf, y0 + h)
    if xa >= xb or ya >= yb: return
    a = np.clip(m[ya - y0:yb - y0, xa - x0:xb - x0], 0, 1)[..., None] * amax
    fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - a) + np.array(col, np.float32) * a

def _smoke(fr, blobs, col=(178, 176, 182), blur=0.5):
    """blobs = [(x, y, r, alpha)] -> one soft grey cloud (drawn in a local box, cheap)"""
    if not blobs: return
    pad = int(max(b[2] for b in blobs) * 2 + 4)
    x0 = int(min(b[0] for b in blobs)) - pad; y0 = int(min(b[1] for b in blobs)) - pad
    x1 = int(max(b[0] for b in blobs)) + pad; y1 = int(max(b[1] for b in blobs)) + pad
    if x1 - x0 < 2 or y1 - y0 < 2 or (x1 - x0) * (y1 - y0) > 4e6: return
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    for x, y, r, a in blobs:
        cv2.circle(m, (int(x - x0), int(y - y0)), max(1, int(r)), float(a), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), max(1.0, blur * max(b[2] for b in blobs)))
    _blend_patch(fr, x0, y0, m, col)

def _wisp(fr, p, hl, t, seed):
    """thin smoke rising from a lit cigarette tip"""
    bl = []
    for i in range(9):
        k = i / 8; y = p[1] - k * 3.2 * hl; x = p[0] + math.sin(t * 1.7 + i * 0.7 + seed) * k * 0.45 * hl
        bl.append((x, y, 0.07 * hl + k * 0.16 * hl, 0.35 * (1 - k)))
    _smoke(fr, bl, blur=0.8)

def _puff(fr, m, hl, u, kind, size, dirx, seed):
    """u = seconds since the puff. exhale: stream out + up that swells and fades; cough: 3 short bursts; sigh: soft cloud"""
    bl = []; rng = np.random.default_rng(seed + int(kind == 'cough'))
    bursts = [0.0, 0.35, 0.7] if kind == 'cough' else [0.0]
    for b in bursts:
        v = u - b
        if v < 0: continue
        for i in range(10):
            f = (i + 1) / 10; age = v - f * 0.25
            if age < 0: continue
            sp = (1.4 if kind == 'exhale' else 0.9 if kind == 'cough' else 0.5) * hl
            x = m[0] + dirx * (sp * min(age, 0.8) * 1.6 + rng.uniform(-0.2, 0.2) * hl)
            y = m[1] - age * 0.9 * hl - (age ** 2) * 0.6 * hl
            r = (0.18 + age * 0.55) * hl * size; a = 0.55 * max(0.0, 1 - age / (2.4 if kind != 'cough' else 1.3))
            bl.append((x, y, r, a))
    _smoke(fr, bl, blur=0.55)

def _flame(fr, p, hl, t):
    h = 0.5 * hl * (1 + 0.12 * math.sin(t * 31)); w = 0.16 * hl
    g = np.zeros((int(3 * h) + 4, int(3 * h) + 4), np.float32); c = (g.shape[1] // 2, int(2.2 * h))
    cv2.ellipse(g, c, (max(1, int(w)), max(1, int(h * 0.55))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    cv2.ellipse(g, (c[0], c[1] - int(h * 0.35)), (max(1, int(w * 0.6)), max(1, int(h * 0.5))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    x0, y0 = int(p[0]) - c[0], int(p[1]) - c[1]
    glow = cv2.GaussianBlur(g, (0, 0), max(1, 0.4 * h))
    Hf, Wf = fr.shape[:2]; xa, ya, xb, yb = max(0, x0), max(0, y0), min(Wf, x0 + g.shape[1]), min(Hf, y0 + g.shape[0])
    if xa < xb and ya < yb:
        fr[ya:yb, xa:xb] = np.minimum(255, fr[ya:yb, xa:xb] + glow[ya - y0:yb - y0, xa - x0:xb - x0, None] * np.array([60, 160, 255], np.float32) * 1.4)
    _blend_patch(fr, x0, y0, cv2.GaussianBlur(g, (0, 0), 1.0), (90, 210, 255), 0.95)

def _map_pt(M, p): return (M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2])

def _map_joints(J, M, flip):
    S = {}
    for k, v in J.items():
        sk = k
        if isinstance(v, dict):
            hv = {kk: (_map_pt(M, vv) if isinstance(vv, tuple) and len(vv) == 2 and kk not in ('d', 'n') else vv) for kk, vv in v.items()}
            if 'geom' in v:
                g = v['geom']; hv['geom'] = {kk: (_map_pt(M, vv) if kk in ('use', 'tip', 'c') else tuple(_map_pt(M, q) for q in vv) if kk == 'seg' else vv) for kk, vv in g.items()}
            S[sk] = hv
        elif isinstance(v, tuple) and len(v) == 2: S[sk] = _map_pt(M, v)
        elif k == 'torso':
            pts = [_map_pt(M, (v[0], v[1])), _map_pt(M, (v[2], v[3]))]
            S[k] = (min(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), max(pts[0][0], pts[1][0]), max(pts[0][1], pts[1][1]))
        else: S[sk] = v
    S['scale'] = math.hypot(M[0, 0], M[1, 0])
    return S

def _line(fr, p0, p1, w, col, outline=True):
    if outline: cv2.line(fr, P(*p0), P(*p1), INKB, max(2, int(w + 4)), cv2.LINE_AA)
    cv2.line(fr, P(*p0), P(*p1), col, max(1, int(w)), cv2.LINE_AA)

def _ember(fr, p, hl, t, k=1.0):
    r = int(0.5 * hl) | 1; x0, y0 = int(p[0]) - r * 2, int(p[1]) - r * 2
    Hf, Wf = fr.shape[:2]
    if x0 >= Wf or y0 >= Hf or x0 + 4 * r < 0 or y0 + 4 * r < 0: return
    g = np.zeros((4 * r, 4 * r), np.float32); cv2.circle(g, (2 * r, 2 * r), max(2, int(0.09 * hl)), 1, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(g, (0, 0), 0.22 * hl)[..., None] * 1.6
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(Wf, x0 + 4 * r), min(Hf, y0 + 4 * r)
    fr[ya:yb, xa:xb] = np.minimum(255, fr[ya:yb, xa:xb] + g[ya - y0:yb - y0, xa - x0:xb - x0] * np.array([40, 110, 255], np.float32) * (1 + 0.2 * math.sin(t * 9)) * k)
    cv2.circle(fr, P(*p), max(2, int(0.07 * hl)), (40, 120, 255), -1, cv2.LINE_AA)

def _log(s, t, st, SJ, J, M, bb, Wf, Hf):
    corners = [_map_pt(M, (bb[0], bb[1])), _map_pt(M, (bb[2], bb[1])), _map_pt(M, (bb[0], bb[3])), _map_pt(M, (bb[2], bb[3]))]
    LOG.append(dict(t=FRAME.get('t', t), shot=FRAME.get('shot'), kind='actor', name=s.name, key=s.key_, W=Wf, H=Hf,
                    x=st['x'], feet=st['feet'], sc=st['sc'], flip=st['flip'], walking=st['walking'], slide=_in(t, [(a, b) for a, b in s.slides]) > 0,
                    pose={c: st['pd'][c] for c in CHAN}, misses=st['misses'], joints=SJ,
                    bbox=(min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners)),
                    events=[e for e in s.events if e['t'] <= t < e['t'] + FRAME.get('dt', 1e-3)]))

# ---------------- lip sync ----------------
VOWEL = {'a': 'a', 'e': 'e', 'i': 'e', 'y': 'e', 'o': 'o', 'u': 'o', 'w': 'o', 'm': 'm', 'b': 'm', 'p': 'm', 'f': 's', 'v': 's'}

class Speech:
    """one voice line: loudness envelope (wav) or a text estimate -> level 0..1 + viseme per frame (held >= 2 frames)"""
    def __init__(s, t0, key, text, wav):
        s.t0, s.key, s.text, s.wav = t0, key, text or '', wav; s.env = None; s.fps = 48; s.src = None
    def _load(s):
        if s.env is not None: return
        import os, wave
        path = s.wav or (os.path.join(os.environ.get('STYLE_E_WORK', ''), 'vo', f'{s.key}.wav') if s.key else None)
        if path and os.path.exists(path):
            with wave.open(path) as w_:
                sr = w_.getframerate(); y = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32) / 32768
                if w_.getnchannels() == 2: y = y.reshape(-1, 2).mean(1)
            hop = sr // s.fps; n = len(y) // hop
            rms = np.sqrt(np.convolve((y[:n * hop].reshape(n, hop) ** 2).mean(1), np.ones(3) / 3, 'same'))
            s.env = np.clip(rms / (np.percentile(rms[rms > 1e-4], 95) if (rms > 1e-4).any() else 1), 0, 1); s.src = 'wav'
        else:                                                                     # text estimate: ~2.6 words/s, 3 syllable pulses / word
            words = s.text.split() or ['...']; dur = max(0.6, len(words) / 2.6); n = int(dur * s.fps)
            tt = np.arange(n) / s.fps; env = np.zeros(n, np.float32)
            for i in range(len(words)):
                a = dur * i / len(words); b = dur * (i + 0.85) / len(words); k = (tt >= a) & (tt < b)
                env[k] = 0.55 + 0.45 * np.abs(np.sin((tt[k] - a) / (b - a) * math.pi * max(1, len(words[i]) // 3)))
            s.env = env; s.src = 'text'
        s.dur = len(s.env) / s.fps
    def level(s, t):
        s._load(); i = int((t - s.t0) * s.fps)
        return float(s.env[i]) if 0 <= i < len(s.env) else None
    def viseme(s, t):
        lv = s.level(t)
        if lv is None: return None
        t2 = s.t0 + math.floor((t - s.t0) * 12) / 12                                # on twos (12 changes / s): no chatter
        lv = s.level(t2) or 0.0
        if lv < 0.12: return 'x'
        letters = [c for c in s.text.lower() if c.isalpha()] or ['a']
        c = letters[min(len(letters) - 1, int((t2 - s.t0) / max(s.dur, 1e-6) * len(letters)))]
        v = VOWEL.get(c, 's')
        if lv < 0.35: return 'm' if v == 'm' else 's'
        return v if v in 'aeo' else ('a' if lv > 0.7 else 's')

def voices(VO, **who):
    """lip sync every line of an episode's VO list: voices(VO, dee=dee, shadow=sh) matches the key prefix ('dee1' -> dee)"""
    for t0, key, txt in VO:
        for name, a in who.items():
            if key.startswith(name): a.say(t0, key, txt); break

# ---------------- mocap motions ----------------
@functools.lru_cache(maxsize=32)
def _load_motion_file(path):
    import json; return json.load(open(path))

def load_motion(m):
    if isinstance(m, dict): return m
    import os
    path = m if os.path.exists(m) else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motions', m if m.endswith('.json') else m + '.json')
    return _load_motion_file(os.path.abspath(path))

def _sample(arr, f):
    if not arr: return 0.0
    i = int(f); k = f - i
    if i >= len(arr) - 1: return arr[-1]
    return arr[i] * (1 - k) + arr[i + 1] * k

# ---------------- the shadow (kit_v4 logo shadow, now with a rig) ----------------
SHADOW_ARMS = False                                                                     # the shadow has no arms (user 17 Dec)

class Shadow:
    """THE SHADOW v2 (user 17 Dec drawing): a floating smoke ghost about the size of the character - round head, tail that
    tapers down and curls, red oval eyes, crescent grin with jagged teeth, NO arms. It tempts and sometimes talks.
    Moves: peek (comes out from BEHIND his head - the usual entrance), emerge, lean_to (beside his ear), whisper, laugh,
    say (mouth opens with its voice), retreat. Idle: floats, tail swims, blinks. Never covers his face (gate).
    cx, base = tail tip, h = full height (default 680 = Dee at sc 1.0; scale it with the actor), lean = head x - cx."""
    def __init__(s, cx=800, base=1600, h=680, name='shadow'):
        s.name = name; s.cx, s.base, s.h, s.leanT = Track(), Track(), Track(), Track()
        s.eyes, s.alpha, s.glow, s.tail = Track(), Track(), Track(), Track()
        for tr, v in ((s.cx, cx), (s.base, base), (s.h, h), (s.leanT, 0.0), (s.eyes, 1.0), (s.alpha, 1.0), (s.glow, 0.95), (s.tail, -1.0)): tr.add(-1e9, v)
        s.arms = []; s.leans = []; s.moods = []; s.seed = 11; s.says = []; s.watch = []; s.stretch = []
    def set(s, t, dur=0.6, **kw):
        for k, v in kw.items(): getattr(s, k if k != 'lean' else 'leanT').add(t, v, dur)
        return s
    def look_at(s, t0, t1, actor, joint='head'):
        """its face turns toward his head (it watches him)"""
        s.watch.append((t0, t1, actor, joint)); return s
    def rise_over(s, t0, t1, actor, side='auto', h=None, rise=1.3, back=0.9):
        """THE MAIN MOVE (user 17 Dec): comes out from BEHIND his head, flows UP like smoke and settles ABOVE his head
        (a little to one side, fully visible), looks DOWN at him and tempts; at t1 it pours back behind his head and fades.
        h default = 1.1 x his head size. Draw the shadow BEFORE the actor."""
        import kit_v4 as K
        J = actor.screen_joints(t0); hx0, hy0 = J['head']; r = J['head_r'] * J.get('scale', 1.0)
        H_ = h or (1.0 * r / K.GHOST_R); s.h.add(t0 - 1e-3, H_); R = K.GHOST_R * H_
        sd = side if side in (-1, 1) else (1 if hx0 < K.W / 2 else -1)
        s.tail.add(t0 - 1e-3, -sd)
        s.alpha.add(t0 - 1e-3, 0.0); s.eyes.add(t0 - 1e-3, 0.0)
        s._put(t0 - 1e-3, hx0, hy0 + 0.1 * r)                                      # hidden behind his head
        s.alpha.add(t0, 1.0, 0.3)
        mx, my = hx0 + sd * (r + 0.6 * R), hy0 - 0.2 * r                           # out beside his head first (like smoke)
        tx = hx0 + sd * 0.55 * R; ty = max(R + 110, hy0 - r - 0.62 * R)              # then ABOVE his head, a bit to one side
        s._put(t0, mx, my, rise * 0.45); s._put(t0 + rise * 0.45, tx, ty, rise * 0.55)
        s.stretch.append((t0, t0 + rise))                                          # long smoky body while it flows
        s.eyes.add(t0 + rise * 0.7, 1.0, 0.3); s.look_at(t0 + rise * 0.5, t1, actor)
        s._put(t1, hx0, hy0 + 0.1 * r, back); s.alpha.add(t1 + back * 0.5, 0.0, back * 0.5); s.eyes.add(t1, 0.0, back * 0.4)
        return s
    def emerge(s, t0, t1, h=None):
        H_ = h or s.h.at(t0); s.h.add(t0 - 1e-3, H_ * 0.25); s.alpha.add(t0 - 1e-3, 0.0); s.eyes.add(t0 - 1e-3, 0.0)
        s.h.add(t0, H_, t1 - t0); s.alpha.add(t0, 1.0, (t1 - t0) * 0.6); s.eyes.add(t0 + (t1 - t0) * 0.6, 1.0, (t1 - t0) * 0.4); return s
    def retreat(s, t0, t1): s.h.add(t0, s.h.at(t0) * 0.35, t1 - t0); s.alpha.add(t0, 0.0, t1 - t0); s.eyes.add(t0, 0.0, (t1 - t0) * 0.5); return s
    def loom(s, t0, t1, h): s.h.add(t0, h, t1 - t0); return s
    def _put(s, t, hx, hy, dur=0.0):
        """move so the HEAD centre is at (hx, hy) (tail follows below)"""
        import kit_v4 as K
        h = s.h.at(t); R = K.GHOST_R * h; tl = s.tail.at(t)
        cx = hx - tl * 0.12 * h; s.leanT.add(t, hx - cx, dur); s.cx.add(t, cx, dur); s.base.add(t, hy + h - R, dur)
    def peek(s, t0, t1, actor, side='auto', out=0.9, back=0.8, h=None):
        """the usual entrance: starts hidden BEHIND his head, floats up + out beside it (eyes on him), holds until t1,
        then slips back behind his head and fades. Draw the shadow BEFORE the actor."""
        import kit_v4 as K
        if h: s.h.add(t0 - 1e-3, h)
        J = actor.screen_joints(t0); hx0, hy0 = J['head']; r = J['head_r'] * J.get('scale', 1.0)
        W_ = K.W
        sd = side if side in (-1, 1) else (1 if hx0 < W_ / 2 else -1)
        H_ = s.h.at(t0); R = K.GHOST_R * H_
        s.tail.add(t0 - 1e-3, -sd)                                                  # tail curls back toward him
        s.alpha.add(t0 - 1e-3, 0.0); s.eyes.add(t0 - 1e-3, 0.0)
        s._put(t0 - 1e-3, hx0, hy0 + 0.2 * R)                                       # hidden behind his head
        s.alpha.add(t0, 1.0, 0.35); s.eyes.add(t0 + out * 0.5, 1.0, out * 0.5)
        tx = hx0 + sd * (r + 0.85 * R); ty = hy0 - 0.45 * R
        s._put(t0, tx, ty, out)
        s._put(t1, hx0, hy0 + 0.2 * R, back); s.alpha.add(t1 + back * 0.5, 0.0, back * 0.5); s.eyes.add(t1, 0.0, back * 0.4)
        return s
    def lean_to(s, t0, t1, actor, joint='ear_r', gap=0.04):
        """head goes BESIDE the target joint (beside his ear), never over his face"""
        s.leans.append(dict(t0=t0, t1=t1, actor=actor, joint=joint, gap=gap)); return s
    def whisper(s, t0, t1): s.moods.append(('whisper', t0, t1)); return s
    def say(s, t0, key=None, text='', wav=None):
        """its voice line: the grin opens with the loudness, eyes flare"""
        L = Speech(t0, key, text, wav); s.says = getattr(s, 'says', []) + [L]; SAYS.append((s.name, L)); return s
    def laugh(s, t0, t1): s.moods.append(('laugh', t0, t1)); return s
    def touch(s, *a, **k): return s                                               # no arms (user 17 Dec): ignored
    def state(s, t):
        import kit_v4 as K
        cx, base, h = s.cx.at(t), s.base.at(t), s.h.at(t); lean = s.leanT.at(t)
        eyes, alpha, glow, tail = s.eyes.at(t), s.alpha.at(t), s.glow.at(t), s.tail.at(t)
        mouth = 0.0
        for L in s.says:
            lv = L.level(t)
            if lv is not None:
                t2 = L.t0 + math.floor((t - L.t0) * 12) / 12; mouth = max(mouth, (L.level(t2) or 0.0)); glow *= 1 + 0.3 * lv
        bob = 0.025 * h * math.sin(2 * math.pi * 0.45 * t); base += bob              # floats
        lean += 0.02 * h * math.sin(2 * math.pi * 0.23 * t + 1.3)                   # drifts
        R = K.GHOST_R * h
        for L in s.leans:
            if L['t0'] <= t <= L['t1'] + 0.6:
                w = smooth((t - L['t0']) / 0.6) * (1 - smooth((t - L['t1']) / 0.6))
                tx, ty = L['actor'].joint(t, L['joint']); side = 1 if tx >= cx else -1
                want = tx + side * (L['gap'] * h + R); lean += (want - cx - lean) * w
                base += ((ty - 0.25 * R) - (base - h + R)) * w                     # head at his ear height
        for kind, a, b in s.moods:
            if a <= t <= b:
                if kind == 'whisper': eyes *= 0.6; mouth = max(mouth, 0.15 + 0.1 * abs(math.sin(t * 14)))
                if kind == 'laugh': eyes *= 0.45; mouth = max(mouth, 0.55 + 0.45 * abs(math.sin(t * 15))); base += 0.012 * h * abs(math.sin(t * 15))
        if _blink(t, (3.5, 6.0), s.seed): eyes *= 0.08
        for a, b in s.stretch:                                                    # flowing: the tail streams out longer
            if a <= t <= b + 0.4: k = math.sin(math.pi * clamp((t - a) / (b + 0.4 - a), 0, 1)); hx_, hy_ = cx + lean, base - h + K.GHOST_R * h; h *= 1 + 0.45 * k; base = hy_ + h - K.GHOST_R * h; lean = hx_ - cx
        gaze = (0.0, 0.0)
        for a, b, act, jn in s.watch:
            if a <= t <= b:
                w = smooth((t - a) / 0.4) * (1 - smooth((t - b) / 0.4)) if t > b - 0.4 else smooth((t - a) / 0.4)
                tx, ty = act.joint(t, jn); hx_, hy_ = cx + lean, base - h + K.GHOST_R * h; d = math.hypot(tx - hx_, ty - hy_) or 1
                gaze = ((tx - hx_) / d * w, (ty - hy_) / d * w)
        return dict(cx=cx, base=base, h=h, lean=lean, eyes=eyes, alpha=alpha, glow=glow, tail=tail, mouth=mouth, gaze=gaze)
    def joint(s, t, name='head', ik=False):
        import kit_v4 as K
        st = s.state(t); hx, hy, R = K.ghost_head(st['cx'], st['base'], st['h'], st['lean']); return hx, hy
    def draw(s, fr, t):
        """draw it BEFORE the actors: it lives behind them"""
        import kit_v4 as K
        st = s.state(t)
        K.smoke_ghost(fr, t, st['cx'], st['base'], st['h'], lean=st['lean'], eyes=st['eyes'], mouth=st['mouth'],
                      alpha=st['alpha'], glow=st['glow'], tail=st['tail'], gaze=st['gaze'])
        hx, hy, R = K.ghost_head(st['cx'], st['base'], st['h'], st['lean'])
        if LOGGING and st['alpha'] > 0.05:
            LOG.append(dict(t=FRAME.get('t', t), shot=FRAME.get('shot'), kind='shadow', name=s.name, W=fr.shape[1], H=fr.shape[0],
                            head=(hx, hy), head_r=R, misses=[], h=st['h'], alpha=st['alpha']))
        return dict(head=(hx, hy), head_r=R)
    def draw_front(s, fr, t): return None                                          # no arms: nothing in front

def _ext(a, b, L):
    d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; return (b[0] + (b[0] - a[0]) / d * L, b[1] + (b[1] - a[1]) / d * L)

def _ik_pts(sh, target, l1, l2, side, up=False):
    dx, dy = target[0] - sh[0], target[1] - sh[1]; d = math.hypot(dx, dy); miss = max(0.0, d - (l1 + l2 - 0.5))
    d = clamp(d, abs(l1 - l2) + 1, l1 + l2 - 0.5); th = ang_of(dx, dy)
    al = math.degrees(math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)))
    best = None
    for sgn in (1, -1):
        a1 = th + sgn * al; e = (sh[0] + vec(a1, l1)[0], sh[1] + vec(a1, l1)[1])
        sc = (e[0] - sh[0]) * (1 if side == 'r' else -1) + (-0.3 if up else 0.6) * (e[1] - sh[1])
        if best is None or sc > best[0]: best = (sc, e)
    e = best[1]; hnd = (sh[0] + vec(th, d)[0], sh[1] + vec(th, d)[1])
    return e, hnd, miss


if __name__ == '__main__':
    print(__doc__)
