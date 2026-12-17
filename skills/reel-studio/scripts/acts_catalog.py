#!/usr/bin/env python3
"""Every acts.py move for Sam and Dee: body check (body_gate rules) + contact sheets. python3 acts_catalog.py OUT_DIR [act ...]"""
import os, sys, types
os.environ['STYLE_E_VERT'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
import style_e                                                        # STYLE E look (thick limbs), as in episodes
import rig, acts, stage, body_gate
W, H, FL = 1080, 1920, 1500
WHO = ('sam', 'dee'); COLS = 4

def scene(name, who):
    """-> (actor, set pieces, t0 of the move, end)"""
    a = rig.Actor(who, x=540, feet=FL, sc=1.15); props = []; t = 1.0; f = getattr(acts, name)
    if name in ('walk', 'run'): a.place(0, x=250); end = f(a, t, 760)
    elif name in ('fall_back', 'fall_forward'): a.place(0, x=660 if name == 'fall_back' else 420); end = f(a, t)
    elif name == 'get_up': a.place(0, x=810); acts.fall_back(a, -1.0); end = f(a, t)
    elif name == 'stand_up': acts.sit(a, -1.0); end = f(a, t)
    elif name in ('open_door', 'close_door'):
        d = stage.Door(x=690, floor=FL, opened=name == 'close_door'); props.append(d)
        a.place(0, x=d.handle()[0] - 250); end = f(a, t, d)
    elif name in ('light_off', 'light_on'):
        a.place(0, x=470); l = stage.Light(x=470 + 250, y=a.joint(0.0, 'shoulder_r')[1], on=name == 'light_off'); props.append(l); end = f(a, t, l)
    else: end = f(a, t)
    return a, props, t, end

def frame(a, props, t):
    fr = np.full((H, W, 3), (187, 221, 235), np.float32); fr[FL - 6:] = (150, 182, 200)
    for p in props: p.draw(fr, t)
    a.draw(fr, t)
    for p in props:
        if hasattr(p, 'shade'): p.shade(fr, t)
    return np.clip(fr, 0, 255).astype(np.uint8)

def main(out, names):
    os.makedirs(out, exist_ok=True); rows = []; bad = []
    for n, name in enumerate(acts.ACTS, 1):
        if names and name not in names: continue
        cells = []
        for who in WHO:
            a, props, t0, end = scene(name, who)
            rig.LOGGING = True; rig.LOG.clear(); dt = 1 / 8
            for i in range(int((end - t0) * 8) + 1):
                t = t0 + i * dt; rig.FRAME.update(t=round(t, 3), shot=0, dt=dt); frame(a, props, t)
            for lv, t, nm, code, msg in body_gate.check(rig.LOG, dt, types.SimpleNamespace(TOT=end)):
                if lv == 'FAIL' and (name, who, code) not in [b[:3] for b in bad]: bad.append((name, who, code, msg))
            rig.LOGGING = False
            for i in range(COLS):
                t = t0 + (end - t0) * (0.18 + 0.7 * i / (COLS - 1))
                c = frame(a, props, t)[580:1600, 40:1040]; cells.append(cv2.resize(c, (240, 245), interpolation=cv2.INTER_AREA))
        sam = np.hstack(cells[:COLS]); dee = np.hstack(cells[COLS:])
        row = np.vstack([sam, dee]); cv2.rectangle(row, (0, 0), (959, 489), (24, 22, 28), 4)
        bar = np.full((40, 960, 3), (28, 22, 24), np.uint8)
        cv2.putText(bar, f'{n}. {name.replace("_", " ").upper()}   (top: SAM, bottom: DEE)', (14, 29), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1, cv2.LINE_AA)
        rows.append(np.vstack([bar, row]))
    for p in range(0, len(rows), 5):
        cv2.imwrite(os.path.join(out, f'moves {p // 5 + 1}.jpg'), np.vstack(rows[p:p + 5]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print('moves:', len(rows), '| body FAILs:', len(bad))
    for b in bad: print(' ', *b)

if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
