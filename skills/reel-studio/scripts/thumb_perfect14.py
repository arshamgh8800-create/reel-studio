"""Cover for video 14 VERSUS "Perfectionist me vs Action me". Usage: python3 thumb_perfect14.py out_dir"""
import sys
from PIL import Image, ImageDraw
import ui, cast
from ui import W, H, font, WHITE, RED, GREEN, YELLOW

def cover():
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, W // 2, H], fill=(70, 18, 22)); d.rectangle([W // 2, 0, W, H], fill=(14, 52, 30))
    d.text((W / 2, 330), "SAME GUY.", font=font('x', 120), fill=WHITE, anchor='mm')
    d.text((W * 0.25, 560), "0", font=font('x', 260), fill=RED, anchor='mm')
    d.text((W * 0.25, 720), "videos in", font=font('m', 52), fill=WHITE, anchor='mm')
    d.text((W * 0.25, 790), "146 days", font=font('x', 64), fill=WHITE, anchor='mm')
    d.text((W * 0.75, 560), "7", font=font('x', 260), fill=GREEN, anchor='mm')
    d.text((W * 0.75, 720), "Shorts in", font=font('m', 52), fill=WHITE, anchor='mm')
    d.text((W * 0.75, 790), "6 days", font=font('x', 64), fill=WHITE, anchor='mm')
    d.ellipse([W / 2 - 80, 900, W / 2 + 80, 1060], fill=RED)
    d.text((W / 2, 980), "VS", font=font('x', 80), fill=WHITE, anchor='mm')
    cast.draw(fr, 'mo', W * 0.25, 1500, 0.0, 'down', scale=11, label=False, dark=True)
    cast.draw(fr, 'dee', W * 0.75, 1500, 0.0, 'calm', scale=11, label=False, dark=True)
    d = ImageDraw.Draw(fr)
    d.text((W / 2, 1640), "what changed?", font=font('x', 70), fill=YELLOW, anchor='mm')
    return fr.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    im = cover(); im.save(f'{out}/perfect14_cover.jpg', quality=95)
    im.crop((0, 240, 1080, 1680)).save(f'{out}/perfect14_grid_preview_3x4.jpg', quality=90)
