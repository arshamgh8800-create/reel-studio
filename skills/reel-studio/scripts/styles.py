"""5 candidate character styles (user 11 Dec: the current cast is not appealing). Each style draws the SAME guy
in a full-body pose + 3 face close-ups (happy / shock / tired) so the user can pick one.
    python3 styles.py sheet OUT.png
A LINE   - round head + stick body, thick black outline (relatable skit look)
B BEAN   - one capsule body, tiny limbs, big face (cute, very readable at phone size)
C FLAT   - real proportions, no outlines, flat two-tone shading (modern explainer)
D CHIBI  - big head, big glossy eyes, spiky hair, hoodie (anime-adjacent)
E TOON   - squarish head, heavy brows, rubbery mouth, bold outline (adult-cartoon energy)
"""
import math, sys
from PIL import Image, ImageDraw, ImageFilter

SS = 3
INK = (24, 22, 28)
SKIN = (255, 222, 190); SKIN_D = (226, 180, 145)
WHITE = (255, 255, 255)

class Pen:
    def __init__(s, w, h):
        s.W, s.H = w, h; s.im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def b(s, box): return [v * SS for v in box]
    def el(s, box, fill, ol=INK, w=0):
        s.d.ellipse(s.b(box), fill=fill, outline=ol if w else None, width=int(w * SS))
    def rr(s, box, r, fill, ol=INK, w=0):
        s.d.rounded_rectangle(s.b(box), int(r * SS), fill=fill, outline=ol if w else None, width=int(w * SS))
    def poly(s, pts, fill, ol=INK, w=0):
        p = [(x * SS, y * SS) for x, y in pts]; s.d.polygon(p, fill=fill)
        if w: s.d.line(p + [p[0]], fill=ol, width=int(w * SS), joint='curve')
    def ln(s, pts, col, w):
        p = [(x * SS, y * SS) for x, y in pts]; s.d.line(p, fill=col, width=int(w * SS), joint='curve')
        for x, y in (p[0], p[-1]): r = w * SS / 2; s.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    def arc(s, box, a0, a1, col, w): s.d.arc(s.b(box), a0, a1, fill=col, width=int(w * SS))
    def chord(s, box, a0, a1, fill): s.d.chord(s.b(box), a0, a1, fill=fill)
    def out(s): return s.im.resize((s.W, s.H), Image.LANCZOS)

# ---------- shared eye / mouth kit (expr: idle happy shock tired) ----------
def eyes(p, cx, cy, gap, r, expr, style='dot', col=INK):
    for ex in (cx - gap, cx + gap):
        if expr == 'happy':
            p.arc((ex - r, cy - r * 0.6, ex + r, cy + r * 1.2), 200, 340, col, max(3, r * 0.35))
        elif expr == 'tired':
            if style == 'dot':
                p.el((ex - r * 0.55, cy - r * 0.2, ex + r * 0.55, cy + r * 0.7), col)
            else:
                p.el((ex - r, cy - r, ex + r, cy + r), WHITE, w=3); p.el((ex - r * 0.5, cy - r * 0.1, ex + r * 0.5, cy + r * 0.9), col)
            p.chord((ex - r * 1.1, cy - r * 1.3, ex + r * 1.1, cy + r * 0.55), 180, 360, SKIN_D)   # heavy lid
            p.arc((ex - r * 1.1, cy - r * 1.3, ex + r * 1.1, cy + r * 0.55), 180, 360, INK, 3)
            p.arc((ex - r, cy + r * 0.6, ex + r, cy + r * 1.5), 20, 160, (190, 140, 130), 3)    # bag
        elif expr == 'shock':
            R = r * 1.35; p.el((ex - R, cy - R, ex + R, cy + R), WHITE, w=3); p.el((ex - r * 0.3, cy - r * 0.3, ex + r * 0.3, cy + r * 0.3), col)
        else:
            if style == 'dot':
                p.el((ex - r * 0.55, cy - r * 0.8, ex + r * 0.55, cy + r * 0.8), col); p.el((ex - r * 0.1, cy - r * 0.6, ex + r * 0.25, cy - r * 0.25), WHITE)
            else:
                p.el((ex - r, cy - r, ex + r, cy + r), WHITE, w=3); p.el((ex - r * 0.5, cy - r * 0.4, ex + r * 0.5, cy + r * 0.6), col)
                p.el((ex - r * 0.1, cy - r * 0.3, ex + r * 0.2, cy), WHITE)

def mouth(p, cx, cy, s, expr, col=INK):
    if expr == 'happy':
        p.chord((cx - s, cy - s * 0.5, cx + s, cy + s * 1.1), 0, 180, (150, 40, 50)); p.arc((cx - s, cy - s * 0.5, cx + s, cy + s * 1.1), 0, 180, col, 3)
        p.chord((cx - s * 0.7, cy - s * 0.4, cx + s * 0.7, cy + s * 0.25), 0, 180, WHITE)
    elif expr == 'shock':
        p.el((cx - s * 0.5, cy - s * 0.3, cx + s * 0.5, cy + s * 1.0), (150, 40, 50), w=3)
    elif expr == 'tired':
        p.ln([(cx - s * 0.6, cy + s * 0.3), (cx - s * 0.2, cy + s * 0.15), (cx + s * 0.2, cy + s * 0.3), (cx + s * 0.6, cy + s * 0.15)], col, 4)
    else:
        p.arc((cx - s * 0.6, cy - s * 0.4, cx + s * 0.6, cy + s * 0.5), 20, 160, col, 4)

# ---------- A: LINE ----------
def style_a(expr='idle', full=True):
    p = Pen(400, 700); top = (60, 120, 200); pants = (40, 44, 60)
    hx, hy, hr = 200, 210, 120
    if full:
        p.ln([(200, 330), (200, 500)], INK, 12)                    # spine (hidden by hoodie)
        p.poly([(140, 340), (260, 340), (285, 520), (115, 520)], top, w=5)
        p.ln([(145, 360), (95, 470), (110, 540)], INK, 11); p.ln([(255, 360), (305, 470), (290, 540)], INK, 11)   # stick arms
        p.ln([(165, 520), (160, 670)], INK, 11); p.ln([(235, 520), (240, 670)], INK, 11)
        p.el((130, 655, 180, 685), INK); p.el((220, 655, 270, 685), INK)
    else:
        hy, hr = 350, 175; hx = 200
    p.el((hx - hr, hy - hr, hx + hr, hy + hr), SKIN, w=7)
    k = hr / 120
    eyes(p, hx + 8 * k, hy - 5 * k, 32 * k, 17 * k, expr, style='big')
    p.ln([(hx - 52 * k, hy - 45 * k), (hx - 18 * k, hy - 50 * k)], INK, 6 * k); p.ln([(hx + 30 * k, hy - 50 * k), (hx + 64 * k, hy - 45 * k)], INK, 6 * k)
    mouth(p, hx + 8 * k, hy + 52 * k, 22 * k, expr)
    return p.out()

# ---------- B: BEAN ----------
def style_b(expr='idle', full=True):
    p = Pen(400, 700); body = (255, 140, 70); dk = (215, 100, 45)
    if full:
        p.ln([(150, 600), (145, 670)], dk, 26); p.ln([(250, 600), (255, 670)], dk, 26)
        p.rr((80, 130, 320, 620), 120, body, ol=dk, w=6)
        p.ln([(88, 420), (50, 480)], body, 30); p.ln([(312, 420), (350, 480)], body, 30)
        cx, cy, k = 200, 300, 1.0
        p.el((cx - 95, cy - 90, cx + 95, cy + 80), (255, 230, 205))   # face patch
    else:
        p.rr((30, 60, 370, 760), 170, body, ol=dk, w=8); cx, cy, k = 200, 330, 1.6
        p.el((cx - 95 * k, cy - 90 * k, cx + 95 * k, cy + 80 * k), (255, 230, 205))
    eyes(p, cx, cy - 15 * k, 38 * k, 20 * k, expr, style='dot')
    mouth(p, cx, cy + 35 * k, 24 * k, expr)
    p.ln([(cx - 15 * k, cy - 120 * k), (cx, cy - 150 * k), (cx + 20 * k, cy - 125 * k)], dk, 8 * k)   # hair tuft
    return p.out()

# ---------- C: FLAT ----------
def style_c(expr='idle', full=True):
    p = Pen(400, 700); top = (52, 92, 160); top_d = (40, 72, 130); hair = (50, 36, 30); pants = (230, 225, 215)
    if full:
        p.rr((150, 470, 195, 670), 20, pants); p.rr((205, 470, 250, 670), 20, (210, 205, 195))
        p.rr((135, 660, 200, 690), 14, (40, 40, 44)); p.rr((200, 660, 265, 690), 14, (40, 40, 44))
        p.rr((125, 250, 275, 490), 50, top); p.rr((200, 250, 275, 490), 50, top_d)
        p.rr((100, 260, 140, 470), 20, top); p.rr((260, 260, 300, 470), 20, top_d)
        p.el((100, 455, 140, 495), SKIN); p.el((260, 455, 300, 495), SKIN_D)
        p.rr((185, 215, 215, 260), 8, SKIN_D)
        hx, hy, s = 200, 160, 1.0
    else:
        hx, hy, s = 200, 340, 2.4
    p.rr((hx - 55 * s, hy - 70 * s, hx + 55 * s, hy + 70 * s), 50 * s, SKIN)
    p.chord((hx + 20 * s, hy - 70 * s, hx + 55 * s, hy + 70 * s), 270, 450, SKIN_D)
    p.chord((hx - 62 * s, hy - 92 * s, hx + 62 * s, hy + 5 * s), 180, 360, hair); p.rr((hx - 62 * s, hy - 50 * s, hx - 40 * s, hy + 10 * s), 10 * s, hair)
    eyes(p, hx, hy + 5 * s, 22 * s, 9 * s, expr, style='dot')
    p.ln([(hx - 32 * s, hy - 18 * s), (hx - 12 * s, hy - 20 * s)], hair, 4 * s); p.ln([(hx + 12 * s, hy - 20 * s), (hx + 32 * s, hy - 18 * s)], hair, 4 * s)
    mouth(p, hx, hy + 38 * s, 13 * s, expr)
    return p.out()

# ---------- D: CHIBI ----------
def style_d(expr='idle', full=True):
    p = Pen(400, 700); hood = (110, 90, 200); hood_d = (80, 64, 160); hair = (40, 40, 60)
    if full:
        p.rr((140, 560, 190, 670), 20, (50, 50, 70)); p.rr((210, 560, 260, 670), 20, (50, 50, 70))
        p.rr((125, 650, 195, 690), 18, WHITE, w=4); p.rr((205, 650, 275, 690), 18, WHITE, w=4)
        p.rr((110, 390, 290, 590), 60, hood, w=5); p.rr((180, 470, 220, 560), 12, hood_d)
        p.ln([(120, 420), (90, 540)], hood, 34); p.ln([(280, 420), (310, 540)], hood, 34)
        p.el((72, 530, 108, 566), SKIN, w=4); p.el((292, 530, 328, 566), SKIN, w=4)
        hx, hy, s = 200, 250, 1.0
    else:
        hx, hy, s = 200, 380, 1.2
    p.el((hx - 140 * s, hy - 130 * s, hx + 140 * s, hy + 140 * s), SKIN, w=6)
    spikes = [(-150, 0), (-160, -80), (-120, -60), (-110, -160), (-60, -110), (-20, -190), (20, -120), (80, -170), (90, -100), (150, -120), (130, -40), (160, 10), (120, -30), (60, -70), (0, -40), (-60, -70), (-110, -20)]
    p.poly([(hx + x * s, hy + y * s) for x, y in spikes], hair, w=5)
    for ex in (hx - 55 * s, hx + 55 * s):   # big glossy eyes
        if expr in ('idle', 'shock'):
            R = (36 if expr == 'idle' else 42) * s
            p.el((ex - R * 0.8, hy + 10 * s - R, ex + R * 0.8, hy + 10 * s + R), WHITE, w=4)
            pr = R * (0.65 if expr == 'idle' else 0.3)
            p.el((ex - pr * 0.8, hy + 18 * s - pr, ex + pr * 0.8, hy + 18 * s + pr), (70, 110, 220) if expr == 'idle' else INK)
            if expr == 'idle':
                p.el((ex - pr * 0.4, hy + 22 * s - pr * 0.5, ex + pr * 0.4, hy + 22 * s + pr * 0.5), INK)
                p.el((ex - 14 * s, hy - 10 * s, ex + 2 * s, hy + 6 * s), WHITE); p.el((ex + 6 * s, hy + 30 * s, ex + 14 * s, hy + 38 * s), WHITE)
        elif expr == 'happy':
            p.arc((ex - 30 * s, hy - 5 * s, ex + 30 * s, hy + 45 * s), 200, 340, INK, 7 * s)
        else:
            p.el((ex - 28 * s, hy, ex + 28 * s, hy + 50 * s), WHITE, w=4); p.el((ex - 14 * s, hy + 20 * s, ex + 14 * s, hy + 48 * s), (70, 110, 220))
            p.chord((ex - 32 * s, hy - 12 * s, ex + 32 * s, hy + 38 * s), 180, 360, SKIN_D); p.ln([(ex - 30 * s, hy + 13 * s), (ex + 30 * s, hy + 13 * s)], INK, 4 * s)
    mouth(p, hx, hy + 85 * s, 16 * s, expr)
    return p.out()

# ---------- E: TOON ----------
def style_e(expr='idle', full=True):
    p = Pen(400, 700); shirt = (230, 60, 70); pants = (40, 60, 110); hair = (30, 26, 24)
    if full:
        p.rr((140, 480, 195, 665), 18, pants, w=5); p.rr((205, 480, 260, 665), 18, pants, w=5)
        p.rr((120, 650, 200, 690), 18, INK); p.rr((200, 650, 280, 690), 18, INK)
        p.poly([(130, 300), (270, 300), (290, 500), (110, 500)], shirt, w=6)
        p.poly([(130, 310), (95, 460), (120, 470), (150, 360)], shirt, w=5); p.poly([(270, 310), (305, 460), (280, 470), (250, 360)], shirt, w=5)
        p.el((90, 455, 130, 495), SKIN, w=4); p.el((270, 455, 310, 495), SKIN, w=4)
        hx, hy, s = 200, 190, 1.0
    else:
        hx, hy, s = 200, 360, 1.7
    p.rr((hx - 100 * s, hy - 105 * s, hx + 100 * s, hy + 110 * s), 55 * s, SKIN, w=7)
    p.el((hx - 115 * s, hy - 10 * s, hx - 85 * s, hy + 35 * s), SKIN, w=5); p.el((hx + 85 * s, hy - 10 * s, hx + 115 * s, hy + 35 * s), SKIN, w=5)
    p.poly([(hx - 105 * s, hy - 50 * s), (hx - 100 * s, hy - 120 * s), (hx + 100 * s, hy - 125 * s), (hx + 108 * s, hy - 45 * s),
            (hx + 70 * s, hy - 80 * s), (hx + 20 * s, hy - 60 * s), (hx - 40 * s, hy - 85 * s)], hair, w=5)
    bi, bo = {'idle': (-32, -34), 'happy': (-40, -36), 'shock': (-58, -50), 'tired': (-36, -24)}[expr]
    p.ln([(hx - 70 * s, hy + bo * s), (hx - 18 * s, hy + bi * s)], hair, 13 * s)
    p.ln([(hx + 18 * s, hy + bi * s), (hx + 70 * s, hy + bo * s)], hair, 13 * s)
    eyes(p, hx, hy + 5 * s, 42 * s, 21 * s, expr, style='big')
    p.el((hx - 14 * s, hy + 25 * s, hx + 18 * s, hy + 60 * s), SKIN_D, w=4)   # nose
    mouth(p, hx, hy + 75 * s, 34 * s, expr)
    return p.out()

STYLES = [('A', 'LINE', 'round head + stick body, thick outline', style_a), ('B', 'BEAN', 'one capsule body, big face, cute', style_b),
          ('C', 'FLAT', 'real proportions, no outline, explainer', style_c), ('D', 'CHIBI', 'big head, big glossy eyes', style_d),
          ('E', 'TOON', 'square head, heavy brows, bold outline', style_e)]

def sheet(out):
    sys.path.insert(0, __file__.rsplit('/', 1)[0]); import ui
    cw, chh = 300, 525; lab = 90
    sh = Image.new('RGB', (cw * 4, (chh + lab) * len(STYLES)), (238, 236, 232)); d = ImageDraw.Draw(sh)
    for r, (key, name, note, fn) in enumerate(STYLES):
        y0 = r * (chh + lab)
        d.rectangle([0, y0, cw * 4, y0 + lab - 6], fill=(28, 28, 34))
        d.text((24, y0 + 42), f"{key}  {name}", font=ui.font('x', 44), fill=WHITE, anchor='lm')
        d.text((cw * 4 - 24, y0 + 42), note, font=ui.font('m', 28), fill=(190, 190, 200), anchor='rm')
        for c, (expr, full) in enumerate([('idle', True), ('happy', False), ('shock', False), ('tired', False)]):
            im = fn(expr, full).resize((cw, int(cw * 700 / 400)), Image.LANCZOS)
            sh.paste(im, (c * cw, y0 + lab + (chh - im.size[1]) // 2), im)
            if c: d.text((c * cw + cw // 2, y0 + lab + chh - 18), ['', 'happy', 'shock', 'tired'][c], font=ui.font('s', 24), fill=(120, 120, 130), anchor='mm')
    sh.save(out); print(out)

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'sheet': sheet(sys.argv[2])
    else: print(__doc__)
