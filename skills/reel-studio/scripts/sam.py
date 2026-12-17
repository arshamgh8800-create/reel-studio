"""SAM (second character, rule 5.2): hand-inked look of assets/characters/sam_parts.png, drawn on the cast5 Pen.
Heads front / 3/4 / side (gaze '' / 'r','l' / 'R','L'), body parts hang on the same skeleton as everyone (rig.py)."""
INK = (14, 11, 10); EYE_W = (243, 231, 198); SHADE = (169, 111, 75)

HEADS = {   # sheet coordinates (origin = head centre of the sheet, facing screen right)
    'front': dict(face=[(-78, -70), (78, -70), (68, 30), (30, 80), (0, 96), (-30, 80), (-68, 30)],
                  hair=[(-90, -5), (-105, -80), (-75, -70), (-92, -125), (-45, -105), (-35, -145), (0, -105), (40, -140), (48, -100),
                        (98, -115), (78, -72), (100, -70), (88, -5), (72, -50), (25, -68), (0, -38), (-20, -68), (-72, -42)],
                  eyes=[(-33, -5, 1.0, 1), (33, -5, 1.0, -1)], nose=[(2, -2), (-10, 42), (12, 46)], mouth=(0, 64), ears=[(-75, -1), (75, 1)]),
    '34':    dict(face=[(-70, -70), (72, -70), (76, 0), (92, 28), (68, 36), (44, 80), (14, 94), (-30, 70), (-62, 30)],
                  hair=[(-80, 0), (-108, -55), (-80, -65), (-100, -118), (-52, -105), (-45, -142), (-8, -108), (30, -140), (40, -100),
                        (92, -118), (72, -78), (98, -62), (78, -20), (64, -52), (28, -68), (8, -40), (-16, -66), (-52, -40), (-48, 5)],
                  eyes=[(-4, -6, 1.0, 1), (52, -6, 0.8, -1)], nose=[(32, -2), (42, 42), (22, 46)], mouth=(36, 66), ears=[(-68, -1)]),
    'side':  dict(face=[(-60, -80), (58, -82), (70, -25), (112, 22), (70, 34), (74, 70), (34, 80), (-26, 62)],
                  hair=[(-64, 62), (-92, -30), (-112, -75), (-70, -75), (-88, -128), (-30, -105), (-14, -148), (20, -108), (70, -132),
                        (64, -98), (104, -84), (60, -64), (0, -62), (-24, -30), (-22, 40)],
                  eyes=[(32, -10, 0.85, 1)], nose=None, mouth=(54, 56), ears=[(-20, -1)]),
}
EYE = [(-28, -8), (-16, -17), (0, -19), (16, -18), (28, -14), (20, 4), (8, 13), (-6, 14), (-19, 9)]

def head(p, c, E, B, M, gaze, hx, hy, r, mouth_fn):
    view = 'side' if gaze[:1] in ('R', 'L') else '34' if gaze[-1:] in ('r', 'l') else 'front'
    fx = -1 if gaze[:1] == 'L' or (view == '34' and gaze[-1:] == 'l') else 1
    H = HEADS[view]; k = r / 105; lw = 7 * k
    def T(x, y): return (hx + fx * x * k, hy + (y - 6) * k)
    def box(x, y, rx, ry):
        cx, cy = T(x, y); return (cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k)
    def line(pts, w=6): p.ln([T(*q) for q in pts], INK, w * k)
    p.poly([T(-30, 60), T(30, 60), T(32, 122), T(-32, 122)], SHADE, lw)                       # neck
    def ear(x, side): p.el(box(x + side * 14, 12, 17, 26), c['skin'], lw)
    if view != 'side':
        for x, side in H['ears']: ear(x, side)
    p.poly([T(*q) for q in H['face']], c['skin'], lw)
    gx = {'r': 5, 'l': -5}.get(gaze[-1:], 0) * fx if view == 'front' else 0
    if E == 'sly' and view == 'front': gx = 9 * fx                                            # side-eye
    gy = -10 if (E == 'up' or gaze.endswith('u')) else 7 if gaze.endswith('d') else -2
    for ex, ey, sc, m in H['eyes']:
        if E == 'closed': line([(ex - 26 * sc, ey), (ex + 26 * sc, ey)], 8); continue
        if E == 'happy': line([(ex - 24 * sc, ey + 4), (ex, ey - 12), (ex + 24 * sc, ey + 4)], 8); continue
        big = 1.2 if E == 'wide' else 1.0
        p.poly([T(ex + m * x * sc * big, ey + y * sc * big) for x, y in EYE], EYE_W, 5 * k)
        p.el(box(ex + gx, ey + gy, 9 * sc / big, 9 * sc / big), INK)
        if E == 'sly': line([(ex - 31 * sc, ey - 8), (ex + 30 * sc, ey - 8)], 9)
        if E == 'half': line([(ex - 32 * sc, ey - 7), (ex + 31 * sc, ey - 7)], 11)
    for i, (ex, ey, sc, m) in enumerate(H['eyes']):
        if E == 'half': break                                                                 # the heavy lid is the brow
        side = -1 if i == 0 else 1; out, inn = ex + side * 24 * sc, ex - side * 22 * sc; y = ey - 27
        dy_out, dy_in = {'flat': (0, 0), 'up': (-6, -6), 'raised': (-14, -14), 'down': (-8, 8), 'worry': (6, -8),
                         'smirk': (-12, -8) if i else (0, 0), 'sly': (4, -2) if i else (-20, -14)}[B]
        line([(out, y + dy_out), (inn, y + dy_in)], 9)
    if H['nose']: line(H['nose'])
    if view == 'side': ear(-20, -1)
    p.poly([T(*q) for q in H['hair']], c['hc'], lw)                                           # hair last, over the brow line
    mx, my = T(*H['mouth']); mouth_fn(p, c, M, mx, my, k)

def leg(p, c, hip, knee, foot, toe):
    parts = ((hip, knee, 40), (knee, foot, 33))
    for a, b, w in parts: p.ln([a, b], INK, w + 12)          # all ink first: no seam ring at the knee
    for a, b, w in parts: p.ln([a, b], c['pc'], w)
    x, y = foot
    p.poly([(x - toe * 24, y - 12), (x - toe * 4, y - 17), (x + toe * 20, y - 11), (x + toe * 42, y + 3),
            (x + toe * 40, y + 16), (x - toe * 25, y + 15)], c['sc'], 6)

def arm(p, c, pts):
    p.ln(pts, INK, 40); p.ln(pts, c['sleeve'], 28)

def torso(p, c, cx, shY, hipY):
    pts = [(cx - 70, shY - 20), (cx - 40, shY - 32), (cx - 24, shY - 34), (cx + 24, shY - 34), (cx + 40, shY - 32), (cx + 70, shY - 20),
           (cx + 84, hipY + 4), (cx + 44, hipY + 16), (cx, hipY + 20), (cx - 44, hipY + 16), (cx - 84, hipY + 4)]
    p.poly(pts, c['tc'], 7)
    p.ln([(cx - 28, shY - 32), (cx - 15, shY - 17), (cx, shY - 12), (cx + 15, shY - 17), (cx + 28, shY - 32)], INK, 6)   # collar
