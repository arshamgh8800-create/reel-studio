"""Cover for video 8 "The 4 types who never finish" (BRAIN LAB). Usage: python3 thumb_brain8.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, font, place, WHITE, BLUE, YELLOW

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.text((W / 2, 400), "4 TYPES WHO", font=font('x', 128), fill=WHITE, anchor='mm')
    d.text((W / 2, 545), "NEVER FINISH", font=font('x', 128), fill=YELLOW, anchor='mm')
    for i, (k, pose) in enumerate([('ego', 'cheer'), ('mo', 'tired'), ('ob', 'tired'), ('lu', 'idle')]):
        cast.draw(fr, k, W * (0.14 + 0.24 * i), 1300, 0.0, pose, scale=7, label=True, dark=True)
    f1, f2 = font('m', 84), font('i', 100)
    a, b = "#4 is ", "you."
    wa, wb = f1.getlength(a), f2.getlength(b); x0 = (W - wa - wb - 30) / 2; y = 1510
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    bx0, bx1 = x0 + wa + 4, x0 + wa + 30 + wb
    od.rectangle([bx0, y - 64, bx1, y + 54], fill=(80, 130, 255, 70), outline=BLUE, width=5)
    for hx, hy in [(bx0, y - 64), (bx1, y - 64), (bx0, y + 54), (bx1, y + 54)]:
        od.rectangle([hx - 10, hy - 10, hx + 10, hy + 10], fill=WHITE, outline=BLUE, width=4)
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((x0, y), a, font=f1, fill=WHITE, anchor='lm'); d.text((bx0 + 13, y), b, font=f2, fill=WHITE, anchor='lm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/brain8_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/brain8_grid_preview_3x4.jpg', quality=90)
