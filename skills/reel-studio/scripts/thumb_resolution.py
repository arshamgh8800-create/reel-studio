"""Cover for video 7 "Your 2027 Resolution Is Already Dead". Usage: python3 thumb_resolution.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, font, place, WHITE, BLUE, RED, GREEN

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.text((W / 2, 400), "YOUR 2027", font=font('x', 140), fill=WHITE, anchor='mm')
    d.text((W / 2, 550), "RESOLUTION", font=font('x', 140), fill=WHITE, anchor='mm')
    c = ui.Card(820, 170, True, radius=34); c.rect(0, 0, 18, 170, fill=ui.ORANGE, r=9)
    c.text(60, 85, "Lose 10 kg · Stop sugar", 'x', 54, anchor='lm')
    place(fr, c.im, W / 2, 790, 1)
    d = ImageDraw.Draw(fr); d.line([(150, 790), (930, 790)], fill=RED, width=7)
    cast.draw(fr, 'mo', W * 0.32, 1340, 0.0, 'down', scale=9, label=True, dark=True)
    cast.draw(fr, 'dee', W * 0.68, 1340, 0.0, 'idle', scale=9, label=True, dark=True)
    f1, f2 = font('m', 88), font('i', 104)
    a, b = "is already ", "dead."
    wa, wb = f1.getlength(a), f2.getlength(b); x0 = (W - wa - wb - 30) / 2; y = 1520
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
    im = cover(); im.save(f'{out}/resolution_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/resolution_grid_preview_3x4.jpg', quality=90)
