"""Cover for video 13 "Why your brain quits on day 3" (BRAIN LAB). Usage: python3 thumb_day3.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, H, font, WHITE, RED, GREEN

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, 760, W // 2, 1560], fill=(52, 199, 89, 40)); od.rectangle([W // 2, 760, W, 1560], fill=(255, 59, 48, 40))
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((W / 2, 420), "WHY YOU QUIT", font=font('x', 118), fill=WHITE, anchor='mm')
    d.text((W / 2, 560), "ON DAY 3", font=font('x', 140), fill=RED, anchor='mm')
    d.text((W * 0.25, 860), "DAY 1", font=font('x', 90), fill=GREEN, anchor='mm')
    d.text((W * 0.75, 860), "DAY 3", font=font('x', 90), fill=RED, anchor='mm')
    cast.draw(fr, 'mo', W * 0.25, 1420, 0.0, 'cheer/happy', scale=10, label=False, dark=True)
    cast.draw(fr, 'mo', W * 0.75, 1420, 0.0, 'down/tired', scale=10, label=False, dark=True)
    d = ImageDraw.Draw(fr); d.text((W / 2, 1620), "it's not laziness", font=font('m', 64), fill=WHITE, anchor='mm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/day3_cover.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/day3_grid_preview_3x4.jpg', quality=90)
