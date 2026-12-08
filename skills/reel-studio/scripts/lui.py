"""Long-video (16:9, 2560x1440) layer on top of ui.py. Import this BEFORE drawing anything:
it switches ui to landscape size so background(), caption(), big_number() etc. use 2560x1440.
Same palette, cards, mascot, caption box as the reels; fonts ~x1.33; calmer motion."""
import math
from PIL import Image, ImageDraw
import ui

ui.W, ui.H = 2560, 1440
W, H, FPS = ui.W, ui.H, 30
S = 1.33  # font scale vs reels

def caption_small(fr, t, words, show, keys, dark, y=190):
    """Long-video captions: only the key words / short phrase of the sentence (words in `show`), small, top third."""
    idx = [i for i, (w, _) in enumerate(words) if w.lower().rstrip('.,:?!;') in show]
    if not idx: return
    out = []
    for n, i in enumerate(idx):
        w, wt = words[i]
        # a phrase ends at a sentence end or where the next shown word is not the next spoken word
        end = w.endswith(('.', '?', '!', ',')) or n + 1 == len(idx) or idx[n + 1] != i + 1
        out.append((w.rstrip('.,:?!;') + ('.' if end else ''), wt))
    ui.caption(fr, t, out, keys, dark, y=y, size=58)

def ken_burns(fr, t, dur, z0=1.0, z1=1.04):
    """Slow zoom of the whole frame (eyes-friendly)."""
    z = z0 + (z1 - z0) * min(1, max(0, t / max(dur, 0.1)))
    if z <= 1.001: return fr
    w, h = int(W / z), int(H / z)
    x0, y0 = (W - w) // 2, (H - h) // 2
    return fr.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BILINEAR)

def chapter_card(fr, t, num, title, of, dark=False):
    """Chapter opener: small label, big italic serif title in the blue selection box, chapter progress dots."""
    k = ui.k_in(t, 0.05, 0.5)
    c = ui.Card(1400, 560, dark, radius=48)
    mut = ui.MUTED_D if dark else ui.MUTED_L
    c.text(700, 90, f"CHAPTER {num}", 's', 44, fill=mut, anchor='mm')
    f = ui.font('i', 190); tw = f.getlength(title)
    x0 = 700 - tw / 2
    kk = ui.k_in(t, 0.5, 0.4)
    if kk > 0:
        c.rect(x0 - 30, 170, x0 - 30 + (tw + 60) * kk, 390, ui.lerp(ui.CARD_D if dark else ui.CARD_L, ui.BLUE, 0.27), outline=ui.BLUE, width=5)
        if kk >= 1:
            for hx, hy in [(x0 - 30, 170), (x0 + tw + 30, 170), (x0 - 30, 390), (x0 + tw + 30, 390)]:
                c.rect(hx - 11, hy - 11, hx + 11, hy + 11, ui.WHITE, outline=ui.BLUE, width=4)
    c.text(700, 280, title, 'i', 190, anchor='mm')
    for i in range(of):
        x = 700 - (of - 1) * 45 + i * 90
        col = ui.BLUE if i == num - 1 else ((50, 51, 58) if dark else (225, 220, 208))
        c.ellipse(x - 14, 470, x + 14, 498, col)
    ui.place(fr, c.im, W / 2, H / 2 + 40, k)
