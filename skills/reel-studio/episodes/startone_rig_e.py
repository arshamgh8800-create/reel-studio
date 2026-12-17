"""SHORT "IT STARTS WITH ONE" - RIG REMAKE (user 17 Dec: "remake startone" with rig.py + beats.py, to compare).
Same script, voices, music, SFX and timing as startone_e.py: the AUDIO is the original mix (no credits).
Shots 0-25 s redrawn with the rig (party, offer, light up, cough, street, second one); cards + sofa scenes kept.
Gate:   python3 ../scripts/body_gate.py startone_rig_e.py
Render: python3 ../scripts/render_rig.py startone_rig_e.py WORK ../../../media/shorts/startone/startone.mp4
"""
import math, os, sys
os.environ['STYLE_E_VERT'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import numpy as np, cv2
from style_e import *
import startone_e as S
import rig, beats

TOT = S.TOT
FEET = 1590                                   # foreground feet (floor line of the rooms is 1500: nearer = lower + bigger)

# ---------------- A  0-3  party: a friend holds a cigarette out to Dee (the picture IS the hook) ----------------
crowd = [rig.Actor('mo', x=210, feet=1430, sc=0.5), rig.Actor('lu', x=470, feet=1430, sc=0.5, flip=True),
         rig.Actor('x_friend', x=760, feet=1430, sc=0.5), rig.Actor('ob', x=980, feet=1430, sc=0.5, flip=True, name='ob_bg')]
crowd[0].key(-1, 'cheer', mood='happy'); crowd[1].key(-1, 'idle', mood='happy'); crowd[2].key(-1, 'hip', mood='happy'); crowd[3].key(-1, 'cheer', mood='happy')
for i, a in enumerate(crowd):                                     # party life: arms pump on the beat, out of step
    for j in range(4): a.key(0.2 + i * 0.13 + j * 0.7, None, jump=12 if j % 2 == 0 else 0, dur=0.3)
deeA = rig.Actor('dee', x=320, feet=FEET, sc=1.3, name='deeA').key(-1, 'idle', mood='idle:r')
obA = rig.Actor('ob', x=790, feet=FEET, sc=1.3, flip=True, name='obA').key(-1, 'idle', mood='smirk:l')
obA.hold(-1, 'r', 'cig', lit=True)
offer_pt = lambda tt: (deeA.joint(tt, 'shoulder_r')[0] + 130, deeA.joint(tt, 'shoulder_r')[1] + 60)
obA.reach(-1.0, 3.0, 'r', offer_pt, ramp=0.4); obA.lean(-1, -3.0, 0.1)
deeA.lean(0.6, -2.0, 0.5); deeA.face(1.6, 'scared:r')

def sA(t, u, d, c):
    fr = S.bg_party(t); S.smoke(fr, t, 0.35, (130, 110, 140), 0.35)
    for a in crowd: a.draw(fr, t, dim=0.42)
    deeA.draw(fr, t); obA.draw(fr, t)
    return finish(fr, t, 1.0 + 0.06 * u / d, beat=False)

# ---------------- B + C + D  3-12.5  close: shadow at his ear, the hand brings it, he takes, lights, drags, coughs ----------------
CS = 2.2; CFEET = 2120                                               # waist-up: frame cuts mid-thigh, never at a joint
dee = rig.Actor('dee', x=400, feet=CFEET, sc=CS).key(-1, 'idle', mood='idle:r')
ob = rig.Actor('ob', x=1190, feet=CFEET, sc=CS, flip=True, name='ob_close').key(-1, 'idle', mood='smirk:l')
ob.hold(-1, 'r', 'cig', lit=True)
sh = rig.Shadow()                                                   # THE SHADOW v2: smoke ghost, no arms
sh.rise_over(3.0, 10.3, dee, rise=1.0).whisper(4.6, 6.6)          # out from behind his head -> above him, looks down
near = lambda tt: (dee.joint(tt, 'shoulder_r')[0] + 170, dee.joint(tt, 'shoulder_r')[1] + 120)
ob.reach(3.4, 6.3, 'r', near, ramp=1.6)                              # the hand slowly brings it in from the right
dee.face(4.6, 'scared:r'); dee.lean(4.8, -2.0, 0.5)
dee.reach(5.3, 5.9, 'r', lambda tt: beats._lerp(dee.joint(tt, 'hand_r'), ob.joint(tt, 'hand_r'), 0.45), ramp=0.4)   # half way... stops
ob.give(6.95, 'r', dee, 'r', dur=0.6)                               # tick 6.9: it is his
dee.face(7.0, 'scared:d')
# light + drag on the sound: crackle 7.7
dee.reach(7.15, 9.25, 'r', 'mouth', ramp=0.35)
dee.hold(7.0, 'l', 'lighter')
L = rig.PROPS['cig']['len'] * rig.HL
dee.reach(7.2, 7.95, 'l', lambda tt: (dee.joint(tt, 'mouth')[0] + 0.86 * L * dee.sc.at(tt), dee.joint(tt, 'mouth')[1] + 0.51 * L * dee.sc.at(tt)), ramp=0.3)
dee.flame(7.35, 7.85, 'l'); dee.hold(8.2, 'l', None)
dee.drag(7.7, 8.9); dee.face(7.7, 'determined')
dee.puff(9.25, 'exhale', 0.7)
beats.cough(dee, 9.65, n=3, gap=0.45)                              # cough SFX 9.8 / 10.25 / 10.7
dee.face(9.6, 'scared'); dee.face(11.6, 'sleep')

def close_room(t, blur):
    fr = S.bg_party(t, blur); S.smoke(fr, t, 0.3, (120, 100, 130), 0.3); return fr

def sB(t, u, d, c):
    fr = close_room(t, 16); sh.draw(fr, t); dee.draw(fr, t); ob.draw(fr, t); sh.draw_front(fr, t)
    return finish(fr, t, 1.0 + 0.05 * u / d, beat=False)

def sC(t, u, d, c):
    fr = close_room(t, 16); sh.draw(fr, t); dee.draw(fr, t); ob.draw(fr, t); sh.draw_front(fr, t)
    S.smoke(fr, t, 0.3 + 0.4 * seg(u, 2.0, 2.7), (140, 138, 148), 0.5)
    return finish(fr, t, 1.04 + 0.05 * u / d, beat=False)

def sD(t, u, d, c):
    fr = close_room(t, 20)
    sh.draw(fr, t); dee.draw(fr, t); sh.draw_front(fr, t)
    S.smoke(fr, t, 0.55 + 0.8 * seg(u, 0.0, 2.2), (136, 134, 144), 0.8)
    S.tilt(fr, 7 * math.sin(u * 2.2)); S.wobble(fr, t, 0.7 * seg(u, 0.5, 2.0)); S.dark(fr, seg(u, 2.0, 3.0))
    return finish(fr, t, 1.0, beat=False)

# ---------------- F  14.5-19.8  street: everyone smokes, the shadow behind Dee ----------------
obF = rig.Actor('ob', x=170, feet=1560, sc=1.05, name='obF').key(-1, 'idle', mood='smirk:r').hold(-1, 'r', 'cig', lit=True)
moF = rig.Actor('mo', x=920, feet=1560, sc=1.05, flip=True, name='moF').key(-1, 'idle', mood='happy:l').hold(-1, 'r', 'cig', lit=True)
deeF = rig.Actor('dee', x=545, feet=1640, sc=1.3, name='deeF').key(-1, 'idle', mood='idle:l')
shF = rig.Shadow(name='shadowF')
shF.rise_over(14.5, 19.3, deeF, rise=0.9).whisper(16.6, 17.4)
beats.drag(obF, 14.8); beats.drag(moF, 15.6, deep=True); beats.drag(obF, 17.9)
beats.look(deeF, 16.3, moF, 'scared'); beats.look(deeF, 18.0, obF, 'idle')

def sF(t, u, d, c):
    fr = S.bg_street(t); shF.draw(fr, t)
    for a in (obF, moF, deeF): a.draw(fr, t)
    shF.draw_front(fr, t); S.smoke(fr, t, 0.28, (110, 100, 100), 0.28)
    return finish(fr, t, 1.0 + 0.05 * u / d, beat=False)

# ---------------- G  19.8-25  the second one: dizzy, the shadow smiles ----------------
deeG = rig.Actor('dee', x=420, feet=CFEET, sc=CS, name='deeG').key(-1, 'idle', mood='idle').hold(-1, 'r', 'cig', lit=True)
shG = rig.Shadow(name='shadowG')
shG.rise_over(19.8, 26.0, deeG, rise=1.2); beats.gloat(shG, 23.6, 1.3)
beats.drag(deeG, 20.6, deep=True)                                    # crackle 21.0
deeG.face(21.2, 'scared'); deeG.face(23.4, 'zombie'); deeG.lean(22.0, -2.5, 1.2); deeG.lean(23.5, 1.5, 1.0)

def sG(t, u, d, c):
    fr = S.bg_street(t) * 0.8; fr = cv2.GaussianBlur(fr, (0, 0), 12)
    shG.draw(fr, t); deeG.draw(fr, t)
    S.smoke(fr, t, 0.35 + 0.35 * seg(u, 1.5, 4.0), (150, 146, 156), 0.55); S.wobble(fr, t, seg(u, 1.0, 2.2))
    return finish(fr, t, 1.0 + 0.04 * u / d, beat=False)

# voices: the shadow's eyes pulse with its lines (wavs cut from the original mix by render_rig.py)
VO = S.VO
for t0, key, txt in VO:
    if key == 'shadow1': sh.say(t0, key, txt)
    if key == 'shadow2': shF.say(t0, key, txt)
    if key == 'shadow3': shG.say(t0, key, txt)
SAID_ELSEWHERE = ['shadow4']                    # sofa scene: the laughing shadow's jaw already moves (legacy grin)
# old Dee on the sofa (kept drawing) still gets real lips: the viseme rides on the mood of the aged head
lipD = rig.Speech(next(t0 for t0, k, _ in VO if k == 'dee1'), 'dee1', next(x for _, k, x in VO if k == 'dee1'), None)
_sofa = S.sofa_scene
def _sofa_lips(fr, t, u, *a, mood='zombie', **kw):
    v = lipD.viseme(t)
    if v and v != 'x': mood = (mood or 'sad').split('@')[0] + '@' + v
    return _sofa(fr, t, u, *a, mood=mood, **kw)
S.sofa_scene = _sofa_lips

# sofa scenes: the old shadow is replaced by the smoke ghost ABOVE old Dee's head, looking down, laughing (shadow4)
import kit_v4 as _K
SOFA_HEAD, SOFA_R = (670, 790), 190                                   # old Dee's head on the sofa (measured on a still)
class _GhostK:
    def __getattr__(s, k): return getattr(_K, k)
    def head_xy(s, *a, **k): return (-5000.0, -5000.0)                # the legacy grin is drawn off-screen
    def shadow_man(s, fr, t, cx, base, h, lean=0.0, eyes=1.0, alpha=1.0, glow=1.0, **kw):
        laugh = max(0.0, (eyes - 0.5) / 0.4)
        R = 1.1 * SOFA_R * min(1.0, h / 1130); H_ = R / _K.GHOST_R; bob = 0.02 * H_ * math.sin(2 * math.pi * 0.45 * t)
        hx, hy = SOFA_HEAD[0] + 0.55 * R, SOFA_HEAD[1] - SOFA_R - 0.7 * R + bob
        lean = 0.12 * H_; cx = hx - lean; base = hy + H_ - R
        d = math.hypot(SOFA_HEAD[0] - hx, SOFA_HEAD[1] - hy) or 1
        mouth = laugh * (0.55 + 0.45 * abs(math.sin(t * 15)))
        _K.smoke_ghost(fr, t, cx, base, H_, lean=lean, eyes=0.6 + 0.4 * (1 - laugh) + 0.25 * laugh, mouth=mouth, alpha=alpha, glow=glow,
                       tail=-1.0, gaze=((SOFA_HEAD[0] - hx) / d, (SOFA_HEAD[1] - hy) / d))
S.K = _GhostK()

O = S._inner
SHOTS = [(0.0, 3.0, sA), (3.0, 6.8, sB), (6.8, 9.5, sC), (9.5, 12.5, sD), (12.5, 14.5, O[12.5]), (14.5, 19.8, sF), (19.8, 25.0, sG),
         (25.0, 27.0, O[25.0]), (27.0, 32.0, O[27.0]), (32.0, 35.5, O[32.0]), (35.5, 38.0, O[35.5]), (38.0, TOT, O[38.0])]
SHOTS = [(a, b, S._wrap(fn)) for a, b, fn in SHOTS]
SFX, SFX_GAIN, CUES, QUIET, MUSIC = S.SFX, S.SFX_GAIN, S.CUES, S.QUIET, S.MUSIC
