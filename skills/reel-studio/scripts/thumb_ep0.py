"""EP0 thumbnails (16:9): 3 versions for YouTube "Test & compare". Renders 2560x1440, exports 1280x720.
usage: EP0_CLIPS=/raw/clips python3 thumb_ep0.py OUT_DIR   (version B uses one real frame of EP0_01d: hands + phone only)"""
import sys, os, io, subprocess
from PIL import Image, ImageDraw, ImageFilter
import ui, cast5
from ui import font, WHITE, RED, BLUE, GREEN
W, H = 2560, 1440
ui.W, ui.H = W, H

def dee(pose, mood, h):
    im = cast5.figure('dee', pose, mood); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def pill(s, bg, fg=WHITE, size=80, dot=None):
    f = font('s', size); h = int(size * 1.9); w = int(f.getlength(s) + h * (1.3 if dot else 0.9))
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg)
    x = h * 0.45
    if dot: d.ellipse((x - 16, h / 2 - 16, x + 16, h / 2 + 16), fill=dot); x += 44
    d.text((x, h / 2), s, font=f, fill=fg, anchor='lm'); return im

def strike(d, x, y, w, col=RED, width=34): d.line([(x - 20, y), (x + w + 20, y)], fill=col, width=width)

def real_frame(w, h):
    p = os.path.join(os.environ.get('EP0_CLIPS', ''), 'EP0_01d.MOV')
    b = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '14', '-i', p, '-frames:v', '1', '-vf',
                        f'crop=1080:608:640:160,scale={w}:{h},eq=contrast=1.1:gamma=1.1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    im = Image.open(io.BytesIO(b)).convert('RGBA'); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 60, fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.paste(im, (0, 0), m); return out

def v_a():   # DAY 0 + "I quit everything"
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    d.text((170, 420), "DAY 0", font=font('x', 400), fill=WHITE, anchor='lm')
    d.text((180, 800), "I quit", font=font('x', 230), fill=WHITE, anchor='lm')
    d.text((180, 1050), "everything.", font=font('x', 230), fill=RED, anchor='lm')
    fr.alpha_composite(pill("0 / 66", (255, 255, 255, 40), size=80), (1900, 120))
    s = dee('sad', 'tired', 1050); fr.alpha_composite(s, (2050 - s.width // 2, 1400 - s.height))
    return fr

def v_b():   # real night scroll + 66 DAYS / 90 MIN
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    rf = real_frame(1300, 732); fr.alpha_composite(rf, (1150, 360))
    d = ImageDraw.Draw(fr); d.rounded_rectangle((1150, 360, 2450, 1092), 60, outline=(255, 255, 255, 170), width=8)
    fr.alpha_composite(pill("REAL · DAY 0", (14, 14, 18, 220), size=56, dot=RED), (1200, 400))
    d.text((150, 470), "66", font=font('x', 520), fill=WHITE, anchor='lm')
    d.text((170, 860), "DAYS", font=font('x', 240), fill=WHITE, anchor='lm')
    fr.alpha_composite(pill("90 MIN / DAY", BLUE + (255,), size=96), (160, 1060))
    return fr

def v_c():   # 5-YEAR PLAN struck -> 1 RULE
    fr = ui.background('dark').copy(); d = ImageDraw.Draw(fr)
    f = font('x', 210); s = "5-YEAR PLAN"; d.text((170, 380), s, font=f, fill=(150, 150, 160), anchor='lm'); strike(d, 170, 380, f.getlength(s))
    d.text((170, 760), "1 RULE.", font=font('x', 330), fill=WHITE, anchor='lm')
    d.text((180, 1080), "66 days.", font=font('i', 190), fill=GREEN, anchor='lm')
    s2 = dee('hips', 'determined', 1100); fr.alpha_composite(s2, (2100 - s2.width // 2, 1410 - s2.height))
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    for n, fn in [('A', v_a), ('B', v_b), ('C', v_c)]:
        fn().convert('RGB').resize((1280, 720), Image.LANCZOS).save(f'{out}/ep0_thumb_{n}.jpg', quality=95)
    print('ok')
