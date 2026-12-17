"""SHADOW v2 DEMO (17 Dec, user drawing): the smoke ghost peeks out from behind Dee's head, whispers, talks, laughs, slips back.
Stills: python3 ../scripts/style_e.py ghost_demo_e.py WORK still 1 2.5 4 6
Gate:   python3 ../scripts/body_gate.py ghost_demo_e.py
"""
import math, os, sys
os.environ['STYLE_E_VERT'] = '1'
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from style_e import *
import rig

TOT = 8.0
FL = 1500

def bg(t):
    fr = np.full((H, W, 3), 26, np.float32); fr[FL - 10:] = (40, 36, 38)
    cv2.line(fr, (0, FL - 10), (W, FL - 10), (70, 64, 66), 3, cv2.LINE_AA)
    return fr

dee = rig.Actor('dee', x=400, feet=FL, sc=1.0)
sh = rig.Shadow(h=680)                                         # the size of Dee
dee.key(0.0, 'idle', mood='idle')
sh.peek(0.8, 6.4, dee)                                         # out from BEHIND his head, back at 6.4
sh.whisper(2.0, 2.8)
dee.face(2.2, 'scared:r')
sh.laugh(5.0, 6.0)
VO = [(3.0, 'shadow1', 'Take it. Only kids say no.')]
rig.voices(VO, shadow=sh)                                      # its grin opens with its voice

def s1(t, u, d, c):
    fr = bg(t); sh.draw(fr, t); dee.draw(fr, t)                # shadow first: it lives behind him
    return finish(fr, t, 1.0, beat=False)

SHOTS = [(0.0, TOT, s1)]
SFX, SFX_GAIN, CUES, QUIET, MUSIC = [], {}, [], [], []
