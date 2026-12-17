"""BEATS DEMO (17 Dec) - the acting library in one scene, vertical. Reference, not a post.
Gate: python3 ../scripts/body_gate.py beats_demo_e.py
"""
import os, sys
os.environ['STYLE_E_VERT'] = '1'
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from style_e import *
import rig, beats

TOT = 16.0
FL = 1500
def bg(t):
    fr = np.full((H, W, 3), 22, np.float32); fr[FL - 10:] = (38, 34, 36)
    cv2.line(fr, (0, FL - 10), (W, FL - 10), (70, 64, 66), 3, cv2.LINE_AA); return fr

dee = rig.Actor('dee', x=380, feet=FL, sc=1.0)
ob = rig.Actor('ob', x=700, feet=FL, sc=1.0, flip=True)
mo = rig.Actor('mo', x=900, feet=FL - 120, sc=0.82, flip=True)
sh = rig.Shadow(cx=170, base=FL + 40, h=1050)

t = beats.offer_cig(ob, dee, 0.5)          # pack, tap one out, lean in / he looks, hesitates, takes
t = beats.light_up(dee, t + 0.2)            # lips, lighter, flame, first drag, exhale
t = beats.cough(dee, t + 0.1)               # 3 coughs
beats.laugh(ob, t - 1.0)                    # Ob laughs at him
beats.scroll_phone(mo, 0.0, 9.0)            # Mo does not care
t = beats.drag(dee, t + 0.4, deep=True)     # second one goes down easier
beats.tempt(sh, dee, 2.0, 13.5)             # the shadow all along
beats.gloat(sh, t - 1.0)

def s1(t, u, d, c):
    fr = bg(t); sh.draw(fr, t)
    for a in (mo, ob, dee): a.draw(fr, t)
    sh.draw_front(fr, t)
    return finish(fr, t, 1.0, beat=False)

SHOTS = [(0.0, TOT, s1)]
VO = []
SFX, SFX_GAIN, CUES, QUIET, MUSIC = [], {}, [], [], []
