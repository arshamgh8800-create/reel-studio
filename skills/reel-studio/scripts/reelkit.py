"""REELKIT - build a whole reel from ONE short YAML file (user, 8 Dec: fewer tokens, higher quality).

A reel = reels/<name>.yaml (voice text + block + args per scene). No per-reel Python any more.
Every block adds its own SFX for each motion, every scene gets edit FX (ken burns, punch zoom on the first key word,
whip on plain cuts), so "no motion without sound / no static shot" holds by default.

    python3 reelkit.py SPEC script                 # voice text for ElevenLabs (paste into creative_generate_speech)
    python3 reelkit.py SPEC timing words.json      # ElevenLabs word timings -> <name>_timing.json (auto-aligned)
    python3 reelkit.py SPEC timing --fake          # estimated timing (150 wpm) for a preview before paying for voice
    python3 reelkit.py SPEC stills [--work DIR]    # ONE contact sheet (2 frames per scene) -> DIR/<name>_sheet.png
    python3 reelkit.py SPEC render [--work DIR]    # scenes in parallel + audio + mix -> DIR/<name>.mp4 (+ final sheet)
    python3 reelkit.py SPEC scene N [--work DIR]   # re-render one scene, then `render --reuse` to only re-concat/mix

Times in a spec: a number = seconds into the scene; a word = when that word is said ("gold", "gold#2" = 2nd time,
"gold+0.3" = 0.3 s after). Block list + args: see BLOCKS below and references/reelkit.md.
"""
import sys, os, re, json, math, subprocess, functools, difflib, importlib.util
from multiprocessing import Pool
import numpy as np
import yaml
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ui, cast
from ui import W, H, FPS, Card, place, pill, font, k_in, ease, lerp, WHITE, INK, BLUE, RED, GREEN, ORANGE, YELLOW

COL = dict(blue=BLUE, red=RED, green=GREEN, orange=ORANGE, yellow=YELLOW, white=WHITE, ink=INK, purple=(150, 110, 255),
           gray=(128, 128, 136), gold=(255, 196, 0))
def col(c, default=BLUE):
    if c is None: return default
    if isinstance(c, (list, tuple)): return tuple(c)
    if c in cast.CAST: return cast.CAST[c]['col']
    return COL.get(c, default)

# ---------------- spec + time helpers ----------------
TAG = re.compile(r'\[[^\]]*\]')
def say_words(s): return TAG.sub(' ', s or '').split()
def norm(w): return re.sub(r'[^a-z0-9]', '', w.lower())

def T(sc, v, default=0.0):
    """Resolve a time: number, 'word', 'word#2', 'word+0.3', 'word-0.2', 'end', 'end-1'."""
    if v is None: return default
    if isinstance(v, (int, float)): return float(v)
    m = re.match(r'^([^#+\-]+)(?:#(\d+))?([+\-][\d.]+)?$', str(v).strip())
    if not m: raise ValueError(f'bad time {v!r} in scene {sc["i"]}')
    word, n, off = m.group(1).strip(), int(m.group(2) or 1), float(m.group(3) or 0)
    if word == 'end': return sc['dur'] + off
    hits = [t for w, t in sc['words'] if norm(w).startswith(norm(word))]
    if not hits:
        raise ValueError(f'scene {sc["i"]}: word {word!r} not in "{" ".join(w for w, _ in sc["words"])}"')
    return hits[min(n, len(hits)) - 1] + off

def ev(sc, t, kind):
    """Register a sound for a motion (collected once for the audio pass)."""
    if kind and sc.get('_collect') is not None and t is not None: sc['_collect'].append((float(t), kind))

def pop(fr, sc, layer, x, y, t, t0, sfx='pop', d=0.25, out=None):
    """Animated entry of a layer + its sound. out = time it blurs away."""
    ev(sc, t0, sfx)
    o = 0.0 if out is None else max(0.0, min(1.0, (t - out) / 0.25))
    place(fr, layer, x, y, k_in(t, t0, d), o)

def text_layer(s, size=64, kind='x', fill=WHITE, maxw=940, align='mm', hi=(), hi_col=YELLOW):
    """Multi-line text on a transparent layer; words in hi get hi_col."""
    f = font(kind, size); words = s.split(); lines, cur = [], ''
    for w in words:
        if cur and f.getlength(cur + ' ' + w) > maxw: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    lh = int(size * 1.18); im = Image.new('RGBA', (maxw + 40, lh * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        x = (im.size[0] - f.getlength(ln)) / 2; y = 15 + i * lh
        for w in ln.split():
            c = hi_col if norm(w) in {norm(h) for h in hi} else fill
            d.text((x + 3, y + 4), w, font=f, fill=(0, 0, 0, 90)); d.text((x, y), w, font=f, fill=c)
            x += f.getlength(w + ' ')
    return im

def bubble_layer(text, dark=False, size=40):
    f = font('x', size); tw = f.getlength(text); w, h = int(tw + 64), int(size * 2)
    c = Card(w, h, dark, radius=30); c.text(w / 2, h / 2, text, 'x', size, anchor='mm')
    d = c.d; m = Card.M; d.polygon([(m + w / 2 - 16, m + h - 2), (m + w / 2 + 16, m + h - 2), (m + w / 2, m + h + 22)],
                                    fill=ui.CARD_D if dark else ui.CARD_L)
    return c.im

def pose_at(sc, spec, key, t, default='idle'):
    """spec: 'run' | {mo: 'run'} | {mo: [[0,'run'],['quit','down']]}"""
    if spec is None: return default
    if isinstance(spec, str): return spec
    p = spec.get(key, default)
    if isinstance(p, str): return p
    cur = default
    for tt, ps in p:
        if t >= T(sc, tt): cur = ps
    return cur

def pose_events(sc, spec, key):
    if isinstance(spec, dict) and isinstance(spec.get(key), list):
        for tt, ps in spec[key]:
            ev(sc, T(sc, tt), {'down': 'thud', 'tired': 'thud', 'cheer': 'ding', 'run': 'whoosh'}.get(ps, 'pop'))

# ---------------- BLOCKS (fn(fr, t, sc, **args)) ----------------
def b_cast_row(fr, t, sc, who=('mo', 'dee', 'ob', 'lu'), y=1560, scale=6, poses=None, enter=None, labels=True,
               bubbles=(), focus=None, xs=None, **_):
    """Characters side by side. focus {who, at, scale} = that one grows (others stay)."""
    dark = sc['bg'] == 'dark'; n = len(who)
    xs = xs or [W * (i + 1) / (n + 1) for i in range(n)]
    for i, k in enumerate(who):
        t0 = T(sc, enter[i] if isinstance(enter, list) else enter, 0.05 + 0.12 * i)
        ev(sc, t0, 'pop'); pose_events(sc, poses, k)
        s = scale
        if focus and focus.get('who') == k:
            ft = T(sc, focus.get('at'), 0); ev(sc, ft, 'snap')
            s = scale + (focus.get('scale', scale + 3) - scale) * k_in(t, ft, 0.25)
        cast.draw(fr, k, xs[i], y, t, pose_at(sc, poses, k, t), scale=int(round(s)), k=k_in(t, t0, 0.25),
                  label=labels, dark=dark)
    for b in bubbles:
        i = list(who).index(b['who']); bt = T(sc, b.get('at'), 0.3)
        pop(fr, sc, bubble_layer(b['text'], not dark, b.get('size', 38)), xs[i], y - scale * 38 - 150, t, bt,
            out=T(sc, b['until']) if b.get('until') is not None else None)

def b_hero(fr, t, sc, who='dee', pose='idle', scale=11, y=1720, x=W / 2, bubble=None, bubble_at=None, card=False,
           card_at=0.1, **_):
    """One character big. card: cast intro card (name / role / trait) above."""
    dark = sc['bg'] == 'dark'; ev(sc, 0.05, 'pop'); pose_events(sc, {who: pose} if isinstance(pose, list) else None, who)
    cast.draw(fr, who, x, y, t, pose_at(sc, {who: pose} if isinstance(pose, list) else pose, who, t),
              scale=scale, k=k_in(t, 0.05, 0.3), dark=dark)
    if card: pop(fr, sc, cast.card(who, dark), W / 2, 760, t, T(sc, card_at))
    if bubble: pop(fr, sc, bubble_layer(bubble, not dark, 46), x, y - scale * 38 - 110, t, T(sc, bubble_at, 0.4))

def b_cards(fr, t, sc, items=(), y0=650, w=900, gap=36, **_):
    """Stacked text cards. item: {title, sub, at, color, who, strike(at), check(at)}"""
    dark = sc['bg'] == 'dark'; y = y0
    for it in items:
        h = 190 if it.get('sub') else 130
        c = Card(w, h, dark, radius=32); cc = col(it.get('color', it.get('who')))
        c.rect(0, 0, 18, h, fill=cc, r=9); tx = 50
        if it.get('who'):
            sp = cast.sprite(it['who'], 'idle', 3); c.paste(sp, 40, h - sp.size[1] - 8); tx = 40 + sp.size[0] + 26
        c.text(tx, 32 if it.get('sub') else h / 2 - 30, it['title'], 'x', 56)
        if it.get('sub'): c.text(tx, 110, it['sub'], 'r', 34, fill=ui.MUTED_D if dark else ui.MUTED_L)
        at = T(sc, it.get('at'), 0.1); pop(fr, sc, c.im, W / 2, y + h / 2, t, at)
        if it.get('strike') is not None:
            st = T(sc, it['strike']); ev(sc, st, 'thud'); k = k_in(t, st, 0.2)
            if k > 0: ImageDraw.Draw(fr).line([(W / 2 - w / 2 + 20, y + h / 2), (W / 2 - w / 2 + 20 + (w - 40) * k, y + h / 2)], fill=RED, width=12)
        if it.get('check') is not None:
            st = T(sc, it['check']); ev(sc, st, 'ding'); k = k_in(t, st, 0.2)
            if k > 0:
                cx = W / 2 + w / 2 - 70; r = 40 * k; d = ImageDraw.Draw(fr)
                d.ellipse([cx - r, y + h / 2 - r, cx + r, y + h / 2 + r], fill=GREEN)
                if k > 0.6: d.line([(cx - 18, y + h / 2), (cx - 4, y + h / 2 + 15), (cx + 20, y + h / 2 - 15)], fill=WHITE, width=8)
        y += h + gap

def b_counter(fr, t, sc, to=100, frm=0, start=0.2, end=None, label='', prefix='', suffix='', color=None, y=1050,
              size=230, decimals=0, label_at=None, **_):
    """Big number counting up (ticks while running, ding at the end)."""
    dark = sc['bg'] == 'dark'; t0 = T(sc, start); t1 = T(sc, end, t0 + 1.2)
    ev(sc, t0, 'tick'); ev(sc, t1, 'ding')
    v = frm + (to - frm) * ease((t - t0) / max(0.01, t1 - t0)) if t >= t0 else frm
    s = f"{prefix}{v:,.{decimals}f}{suffix}"
    ui.big_number(fr, s, W / 2, y, size, fill=col(color, WHITE if dark else INK), k=k_in(t, t0 - 0.1, 0.25))
    if label: pop(fr, sc, pill(label, dark, dot=col(color, BLUE), size=40), W / 2, y + size * 0.95, t, T(sc, label_at, t0))

def b_bars(fr, t, sc, items=(), y_base=1560, max_h=700, unit='', **_):
    """3D bars growing. item: {label, value, at, color|who}. Biggest value = max_h."""
    dark = sc['bg'] == 'dark'; n = len(items); bw = min(170, int(800 / n) - 40)
    mx = max(it['value'] for it in items) or 1; d = ImageDraw.Draw(fr)
    for i, it in enumerate(items):
        x = W / 2 - (n * (bw + 70) - 70) / 2 + i * (bw + 70) - 20
        at = T(sc, it.get('at'), 0.2 + 0.3 * i); ev(sc, at, 'pop'); k = k_in(t, at, 0.6)
        if k <= 0: continue
        h = max(6, it['value'] / mx * max_h * k); c = col(it.get('color', it.get('who')))
        ui.bar3d(d, x, y_base, bw, h, c)
        d.text((x + bw / 2, y_base - h - 70), f"{it['value'] * k:,.0f}{unit}", font=font('x', 54), fill=WHITE if dark else INK, anchor='mm')
        d.text((x + bw / 2, y_base + 50), it.get('label', ''), font=font('s', 36), fill=WHITE if dark else INK, anchor='mm')
        if it.get('who'): cast.draw(fr, it['who'], x + bw / 2, y_base - h - 110, t, it.get('pose', 'idle'), scale=4, dark=dark)

def b_list(fr, t, sc, title=None, items=(), y0=640, **_):
    """Numbered rules. item: {text, at} (or a plain string)."""
    dark = sc['bg'] == 'dark'; y = y0
    if title: pop(fr, sc, pill(title, dark, dot=BLUE, size=42), W / 2, y, t, 0.05); y += 150
    for i, it in enumerate(items):
        it = {'text': it} if isinstance(it, str) else it
        c = Card(900, 140, dark, radius=34); c.ellipse(30, 30, 110, 110, BLUE); c.text(70, 70, str(i + 1), 'x', 48, fill=WHITE, anchor='mm')
        c.text(140, 70, it['text'], 'b', 46, anchor='lm')
        pop(fr, sc, c.im, W / 2, y + 70, t, T(sc, it.get('at'), 0.3 + 0.5 * i)); y += 175

def b_versus(fr, t, sc, left=None, right=None, vs_at=0.3, **_):
    """Split screen: {who, title, color, pose, lines:[{text, at, good}]} each side, VS badge."""
    dark = sc['bg'] == 'dark'; d = ImageDraw.Draw(fr)
    for side, cfg in ((0, left or {}), (1, right or {})):
        cx = W * (0.25 + 0.5 * side); c = col(cfg.get('color', cfg.get('who')))
        at = T(sc, cfg.get('at'), 0.05 + 0.15 * side); ev(sc, at, 'whoosh'); k = k_in(t, at, 0.3)
        if k > 0:
            ov = Image.new('RGBA', (W // 2, H), c + (int(40 * k),)); fr.alpha_composite(ov, (side * W // 2, 0))
        pop(fr, sc, text_layer(cfg.get('title', ''), 60, fill=c, maxw=480), cx, 640, t, at)
        y = 760
        for ln in cfg.get('lines', []):
            ln = {'text': ln} if isinstance(ln, str) else ln
            mark = ('+ ' if ln.get('good', True) else '- ')
            pop(fr, sc, text_layer(mark + ln['text'], 40, kind='b', fill=WHITE if dark else INK, maxw=460), cx, y, t,
                T(sc, ln.get('at'), at + 0.4)); y += 110
        if cfg.get('who'):
            cast.draw(fr, cfg['who'], cx, 1700, t, pose_at(sc, cfg.get('pose'), cfg['who'], t), scale=cfg.get('scale', 8),
                      k=k, label=True, dark=dark, flip=bool(side))
    vt = T(sc, vs_at); ev(sc, vt, 'impact'); k = k_in(t, vt, 0.2)
    if k > 0:
        r = 85 * (0.6 + 0.4 * k); d.ellipse([W / 2 - r, 1250 - r, W / 2 + r, 1250 + r], fill=RED, outline=WHITE, width=6)
        d.text((W / 2, 1250), 'VS', font=font('x', int(70 * k) + 1), fill=WHITE, anchor='mm')

def phone_layer(t, feed, notif, text, scale=1.0, feed_t0=0.0):
    w, h = int(420 * scale), int(840 * scale)
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 28, 20 + w, 28 + h], int(60 * scale), fill=(0, 0, 0, 120))
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], int(60 * scale), fill=(30, 31, 36), outline=(70, 71, 80), width=5)
    scr = Image.new('RGBA', (w - 32, h - 32), (12, 12, 16, 255)); sd = ImageDraw.Draw(scr)
    if feed:
        off = max(0, t - feed_t0) * 900; cols = [(255, 90, 120), (90, 170, 255), (255, 200, 80), (140, 255, 170), (200, 120, 255)]
        ph = 300
        for j in range(-1, 6):
            idx = int(off // ph) + j; y = j * ph - (off % ph)
            sd.rounded_rectangle([18, y + 18, scr.size[0] - 18, y + ph - 18], 24, fill=cols[idx % 5])
            sd.ellipse([40, y + 40, 90, y + 90], fill=(255, 255, 255, 200))
    elif text:
        sd.text((scr.size[0] / 2, scr.size[1] * 0.3), text, font=font('x', int(80 * scale)), fill=WHITE, anchor='mm')
    m = Image.new('L', scr.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, scr.size[0], scr.size[1]], int(48 * scale), fill=255)
    im.paste(scr, (36, 36), m)
    d.rounded_rectangle([20 + w / 2 - 60 * scale, 48, 20 + w / 2 + 60 * scale, 48 + 28 * scale], 14, fill=(0, 0, 0))
    if notif:
        r = 64 * scale; cx, cy = 20 + w - 6, 34
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED); d.text((cx, cy), str(notif), font=font('b', int(46 * scale)), fill=WHITE, anchor='mm')
    return im

def b_phone(fr, t, sc, at=0.05, feed=None, notif=(), text='9:41', y=1150, scale=1.0, who=None, **_):
    """Phone: feed {start, end} = endless scroll (swipe sounds); notif [[at, count], ...] badge counts up."""
    t0 = T(sc, at); ev(sc, t0, 'pop'); n = 0
    for nt, cnt in notif:
        nt = T(sc, nt); ev(sc, nt, 'ding')
        if t >= nt: n = cnt
    on = False; fs = 0
    if feed:
        fs, fe = T(sc, feed.get('start'), 0.3), T(sc, feed.get('end'), sc['dur'])
        for k in range(int((fe - fs) / 0.5)): ev(sc, fs + k * 0.5, 'swipe')
        on = fs <= t <= fe
    pop(fr, sc, phone_layer(t, on, n, text, scale, fs), W / 2, y, t, t0, sfx=None)
    if who: cast.draw(fr, who, W / 2 + 330, 1760, t, 'idle', scale=6, dark=sc['bg'] == 'dark')

def b_grid(fr, t, sc, n=100, cols=10, fill_to=None, start=0.3, end=None, miss=(), color='green', label=None, y0=640,
           cell=None, **_):
    """Streak / calendar grid filling up; miss = cell numbers drawn as red X (thud)."""
    dark = sc['bg'] == 'dark'; fill_to = n if fill_to is None else fill_to; t0 = T(sc, start); t1 = T(sc, end, t0 + 2.0)
    ev(sc, t0, 'tick'); ev(sc, t1, 'ding'); rows = math.ceil(n / cols)
    cell = cell or min(80, int(900 / cols) - 8); gap = 8; gw = cols * (cell + gap) - gap; x0 = (W - gw) / 2
    done = int(fill_to * ease((t - t0) / max(0.01, t1 - t0))) if t >= t0 else 0
    d = ImageDraw.Draw(fr); c = col(color, GREEN); empty = (40, 41, 48) if dark else (222, 217, 204)
    for i in range(n):
        r, cc = divmod(i, cols); x = x0 + cc * (cell + gap); y = y0 + r * (cell + gap)
        isx = (i + 1) in miss and i < done
        d.rounded_rectangle([x, y, x + cell, y + cell], max(4, cell // 5), fill=RED if isx else (c if i < done else empty))
        if isx: d.line([(x + 10, y + 10), (x + cell - 10, y + cell - 10)], fill=WHITE, width=5); d.line([(x + cell - 10, y + 10), (x + 10, y + cell - 10)], fill=WHITE, width=5)
    for m in miss:
        if m <= fill_to: ev(sc, t0 + (t1 - t0) * (m / fill_to), 'thud')
    if label:
        txt = label.replace('{n}', str(done))
        ui.big_number(fr, txt, W / 2, y0 + rows * (cell + gap) + 120, 110, fill=WHITE if dark else INK, k=k_in(t, t0, 0.2))

def b_quote(fr, t, sc, lines=(), at=None, hi=(), size=84, y=1000, who=None, pose='idle', **_):
    """Big statement, one line pops per time in at (list)."""
    dark = sc['bg'] == 'dark'; n = len(lines); ats = at if isinstance(at, list) else [at] * n
    lh = size * 1.5 + 20; yy = y - (n - 1) * lh / 2
    for i, ln in enumerate(lines):
        pop(fr, sc, text_layer(ln, size, fill=WHITE if dark else INK, hi=hi), W / 2, yy + i * lh, t,
            T(sc, ats[i], 0.1 + 0.4 * i), sfx='snap')
    if who: cast.draw(fr, who, W / 2, 1780, t, pose, scale=6, dark=dark)

def b_race(fr, t, sc, track=None, y0=760, gap=250, finish=True, scale=5, **_):
    """Horizontal race. track {mo: [[time, progress 0-1, pose?], ...]} - progress eased between keys."""
    dark = sc['bg'] == 'dark'; d = ImageDraw.Draw(fr); xa, xb = 120, 940
    keys = list(track.keys())
    if finish:
        for r in range(0, len(keys) * gap, 30):
            for c2 in range(2):
                d.rectangle([xb + 20 + c2 * 15, y0 - 200 + r, xb + 35 + c2 * 15, y0 - 185 + r],
                            fill=(WHITE if (r // 30 + c2) % 2 else INK))
    for li, k in enumerate(keys):
        y = y0 + li * gap; kf = [(T(sc, a[0]), a[1], a[2] if len(a) > 2 else None) for a in track[k]]
        d.line([(xa - 40, y + 6), (xb + 50, y + 6)], fill=(60, 61, 70) if dark else (205, 200, 188), width=4)
        p, pose = kf[0][1], kf[0][2] or 'idle'; moving = False
        for j, (kt, kp, kpose) in enumerate(kf):
            if t >= kt: p, pose = kp, kpose or pose
            if j + 1 < len(kf) and kt <= t < kf[j + 1][0]:
                nt, np_, _ = kf[j + 1]; p = kp + (np_ - kp) * ((t - kt) / (nt - kt)); moving = np_ != kp
            if kpose: ev(sc, kt, {'down': 'thud', 'tired': 'thud', 'cheer': 'impact', 'run': 'whoosh'}.get(kpose, 'pop'))
        if kf[-1][1] >= 1: ev(sc, kf[-1][0], 'ding')
        cast.draw(fr, k, xa + (xb - xa) * p, y, t, 'run' if moving and pose in ('idle', 'run', 'walk') else pose,
                  scale=scale, label=True, dark=dark)

def b_progress(fr, t, sc, label='', frm=0, to=100, start=0.2, end=None, color='blue', y=1100, badge=None, **_):
    """Progress bar with % (badge = 'DAY 3 / 7' style pill above)."""
    dark = sc['bg'] == 'dark'; t0 = T(sc, start); t1 = T(sc, end, t0 + 1.5); ev(sc, t0, 'tick'); ev(sc, t1, 'ding')
    v = frm + (to - frm) * ease((t - t0) / max(0.01, t1 - t0)) if t >= t0 else frm
    c = Card(900, 260, dark); c.text(50, 40, label, 'b', 48); c.text(850, 40, f"{v:.0f}%", 'x', 52, fill=col(color), anchor='ra')
    c.rect(50, 150, 850, 200, fill=(40, 41, 48) if dark else (225, 220, 208), r=25)
    if v > 0: c.rect(50, 150, 50 + 800 * v / 100, 200, fill=col(color), r=25)
    pop(fr, sc, c.im, W / 2, y, t, t0 - 0.15)
    if badge: pop(fr, sc, pill(badge, dark, dot=col(color), size=44), W / 2, y - 260, t, 0.05)

def b_end(fr, t, sc, question='', options=('YES', 'NO'), at=0.1, follow_at=None, sub='discipline & habits', colors=None, **_):
    """Ending: question + answer buttons, then the REAL channel card with a cursor click on Follow."""
    dark = sc['bg'] == 'dark'; t0 = T(sc, at)
    if question: pop(fr, sc, text_layer(question, 74, fill=WHITE if dark else INK), W / 2, 760, t, t0, sfx='snap')
    n = len(options)
    for i, o in enumerate(options):
        bw = 380 if n == 2 else 260 if n == 3 else 220   # 4 options fit inside 1080
        c = Card(bw, 130, dark, radius=65); c.text(bw / 2, 65, o, 'x', 56 if n < 4 else 50, anchor='mm',
                                                  fill=col(colors[i]) if colors else [GREEN, RED, BLUE, ORANGE][i % 4])
        pop(fr, sc, c.im, W / 2 + (i - (n - 1) / 2) * (bw + 40), 1000, t, t0 + 0.3 + 0.15 * i)
    if follow_at is not None:
        ft = T(sc, follow_at); ev(sc, ft, 'whoosh'); ev(sc, ft + 0.9, 'click')
        pop(fr, sc, ui.channel_card(sub, following=t > ft + 0.9, dark=dark), W / 2, 1420, t, ft, sfx=None)
        if t > ft + 0.2:
            k = ease((t - ft - 0.2) / 0.6); ui.cursor(fr, int(lerp((900, 1800), (540, 1530), k)[0]), int(lerp((900, 1800), (540, 1530), k)[1]),
                                                      click=max(0, min(1, (t - ft - 0.9) / 0.3)))

@functools.lru_cache(4)
def _img(path, w, h):
    im = Image.open(path).convert('RGBA'); s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def _clip_frames(path, start, dur, w, h):
    key = re.sub(r'[^a-zA-Z0-9]', '_', f'{os.path.basename(path)}_{start}_{dur}_{w}x{h}')
    cdir = os.path.join(WORK, 'clipcache', key)
    if not os.path.isdir(cdir):
        os.makedirs(cdir + '.tmp', exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(start), '-i', path, '-t', str(dur), '-an', '-vf',
                        f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}', '-q:v', '3',
                        os.path.join(cdir + '.tmp', '%05d.jpg')], check=True)
        os.replace(cdir + '.tmp', cdir)
    return cdir, sorted(os.listdir(cdir))

def b_footage(fr, t, sc, path=None, start=0, dim=0.35, card=False, y=1150, speed=1.0, **_):
    """User's own footage / photo (path relative to the spec or absolute). Full screen (dimmed for the caption) or in a card."""
    p = path if os.path.isabs(path) else os.path.join(SPEC_DIR, path)
    w, h = (880, 1100) if card else (W, H)
    if p.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')): im = _img(p, w, h)
    else:
        cdir, files = _clip_frames(p, start, sc['dur'] * speed + 0.5, w, h)
        im = Image.open(os.path.join(cdir, files[min(len(files) - 1, int(t * speed * FPS))])).convert('RGBA')
    if card:
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 40, fill=255); im = im.copy(); im.putalpha(m)
        pop(fr, sc, im, W / 2, y, t, 0.02, sfx='whoosh')
    else:
        fr.alpha_composite(im)
        if dim: fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * dim))))

def b_curve(fr, t, sc, label='', days=80, tau=22.0, start=0.1, end=None, marks=(), color='blue', y=1080, note='', **_):
    """Habit-strength curve 1-exp(-day/tau) drawn left to right (shape only, no fake numbers).
    marks: [{day, text, at, color}] = dot + label on the curve, popping in at `at`."""
    dark = sc['bg'] == 'dark'; t0 = T(sc, start); t1 = T(sc, end, t0 + 1.6); ev(sc, t0, 'whoosh')
    cw, ch = 940, 700; c = Card(cw, ch, dark); fg = WHITE if dark else INK; grid = (60, 61, 70) if dark else (215, 210, 198)
    x0, y0, x1, y1 = 90, ch - 110, cw - 50, 120
    c.line([(x0, y1 - 20), (x0, y0), (x1, y0)], fill=grid, width=5)
    c.text(50, 40, label, 'b', 44, fill=fg)
    c.text(x1, y0 + 30, f"DAY {days}", 'b', 32, fill=fg, anchor='ra'); c.text(x0, y0 + 30, "DAY 1", 'b', 32, fill=fg)
    if note: c.text(cw / 2, ch - 40, note, 'm', 28, fill=(150, 150, 160), anchor='mm')
    P = lambda d: (x0 + (x1 - x0) * d / days, y0 - (y0 - y1) * (1 - math.exp(-d / tau)))
    k = ease((t - t0) / max(0.01, t1 - t0)) if t >= t0 else 0
    if k > 0:
        pts = [P(days * k * i / 60) for i in range(61)]; c.line(pts, fill=col(color), width=12)
    for m in marks:
        ta = T(sc, m.get('at', 0))
        if t >= ta:
            if abs(t - ta) < 1 / FPS: pass
            px, py = P(m['day']); mc = col(m.get('color'), col(color))
            r = 18 * min(1, (t - ta) / 0.2 + 0.2); c.ellipse(px - r, py - r, px + r, py + r, fill=mc, outline=WHITE, width=4)
            c.text(px, py - 40 if py > y1 + 80 else py + 50, m.get('text', ''), 'x', 40, fill=mc, anchor='mm')
    for m in marks: ev(sc, T(sc, m.get('at', 0)), 'pop')
    pop(fr, sc, c.im, W / 2, y, t, t0 - 0.2)

def b_custom(fr, t, sc, fn=None, **args):
    """One-off scene: def <fn>(fr, t, sc, **args) in <spec name>_custom.py next to the spec (use ev() for sounds)."""
    getattr(CUSTOM, fn)(fr, t, sc, **args)

BLOCKS = {k[2:]: v for k, v in globals().items() if k.startswith('b_')}

# ---------------- scenes / frames ----------------
FX_SFX = {'punch': 'snap', 'hold': 'whoosh', 'shake': 'impact', 'glitch': 'glitch', 'flash': 'impact', 'whip': 'whip'}
SPEC = None; SPEC_DIR = '.'; WORK = '.'; CUSTOM = None; NAME = 'reel'

def load(path):
    global SPEC, SPEC_DIR, CUSTOM, NAME
    SPEC = yaml.safe_load(open(path)); SPEC_DIR = os.path.dirname(os.path.abspath(path))
    NAME = SPEC.get('name') or os.path.splitext(os.path.basename(path))[0]
    cp = os.path.join(SPEC_DIR, f'{NAME}_custom.py')
    if os.path.exists(cp):
        s = importlib.util.spec_from_file_location('custom', cp); CUSTOM = importlib.util.module_from_spec(s)
        s.loader.exec_module(CUSTOM); CUSTOM.__dict__.update({k: v for k, v in globals().items() if not k.startswith('__')})

def timing_path(): return os.path.join(SPEC_DIR, SPEC.get('timing', f'{NAME}_timing.json'))

SPEED_DEFAULT = 1.08   # user, 9 Dec: narration a bit faster, whole video in proportion (atempo, pitch kept)
def speed(): return float(SPEC.get('speed', SPEED_DEFAULT))

def scenes():
    tm = json.load(open(timing_path())); sp = speed()
    if sp != 1:   # voice is sped up with atempo -> every time scales by 1/sp; the end card keeps its length
        tail = 3.0; last = tm['total'] - tail
        tm = dict(tm, starts=[round(x / sp, 3) for x in tm['starts']], total=round(last / sp + tail, 3),
                  words=[[[w, round(t / sp, 3)] for w, t in sc] for sc in tm['words']])
    st, total = tm['starts'], tm['total']; out = []
    S = SPEC['scenes']
    for i, s in enumerate(S):
        e = st[i + 1] if i + 1 < len(st) else total
        bg = s.get('bg', 'dark'); prev = S[i - 1].get('bg', 'dark') if i else None
        out.append(dict(i=i, spec=s, bg=bg, keys={norm(k) for k in s.get('keys', [])}, start=st[i], dur=e - st[i],
                        words=tm['words'][i], section=(i == 0 or prev != bg or s.get('section', False))))
    return out, total, tm

def fx_list(sc):
    s = sc['spec']; fx = [list(f) if isinstance(f, (list, tuple)) else [f] for f in s.get('fx', [])]
    if SPEC.get('auto_punch', True) and s.get('auto_punch', True) and sc['keys'] and not any(f[0] == 'punch' for f in fx):
        hits = [w for w, _ in sc['words'] if norm(w) in sc['keys']]
        if hits: fx.append(['punch', norm(hits[0]), {'amt': 0.06}])
    if SPEC.get('auto_whip', True) and not sc['section'] and sc['i'] and s.get('cut', 'whip') == 'whip' and not any(f[0] == 'whip' for f in fx):
        fx.append(['whip', 0, {'direction': 1 if sc['i'] % 2 else -1}])
    return fx

def apply_fx(fr, t, sc):
    for f in fx_list(sc):
        kind = f[0]; tt = T(sc, f[1] if len(f) > 1 and not isinstance(f[1], dict) else 0)
        o = next((x for x in f if isinstance(x, dict)), {})
        if kind == 'punch': fr = ui.punch_zoom(fr, t, tt, **o)
        elif kind == 'hold': fr = ui.hold_zoom(fr, t, tt, **o)
        elif kind == 'shake': fr = ui.shake(fr, t, tt, **o)
        elif kind == 'glitch': fr = ui.glitch(fr, t, tt, **o)
        elif kind == 'flash': fr = ui.flash(fr, t, tt, **o)
        elif kind == 'whip': fr = ui.whip(fr, t, **o)
        elif kind == 'vignette': fr = ui.vignette(fr, **o)
    if sc['spec'].get('kb', SPEC.get('kb', True)):
        fr = ui.ken_burns(fr, t, sc['dur'], 1.0, 1.0 + float(sc['spec'].get('kb_amt', 0.035)))
    return fr

def draw_content(fr, t, sc):
    s = sc['spec']; blocks = s.get('blocks') or [{'block': s['block'], **(s.get('args') or {})}]
    for b in blocks:
        b = dict(b); name = b.pop('block'); BLOCKS[name](fr, t, sc, **b)
    if s.get('pill'): pop(fr, sc, pill(s['pill'], sc['bg'] == 'dark', dot=col(s.get('pill_color')), size=40), W / 2, s.get('pill_y', 560), t, 0.05)
    if sc['i'] == 0 and SPEC.get('series'):
        pop(fr, sc, pill(SPEC['series'], sc['bg'] == 'dark', dot=BLUE, size=36), W / 2, 150, t, 0.05, sfx=None)

def frame(sc, t):
    fr = ui.background(sc['bg']).copy()
    draw_content(fr, t, sc)
    fr = apply_fx(fr, t, sc)
    ui.caption(fr, t, sc['words'], sc['keys'], sc['bg'] == 'dark')
    if sc['section'] and sc['i']: fr = ui.section_flash(fr, t)
    return fr.convert('RGB')

def sfx_of(sc):
    sc = dict(sc); sc['_collect'] = []
    draw_content(ui.background(sc['bg']).copy(), 0.0, sc)
    for f in fx_list(sc):
        if f[0] in FX_SFX: sc['_collect'].append((T(sc, f[1] if len(f) > 1 and not isinstance(f[1], dict) else 0), FX_SFX[f[0]]))
    for a, kind in sc['spec'].get('sfx', []): sc['_collect'].append((T(sc, a), kind))
    for kind in sc['spec'].get('no_sfx', []): sc['_collect'] = [e for e in sc['_collect'] if e[1] != kind]
    seen, out = set(), []
    for tt, k in sorted(sc['_collect']):
        if k and (round(tt, 2), k) not in seen: seen.add((round(tt, 2), k)); out.append((tt, k))
    return out

# ---------------- commands ----------------
def render_scene(i):
    S, total, tm = scenes(); sc = S[i]; out = os.path.join(WORK, f'{NAME}_s{i:02d}.mp4'); tmp = out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    nf = int(round((sc['start'] + sc['dur']) * FPS)) - int(round(sc['start'] * FPS))
    for f in range(nf): p.stdin.write(frame(sc, f / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit(f'scene {i} failed')
    os.replace(tmp, out); return out

def sheet(imgs, out, cols=8, tw=270):
    th = int(tw * H / W); rows = math.ceil(len(imgs) / cols); sh = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    for k, (im, lab) in enumerate(imgs):
        x, y = (k % cols) * tw, (k // cols) * th; sh.paste(im.resize((tw, th)), (x, y))
        ImageDraw.Draw(sh).text((x + 6, y + 4), lab, font=font('b', 22), fill=(255, 60, 60))
    sh.save(out); return out

def cmd_script():
    pre = SPEC.get('voice_prompt', '[confident, conversational]')
    print(pre + ' ' + ' '.join(s['say'].strip() for s in SPEC['scenes']))

def cmd_timing(arg):
    says = [say_words(s['say']) for s in SPEC['scenes']]; flat = [w for s in says for w in s]
    if arg == '--fake':
        t, times = 0.3, []
        for w in flat: times.append(t); t += 0.4 + (0.25 if w.endswith(('.', '?', '!')) else 0)
    else:
        raw = json.load(open(arg)); raw = raw.get('words', raw) if isinstance(raw, dict) else raw
        got = []
        for r in raw:
            w, s = (r[0], r[1]) if isinstance(r, (list, tuple)) else (r.get('word', r.get('text')), r.get('start', r.get('start_time')))
            if w and norm(TAG.sub('', w)): got.append((w, float(s)))
        a, b = [norm(w) for w in flat], [norm(w) for w, _ in got]; times = [None] * len(flat)
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for k in range(blk.size): times[blk.a + k] = got[blk.b + k][1]
        miss = [flat[k] for k, v in enumerate(times) if v is None]
        for k in range(len(times)):   # interpolate words the aligner could not match (e.g. "100" said "a hundred")
            if times[k] is None:
                lo = next((times[j] for j in range(k - 1, -1, -1) if times[j] is not None), 0.0)
                hi = next((times[j] for j in range(k + 1, len(times)) if times[j] is not None), lo + 0.8)
                times[k] = (lo + hi) / 2
        if miss: print('interpolated:', miss)
    starts, words, k = [], [], 0
    for i, s in enumerate(says):
        st = 0.0 if i == 0 else max(0.0, times[k] - 0.12); starts.append(round(st, 3))
        words.append([[w, round(times[k + j] - st, 3)] for j, w in enumerate(s)]); k += len(s)
    total = round(times[-1] + 0.6 + float(SPEC.get('tail', 2.4)), 2)
    json.dump({'starts': starts, 'total': total, 'words': words}, open(timing_path(), 'w'))
    print(f'{timing_path()}: {len(starts)} scenes, {total} s')

def cmd_stills():
    S, total, _ = scenes(); imgs = []
    for sc in S:
        for tt in (min(0.6, sc['dur'] * 0.3), sc['dur'] * 0.8): imgs.append((frame(sc, tt), f"{sc['i']} @{tt:.1f}"))
    print(sheet(imgs, os.path.join(WORK, f'{NAME}_sheet.png')))

def cmd_render(reuse=False):
    S, total, tm = scenes()
    todo = [sc['i'] for sc in S if not (reuse and os.path.exists(os.path.join(WORK, f'{NAME}_s{sc["i"]:02d}.mp4')))]
    with Pool(max(1, os.cpu_count() or 2)) as pool: pool.map(render_scene, todo)
    lst = os.path.join(WORK, f'{NAME}_list.txt')
    open(lst, 'w').write(''.join(f"file '{NAME}_s{sc['i']:02d}.mp4'\n" for sc in S))
    vid = os.path.join(WORK, f'{NAME}_video.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid], check=True)
    bg = os.path.join(WORK, f'{NAME}_bg.wav'); sfx = {sc['i']: sfx_of(sc) for sc in S}
    sections = {sc['i'] for sc in S if sc['section']}
    bf = SPEC.get('bright_from', int(len(S) * 0.7)); ui.build_audio(total, tm['starts'], sections, sfx, bg, bright_from=tm['starts'][bf],
                                                                     cut_fx=not SPEC.get('auto_whip', True))
    voice = SPEC.get('voice'); vp = os.path.join(SPEC_DIR, voice) if voice and not os.path.isabs(voice) else voice
    if not vp or not os.path.exists(vp):   # preview without a voice yet
        vp = os.path.join(WORK, 'silence.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(total), vp], check=True)
    elif speed() != 1:
        fast = os.path.join(WORK, f'{NAME}_voice_x{speed():g}.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vp, '-filter:a', f'atempo={speed()}', '-b:a', '192k', fast], check=True)
        vp = fast
    out = os.path.join(WORK, f'{NAME}.mp4')
    subprocess.run(['bash', os.path.join(HERE, 'mix.sh'), vid, vp, bg, out, str(total)], check=True, cwd=WORK)
    print(out, f'{total} s, {len(S)} scenes, sfx events: {sum(len(v) for v in sfx.values())}')
    if total < 65: print(f'WARNING: {total} s < 65 s minimum (user rule 9 Dec) - add a real beat, never padding')

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--work' in args:
        k = args.index('--work'); WORK = os.path.abspath(args[k + 1]); del args[k:k + 2]
    os.makedirs(WORK, exist_ok=True)
    load(args[0]); cmd = args[1]
    if cmd == 'script': cmd_script()
    elif cmd == 'timing': cmd_timing(args[2])
    elif cmd == 'stills': cmd_stills()
    elif cmd == 'scene': render_scene(int(args[2]))
    elif cmd == 'render': cmd_render(reuse='--reuse' in args)
    elif cmd == 'sfx':
        for sc in scenes()[0]: print(sc['i'], sfx_of(sc))
    else: print(__doc__)
