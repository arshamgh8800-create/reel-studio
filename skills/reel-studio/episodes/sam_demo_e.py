"""SAM DEMO (17 Dec) - Sam on the rig: walk (side head), stop, think (3/4), talk, shrug, phone. Not a video to post.
Gate: python3 ../scripts/body_gate.py sam_demo_e.py
"""
import os, sys
os.environ['STYLE_E_VERT'] = '1'
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from style_e import *
import rig

TOT = 10.0
FL = 1500

def bg(t):
    fr = np.full((H, W, 3), 70, np.float32); fr[FL - 10:] = (58, 54, 56)
    cv2.line(fr, (0, FL - 10), (W, FL - 10), (90, 84, 86), 3, cv2.LINE_AA)
    return fr

sam = rig.Actor('sam', x=-170, feet=FL, sc=1.25)
sam.walk(0.0, 2.6, to_x=500).key(0.0, 'idle', mood='idle').turn(2.7, False)
sam.key(3.0, 'think', mood='think:r')                        # 3/4 head, hand to chin
sam.key(5.0, 'idle', mood='idle')
sam.key(6.6, 'shrug', mood='smirk')
sam.key(8.0, 'idle', mood='tired').hold(8.2, 'r', 'phone').reach(8.2, 10.0, 'r', 'look').face(8.6, 'calm:d')

VO = [(5.2, 'sam1', 'Tomorrow. I start tomorrow.')]
rig.voices(VO, sam=sam)

def s1(t, u, d, c):
    fr = bg(t); sam.draw(fr, t)
    return finish(fr, t, 1.0, beat=False)

SHOTS = [(0.0, TOT, s1)]
SFX, SFX_GAIN, CUES, QUIET, MUSIC = [], {}, [], [], []
