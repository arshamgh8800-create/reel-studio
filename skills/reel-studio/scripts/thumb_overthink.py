"""Cover for video 12 "How to stop overthinking" (YOU ASKED). Usage: python3 thumb_overthink.py out_dir"""
import sys, math
from PIL import Image, ImageDraw
import ui, cast
from ui import W, H, font, WHITE, RED, GREEN, YELLOW

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.text((W / 2, 430), "STOP", font=font('x', 150), fill=WHITE, anchor='mm')
    d.text((W / 2, 580), "OVERTHINKING", font=font('x', 118), fill=YELLOW, anchor='mm')
    d.text((W / 2, 700), "3 tools. #3 nobody uses.", font=font('m', 58), fill=WHITE, anchor='mm')
    # the loop: a red circle of arrows around Dee's head (the decision that never closes)
    cx, cy, r = W / 2, 985, 150
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.arc([cx - r, cy - r, cx + r, cy + r], 200, 520, fill=RED + (255,) if len(RED) == 3 else RED, width=16)
    a = math.radians(520 - 360); ax, ay = cx + r * math.cos(a), cy + r * math.sin(a)
    od.polygon([(ax + 34, ay - 10), (ax - 22, ay - 30), (ax - 6, ay + 30)], fill=RED)
    fr.alpha_composite(ov)
    cast.draw(fr, 'dee', W / 2, 1420, 0.0, 'think/think:u', scale=12, label=False, dark=True)
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([W / 2 - 300, 1500, W / 2 + 300, 1600], 50, fill=GREEN)
    d.text((W / 2, 1550), "CLOSE THE LOOP", font=font('x', 54), fill=WHITE, anchor='mm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/overthink_cover.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/overthink_grid_preview_3x4.jpg', quality=90)
