"""L1 full video - style frames (stills) for the 10-min "What 7 Days of Monk Mode Does to Your Brain".
Usage: python3 long1_style.py <outdir>   -> 6 frames 2560x1440 + sheet.jpg"""
import sys, os, math
from PIL import Image, ImageDraw
import lui, ui, cast
from lui import W, H, chapter_card
from ui import Card, place, pill, cursor, font, ease, lerp, WHITE, INK, BLUE, RED, GREEN, ORANGE, YELLOW, MUTED_D, MUTED_L

PURPLE = (150, 110, 255)
T = 9.0  # "late" time so every animation is finished

def cap(fr, text, keys, dark, y=190):
    ui.caption(fr, T, [(w, 0.0) for w in text.split()], keys, dark, y=y, size=58)

def bubble(fr, text, x, y, dark=False, size=46):
    f = font('x', size); tw = f.getlength(text)
    c = Card(int(tw + 70), int(size * 2.1), dark, radius=32)
    c.text((tw + 70) / 2, size * 1.05, text, 'x', size, anchor='mm')
    place(fr, c.im, x, y, 1)

def tracker(c, x, y, upto, out_day=None, q8=True, dark=True, cell=120):
    for i in range(8):
        xx = x + i * (cell + 22)
        if i == 7:
            col = (40, 41, 48) if dark else (225, 220, 208)
        elif out_day and i + 1 >= out_day:
            col = RED if i + 1 == out_day else ((40, 41, 48) if dark else (225, 220, 208))
        else:
            col = GREEN if i < upto else ((40, 41, 48) if dark else (225, 220, 208))
        c.rect(xx, y, xx + cell, y + cell, col, r=24)
        lab = "?" if (i == 7 and q8) else ("X" if out_day and i + 1 == out_day else str(i + 1))
        c.text(xx + cell / 2, y + cell / 2, lab, 'x', 58, anchor='mm', fill=WHITE)

def f1_hook():
    fr = ui.background('dark').copy()
    cap(fr, "Two people  same rule  7 days", {'days'}, True)
    ui.big_number(fr, "7 DAYS", W / 2, 430, size=200)
    for i, lab in enumerate(["PHONE", "SOCIAL MEDIA", "NOISE"]):
        c = Card(560, 170, True, radius=36)
        c.text(280, 85, lab, 'x', 56, anchor='mm', fill=MUTED_D)
        fw = font('x', 56).getlength(lab); c.line([(280 - fw / 2 - 26, 88), (280 + fw / 2 + 26, 88)], RED, 9)
        place(fr, c.im, W / 2 + (i - 1) * 620, 680, 1)
    cast.draw(fr, 'mo', 300, 1370, 0.4, 'cheer', scale=10, label=True)
    cast.draw(fr, 'dee', W - 300, 1370, 0.4, 'idle', scale=10, label=True)
    bubble(fr, "LET'S GOOO!", 300, 790, dark=True, size=40)
    bubble(fr, "Same time tomorrow", W - 330, 790, dark=True, size=36)
    cast.draw(fr, 'lu', W / 2, 1370, 0.4, 'idle', scale=6, k=0.35)
    place(fr, pill("DAY 4 → ?   ·   DAY 8 → ??", True, dot=RED, size=40), W / 2, 1000, 1)
    place(fr, pill("MINDSET RACE  ·  LONG", True, dot=BLUE, size=36), 330, 90, 1)
    return fr

def f2_chapter():
    fr = ui.background('light').copy()
    chapter_card(fr, T, 3, "The Crash", 5, dark=False)
    cast.draw(fr, 'mo', W / 2 - 900, 1330, 0.4, 'tired', scale=8, dark=False)
    cast.draw(fr, 'lu', W / 2 + 900, 1330, 0.4, 'idle', scale=8, dark=False, flip=True)
    place(fr, pill("DAY 4", False, dot=RED, size=44), W / 2, 230, 1)
    return fr

def f3_chart():
    fr = ui.background('light').copy()
    cap(fr, "67% of the men pressed it anyway", {'anyway'}, False)
    c = Card(1700, 860, False)
    c.text(70, 60, "EXPERIMENT  ·  UNIVERSITY OF VIRGINIA  ·  2014", 's', 38, fill=MUTED_L)
    c.text(70, 120, "15 min alone in a room  vs  an electric shock", 'b', 54)
    for i, (lab, v, col) in enumerate([("MEN", 67, RED), ("WOMEN", 25, ORANGE)]):
        y = 300 + i * 200
        c.text(70, y + 40, lab, 's', 44, fill=MUTED_L, anchor='lm')
        c.rect(330, y, 330 + 1100, y + 90, (236, 232, 222), r=45)
        c.rect(330, y, 330 + 1100 * v / 100, y + 90, col, r=45)
        c.text(330 + 1100 * v / 100 + 30, y + 45, f"{v}%", 'x', 72, anchor='lm')
    c.text(70, 720, "chose the shock", 'r', 42, fill=MUTED_L)
    place(fr, c.im, W / 2 - 220, 860, 1)
    s = Card(560, 420, True)
    s.text(50, 46, "ONE MAN", 's', 36, fill=MUTED_D)
    s.text(50, 100, "190", 'x', 200, fill=RED)
    s.text(50, 330, "shocks in 15 minutes", 'r', 36, fill=MUTED_D)
    place(fr, s.im, W - 420, 1060, 1)
    return fr

def f4_lu():
    fr = ui.background('dark').copy()
    cap(fr, "Just check one message  you've earned it", {'earned'}, True)
    cast.draw(fr, 'mo', 640, 1290, 0.4, 'tired', scale=10)
    cast.draw(fr, 'lu', 1180, 1290, 0.4, 'idle', scale=10, flip=True)
    bubble(fr, "Just one more...", 1180, 1290 - 10 * 38 - 150, dark=True, size=50)
    c = Card(820, 620, True)
    c.text(60, 54, "SCREEN TIME  ·  DAY 4", 's', 38, fill=MUTED_D)
    c.text(60, 120, "2h 40m", 'x', 190, fill=RED)
    for i, (lab, v, col) in enumerate([("Videos", 0.85, RED), ("Social", 0.55, PURPLE), ("Messages", 0.12, BLUE)]):
        y = 380 + i * 70
        c.text(60, y + 18, lab, 'm', 34, fill=MUTED_D, anchor='lm')
        c.rect(280, y, 760, y + 36, (40, 41, 48), r=18); c.rect(280, y, 280 + 480 * v, y + 36, col, r=18)
    place(fr, c.im, 1980, 820, 1)
    place(fr, pill("DAY 4", True, dot=RED, size=40), 260, 90, 1)
    return ui.vignette(fr, 0.45) if hasattr(ui, 'vignette') else fr

def f5_myth():
    fr = ui.background('light').copy()
    cap(fr, "Not willpower  distance", {'distance'}, False)
    a = Card(1000, 560, False)
    a.text(60, 56, "MYTH", 's', 40, fill=RED)
    for yy, tx in [(190, "\"Drain your"), (300, "dopamine\"")]:
        a.text(60, yy, tx, 'x', 84, fill=MUTED_L, anchor='lm')
        a.line([(45, yy + 16), (75 + font('x', 84).getlength(tx), yy + 16)], RED, 12)
    a.text(60, 440, "your brain makes it all day", 'r', 38, fill=MUTED_L)
    place(fr, a.im, W / 2 - 560, 780, 1)
    b = Card(1000, 560, False)
    b.text(60, 56, "WHAT REALLY CHANGES", 's', 40, fill=GREEN)
    b.text(60, 140, "The loop", 'x', 96)
    b.rect(60, 300, 940, 360, (236, 232, 222), r=30); b.rect(60, 300, 60 + 880 * 7 / 66, 360, GREEN, r=30)
    b.text(60, 400, "day 7", 's', 36, fill=MUTED_L); b.text(940, 400, "66 days", 's', 36, fill=INK, anchor='ra')
    b.text(60, 470, "to feel automatic", 'r', 38, fill=MUTED_L)
    place(fr, b.im, W / 2 + 560, 780, 1)
    cast.draw(fr, 'mo', W / 2 - 560, 1390, 0.4, 'tired', scale=6, dark=False)
    cast.draw(fr, 'dee', W / 2 + 560, 1390, 0.4, 'idle', scale=6, dark=False)
    return fr

def f6_rules():
    fr = ui.background('dark').copy()
    cap(fr, "Put a book where the phone used to be", {'book'}, True)
    c = Card(1500, 820, True)
    c.text(60, 56, "THE 3 RULES", 's', 40, fill=MUTED_D)
    rows = [("Move the phone", "it sleeps in another room"), ("First hour: no screen", "your thoughts before anyone else's"),
            ("Plan your boredom", "a book where the phone used to be")]
    for i, (a, b) in enumerate(rows):
        y = 150 + i * 210
        c.rect(60, y, 170, y + 110, GREEN, r=26)
        c.line([(88, y + 58), (110, y + 84), (148, y + 30)], WHITE, 13)
        c.text(220, y + 4, a, 'b', 66); c.text(220, y + 86, b, 'r', 40, fill=MUTED_D)
    place(fr, c.im, W / 2 + 330, 850, 1)
    cast.draw(fr, 'dee', 520, 1300, 0.4, 'cheer', scale=11)
    cursor(fr, W / 2 + 330 - 750 + 115, 850 - 410 + 150 + 2 * 210 + 70, click=0.5)
    return fr

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    frames = [f1_hook(), f2_chapter(), f3_chart(), f4_lu(), f5_myth(), f6_rules()]
    names = ['1_hook', '2_chapter_card', '3_study_chart', '4_day4_lu', '5_myth_vs_real', '6_three_rules']
    for f, n in zip(frames, names):
        f.convert('RGB').save(os.path.join(out, f'{n}.jpg'), quality=90)
    tw, th = 1280, 720
    sheet = Image.new('RGB', (tw * 2 + 30, th * 3 + 40), (20, 20, 22))
    for i, f in enumerate(frames):
        sheet.paste(f.convert('RGB').resize((tw, th), Image.LANCZOS), (10 + (i % 2) * (tw + 10), 10 + (i // 2) * (th + 10)))
    sheet.save(os.path.join(out, 'sheet.jpg'), quality=88)
