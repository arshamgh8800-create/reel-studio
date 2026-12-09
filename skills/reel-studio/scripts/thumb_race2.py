"""Cover for MINDSET RACE EP 2 "The Fall" (video 6). Usage: python3 thumb_race2.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, font, place, pill, WHITE, BLUE, RED, INK

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    place(fr, pill("MINDSET RACE  ·  EP 2", True, dot=BLUE, size=40), W / 2, 330, 1)
    d.text((W / 2, 480), "ALL 4 FALL", font=font('x', 150), fill=WHITE, anchor='mm')
    d.text((W / 2, 630), "1 GETS UP", font=font('x', 120), fill=RED, anchor='mm')
    for i, k in enumerate(cast.ORDER):
        cast.draw(fr, k, W * (i + 1) / 5, 1240, 0.0, 'down', scale=9, label=True, dark=True)
    f1, f2 = font('m', 88), font('i', 104)
    a, b = "Which ", "one?"
    wa, wb = f1.getlength(a), f2.getlength(b); x0 = (W - wa - wb - 30) / 2; y = 1460
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    bx0, bx1 = x0 + wa + 4, x0 + wa + 30 + wb
    od.rectangle([bx0, y - 66, bx1, y + 56], fill=(80, 130, 255, 70), outline=BLUE, width=5)
    for hx, hy in [(bx0, y - 66), (bx1, y - 66), (bx0, y + 56), (bx1, y + 56)]:
        od.rectangle([hx - 10, hy - 10, hx + 10, hy + 10], fill=WHITE, outline=BLUE, width=4)
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((x0, y), a, font=f1, fill=WHITE, anchor='lm'); d.text((bx0 + 13, y), b, font=f2, fill=WHITE, anchor='lm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/race2_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/race2_grid_preview_3x4.jpg', quality=90)
