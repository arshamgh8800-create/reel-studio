"""Cover for video 9 "Day 8 vs Day 48" (VERSUS). Usage: python3 thumb_vs9.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, H, font, WHITE, RED, GREEN, BLUE

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([0, 0, W // 2, H], fill=(255, 59, 48, 38)); od.rectangle([W // 2, 0, W, H], fill=(52, 199, 89, 38))
    fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
    d.text((W * 0.25, 520), "DAY 8", font=font('x', 130), fill=RED, anchor='mm')
    d.text((W * 0.75, 520), "DAY 48", font=font('x', 130), fill=GREEN, anchor='mm')
    d.text((W * 0.25, 650), "a fight", font=font('m', 64), fill=WHITE, anchor='mm')
    d.text((W * 0.75, 650), "?", font=font('x', 90), fill=WHITE, anchor='mm')
    cast.draw(fr, 'dee', W * 0.25, 1340, 0.0, 'tired', scale=10, label=False, dark=True)
    cast.draw(fr, 'dee', W * 0.75, 1340, 0.0, 'calm', scale=10, label=False, dark=True)
    d = ImageDraw.Draw(fr); d.ellipse([W / 2 - 70, 900, W / 2 + 70, 1040], fill=RED, outline=WHITE, width=6)
    d.text((W / 2, 970), "VS", font=font('x', 60), fill=WHITE, anchor='mm')
    d.text((W / 2, 1520), "Same guy. Same habit.", font=font('m', 70), fill=WHITE, anchor='mm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/vs9_cover_9x16.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/vs9_grid_preview_3x4.jpg', quality=90)
