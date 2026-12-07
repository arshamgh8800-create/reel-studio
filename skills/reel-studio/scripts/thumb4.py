"""Cover for reel 4 (7 Days in Monk Mode). Usage: python3 thumb4.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui
from ui import W, font, place, pill, Card, WHITE, BLUE, RED, GREEN, MUTED_D
from reel4 import box_img, phone_img

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.text((W / 2, 400), "7 DAYS", font=font('x', 190), fill=WHITE, anchor='mm')
    d.text((W / 2, 560), "NO PHONE", font=font('x', 130), fill=RED, anchor='mm')
    place(fr, box_img(0.0), W / 2, 1050, 1.0)
    place(fr, pill("LOCKED  ·  DAY 1 / 7", True, dot=RED, size=46), W / 2, 1370, 1.0)
    f1, f2 = font('m', 92), font('i', 110)
    a, b = "What ", "happened?"
    wa, wb = f1.getlength(a), f2.getlength(b); x0 = (W - wa - wb - 30) / 2; y = 1540
    d.text((x0, y), a, font=f1, fill=WHITE, anchor='lm')
    bx0, bx1 = x0 + wa + 4, x0 + wa + 30 + wb
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([bx0, y - 70, bx1, y + 60], fill=(80, 130, 255, 70), outline=BLUE, width=5)
    for hx, hy in [(bx0, y - 70), (bx1, y - 70), (bx0, y + 60), (bx1, y + 60)]:
        od.rectangle([hx - 10, hy - 10, hx + 10, hy + 10], fill=WHITE, outline=BLUE, width=4)
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((bx0 + 13, y), b, font=f2, fill=WHITE, anchor='lm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/reel4_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/reel4_grid_preview_3x4.jpg', quality=90)
