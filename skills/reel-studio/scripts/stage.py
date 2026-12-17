"""stage.py - set pieces the actors use: a Door (opens / closes) and a room light with its wall Switch.
    door = stage.Door(x=700, floor=1500, h=820); door.draw(fr, t)          # behind the actor
    lamp = stage.Light(x=760, y=1000); lamp.draw(fr, t); ...actors...; lamp.shade(fr, t)   # shade = last
"""
import numpy as np, cv2
import rig

INK = (24, 22, 28)
def _box(fr, x0, y0, x1, y1, col, w=5):
    cv2.rectangle(fr, (int(x0), int(y0)), (int(x1), int(y1)), col, -1)
    cv2.rectangle(fr, (int(x0), int(y0)), (int(x1), int(y1)), INK, w, cv2.LINE_AA)

class Door:
    def __init__(s, x=700, floor=1500, w=300, h=820, opened=False):
        s.x, s.floor, s.w, s.h = x, floor, w, h; s.k = rig.Track(); s.k.add(-1e9, 1.0 if opened else 0.0)
    def open(s, t, dur=0.8): s.k.add(t, 1.0, dur); return t + dur
    def close(s, t, dur=0.8): s.k.add(t, 0.0, dur); return t + dur
    def handle(s): return (s.x + s.w * 0.14, s.floor - s.h * 0.47)       # closed door: handle on the left (screen)
    def draw(s, fr, t):
        x0, y0, x1, y1 = s.x, s.floor - s.h, s.x + s.w, s.floor - 10; o = s.k.at(t)
        _box(fr, x0 - 18, y0 - 18, x1 + 18, y1, (60, 74, 96))
        _box(fr, x0, y0, x1, y1, (150, 215, 250) if o > 0.02 else (60, 74, 96), 4)       # light outside
        w = s.w * (1 - 0.82 * o); lx = x1 - w                                           # leaf swings on the right hinge
        pts = np.array([(lx, y0 + 30 * o), (x1, y0), (x1, y1), (lx, y1 - 30 * o)], np.int32)
        cv2.fillPoly(fr, [pts], (70, 110, 160), cv2.LINE_AA); cv2.polylines(fr, [pts], True, INK, 5, cv2.LINE_AA)
        cv2.circle(fr, (int(lx + w * 0.14), int(s.floor - s.h * 0.47)), 14, (80, 200, 240), -1, cv2.LINE_AA)

class Light:
    def __init__(s, x=760, y=1000, on=True, dark=0.28):
        s.x, s.y, s.dark = x, y, dark; s.s = rig.Steps(on)
    def on(s, t): s.s.add(t, True); return t
    def off(s, t): s.s.add(t, False); return t
    def draw(s, fr, t):
        _box(fr, s.x - 26, s.y - 40, s.x + 26, s.y + 40, (225, 230, 235), 4)
        dy = -12 if s.s.at(t) else 12
        _box(fr, s.x - 10, s.y + dy - 16, s.x + 10, s.y + dy + 16, (150, 160, 170), 3)
    def shade(s, fr, t):
        if not s.s.at(t): fr *= np.array([s.dark * 1.35, s.dark, s.dark * 0.85], np.float32)
