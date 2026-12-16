"""Channel branding (req 41, user 16 Dec): logo / banner / watermark with the approved CAP Dee (STYLE E).
    python3 channel_brand.py OUT_DIR
LOGO = his own file `media/channel/logo.png` (user 16 Dec, final; also round in `assets/profile.png`) - this script never writes it.
Writes logo drafts (800x800), banner.png (2560x1440), banner_preview.jpg (safe areas), watermark.png (300x300).
All code, 0 credits."""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cast5
cast5.LEG_FILL = 'skin'

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
FD = '/usr/share/fonts/opentype/inter/'
def F(w, s): return ImageFont.truetype(FD + f'Inter-{w}.otf', s)
BLUE, PINK, RED, DARK = (86, 132, 255), (255, 105, 180), (230, 40, 40), (16, 16, 20)


def shadow_fig(w, h, seed=3):
    """the SHADOW: tall black smoky figure, red glow, red slit eyes (RGBA)"""
    m = np.zeros((h, w), np.uint8); cx = w // 2
    hr = int(w * 0.15); hy = int(h * 0.2); cv2.circle(m, (cx, hy), hr, 255, -1, cv2.LINE_AA)
    sh_y = int(h * 0.36)                                                        # shoulders -> tapering smoky body
    body = np.array([[cx - w * 0.36, sh_y + h * 0.05], [cx - w * 0.2, sh_y - h * 0.02], [cx + w * 0.2, sh_y - h * 0.02], [cx + w * 0.36, sh_y + h * 0.05],
                     [cx + w * 0.3, h * 0.7], [cx + w * 0.16, h * 0.97], [cx - w * 0.16, h * 0.97], [cx - w * 0.3, h * 0.7]], np.int32)
    cv2.fillPoly(m, [body], 255, cv2.LINE_AA); cv2.rectangle(m, (cx - int(hr * 0.5), hy), (cx + int(hr * 0.5), sh_y), 255, -1)
    near = cv2.GaussianBlur(m, (0, 0), 10).astype(np.float32) / 255
    nz = cv2.resize(np.random.default_rng(seed).normal(0, 1, (h // 40, w // 40)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 40 * (near > 0.05)
    mk = ((cv2.GaussianBlur(m, (0, 0), 8).astype(np.float32) + nz) > 128).astype(np.float32)
    glow = cv2.GaussianBlur(mk, (0, 0), w * 0.06)
    rgb = np.zeros((h, w, 3), np.float32); rgb[:] = np.array([210, 25, 25])
    a = np.clip(glow * 0.9, 0, 1); body = cv2.GaussianBlur(mk, (0, 0), 1.5)
    rgb = rgb * (1 - body[..., None]) + np.array([6, 5, 8]) * body[..., None]; a = np.maximum(a, body)
    ey = np.zeros((h, w), np.float32)
    for sx in (-1, 1): cv2.ellipse(ey, (int(cx + sx * hr * 0.4), hy + 4), (int(hr * 0.28), max(2, int(hr * 0.08))), -12 * sx, 0, 360, 1, -1, cv2.LINE_AA)
    eg = cv2.GaussianBlur(ey, (0, 0), hr * 0.12)
    rgb = np.minimum(255, rgb + eg[..., None] * np.array([255, 40, 40]) * 1.5); rgb = rgb * (1 - ey[..., None]) + np.array([255, 90, 80]) * ey[..., None]
    a = a * np.clip((h * 0.98 - np.arange(h)[:, None]) / (h * 0.28), 0, 1)        # body dissolves into smoke at the bottom
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8), 'RGBA')


def crop_alpha(im):
    return im.crop(im.getbbox())


def logo(bg, mood, ring=None, name='logo'):
    S = 800; im = Image.new('RGBA', (S, S), bg + (255,)); d = ImageDraw.Draw(im)
    if ring: d.ellipse([26, 26, S - 26, S - 26], outline=ring, width=22)
    h = crop_alpha(cast5.head('dee', mood, r=230))
    h = h.resize((int(h.width * 600 / h.height), 600), Image.LANCZOS) if h.height > 600 else h
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); a = h.split()[3]
    sh.paste((0, 0, 0, 110), ((S - h.width) // 2 + 10, (S - h.height) // 2 + 34), a)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    im.alpha_composite(h, ((S - h.width) // 2, (S - h.height) // 2 + 20))
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0)); m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse([0, 0, S, S], fill=255)
    out.paste(im, (0, 0), m); im.convert('RGB').save(f'{OUT}/{name}.png'); return out


def logo_duo():
    """C: Dee + his shadow behind him (the series in one picture)"""
    S = 800; im = Image.new('RGBA', (S, S), (22, 22, 28, 255))
    g = np.zeros((S, S), np.float32); cv2.circle(g, (S // 2, S // 2), 330, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 90)
    im.alpha_composite(Image.fromarray((np.dstack([np.full((S, S), 120), np.full((S, S), 14), np.full((S, S), 20), g * 160])).astype(np.uint8), 'RGBA'))
    sf = shadow_fig(480, 620); im.alpha_composite(sf, (S // 2 - 240 + 120, 60))      # FINAL logo (user 16 Dec picked C): Dee bigger so he reads at 40 px
    h = crop_alpha(cast5.head('dee', 'determined', r=185)); im.alpha_composite(h, (S // 2 - h.width // 2 - 60, S - h.height - 105))
    d = ImageDraw.Draw(im); d.ellipse([20, 20, S - 20, S - 20], outline=RED, width=16)
    im.convert('RGB').save(f'{OUT}/logo_c_draft.png')   # 16 Dec: the REAL logo is HIS file media/channel/logo.png - never overwrite it


def banner():
    W, H = 2560, 1440; SX0, SX1, SY0, SY1 = 507, 2053, 508, 931     # safe area 1546 x 423 (all devices)
    yy, xx = np.mgrid[0:H, 0:W]
    g = np.clip(1 - np.hypot((xx - 1280) / 1500, (yy - 720) / 700), 0, 1)
    bg = np.dstack([14 + 16 * g, 14 + 16 * g, 18 + 20 * g]).astype(np.float32)
    rg = np.clip(1 - np.hypot((xx - 1910) / 420, (yy - 720) / 380), 0, 1) ** 2          # red glow behind the shadow
    bg += rg[..., None] * np.array([110, 8, 14])
    pg = np.clip(1 - np.hypot((xx - 640) / 300, (yy - 760) / 260), 0, 1) ** 2           # pink phone glow behind Dee
    bg += pg[..., None] * np.array([70, 25, 50])
    bg += np.random.default_rng(1).normal(0, 3.5, (H, W, 1))
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
    # the shadow (right), Dee walking forward (left) -> he walks away from it
    sf = shadow_fig(420, 520); im.alpha_composite(sf, (1700, SY1 - 520 + 10))
    dee = crop_alpha(cast5.figure('dee', 'walk', 'determined')); dee = dee.resize((int(dee.width * 400 / dee.height), 400), Image.LANCZOS)
    im.alpha_composite(dee, (540, SY1 - 400 - 14))
    d = ImageDraw.Draw(im); cx = 1280
    d.text((cx, 600), 'DAY 1 / 66', font=F('SemiBold', 34), fill=(170, 170, 178), anchor='mm')
    d.text((cx, 690), 'REBUILDING MYSELF', font=F('Black', 92), fill=(245, 245, 245), anchor='mm')
    d.text((cx, 782), 'IN 66 DAYS', font=F('Black', 92), fill=PINK, anchor='mm')
    d.text((cx, 872), 'New episodes  ·  Thu & Sun', font=F('Medium', 34), fill=(190, 190, 198), anchor='mm')
    im.convert('RGB').save(f'{OUT}/banner.png', optimize=True)
    pv = im.convert('RGB').copy(); pd = ImageDraw.Draw(pv)
    pd.rectangle([0, 509, W, 931], outline=(0, 200, 255), width=4)          # desktop max visible
    pd.rectangle([SX0, SY0, SX1, SY1], outline=(255, 220, 0), width=4)      # safe on every device
    pv.resize((1280, 720), Image.LANCZOS).save(f'{OUT}/banner_preview.jpg', quality=90)


def watermark():
    """user 16 Dec: NO background - just Dee's head, transparent PNG, nothing else"""
    h = crop_alpha(cast5.head('dee', 'determined', r=300)); S = 600
    k = 540 / max(h.size); h = h.resize((int(h.width * k), int(h.height * k)), Image.LANCZOS)
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); pos = ((S - h.width) // 2, (S - h.height) // 2)
    a = Image.new('L', (S, S), 0); a.paste(h.split()[3], pos)
    halo = a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5))
    im.alpha_composite(h, pos)                                                  # user 16 Dec: ONLY the character, no halo
    im.resize((300, 300), Image.LANCZOS).save(f'{OUT}/watermark.png')


if __name__ == '__main__':
    logo(BLUE, 'determined', name='logo_a')              # A: head on his shirt blue
    logo(PINK, 'smirk', ring=None, name='logo_b')        # B: head on the pink accent
    logo_duo()                                           # C: Dee + the shadow
    banner(); watermark()
    print('done', sorted(os.listdir(OUT)))
