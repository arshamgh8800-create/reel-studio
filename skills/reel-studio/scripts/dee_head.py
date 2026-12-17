"""DEE turned heads (3/4 and side), same round cap-head as his front view (cast5.draw_head).
Gaze letters like Sam: 'r' / 'l' = 3/4 view, 'R' / 'L' = side view, anything else = front (cast5 draws that).
Everything is built in head-radius units, +x = the way he faces, mirrored for left."""
import math

INK = (14, 11, 10); WHITE = (255, 255, 255)

def view_of(g):
    return 'side' if g[:1] in ('R', 'L') else '34' if g[-1:] in ('r', 'l') else 'front'

def _dk(c, f): return tuple(int(v * f) for v in c)
def _lt(c, f): return tuple(int(v + (255 - v) * f) for v in c)

def head(p, c, E, B, M, g, hx, hy, r, mouth_fn, mood='', ow=7):
    view = view_of(g); fx = -1 if (g[:1] == 'L' or (view == '34' and g[-1:] == 'l')) else 1
    k = r / 120; sk = c.get('skin', (255, 222, 190)); skd = _dk(sk, 0.88); cap = c['cap']
    def T(x, y): return (hx + fx * x * r, hy + y * r)
    def box(x, y, rx, ry):
        cx, cy = T(x, y); return (cx - rx * r, cy - ry * r, cx + rx * r, cy + ry * r)
    def pts(*q): return [T(*a) for a in q]
    side = view == 'side'
    hw = 0.93 if side else 1.0                                              # side view: head a little narrower
    # ---- ear behind the face (3/4: the far ear is hidden, the near one shows at the back)
    if view == '34': p.el(box(-0.86, 0.12, 0.2, 0.26), sk, ow)
    cx0 = 0.05 if view == '34' else 0.0
    p.el(box(cx0, 0.0, hw, 1.0), sk, ow)
    # ---- nose bump on the silhouette (front edge)
    nx = (0.93 if side else 0.97)
    p.el(box(nx + 0.05, 0.2, 0.13, 0.12), sk, ow * 0.8)
    p.el(box(nx - 0.04, 0.2, 0.07, 0.1), sk, 0, sk)                              # hide the outline where the nose joins the face
    if side: p.el(box(-0.1, 0.16, 0.12, 0.2), skd, ow * 0.7)
    # ---- eyes
    ey = 0.05
    eyes = [(0.62, 0.84)] if side else [(0.14, 1.0), (0.62, 0.8)] if view == '34' else []
    er = 0.158
    for ex, sc in eyes:
        w = er * sc; h = er
        if E in ('open', 'up', 'wide'):
            big = 1.3 if E == 'wide' else 1.0
            p.el(box(ex, ey, w * 1.0 * big, h * 1.1 * big), WHITE, ow * 0.6)
            pr = 0.32 if E == 'wide' else 0.55
            gy = -0.05 if E == 'up' else 0.025
            px, py = ex + 0.05 * sc, ey + gy
            p.el(box(px, py, w * pr * (1 if E != 'wide' else 1.0), h * pr * 1.12), c.get('eye', INK))
            if E != 'wide': p.el(box(px + 0.02, py - 0.05, w * 0.18, h * 0.2), WHITE)
        elif E in ('half', 'sly'):
            p.el(box(ex, ey, w, h * 1.1), WHITE, ow * 0.6)
            px = ex + (0.1 if E == 'sly' else 0.05) * sc
            p.el(box(px, ey + 0.04, w * 0.55, h * 0.5), c.get('eye', INK))
            p.chord(box(ex, ey - 0.03, w * 1.05, h * 1.2), 180, 360, skd)
            p.ln([T(ex - w * 1.05, ey - 0.04), T(ex + w * 1.05, ey - 0.04)], INK, 4 * k)
        elif E == 'closed':
            p.arc(box(ex, ey - 0.01, w, h * 0.75), 20, 160, INK, 5 * k)
        elif E == 'happy':
            p.arc(box(ex, ey + 0.1, w, h * 0.9), 200, 340, INK, 6 * k)
    # ---- brows
    bc = _dk(c['hc'], 0.55); by = ey - 0.3
    for i, (ex, sc) in enumerate(eyes):
        a, b2 = ex - 0.15 * sc, ex + 0.15 * sc
        inner, outer = (a, b2) if side or (view == '34' and i == 1) else (b2, a)
        if B == 'flat': q = [(a, by), (b2, by)]
        elif B == 'up': q = [(a, by - 0.02), ((a + b2) / 2, by - 0.07), (b2, by - 0.02)]
        elif B == 'raised': q = [(a, by - 0.08), ((a + b2) / 2, by - 0.15), (b2, by - 0.08)]
        elif B == 'down': q = [(outer, by - 0.06), (inner, by + 0.06)]
        elif B == 'worry': q = [(outer, by + 0.05), (inner, by - 0.07)]
        elif B == 'sly': q = [(a, by - 0.13), ((a + b2) / 2, by - 0.18), (b2, by - 0.11)] if i == 0 else [(a, by + 0.05), (b2, by - 0.02)]
        else: q = [(a, by), (b2, by)] if i == 0 else [(a, by - 0.05), ((a + b2) / 2, by - 0.1), (b2, by - 0.05)]
        p.ln([T(*a_) for a_ in q], bc, 7 * k)
    # ---- mouth (kept symmetrical, a bit smaller on the foreshortened face)
    mx, my = T(0.5, 0.5) if side else T(0.42, 0.52)
    mouth_fn(p, c, M, mx, my, k * (0.62 if side else 0.88))
    # ---- cheek / sweat / vein (same moods as the front head)
    mood_hint = mood
    if mood_hint in ('happy', 'angry', 'calm'):
        col = (250, 160, 150) if mood_hint != 'angry' else (240, 110, 100)
        p.el(box(0.5 if side else 0.3, 0.33, 0.12, 0.05), col)
    if mood_hint in ('scared', 'tired'):
        dx, dy = T(-0.82, -0.2); p.poly([(dx, dy - 18 * k), (dx - 9 * k, dy), (dx + 9 * k, dy)], (140, 205, 255)); p.el((dx - 9 * k, dy - 8 * k, dx + 9 * k, dy + 10 * k), (140, 205, 255))
    # ---- cap: dome over the top, brim pointing the way he faces
    top = (hx + fx * cx0 * r - hw * r, hy - 1.06 * r, hx + fx * cx0 * r + hw * r, hy + 0.5 * r)
    p.chord(top, 180, 360, cap); p.arc(top, 180, 360, INK, ow)
    p.ln([T(cx0 - hw * 0.98, -0.28), T(cx0 + hw * 0.98, -0.28)], INK, ow)
    b0 = 0.45 if side else 0.25; b1 = 1.55 if side else 1.45
    p.poly(pts((b0, -0.34), (b1, -0.26), (b1 - 0.06, -0.12), (b0, -0.2)), cap, ow)
    p.el(box(cx0, -1.04, 0.075, 0.07), _lt(cap, 0.3), ow * 0.6)
    p.arc(box(cx0 - 0.3, -0.62, 0.4, 0.32), 200 if fx > 0 else 260, 280 if fx > 0 else 340, _lt(cap, 0.35), 5 * k)
    if mood_hint == 'angry':
        vx, vy = T(-0.3, -0.72)
        for a in (45, 135, 225, 315):
            ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.ln([(vx + ux * 5 * k, vy + uy * 5 * k), (vx + ux * 15 * k, vy + uy * 15 * k)], (230, 50, 50), 5 * k)
