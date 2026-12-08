"""Thumbnail for long video 1 (16:9). Renders 2560x1440, exports 1280x720. Usage: python3 thumb_long1.py out_dir"""
import sys
from PIL import Image, ImageDraw
import lui, ui
from ui import font, place, pill, mascot, WHITE, RED, BLUE

def thumb():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.text((180, 430), "7 DAYS", font=font('x', 380), fill=WHITE, anchor='lm')
    d.text((180, 800), "NO PHONE", font=font('x', 300), fill=RED, anchor='lm')
    f = font('i', 170); a = "What happened?"; tw = f.getlength(a); x0, y = 200, 1130
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([x0 - 30, y - 110, x0 + tw + 30, y + 100], fill=(80, 130, 255, 70), outline=BLUE, width=7)
    for hx, hy in [(x0 - 30, y - 110), (x0 + tw + 30, y - 110), (x0 - 30, y + 100), (x0 + tw + 30, y + 100)]:
        od.rectangle([hx - 16, hy - 16, hx + 16, hy + 16], fill=WHITE, outline=BLUE, width=6)
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((x0, y), a, font=f, fill=WHITE, anchor='lm')
    mascot(fr, 2130, 1180, 0, (120, 200, 255), scale=60)
    place(fr, pill("DAY 1 / 7", True, dot=RED, size=70), 2130, 330, 1.0)
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    thumb().resize((1280, 720), Image.LANCZOS).save(f'{out}/long1_thumbnail_1280x720.jpg', quality=95)
