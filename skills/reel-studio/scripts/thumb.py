"""Cover / thumbnail for reel 3 in the UI-explainer style. Usage: python3 thumb.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui
from ui import W, font, place, pill, Card, WHITE, BLUE, MUTED_D

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    # title (kept inside the 3:4 grid crop: y 240-1680)
    d.text((W / 2, 400), "MOTIVATION", font=font('x', 128), fill=(255, 149, 0), anchor='mm')
    d.text((W / 2, 520), "vs DISCIPLINE", font=font('x', 112), fill=(80, 130, 255), anchor='mm')
    d.text((W / 2, 635), "vs OBSESSION", font=font('x', 112), fill=(232, 72, 60), anchor='mm')
    for i, (col, nm, st) in enumerate([((255, 149, 0), "Mo", "FEELINGS"), ((80, 130, 255), "Dee", "SYSTEM"),
                                        ((232, 72, 60), "Ob", "ALL IN")]):
        c = Card(300, 430, True)
        c.rect(30, 30, 270, 270, ui.lerp(col, (0, 0, 0), 0.55), r=30)
        c.paste(ui.mascot_img(col, 'idle', 13), 150 - 45, 50)
        c.text(150, 320, nm, 'b', 50, anchor='mm')
        c.text(150, 385, st, 's', 30, fill=MUTED_D, anchor='mm')
        place(fr, c.im, 200 + i * 340, 1020, 1.0)
    # "Who wins?" with the selection-box key word
    f1, f2 = font('m', 96), font('i', 112)
    a, b = "Who ", "wins?"
    wa, wb = f1.getlength(a), f2.getlength(b); x0 = (W - wa - wb - 30) / 2; y = 1430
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
    im = cover(); im.save(f'{out}/reel3_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/reel3_grid_preview_3x4.jpg', quality=90)
