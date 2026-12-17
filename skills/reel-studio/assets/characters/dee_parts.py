"""Dee parts sheet (STYLE E). python3 dee_parts.py [OUT.png]  -  front view only (the engine has no 3/4 or side head)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../scripts'))
import cast, cast5 as c5
from PIL import Image, ImageDraw, ImageFont
c5.LEG_FILL = 'skin'
c = cast.CAST['dee']; skin = c.get('skin', c5.SKIN)
W, H = 1080, 1920
S = Image.new('RGBA', (W, H), (235, 221, 187, 255)); d = ImageDraw.Draw(S)
def font(n):
    p = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    return ImageFont.truetype(p, n) if os.path.exists(p) else ImageFont.load_default(n)
def title(y, t): d.text((40, y), t, font=font(34), fill=(217, 72, 43))
def label(x, y, t): d.text((x, y), t, font=font(20), fill=c5.INK, anchor='mm')
def paste(im, x, y, s=1.0):
    bb = im.getbbox(); im = im.crop(bb); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    S.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
def dot(x, y): d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(232, 50, 30), outline=(255, 255, 255), width=3)
title(20, '1. HEAD - MOODS')
for i, m in enumerate(['idle', 'happy', 'determined', 'think', 'tired', 'shock', 'sad', 'angry']):
    x, y = 140 + (i % 4) * 267, 180 + (i // 4) * 260
    paste(c5.head('dee', m, 80), x, y); label(x, y + 115, m.upper())
title(580, '2. BLINK + MOUTHS')
for i, (n, m) in enumerate([('BLINK', '~idle'), ('A', 'idle@a'), ('E', 'idle@e'), ('O', 'idle@o'), ('M', 'idle@m')]):
    x = 120 + i * 210; paste(c5.head('dee', m, 66), x, 720); label(x, 820, n)
title(860, '3. HANDS + PHONE')
for i, k in enumerate(['relax', 'open', 'point', 'fist']):
    p = c5.Pen(300, 300); c5.GLOVE, c5.GLOVE_D = skin, c5.dk(skin, 0.88); c5.hand(p, (150, 150), 180, k)
    x = 130 + i * 205; paste(p.out(), x, 990); label(x, 1085, k.upper())
p = c5.Pen(80, 110); p.poly([(10, 10), (60, 10), (60, 100), (10, 100)], (40, 40, 48), 4); p.poly([(17, 17), (53, 17), (53, 90), (17, 90)], (255, 105, 180))
paste(p.out(), 960, 990); label(960, 1085, 'PINK PHONE')
title(1130, '4. BODY + LIMBS')
p = c5.Pen(); c5.torso(p, c, c5.SHY, c5.HIPY - 18); paste(p.out(), 190, 1330, 1.3); label(190, 1500, 'TORSO (jacket)')
for x, n, L in [(440, 'UPPER ARM', c5.UA), (600, 'FOREARM', c5.FA), (760, 'THIGH', c5.TH), (920, 'SHIN', c5.SH)]:
    p = c5.Pen(100, 260); a, b = (50, 40), (50, 40 + L)
    p.ln([a, b], c5.INK, c5.LW + 22); p.ln([a, b], skin, c5.LW + 12)
    im = p.out(); S.alpha_composite(im, (x - 50, 1200)); dot(x, 1240); dot(x, 1240 + L); label(x, 1430, f'{n} {L}px')
p = c5.Pen(200, 120); p.poly([(40, 30), (164, 30), (156, 78), (44, 78)], c['pc'], c5.OW); paste(p.out(), 190, 1590, 1.3); label(190, 1650, 'HIPS')
for x, side, n in [(480, -1, 'SHOE L'), (700, 1, 'SHOE R')]:
    p = c5.Pen(120, 70); sc = c['sc']; sx = 60 + side * 6
    p.el((sx - 30, 20, sx + 30, 50), sc, c5.OW); p.ln([(sx - 26, 43), (sx + 26, 43)], c5.lt(sc, 0.5), 3)
    paste(p.out(), x, 1590, 1.8); label(x, 1650, n)
title(1680, 'REFERENCE')
paste(c5.figure('dee', 'idle', 'determined'), 540, 1800, 0.30)
S.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'dee_parts.png'))
