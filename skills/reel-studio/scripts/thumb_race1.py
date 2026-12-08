"""Cover for MINDSET RACE EP 1. Usage: python3 thumb_race1.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, font, place, pill, WHITE, BLUE, RED, INK
import race1

def cover():
    fr = ui.background('light').copy()
    race1.site(fr, 0.3, {}, labels=True)
    d = ImageDraw.Draw(fr)
    place(fr, pill("MINDSET RACE  ·  EP 1", False, dot=race1.GOLD, size=40), W / 2, 150, 1)
    d.text((W / 2, 300), "4 DIGGERS", font=font('x', 150), fill=INK, anchor='mm')
    d.text((W / 2, 450), "1 TREASURE", font=font('x', 120), fill=RED, anchor='mm')
    f1, f2 = font('m', 88), font('i', 104)
    a, b = "Who gets ", "it?"
    wa, wb = f1.getlength(a), f2.getlength(b); x0 = (W - wa - wb - 30) / 2; y = 1280
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([x0 - 40, y - 100, x0 + wa + wb + 70, y + 90], 40, fill=(252, 251, 247, 235))
    bx0, bx1 = x0 + wa + 4, x0 + wa + 30 + wb
    od.rectangle([bx0, y - 66, bx1, y + 56], fill=(80, 130, 255, 70), outline=BLUE, width=5)
    for hx, hy in [(bx0, y - 66), (bx1, y - 66), (bx0, y + 56), (bx1, y + 56)]:
        od.rectangle([hx - 10, hy - 10, hx + 10, hy + 10], fill=WHITE, outline=BLUE, width=4)
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((x0, y), a, font=f1, fill=INK, anchor='lm'); d.text((bx0 + 13, y), b, font=f2, fill=INK, anchor='lm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/race1_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/race1_grid_preview_3x4.jpg', quality=90)
