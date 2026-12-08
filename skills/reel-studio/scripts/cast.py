"""THE CAST - 4 fixed pixel characters for every reel / Short / long video (card: references/cast.md).
Mo = Motivation (orange), Dee = Discipline (blue), Ob = Obsession (red), Lu = Lust / cheap dopamine (purple).
Guests (Ego, Anger, Talent, Born Rich...) reuse a base body with their own colour + accessory: guest(...).

    import cast
    cast.draw(frame, 'dee', x, y_feet, t, pose='walk', scale=14, label=True)
    cast.card('lu', dark=True)            -> RGBA "character card" for place()
    python3 cast.py sheet out.png         -> preview of everyone in every pose

Poses: idle, walk, run (faster walk), cheer (arms up), down (sat down / quit), tired (slumped, sweat).
"""
import sys, math, functools
from PIL import Image, ImageDraw
import ui

SKIN, EYE, SHOE, TEETH = (255, 204, 170), (20, 20, 24), (245, 245, 245), (250, 250, 250)

# 9 wide. Letters: h hair, b band/cap, s skin, k eye, m mouth, g teeth, p heart-eye, o shirt, d pants, w shoe,
# a accessory (watch / phone glow), q phone body.  '.' = empty.
CAST = {
 'mo': dict(name='Mo', role='MOTIVATION', col=ui.ORANGE,
            pal={'h': (255, 196, 40), 'o': ui.ORANGE, 'd': (60, 64, 90), 'm': (150, 40, 40)},
            head=[".h.h.h.h.", ".hhhhhhh.", ".hsksksh.", "..ssmss.."],
            trait="Starts fastest, loudest. Quits the moment the feeling is gone.",
            line="LET'S GOOO!"),
 'dee': dict(name='Dee', role='DISCIPLINE', col=ui.BLUE,
             pal={'h': (60, 40, 28), 'b': (22, 24, 34), 'o': ui.BLUE, 'd': (36, 40, 60), 'a': (240, 240, 240)},
             head=["..bbbbb..", ".bbbbbbbb", ".hsksksh.", "..sssss.."],
             watch=True,
             trait="Slow, boring, same pace every day. Never stops. Usually wins.",
             line="Same time tomorrow."),
 'ob': dict(name='Ob', role='OBSESSION', col=ui.RED,
            pal={'h': (40, 20, 20), 'b': (255, 255, 255), 'o': ui.RED, 'd': (30, 30, 34)},
            head=[".hhhhhhh.", "hbbbbbbbh", "hhskskshh", ".hsgggsh."],
            trait="Doesn't eat, doesn't sleep, can't stop. Wins big or burns out.",
            line="Again."),
 'lu': dict(name='Lu', role='LUST', col=(175, 82, 222),
            pal={'h': (90, 30, 120), 'o': (175, 82, 222), 'd': (40, 30, 56), 'p': (255, 90, 160),
                 'a': (120, 230, 255), 'q': (20, 20, 26), 'm': (150, 40, 80)},
            head=["...hhhh..", "..hhhhhh.", "..spspsh.", "..sssms.."],
            phone=True,
            trait="Cheap dopamine. Always one scroll away. Tempts the others off the road.",
            line="Just one more..."),
}
# Guests: same body, own look. Use only when a topic needs a 5th+ mindset; the 4 above stay the main cast.
CAST.update({
 'ego': dict(name='Ego', role='EGO', col=(255, 214, 10), guest=True,
             pal={'h': (60, 40, 28), 'b': (255, 214, 10), 'o': (34, 34, 40), 'd': (34, 34, 40)},
             head=[".b.b.b.b.", ".bbbbbbb.", ".hsksksh.", "..ssmss.."], trait="Needs to look good. Quits when nobody watches.", line="Watch me."),
 'anger': dict(name='Rage', role='ANGER', col=(200, 30, 30), guest=True,
               pal={'h': (20, 10, 10), 'o': (200, 30, 30), 'd': (30, 20, 20)},
               head=["h.h.h.h.h", ".hhhhhhh.", ".hkskskh.", "..sgggs.."], trait="Explodes fast, burns out faster.", line="ARGH!"),
 'talent': dict(name='Tal', role='TALENT', col=ui.GREEN, guest=True,
                pal={'h': (60, 40, 28), 'o': ui.GREEN, 'd': (30, 50, 40)},
                head=["..hhhhh..", ".hhhhhhh.", ".hsksksh.", "..ssmss.."], trait="Gifted. Skips practice. Gets passed.", line="Easy."),
 'rich': dict(name='Rich', role='BORN RICH', col=(230, 190, 90), guest=True,
              pal={'h': (240, 220, 160), 'q': (15, 15, 15), 'o': (230, 190, 90), 'd': (40, 40, 40)},
              head=["..hhhhh..", ".hhhhhhh.", ".hqqqqqh.", "..ssmss.."], trait="Started at the finish line. The joke ending.", line="Oh, a race?"),
})

BODY = ["...ooo...", ".ooooooo.", ".s.ooo.s.", "...ddd..."]
LEGS = {'idle': ["...d.d...", "..ww.ww.."], 'w1': ["..d...d..", ".ww...ww."], 'w2': ["....d....", "...ww...."]}

def _rows(key, pose):
    c = CAST[key]
    head = [list(r) for r in c['head']]
    body = [list(r) for r in BODY]
    legs = [list(r) for r in LEGS['idle' if pose in ('idle', 'cheer', 'tired') else pose if pose in LEGS else 'idle']]
    if pose == 'cheer':                                   # arms up, open mouth
        body[2][1] = body[2][7] = '.'
        body[1][1] = body[1][7] = '.'
        head[3] = list(head[3]); head[3][4] = 'm'
        rows = [list("s.......s"), list("o.......o")] + head + body + legs
        rows[2][0] = 'o'; rows[2][8] = 'o'; rows[3][0] = 'o'; rows[3][8] = 'o'
        rows[4][0] = '.'; rows[4][8] = '.'
        rows[6][1] = 'o'; rows[6][7] = 'o'
        return rows
    if pose == 'down':                                    # sat on the floor, eyes shut
        head[2] = [ch if ch not in 'kp' else 's' for ch in head[2]]
        head[2] = list("".join(head[2]))
        head[3] = list("..smmms..") if key != 'ob' else head[3]
        return [list(".........")] * 2 + head + body[:3] + [list(".dddddddd"), list(".ww....ww")]
    if pose == 'tired':                                   # slumped: head one row down, sweat drop
        rows = [list(".........")] + head + body + legs
        rows[1][8] = 'a' if key != 'lu' else rows[1][8]
        return rows
    rows = head + body + legs
    if c.get('watch'): rows[6][7] = 'a'
    if c.get('phone'): rows[5][8] = 'q'; rows[6][8] = 'a'
    return rows

@functools.lru_cache(None)
def sprite(key, pose='idle', scale=14):
    c = CAST[key]
    pal = {'s': SKIN, 'k': EYE, 'w': SHOE, 'g': TEETH, 'm': (110, 40, 40), 'a': (140, 210, 255), 'b': (30, 30, 30)}
    pal.update(c['pal'])
    rows = _rows(key, pose)
    h, w = len(rows), 9
    im = Image.new('RGBA', (w + 2, h + 2), (0, 0, 0, 0)); px = im.load()
    for r, row in enumerate(rows):
        for col, ch in enumerate(row):
            if ch != '.': px[col + 1, r + 1] = pal[ch] + (255,)
    # 1-px dark outline so the cast reads on both dark and cream backgrounds
    a = im.getchannel('A'); out = Image.new('RGBA', im.size, (0, 0, 0, 0)); op = out.load(); ap = a.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            if ap[x, y] == 0 and any(0 <= x + dx < im.size[0] and 0 <= y + dy < im.size[1] and ap[x + dx, y + dy]
                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = (14, 14, 18, 255)
    out.alpha_composite(im)
    return out.resize((out.size[0] * scale, out.size[1] * scale), Image.NEAREST)

def tag(key, size=30, dark=True):
    c = CAST[key]
    return ui.pill(c['name'].upper(), dark=dark, dot=c['col'], size=size)

def draw(frame, key, x, y, t, pose='idle', scale=14, k=1.0, label=False, dark=True, flip=False, shadow=True):
    """x, y = feet centre. pose 'walk'/'run' animate legs; others bob."""
    if k <= 0: return
    if pose in ('walk', 'run'):
        fr = ['w1', 'idle', 'w2', 'idle'][int(t * (10 if pose == 'walk' else 16)) % 4]
        bob = 0
    else:
        fr = pose; bob = int(3 * math.sin(t * (4 if pose != 'tired' else 2)))
    im = sprite(key, fr, scale)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if pose == 'cheer': bob = -abs(int(18 * math.sin(t * 7)))
    if shadow:
        d = ImageDraw.Draw(frame); sw = im.size[0] * 0.42
        d.ellipse([x - sw, y - 8, x + sw, y + 8], fill=(0, 0, 0, 80))
    a = im if k >= 1 else im.copy()
    if k < 1: a.putalpha(a.getchannel('A').point(lambda v: int(v * k)))
    top = int(y - im.size[1] + bob + 30 * (1 - k) + scale)
    frame.alpha_composite(a, (int(x - im.size[0] / 2), top))
    if label:
        ui.place(frame, tag(key, max(22, scale * 2), dark), x, top - scale * 2.2, k)

def card(key, dark=True, w=760, h=300):
    """Character intro card: big sprite left, NAME / ROLE / trait right."""
    c = CAST[key]; cd = ui.Card(w, h, dark)
    sp = sprite(key, 'idle', 16)
    cd.rect(24, 24, 24 + 230, h - 24, fill=ui.lerp(c['col'], (255, 255, 255) if not dark else (0, 0, 0), 0.75), r=24)
    cd.paste(sp, 24 + 115 - sp.size[0] / 2, h - 30 - sp.size[1])
    cd.text(290, 40, c['name'], 'x', 72)
    cd.text(292, 128, c['role'], 's', 30, fill=c['col'])
    words, line, y = c['trait'].split(), '', 180
    for wd in words:
        if ui.font('r', 28).getlength(line + ' ' + wd) > w - 320:
            cd.text(292, y, line.strip(), 'r', 28, fill=ui.MUTED_D if dark else ui.MUTED_L); y += 36; line = ''
        line += ' ' + wd
    cd.text(292, y, line.strip(), 'r', 28, fill=ui.MUTED_D if dark else ui.MUTED_L)
    return cd.im

ORDER = ['mo', 'dee', 'ob', 'lu']

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'sheet':
    fr = ui.background('dark')
    ui.place(fr, ui.pill("THE CAST", dark=True, dot=ui.BLUE, size=44), ui.W / 2, 110, 1)
    poses = ['idle', 'walk', 'cheer', 'tired', 'down']
    for i, key in enumerate(ORDER):
        y = 330 + i * 300
        for j, p in enumerate(poses):
            draw(fr, key, 130 + j * 205, y + 120, 0.07 * j, p, scale=11, label=(j == 0))
    for i, key in enumerate(ORDER[:2]):
        ui.place(fr, card(key, True, 860, 300), ui.W / 2, 1560 + i * 0, 1) if i == 0 else None
    fr2 = ui.background('light')
    for i, key in enumerate(ORDER):
        ui.place(fr2, card(key, False), ui.W / 2, 330 + i * 400, 1)
    sheet = Image.new('RGB', (ui.W * 2, ui.H)); sheet.paste(fr.convert('RGB'), (0, 0)); sheet.paste(fr2.convert('RGB'), (ui.W, 0))
    sheet.save(sys.argv[2])
