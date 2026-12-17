"""RIG DEMO (17 Dec) - the reference for rig.py: every move once, vertical 9:16. Not a video to post.
Stills: STYLE_E_VERT=1 python3 ../scripts/style_e.py rig_demo_e.py WORK still 1 3 5 ...
Gate:   python3 ../scripts/body_gate.py rig_demo_e.py
"""
import math, os, sys
os.environ['STYLE_E_VERT'] = '1'
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from style_e import *
import rig

TOT = 12.0
FL = 1500                                                     # the floor line of the street

def bg(t):
    fr = np.full((H, W, 3), 22, np.float32); fr[FL - 10:] = (38, 34, 36)
    cv2.line(fr, (0, FL - 10), (W, FL - 10), (70, 64, 66), 3, cv2.LINE_AA)
    return fr

# --- cast: placement, personality from rig.PROFILES ---
dee = rig.Actor('dee', x=-160, feet=FL, sc=1.0)
ob = rig.Actor('ob', x=650, feet=FL, sc=1.0, flip=True)
mo = rig.Actor('mo', x=805, feet=FL - 120, sc=0.82)          # further back = higher feet + smaller (perspective)
lu = rig.Actor('lu', x=950, feet=FL - 120, sc=0.82, flip=True)
sh = rig.Shadow(cx=150, base=FL + 40, h=1050)

# --- the story in moves ---
dee.walk(0.0, 2.2, to_x=360).key(0.0, 'idle', mood='idle:r').turn(2.3, False)
ob.hold(0.0, 'r', 'cig', lit=True).key(0.0, 'idle', mood='smirk:l')
ob.give(3.0, 'r', dee, 'r')                                    # hand to hand at chest height, then it is Dee's
dee.face(3.2, 'scared:r')
dee.reach(4.2, 6.2, 'r', 'mouth').drag(5.0, 5.8)              # filter to HIS mouth, ember glows on the drag
dee.face(6.3, 'tired')
mo.hold(0.0, 'r', 'cup').reach(4.0, 5.2, 'r', 'mouth').key(0.0, 'idle', mood='happy:r')
lu.hold(0.0, 'r', 'phone').reach(0.0, 12.0, 'r', 'look').face(0.0, 'calm:d')   # phone held up to read, in her hand
sh.emerge(1.0, 2.6).lean_to(3.4, 9.8, dee, 'ear_l').whisper(3.6, 5.0).touch(6.6, 9.5, 'auto', dee, 'shoulder_l').laugh(8.6, 9.6)
ob.walk(8.0, 11.5, to_x=1300).face(8.0, 'idle')
dee.play(9.6, 'test_tpose', parts=('arms', 'head', 'lean'), amount=0.8)       # MOCAP: arms copied from a phone video

VO = [(3.6, 'shadow1', 'Take it. Only kids say no.'), (6.4, 'dee1', 'It was just one.')]
rig.voices(VO, dee=dee, shadow=sh)                             # LIP SYNC: mouths / shadow eyes follow the voice files

def s1(t, u, d, c):
    fr = bg(t)
    sh.draw(fr, t)                                             # behind everyone
    for a in (mo, lu, ob, dee): a.draw(fr, t)                  # back row first
    sh.draw_front(fr, t)                                       # its hand ON his shoulder
    return finish(fr, t, 1.0, beat=False)

SHOTS = [(0.0, TOT, s1)]
SFX, SFX_GAIN, CUES, QUIET, MUSIC = [], {}, [], [], []
