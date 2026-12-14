"""REELKIT - build a whole reel from ONE short YAML file (user, 8 Dec: fewer tokens, higher quality).

A reel = reels/<name>.yaml (voice text + block + args per scene). No per-reel Python any more.
Every block adds its own SFX for each motion, every scene gets edit FX (ken burns, punch zoom on the first key word,
whip on plain cuts), so "no motion without sound / no static shot" holds by default.

    python3 reelkit.py SPEC script                 # voice text for ElevenLabs (paste into creative_generate_speech)
    python3 reelkit.py SPEC timing words.json      # ElevenLabs word timings -> <name>_timing.json (auto-aligned)
    python3 reelkit.py SPEC timing --fake          # estimated timing (150 wpm) for a preview before paying for voice
    python3 reelkit.py SPEC stills [--work DIR]    # ONE contact sheet (2 frames per scene) -> DIR/<name>_sheet.png
    python3 reelkit.py SPEC render [--work DIR]    # scenes in parallel + audio + mix -> DIR/<name>.mp4 (+ final sheet)
    python3 reelkit.py SPEC render --cast pixel     # A/B test: same reel with the other cast look -> <name>_pixel.mp4
    python3 reelkit.py SPEC scene N [--work DIR]   # re-render one scene, then `render --reuse` to only re-concat/mix

Times in a spec: a number = seconds into the scene; a word = when that word is said ("gold", "gold#2" = 2nd time,
"gold+0.3" = 0.3 s after). Block list + args: see BLOCKS below and references/reelkit.md.
"""
import sys, os, re, json, math, subprocess, functools, difflib, importlib.util
from multiprocessing import Pool
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter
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

def tr(s):
    """Translate a fixed UI label with the spec's `tr` map (Persian versions)."""
    return (SPEC.get('tr') or {}).get(s, s) if SPEC else s

def text_layer(s, size=64, kind='x', fill=WHITE, maxw=940, align='mm', hi=(), hi_col=YELLOW):
    """Multi-line text on a transparent layer; words in hi get hi_col. Persian = right-to-left lines (raqm)."""
    if ui.is_fa(s):
        f = ui.fa_font(kind, size); L = lambda x: f.getlength(x, **ui.RTL); lines, cur = [], ''
        for w in s.split():
            if cur and L(cur + ' ' + w) > maxw: lines.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        lines.append(cur); lh = int(size * 1.55)
        im = Image.new('RGBA', (maxw + 40, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            x = (im.size[0] - L(ln)) / 2; y = 10 + i * lh
            d.text((x + 3, y + 4), ln, font=f, fill=(0, 0, 0, 90), **ui.RTL); d.text((x, y), ln, font=f, fill=fill, **ui.RTL)
        return im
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

def b_bars(fr, t, sc, items=(), y_base=1560, max_h=700, unit='', values=True, **_):
    """3D bars growing. item: {label, value, at, color|who}. Biggest value = max_h. values=false = shape only (no fake numbers)."""
    dark = sc['bg'] == 'dark'; n = len(items); bw = min(170, int(800 / n) - 40)
    mx = max(it['value'] for it in items) or 1; d = ImageDraw.Draw(fr)
    for i, it in enumerate(items):
        x = W / 2 - (n * (bw + 70) - 70) / 2 + i * (bw + 70) - 20
        at = T(sc, it.get('at'), 0.2 + 0.3 * i); ev(sc, at, 'pop'); k = k_in(t, at, 0.6)
        if k <= 0: continue
        h = max(6, it['value'] / mx * max_h * k); c = col(it.get('color', it.get('who')))
        ui.bar3d(d, x, y_base, bw, h, c)
        if values: d.text((x + bw / 2, y_base - h - 70), f"{it['value'] * k:,.0f}{unit}", font=font('x', 54), fill=WHITE if dark else INK, anchor='mm')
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

def b_end(fr, t, sc, question='', options=('YES', 'NO'), at=0.1, follow_at=None, sub='discipline & habits', colors=None,
          bw=None, fsize=None, **_):
    """Ending: question + answer buttons, then the REAL channel card with a cursor click on Follow."""
    dark = sc['bg'] == 'dark'; t0 = T(sc, at)
    if question: pop(fr, sc, text_layer(question, 74, fill=WHITE if dark else INK), W / 2, 760, t, t0, sfx='snap')
    n = len(options)
    for i, o in enumerate(options):
        bw_ = bw or (380 if n == 2 else 260 if n == 3 else 220)   # 4 options fit inside 1080
        c = Card(bw_, 130, dark, radius=65); c.text(bw_ / 2, 65, o, 'x', fsize or (56 if n < 4 else 50), anchor='mm',
                                                  fill=col(colors[i]) if colors else [GREEN, RED, BLUE, ORANGE][i % 4])
        pop(fr, sc, c.im, W / 2 + (i - (n - 1) / 2) * (bw_ + 30), 1000, t, t0 + 0.3 + 0.15 * i)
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

def b_footage(fr, t, sc, path=None, start=0, dim=0.35, card=False, y=1150, speed=1.0, glass=None, at=0, **_):
    """User's own footage / photo (path relative to the spec or absolute). Full screen (dimmed for the caption) or in a card.
    glass = pill text (e.g. "REAL · DAY 5"): 16:9 clip in a frosted glass window (rules-footage), the scene keeps its bg."""
    p = path if os.path.isabs(path) else os.path.join(SPEC_DIR, path)
    if glass is not None:
        w, h = 960, 540; t0 = T(sc, at)
        if t < t0 - 0.3: return
        if p.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')): im = _img(p, w, h)
        else:
            cdir, files = _clip_frames(p, start, sc['dur'] * speed + 0.5, w, h)
            im = Image.open(os.path.join(cdir, files[min(len(files) - 1, int(max(0, t - t0) * speed * FPS))])).convert('RGBA')
        pad = 26; gw, gh = w + 2 * pad, h + 2 * pad + 70
        x0, y0 = int(W / 2 - gw / 2), int(y - gh / 2)
        k = k_in(t, t0, 0.3)
        if k > 0.02:
            box = fr.crop((x0, y0, x0 + gw, y0 + gh)).filter(ImageFilter.GaussianBlur(28))
            box = Image.blend(box.convert('RGB'), Image.new('RGB', box.size, (255, 255, 255)), 0.28).convert('RGBA')
            m = Image.new('L', (gw, gh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, gw - 1, gh - 1], 46, fill=255)
            g = Image.new('RGBA', (gw, gh), (0, 0, 0, 0)); g.paste(box, (0, 0), m)
            d = ImageDraw.Draw(g); d.rounded_rectangle([0, 0, gw - 1, gh - 1], 46, outline=(255, 255, 255, 230), width=5)
            cm = Image.new('L', (w, h), 0); ImageDraw.Draw(cm).rounded_rectangle([0, 0, w - 1, h - 1], 28, fill=255)
            g.paste(im, (pad, pad + 70), cm)
            pl = pill(glass, dark=True, size=34)
            g.alpha_composite(pl, (pad, max(0, 35 - pl.size[1] // 2)))
            pop(fr, sc, g, W / 2, y, t, t0, sfx='whoosh')
        return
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

# ---------------- SILENT STORY blocks (user, 10 Dec: Shorts without a narrator, ref Day One Films) ----------------
# A dark room with Dee at a desk, the phone (Lu) on it, a wolf-shaped shadow on the wall, a door, two pixel wolves.
def nl(a, b, k): return a + (b - a) * k

WOLF = [   # sitting wolf, facing right. X body, E eye
    ".............X.X........",
    ".............XXX........",
    "............XXXXX.......",
    "............XXXXXX......",
    "............XXEXXXXX....",
    "...........XXXXXXXXXXX..",
    "...........XXXXXXXXXX...",
    "..........XXXXXXXX......",
    "..........XXXXXXX.......",
    ".........XXXXXXXX.......",
    "........XXXXXXXXX.......",
    ".......XXXXXXXXXX.......",
    "......XXXXXXXXXXX.......",
    ".....XXXXXXXXXXXX.......",
    ".....XXXXXXXXXXXX.......",
    "....XXXXXXXXXXXXX.......",
    "...XXXXXXXXX.XXXX.......",
    "..XXXXXXXXXX.XX.XX......",
    ".XXXXXXXXXXX.XX.XX......",
    "XXXX.XXXXXXX.XX.XX......",
    "XXX..XXXXXXXXXXXXXX.....",
]
WOLF_POLY = [(1, 21), (0, 19.2), (1.4, 17.4), (3.4, 18.4), (5, 14.5), (7, 11.2), (9.4, 8.6), (11, 6.6), (11.8, 4.6),
             (12.3, 2.4), (12.9, 0.2), (14.1, 2.3), (15.2, 0.5), (15.7, 3.2), (17.2, 4.2), (20.6, 5.0), (23.2, 5.7),
             (22.7, 6.8), (19.2, 7.3), (17.2, 8.4), (16.8, 10.6), (17.4, 14.5), (17.6, 19.8), (18.6, 21)]
@functools.lru_cache(64)
def wolf_img(body, eye, scale, flip=False, glow=False):
    """Wolf, sitting, facing right (24 x 21 * scale). Smooth vector with the 'line' cast, else pixel.
    body/eye = rgba tuples. glow = soft red glow around the eyes."""
    if cast.STYLE in ('line', 'smooth'):
        ss = 3; u = scale * ss; im = Image.new('RGBA', (24 * u, 21 * u), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        out = tuple(int(v * 0.55) for v in body[:3]) + (body[3],)
        d.polygon([(x * u, y * u) for x, y in WOLF_POLY], fill=body, outline=out, width=max(2, u // 3))
        d.line([(15.4 * u, 15 * u), (15.2 * u, 21 * u)], fill=out, width=max(2, u // 3))      # front legs
        d.line([(12.6 * u, 3.2 * u), (13.2 * u, 1.8 * u)], fill=out, width=max(1, u // 4))    # inner ear
        if eye[:3] != body[:3]: d.ellipse([14.1 * u, 4.0 * u, 15.3 * u, 5.2 * u], fill=eye)
        im = im.resize((24 * scale, 21 * scale), Image.LANCZOS)
        if glow:
            ex, ey = int(14.7 * scale), int(4.6 * scale)
            g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([ex - 3 * scale, ey - 3 * scale, ex + 3 * scale, ey + 3 * scale], fill=eye[:3] + (150,))
            im = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(scale * 1.5)), im)
        return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    h, w = len(WOLF), len(WOLF[0]); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); p = im.load()
    for y, row in enumerate(WOLF):
        for x, ch in enumerate(row):
            if ch == 'X': p[x, y] = body
            elif ch == 'E': p[x, y] = eye
    im = im.resize((w * scale, h * scale), Image.NEAREST)
    if glow:
        ex, ey = 14 * scale + scale // 2, 4 * scale + scale // 2
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([ex - 3 * scale, ey - 3 * scale, ex + 3 * scale, ey + 3 * scale], fill=eye[:3] + (150,))
        im = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(scale * 1.5)), im)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def alpha(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0, a)))); return im

def kf_val(sc, keys, t, default=0.0):
    """keys [[time, value], ...] -> value eased between keys (value may be a number)."""
    if keys is None: return default
    if isinstance(keys, (int, float)): return float(keys)
    pts = [(T(sc, a), float(b)) for a, b in keys]
    if t <= pts[0][0]: return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1: return nl(v0, v1, ease((t - t0) / max(0.01, t1 - t0)))
    return pts[-1][1]

REDGLOW = (255, 48, 48)
FLOOR_Y = 1660; DESK_Y = 1360

def room_bg(fr, lamp=1.0):
    """Night room: dark wall, floor line, warm lamp glow upper left."""
    d = ImageDraw.Draw(fr); d.rectangle([0, 0, W, H], fill=(14, 14, 19, 255))
    d.rectangle([0, FLOOR_Y + 40, W, H], fill=(10, 10, 13, 255)); d.line([(0, FLOOR_Y + 40), (W, FLOOR_Y + 40)], fill=(32, 32, 40), width=4)
    if lamp > 0:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([-250, 500, 1000, 1700], fill=(255, 190, 110, int(70 * lamp)))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(160)))

def draw_phone(fr, x, y, t, face='down', eyes=0.0, light=0.0, s=1.0, buzz=0.0):
    """Phone lying flat on the desk, seen from above at an angle so it READS as a phone (user 10 Dec: the old
    thin bar was unclear): rounded body, camera bump with 3 lenses, logo dot. x, y = bottom centre.
    eyes 0-1 = Lu's red eyes on the back; light = screen glow (face up); buzz 0-1 = vibrating + notification light
    leaking from under the edges + buzz arcs."""
    bx = math.sin(t * 90) * 5 * buzz
    w, h = 190 * s, 58 * s; x0, y0 = x - w / 2 + bx, y - h
    if light > 0 or buzz > 0:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([x - w * 0.8, y - h * 1.6, x + w * 0.8, y + h * 0.6], fill=(150, 210, 255, int(150 * max(light, buzz))))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(fr)
    k = 18 * s   # perspective: top edge narrower
    body = [(x0 + k, y0), (x0 + w - k, y0), (x0 + w, y), (x0, y)]
    d.polygon([(px, py + 10 * s) for px, py in body], fill=(14, 14, 18))                      # thickness
    d.polygon(body, fill=(40, 42, 52) if face == 'down' else (22, 22, 28), outline=(105, 108, 125))
    d.line([(x0 + k + 6, y0 + 4), (x0 + w - k - 6, y0 + 4)], fill=(130, 134, 150), width=max(2, int(2 * s)))   # edge highlight
    if face == 'down':
        cx, cy = x0 + k + 34 * s, y0 + 20 * s                                                   # camera bump
        d.rounded_rectangle([cx - 24 * s, cy - 14 * s, cx + 24 * s, cy + 14 * s], int(8 * s), fill=(26, 27, 34), outline=(90, 92, 108), width=2)
        for lx, ly in ((-11, -5), (11, -5), (0, 6)):
            d.ellipse([cx + (lx - 6) * s, cy + (ly - 5) * s, cx + (lx + 6) * s, cy + (ly + 5) * s], fill=(8, 8, 12), outline=(120, 124, 140))
        d.ellipse([x + bx - 8 * s, y0 + 24 * s, x + bx + 8 * s, y0 + 36 * s], fill=(70, 72, 86))   # logo
    elif light > 0:
        d.polygon([(x0 + k + 8, y0 + 6), (x0 + w - k - 8, y0 + 6), (x0 + w - 10, y - 6), (x0 + 10, y - 6)], fill=ui.lerp((22, 22, 28), (170, 225, 255), light))
    if buzz > 0:
        for side in (-1, 1):
            for i in (1, 2):
                r = (w / 2 + 16 * i * s)
                d.arc([x - r, y - h / 2 - 30 * s * i, x + r, y - h / 2 + 30 * s * i], 330 if side > 0 else 150, 30 if side > 0 else 210,
                      fill=(200, 230, 255, int(255 * buzz)), width=max(3, int(4 * s)))
    if eyes > 0:
        ey = y0 + h * 0.6
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for ex in (x + bx + 10 * s, x + bx + 50 * s):
            gd.ellipse([ex - 22 * s, ey - 18 * s, ex + 22 * s, ey + 18 * s], fill=REDGLOW + (int(160 * eyes),))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
        for ex in (x + bx + 10 * s, x + bx + 50 * s):
            d.rectangle([ex - 8 * s, ey - 5 * s, ex + 8 * s, ey + 5 * s], fill=ui.lerp((40, 42, 52), (255, 80, 70), eyes))

def thought_phone(fr, x, y, k, size=1.0):
    """Thought bubble with a phone + red notification dot: 'his mind is on the phone' (k = 0..1 in)."""
    if k <= 0: return
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for cx, cy, r in ((40, 270, 12), (70, 236, 20)): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 245))
    d.ellipse([70, 30, 290, 220], fill=(240, 240, 245))
    d.rounded_rectangle([145, 55, 215, 195], 14, fill=(30, 30, 36)); d.rounded_rectangle([152, 66, 208, 182], 8, fill=(110, 190, 255))
    for i in range(3): d.rounded_rectangle([158, 76 + i * 30, 202, 96 + i * 30], 5, fill=(240, 248, 255))
    d.ellipse([196, 42, 228, 74], fill=(240, 60, 60)); d.text((212, 58), '3', font=ui.font('b', 22), fill=WHITE, anchor='mm')
    sc_ = (0.4 + 0.6 * ease(k)) * size; im = im.resize((int(300 * sc_), int(300 * sc_)))
    fr.alpha_composite(alpha(im, min(1, k * 1.5)), (int(x), int(y - im.size[1])))

def blink(t, t0, period=2.6):
    """0 before t0, then 1 with a short blink every period s."""
    if t < t0: return 0.0
    k = min(1, (t - t0) / 0.35); ph = (t - t0) % period
    return k * (0.0 if period - 0.12 < ph < period else 1.0)

def b_room(fr, t, sc, phone='desk', eyes_at=None, eyes_k=None, shadow=0.0, shadow_scale=30, lu_shadow=None, pose='idle',
           dee=True, timer=None, work=None, link=None, lamp=1.0, glance=(), dee_x=540, buzz=(), think=None, typing=True, **_):
    """Dee at the desk at night. phone desk|none; eyes_at (Lu's eyes open); shadow 0-1 (Dee's wolf shadow on the wall,
    or [[t, a]...]); lu_shadow [[t, scale]] (red-eyed wolf rising from the phone); timer {frm, to, start, end, at}
    ("90:00" -> "61:00" in minutes); work {frm, to, start, end, label}; link {at, drain_to} = red line phone -> head + a
    draining FOCUS bar; glance [times] = Dee looks at the phone (flip)."""
    room_bg(fr, lamp)
    sa = kf_val(sc, shadow, t)
    if sa > 0:
        wi = alpha(wolf_img((4, 4, 8, 255), (4, 4, 8, 255), shadow_scale), sa * 0.9)
        fr.alpha_composite(wi, (int(dee_x - wi.size[0] * 0.62), int(DESK_Y - wi.size[1] - 40)))
    if lu_shadow is not None:
        ls = kf_val(sc, lu_shadow, t)
        if ls > 0.05:
            wi = wolf_img((40, 8, 12, 235), REDGLOW + (255,), max(2, int(round(ls))), flip=True, glow=True)
            fr.alpha_composite(wi, (int(860 - wi.size[0] / 2), int(DESK_Y - wi.size[1] - 10)))
    if dee:
        # glance = eyes + head lean toward the phone for ~1 s (eases in/out); typing = small fast bob between glances
        gk = 0.0
        for g in glance:
            g0 = T(sc, g); gk = max(gk, ease((t - g0) / 0.2) * (1 - ease((t - g0 - 0.8) / 0.25)) if t >= g0 else 0)
        bz = [T(sc, b) for b in buzz]
        for b0 in bz:   # a buzz pulls his eyes after 0.25 s
            if t >= b0 + 0.25: gk = max(gk, ease((t - b0 - 0.25) / 0.2) * (1 - ease((t - b0 - 1.3) / 0.25)))
        if isinstance(pose, list): pose = pose_at(sc, {'dee': pose}, 'dee', t)
        im = cast.sprite('dee', f'{pose}:dr' if gk > 0.4 else pose, 12)
        if gk > 0.01: im = im.rotate(-7 * gk, resample=Image.BICUBIC, center=(im.size[0] / 2, im.size[1]))
        bob = int(round(4 * math.sin(t * 1.6)))
        if typing and gk < 0.1 and pose in ('idle', 'determined', 'calm', 'think', 'tired', 'sad'): bob += int(round(2.5 * abs(math.sin(t * 11))))
        fr.alpha_composite(im, (int(dee_x + 22 * gk - im.size[0] / 2), DESK_Y - 300 + bob))
    d = ImageDraw.Draw(fr)
    # laptop (back side) + desk
    d.rounded_rectangle([250, DESK_Y - 175, 470, DESK_Y - 8], 10, fill=(58, 60, 70), outline=(85, 88, 100), width=4)
    d.ellipse([350, DESK_Y - 102, 372, DESK_Y - 80], fill=(95, 98, 112))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([270, DESK_Y - 260, 450, DESK_Y - 120], fill=(150, 190, 255, 40))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    d.rectangle([60, DESK_Y, W - 60, DESK_Y + 34], fill=(92, 66, 48)); d.rectangle([60, DESK_Y + 34, W - 60, DESK_Y + 44], fill=(60, 42, 30))
    d.rectangle([380, DESK_Y + 44, 700, DESK_Y + 230], fill=(48, 34, 26));
    d.rectangle([90, DESK_Y + 44, 120, FLOOR_Y + 40], fill=(60, 42, 30)); d.rectangle([W - 120, DESK_Y + 44, W - 90, FLOOR_Y + 40], fill=(60, 42, 30))
    # lamp
    d.line([(150, DESK_Y), (150, DESK_Y - 260)], fill=(70, 70, 80), width=10); d.polygon([(90, DESK_Y - 250), (210, DESK_Y - 250), (180, DESK_Y - 330), (120, DESK_Y - 330)], fill=(230, 170, 90))
    if phone == 'desk':
        e = eyes_k if eyes_k is not None else (blink(t, T(sc, eyes_at)) if eyes_at is not None else 0)
        if isinstance(e, list): e = kf_val(sc, e, t)
        bk = 0.0
        for b in buzz:
            b0 = T(sc, b); ev(sc, b0, 'notif')
            if b0 <= t < b0 + 0.9: bk = max(bk, 1 - (t - b0) / 0.9)
        draw_phone(fr, 830, DESK_Y, t, 'down', e, s=1.45, buzz=bk)
        if eyes_at is not None: ev(sc, T(sc, eyes_at), 'heartbeat')
    if think is not None:
        t0, t1 = (think if isinstance(think, list) else [think, 99])
        tk = ease((t - T(sc, t0)) / 0.35) * (1 - ease((t - T(sc, t1)) / 0.3)) if t >= T(sc, t0) else 0
        thought_phone(fr, dee_x + 120, DESK_Y - 105, tk * 0.999, size=0.72); ev(sc, T(sc, t0), 'pop')
    if link:
        lt = T(sc, link.get('at', 0)); k = ease((t - lt) / 0.8) if t > lt else 0
        if k > 0:
            hx, hy = dee_x + 10, DESK_Y - 240; px_, py_ = 830, DESK_Y - 40
            pts = [(nl(px_, hx, i / 30), nl(py_, hy, i / 30) - math.sin(math.pi * i / 30) * 160) for i in range(int(30 * k) + 1)]
            pulse = 0.6 + 0.4 * math.sin(t * 7)
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).line(pts, fill=REDGLOW + (int(200 * pulse),), width=18)
            fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(fr).line(pts, fill=(255, 120, 110), width=5)
            ev(sc, lt, 'riser')
    if timer:
        ta = T(sc, timer.get('at', 0)); k = ease((t - T(sc, timer.get('start', 0))) / max(0.1, T(sc, timer.get('end', 1)) - T(sc, timer.get('start', 0))))
        m = nl(timer.get('frm', 90), timer.get('to', 90), max(0, min(1, k))); done = timer.get('to', 90) == 0 and k >= 1
        c = Card(420, 130, True, radius=40); c.text(40, 65, tr('FOCUS'), 's', 34, fill=ui.MUTED_D, anchor='lm')
        c.text(380, 65, f"{int(m):02d}:{int((m % 1) * 60):02d}", 'x', 64, fill=GREEN if done else WHITE, anchor='rm')
        pop(fr, sc, c.im, W / 2, 860, t, ta, sfx=None)
        if done: ev(sc, T(sc, timer.get('end', 1)), 'ding')
    if work:
        ws = T(sc, work.get('start', 0)); we = T(sc, work.get('end', 1)); k = ease((t - ws) / max(0.1, we - ws)) if t > ws else 0
        v = nl(work.get('frm', 0), work.get('to', 10), k) / 100
        c = Card(620, 110, True, radius=34); c.text(36, 55, tr(work.get('label', 'WORK DONE')), 's', 30, fill=ui.MUTED_D, anchor='lm')
        c.rect(260, 42, 580, 68, fill=(50, 51, 60), r=13); c.rect(260, 42, 260 + max(26, 320 * v), 68, fill=col(work.get('color', 'blue')), r=13)
        pop(fr, sc, c.im, W / 2, 990, t, T(sc, work.get('at', 0)), sfx=None)
    if link and link.get('drain_to') is not None:
        lt = T(sc, link.get('at', 0)); k = ease((t - lt - 0.6) / 2.5) if t > lt + 0.6 else 0
        v = nl(1.0, link['drain_to'], k)
        c = Card(620, 110, True, radius=34); c.text(36, 55, tr('YOUR FOCUS'), 's', 30, fill=ui.MUTED_D, anchor='lm')
        c.rect(260, 42, 580, 68, fill=(50, 51, 60), r=13); c.rect(260, 42, 260 + 320 * v, 68, fill=ui.lerp(RED, BLUE, v), r=13)
        pop(fr, sc, c.im, W / 2, 860, t, lt + 0.3, sfx=None)

def b_wolves(fr, t, sc, lu_scale=None, push_at=None, bowl_out_at=None, eyes=1.0, at=0.1, y=1420, **_):
    """The fable: Dee's wolf (left) and Lu's wolf (right, red eyes), a bowl in front of each.
    push_at = Lu's bowl slides a little away (starving it); bowl_out_at = Lu's bowl slides out of the frame;
    lu_scale [[t, scale]] (it grows anyway)."""
    room_bg(fr, 0.4); k = k_in(t, T(sc, at), 0.5); ev(sc, T(sc, at), 'whoosh')
    d = ImageDraw.Draw(fr); d.ellipse([60, y + 10, 1020, y + 70], fill=(8, 8, 10))
    a = wolf_img((150, 160, 185, 255), (20, 22, 30, 255), 16)
    fr.alpha_composite(alpha(a, k), (int(300 - a.size[0] / 2), y - a.size[1] + 20))
    ls = kf_val(sc, lu_scale, t, 16)
    b = wolf_img((96, 52, 118, 255), REDGLOW + (255,), max(4, int(round(ls))), flip=True, glow=True)
    fr.alpha_composite(alpha(b, k), (int(790 - b.size[0] / 2), y - b.size[1] + 20))
    def bowl(x):
        d.ellipse([x - 70, y + 30, x + 70, y + 60], fill=(60, 60, 70)); d.chord([x - 70, y - 10, x + 70, y + 60], 0, 180, fill=(110, 112, 125))
    bowl(420)
    bx = 660
    if push_at is not None:
        pt = T(sc, push_at); bx += 120 * ease((t - pt) / 0.5) if t > pt else 0; ev(sc, pt, 'swipe')
    if bowl_out_at is not None:
        bt = T(sc, bowl_out_at); bx += 900 * ease((t - bt) / 0.7) if t > bt else 0; ev(sc, bt, 'whoosh')
    bowl(bx)
    if lu_scale: ev(sc, T(sc, lu_scale[1][0]) if len(lu_scale) > 1 else 0, 'impact')

def draw_door(fr, x, y_floor, open_k, glow=0.0):
    """Door on the right wall. open_k 0 = closed, 1 = open (dark gap)."""
    d = ImageDraw.Draw(fr); w, h = 300, 620; x0, y0 = x - w / 2, y_floor - h
    d.rectangle([x0 - 16, y0 - 16, x0 + w + 16, y_floor], fill=(48, 40, 36))
    d.rectangle([x0, y0, x0 + w, y_floor], fill=(4, 4, 6))
    pw = w * (1 - 0.85 * open_k)
    d.rectangle([x0, y0, x0 + pw, y_floor], fill=(84, 64, 50)); d.rectangle([x0 + 20, y0 + 30, x0 + pw - 20, y0 + h / 2 - 20], outline=(66, 50, 40), width=6)
    d.rectangle([x0 + 20, y0 + h / 2 + 10, x0 + pw - 20, y_floor - 30], outline=(66, 50, 40), width=6)
    if pw > 60: d.ellipse([x0 + pw - 50, y0 + h / 2 - 12, x0 + pw - 26, y0 + h / 2 + 12], fill=(210, 180, 90))
    if glow > 0:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle([x0 - 40, y_floor - 14, x0 + w + 40, y_floor + 30], fill=REDGLOW + (int(220 * glow),))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
        ImageDraw.Draw(fr).rectangle([x0, y_floor - 6, x0 + w, y_floor], fill=ui.lerp((84, 64, 50), (255, 90, 80), glow))

def b_hall(fr, t, sc, path=None, door_open=None, glow=None, phone_until=None, hand_at=None, door_x=820, **_):
    """Dee walking to the (kitchen) door. path [[t, x, pose], ...] (x eased, pose walk|idle); door_open [[t, k]];
    phone_until = Dee carries the phone until then; glow [[t, a]] = Lu's red light under the closed door;
    hand_at = Dee stops with his hand on the handle (tension)."""
    room_bg(fr, 0.6); d = ImageDraw.Draw(fr)
    ok = kf_val(sc, door_open, t, 0.0); gl = kf_val(sc, glow, t, 0.0)
    draw_door(fr, door_x, FLOOR_Y + 40, ok, gl)
    if door_open:
        for a, b in zip(door_open, door_open[1:]):
            if b[1] < a[1]: ev(sc, T(sc, b[0]), 'door')
    if path:
        pts = [(T(sc, p[0]), float(p[1]), p[2] if len(p) > 2 else 'idle') for p in path]
        x, pose = pts[0][1], pts[0][2]
        for (t0, x0, p0), (t1, x1, p1) in zip(pts, pts[1:]):
            if t0 <= t < t1: x = nl(x0, x1, (t - t0) / max(0.01, t1 - t0)); pose = 'walk' if x1 != x0 else p0
            elif t >= t1: x, pose = x1, p1
        flip = any(b[1] < a[1] and a[0] <= t for a, b in zip(pts, pts[1:]) if b[0] > t)
        if any(p[1] != q[1] for p, q in zip(pts, pts[1:])): ev(sc, pts[0][0], 'steps')
        cast.draw(fr, 'dee', x, FLOOR_Y + 30, t, pose, scale=9, flip=flip)
        if phone_until is not None and t < T(sc, phone_until):   # the phone (red eyes) in his hand, tossed into the room
            pu = T(sc, phone_until); k = ease((t - (pu - 0.45)) / 0.45) if t > pu - 0.45 else 0
            px_, py_ = nl(x + 70, door_x, k), nl(FLOOR_Y - 130, FLOOR_Y - 220, k) - 80 * math.sin(math.pi * k)
            if k > 0.05: ev(sc, pu - 0.45, 'whoosh')
            d.rounded_rectangle([px_ - 26, py_ - 46, px_ + 26, py_ + 46], 9, fill=(30, 30, 36), outline=(110, 110, 120), width=4)
            for ex in (px_ - 10, px_ + 10): d.rectangle([ex - 5, py_ - 4, ex + 5, py_ + 4], fill=(255, 70, 60))
        if hand_at is not None and t >= T(sc, hand_at):
            ev(sc, T(sc, hand_at), 'thud')

def b_kitchen(fr, t, sc, notif_at=None, path=None, glass=True, lu_text=None, **_):
    """Kitchen counter: the phone face-up (lights up on notif_at), a glass; Dee walks past (path like b_hall)."""
    room_bg(fr, 0.3); d = ImageDraw.Draw(fr)
    d.rectangle([0, 1380, W, 1420], fill=(150, 150, 160)); d.rectangle([0, 1420, W, FLOOR_Y + 40], fill=(52, 54, 64))
    for x in range(100, W, 300): d.rectangle([x, 1470, x + 240, 1690], outline=(70, 72, 84), width=5)
    li = 0.0
    if notif_at is not None:
        nt = T(sc, notif_at); li = max(0, 1 - abs(t - nt - 0.6) / 0.9) if t > nt else 0; ev(sc, nt, 'notif')
    draw_phone(fr, 760, 1380, t, 'up', 0, li, s=1.6)
    if path:
        b_hall_dee(fr, t, sc, path, glass)

def b_hall_dee(fr, t, sc, path, glass):
    pts = [(T(sc, p[0]), float(p[1]), p[2] if len(p) > 2 else 'idle') for p in path]
    x, pose = pts[0][1], pts[0][2]
    for (t0, x0, p0), (t1, x1, p1) in zip(pts, pts[1:]):
        if t0 <= t < t1: x = nl(x0, x1, (t - t0) / max(0.01, t1 - t0)); pose = 'walk' if x1 != x0 else p0
        elif t >= t1: x, pose = x1, p1
    ev(sc, pts[0][0], 'steps')
    cast.draw(fr, 'dee', x, FLOOR_Y + 30, t, pose, scale=9, flip=True)
    if glass:
        d = ImageDraw.Draw(fr); d.rectangle([x - 92, FLOOR_Y - 170, x - 56, FLOOR_Y - 100], fill=(170, 210, 240), outline=(230, 240, 250), width=3)

def b_places(fr, t, sc, items=(), y0=820, **_):
    """Ranked places (no fake %): items [{label, sub, level 0-1, at, color}] -> rows with a FOCUS bar each."""
    for i, it in enumerate(items):
        at = T(sc, it.get('at', 0.2 + 0.6 * i)); c = Card(920, 200, True, radius=36); cc = col(it.get('color', 'blue'))
        c.text(40, 50, it['label'], 'x', 50, fill=WHITE); c.text(40, 118, it.get('sub', ''), 'r', 30, fill=ui.MUTED_D)
        k = ease((t - at - 0.2) / 0.7) if t > at + 0.2 else 0
        c.text(560, 50, tr('FOCUS LEFT'), 's', 26, fill=ui.MUTED_D)
        c.rect(560, 100, 880, 132, fill=(50, 51, 60), r=16); c.rect(560, 100, 560 + max(32, 320 * it.get('level', 0.5) * k), 132, fill=cc, r=16)
        pop(fr, sc, c.im, W / 2, y0 + i * 250, t, at)

def story_text(fr, t, sc):
    """SILENT mode text: scene `text: [{s, at, until, red, y, size, small}]`. White = story, RED = the enemy (glow + whisper)."""
    items = sc['spec'].get('text', []); yy = 560
    for it in items:
        if isinstance(it, str): it = {'s': it}
        at = T(sc, it.get('at', 0.15)); y = it.get('y', yy); yy = y + int(it.get('size', 64) * 1.45)
        if t < at: continue
        until = it.get('until'); out = max(0.0, min(1.0, (t - T(sc, until)) / 0.3)) if until is not None else 0
        if out >= 1: continue
        size = it.get('size', 64); red = it.get('red', False)
        if not red and not ui.is_fa(it['s']) and not it.get('plain'):
            # user 10 Dec caption style (ref IG DfnkYAoBJgR): line sits still, dim words light up one by one at reading pace
            lit = (t - at) / max(0.18, min(0.3, 1.6 / max(1, len(it['s'].split())))) + 1
            fr.alpha_composite(alpha(ui.lit_words(it['s'], size, lit), 1 - out), (0, int(y - size * 0.7)))
            continue
        layer = text_layer(it['s'], size, 'b' if not red else 'x', fill=(255, 70, 60) if red else WHITE, maxw=980)
        if red:
            g = Image.new('RGBA', layer.size, (0, 0, 0, 0)); g.alpha_composite(text_layer(it['s'], size, 'x', fill=REDGLOW, maxw=980))
            g = g.filter(ImageFilter.GaussianBlur(10)); g.alpha_composite(layer); layer = g
        a = min(1.0, (t - at) / 0.45) * (1 - out)
        jx = (math.sin(t * 31) * 2) if red else 0
        ui.place(fr, alpha(layer, a), W / 2 + jx, y, 1.0)
        if red: ev(sc, at, None)

def day_pill(fr, t, sc):
    """SILENT mode DAY counter top-left (scene `day: 3` or [[t, n], ...]); a click on every change."""
    dd = sc['spec'].get('day')
    if dd is None: return
    n = dd if isinstance(dd, (int, str)) else None
    if n is None:
        for a, v in dd:
            if t >= T(sc, a): n = v
        for a, v in dd: ev(sc, T(sc, a), 'click')
    if n is None: return
    p = pill(tr("DAY {n}").format(n=n), True, dot=col(sc['spec'].get('day_color', 'red')), size=40)
    fr.alpha_composite(p, (40, 190))

def day66_meter(fr):
    """Rule 5.5 (user 13 Dec): every Short carries the series - top-level `day66: n` -> 'DAY n/66' pill top-right, all scenes."""
    n = SPEC.get('day66')
    if n is None: return
    p = pill(f"DAY {n}/66", True, dot=col('green'), size=38)
    fr.alpha_composite(p, (40, 120))   # top-left, above the caption row (scene-0 series pill sits centre)

def b_place(fr, t, sc, place='bedroom', time=None, people=(), crowd=0, seed=1, scale=9, **_):
    """A real place from the backdrop library (scripts/scenes.py, user 10 Dec: vary the places).
    place: bedroom kitchen office study living dining bathroom gym library cafe bus street park beach forest mountain
    rooftop track classroom; time: morning|day|sunset|night; crowd: n extras small in the back (busy place);
    people [{who, x, pose, scale, flip, enter, path [[t, x, pose]]}] - who = mo/dee/ob/lu or an extra (x_mom, x_dad, x_sis,
    x_grandpa, x_boss, x_coworker, x_friend, x_stranger1/2)."""
    import scenes
    fr.alpha_composite(scenes.backdrop(place, time, seed))
    rnd = __import__('random').Random(seed)
    for i in range(crowd):   # background people, small and dimmed = a busy place
        k = rnd.choice(cast.EXTRAS); x = rnd.randrange(60, W - 60); y = scenes.GROUND - 70 - rnd.randrange(0, 60)
        im = alpha(cast.sprite(k, rnd.choice(['idle', 'w1', 'w2', 'calm', 'think']), 5), 0.75)
        if rnd.random() < 0.5: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        fr.alpha_composite(im, (int(x - im.size[0] / 2), int(y - im.size[1])))
    for p in people:
        x, pose = p.get('x', W / 2), p.get('pose', 'idle')
        if p.get('path'):
            pts = [(T(sc, a[0]), float(a[1]), a[2] if len(a) > 2 else 'idle') for a in p['path']]; x, pose = pts[0][1], pts[0][2]
            for (t0, x0, p0), (t1, x1, p1) in zip(pts, pts[1:]):
                if t0 <= t < t1: x = nl(x0, x1, (t - t0) / max(0.01, t1 - t0)); pose = 'walk' if x1 != x0 else p0
                elif t >= t1: x, pose = x1, p1
            ev(sc, pts[0][0], 'steps')
        elif isinstance(pose, list): pose = pose_at(sc, {p['who']: pose}, p['who'], t)
        t0 = T(sc, p.get('enter', 0.05)); ev(sc, t0, 'pop')
        cast.draw(fr, p['who'], x, scenes.GROUND + 10, t, pose, scale=p.get('scale', scale), k=k_in(t, t0, 0.3), flip=p.get('flip', False),
                  label=p.get('label', False))

# ---------------- WALL room (video 11, 12 Dec: Dee stares at a blank wall; reusable for boredom / focus stories) ----------------
WALL_FLOOR = 1640
def wall_bg(fr, time='day'):
    """Plain room: blank wall, skirting board, floor; day = warm cream wall, night = dark wall + lamp glow."""
    night = time == 'night'
    wall, floor = ((40, 42, 54), (26, 24, 30)) if night else ((236, 228, 212), (178, 146, 112))
    d = ImageDraw.Draw(fr); d.rectangle([0, 0, W, H], fill=wall + (255,))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([-300, 300, 900, 1500], fill=(255, 200, 120, 60) if night else (255, 255, 255, 70))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(fr)
    d.rectangle([0, WALL_FLOOR - 30, W, WALL_FLOOR], fill=(60, 60, 74) if night else (250, 246, 238))
    d.line([(0, WALL_FLOOR - 30), (W, WALL_FLOOR - 30)], fill=(30, 30, 38) if night else (205, 196, 180), width=3)
    d.rectangle([0, WALL_FLOOR, W, H], fill=floor + (255,))
    for x in range(-200, W + 200, 150): d.line([(x, WALL_FLOOR), (x - 120, H)], fill=tuple(max(0, c - 14) for c in floor), width=3)

def wall_timer(fr, t, sc, frm=30, to=0, start=0.1, end=None, at=0.05, label='WALL TIME', y=720, color=None, stop=None):
    """Countdown card in minutes ("30:00" -> "26:00"); stop = time it freezes red (he quits)."""
    t0, t1 = T(sc, start), T(sc, end, sc['dur'])
    tt = min(t, T(sc, stop)) if stop is not None else t
    m = nl(frm, to, max(0.0, min(1.0, (tt - t0) / max(0.1, t1 - t0))))
    red = stop is not None and t >= T(sc, stop)
    c = Card(470, 140, True, radius=44); c.text(40, 70, tr(label), 's', 32, fill=ui.MUTED_D, anchor='lm')
    c.text(430, 70, f"{int(m):02d}:{int(round((m % 1) * 60)) % 60:02d}", 'x', 68, fill=RED if red else col(color, WHITE), anchor='rm')
    pop(fr, sc, c.im, W / 2, y, t, T(sc, at), sfx='tick')
    if stop is not None: ev(sc, T(sc, stop), 'thud')

def b_wall(fr, t, sc, time='day', pose='sit/calm:r', dee_x=290, scale=15, stand_x=None, timer=None, spot=True,
           ghost=None, lu=None, thoughts=(), button=None, who='dee', **_):
    """Dee on a chair staring at a blank wall (taped square = 'the spot').
    pose: str or [[t, pose]] (sit/sitreach/sitthink + mood; a standing pose = he got up, the empty chair stays);
    timer {frm, to, start, end, at, stop, label}; ghost {at, until} = dashed outline of a phone that isn't there at his hand;
    lu {at, until, text} = Lu's face rises on the wall, red whisper bubble; thoughts [{text, at, color}] = notes appear
    on the wall one by one; button {at, press [t]} = red shock button on a stool, each press = flash + zap."""
    wall_bg(fr, time); night = time == 'night'; d = ImageDraw.Draw(fr)
    if spot:   # the spot he stares at
        x0, y0 = 600, 930
        d.rectangle([x0, y0, x0 + 300, y0 + 300], outline=(70, 72, 88) if night else (214, 204, 186), width=4)
        for cx, cy in ((x0, y0), (x0 + 300, y0), (x0, y0 + 300), (x0 + 300, y0 + 300)):
            d.rectangle([cx - 22, cy - 9, cx + 22, cy + 9], fill=(120, 120, 140) if night else (240, 220, 150))
    if lu:
        la, lb = T(sc, lu.get('at', 0.2)), T(sc, lu.get('until'), sc['dur'] + 1)
        k = ease((t - la) / 0.5) * (1 - ease((t - lb) / 0.3)) if t >= la else 0
        if k > 0.01:
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([570, 840, 930, 1300], fill=REDGLOW + (int(120 * k),))
            fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(50)))
            im = cast.sprite('lu', 'hip/smirk:l', 13); hd = im.crop((0, 0, im.size[0], int(im.size[1] * 0.5)))
            fr.alpha_composite(alpha(hd, 0.85 * k), (int(750 - hd.size[0] / 2), int(1100 - hd.size[1] / 2 + 40 * (1 - k))))
            ev(sc, la, 'glitch')
            if lu.get('text'):
                bub = text_layer(lu['text'], 66, fill=(255, 90, 90))
                place(fr, bub, 640, 820, k, 0)
    for i, th in enumerate(thoughts):
        ta = T(sc, th.get('at', 0.3 + 0.8 * i))
        c = Card(470, 104, False, radius=26); c.rect(24, 34, 60, 70, fill=col(th.get('color', 'yellow')), r=10)
        c.text(84, 52, th['text'], 'x', 38, anchor='lm')
        pop(fr, sc, c.im, 750, 860 + 125 * i, t, ta, sfx='ding' if th.get('ding') else 'pop')
    p = pose_at(sc, {who: pose} if isinstance(pose, list) else pose, who, t, 'sit/calm:r')
    if isinstance(pose, list):
        for tt, ps in pose:
            ev(sc, T(sc, tt), 'thud' if not ps.startswith('sit') else 'pop')
    standing = not p.startswith('sit')
    if standing:
        ch = cast.chair_sprite(scale); fr.alpha_composite(ch, (int(dee_x - ch.size[0] / 2), int(WALL_FLOOR - ch.size[1] + scale * 2)))
    cast.draw(fr, who, (stand_x or dee_x + 170) if standing else dee_x, WALL_FLOOR, t, p, scale=scale, k=1.0)
    if button:
        bx, by = dee_x + 400, WALL_FLOOR
        d = ImageDraw.Draw(fr)
        d.rectangle([bx - 70, by - 230, bx + 70, by - 205], fill=(70, 70, 82)); d.line([(bx - 50, by - 205), (bx - 60, by)], fill=INK, width=9)
        d.line([(bx + 50, by - 205), (bx + 60, by)], fill=INK, width=9)
        pr = [T(sc, x) for x in button.get('press', [])]; hit = any(x <= t < x + 0.35 for x in pr)
        d.ellipse([bx - 52, by - 290, bx + 52, by - 216], fill=(255, 220, 60) if hit else (230, 40, 40), outline=INK, width=6)
        d.text((bx, by - 254), 'ZAP', fill=INK, font=font('x', 30), anchor='mm')
        for x in pr:
            ev(sc, x, 'impact')
            if x <= t < x + 0.25:
                fl = Image.new('RGBA', (W, H), (255, 240, 120, int(110 * (1 - (t - x) / 0.25)))); fr.alpha_composite(fl)
    if ghost:
        ga, gb = T(sc, ghost.get('at', 0.3)), T(sc, ghost.get('until'), sc['dur'] + 1)
        k = ease((t - ga) / 0.25) * (1 - ease((t - gb) / 0.25)) if t >= ga else 0
        if k > 0.01:
            gx, gy = ghost.get('x', dee_x + 300), ghost.get('y', WALL_FLOOR - 420)
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); c_ = (255, 80, 80, int(255 * k))
            for yy in range(gy - 90, gy + 90, 22): gd.line([(gx - 48, yy), (gx - 48, yy + 11)], fill=c_, width=6); gd.line([(gx + 48, yy), (gx + 48, yy + 11)], fill=c_, width=6)
            for xx in range(gx - 48, gx + 48, 22): gd.line([(xx, gy - 90), (xx + 11, gy - 90)], fill=c_, width=6); gd.line([(xx, gy + 90), (xx + 11, gy + 90)], fill=c_, width=6)
            gd.text((gx, gy), '?', fill=c_, font=font('x', 80), anchor='mm'); fr.alpha_composite(g); ev(sc, ga, 'glitch')
    if timer: wall_timer(fr, t, sc, **timer)

def b_custom(fr, t, sc, fn=None, **args):
    """One-off scene: def <fn>(fr, t, sc, **args) in <spec name>_custom.py next to the spec (use ev() for sounds)."""
    getattr(CUSTOM, fn)(fr, t, sc, **args)


# ---------------- BED skit (user 11 Dec, ref IG skit: one bedroom, clock on screen, silent comedy) ----------------
BED_HEAD = (350, 1020)
def bed_room(fr, time='night', seed=3):
    """Close-up bedroom with a big bed, window (night/morning), picture frame, nightstand. Library place 'bed'."""
    import scenes
    fr.alpha_composite(scenes.backdrop('bed', time, seed))

def _mo_head(mood, scale=21):
    if cast.STYLE == 'line':
        import cast5; mood = cast.LINE_MAP.get(mood, (None, mood))[1] if mood not in cast5.FACE else mood
        return cast5.head('mo', mood, int(scale * 7.2))
    im = cast.sprite('mo', mood, scale); w, h = im.size
    return im.crop((0, 0, w, int(h * 0.56)))

def b_bed(fr, t, sc, who='mo', time='night', mood='happy', moods=None, phone='hand', glow=0.0, glows=None, clock=None,
          clocks=None, put_down=None, reach=None, ring=None, dark=None, shake=None, seed=3, zoom=1.2, slaps=(), stuff=None,
          stretch=None, gone=None, zzz=None, clock_color=None, **_):
    """Lying in bed (head on pillow). mood or moods [[t, mood]]; phone hand|stand|none; glow 0-1 (screen light on the face)
    or glows [[t, a]]; clock '11:00 PM' (big white text above the head) or clocks [[t, text]]; put_down t = phone goes
    from the hand to the nightstand; reach t = arm grabs it from the nightstand to the face; ring [t0, t1] = phone on the
    stand rings + shakes; dark [[t, a]] = fade to black; shake t = head jolts (alarm shock)."""
    bed_room(fr, time, seed)
    m = mood
    if moods:
        for a, v in moods:
            if t >= T(sc, a): m = v
    hx, hy = BED_HEAD
    if shake is not None and T(sc, shake) <= t < T(sc, shake) + 0.35: hx += math.sin(t * 80) * 10; hy -= 14
    head = _mo_head(m).rotate(8, resample=Image.BICUBIC, expand=True)
    gl = kf_val(sc, glows, t) if glows else glow
    gk = ease((t - T(sc, gone)) / 0.35) if gone is not None and t >= T(sc, gone) else 0
    if gone is not None: ev(sc, T(sc, gone), 'whoosh')
    sl = cast.CAST['mo']['tc']; skin, ol = (244, 206, 168), (120, 80, 60)
    if stretch is not None and gk == 0:   # both arms up, a big morning stretch
        sk = ease((t - T(sc, stretch)) / 0.45) if t >= T(sc, stretch) else 0
        if sk > 0:
            dd = ImageDraw.Draw(fr)
            for (bx_, by_), (ex_, ey_) in (((230, 1110), (150, 780)), ((480, 1090), (590, 760))):
                ex2, ey2 = nl(bx_, ex_, sk), nl(by_, ey_, sk)
                dd.line([(bx_, by_), (ex2, ey2)], fill=sl, width=46); dd.ellipse([ex2 - 30, ey2 - 30, ex2 + 30, ey2 + 30], fill=skin, outline=ol, width=4)
            ev(sc, T(sc, stretch), 'rustle')
    if gk < 0.2: fr.alpha_composite(head, (int(hx - head.size[0] / 2), int(hy - head.size[1] + 70)))
    if gl > 0:   # blue screen light on the face
        msk = head.getchannel('A').point(lambda v: int(v * 0.2 * gl))
        tint = Image.new('RGBA', head.size, (70, 140, 255, 0)); tint.putalpha(msk)
        fr.alpha_composite(tint, (int(hx - head.size[0] / 2), int(hy - head.size[1] + 70)))
    d = ImageDraw.Draw(fr)
    # blanket (covers body + neck)
    bl, bd = (86, 96, 150), (62, 70, 118)
    ox, oy = 1150 * gk, -650 * gk + 400 * gk * gk
    top = [(230, 1110), (330, 1080), (450, 1050), (560, 1020), (680, 1000), (800, 1010), (920, 1050), (1010, 1100), (1070, 1150)]
    if gk > 0: top = [(x, 1150) for x, _ in top]; d.rectangle([180, 1060, 1070, 1430], fill=bd)   # empty bed under it
    top = [(x + ox, y + oy) for x, y in top]
    d.polygon(top + [(1070 + ox, 1420 + oy), (210 + ox, 1420 + oy), (200 + ox, 1200 + oy)], fill=bl)
    d.line(top, fill=(130, 140, 200), width=10, joint='curve')
    for x0, y0 in ((520, 1150), (720, 1120), (900, 1180)):
        d.arc([x0 - 110 + ox, y0 + oy, x0 + 110 + ox, y0 + 170 + oy], 200, 330, fill=bd, width=7)
    if 0 < gk < 1 or (gone is not None and T(sc, gone) <= t < T(sc, gone) + 0.8):
        for k in range(5):   # speed lines (he shot out of bed)
            yy = 900 + k * 90; d.line([(80 + 40 * k, yy), (520 + 40 * k, yy)], fill=(255, 255, 255), width=8)
    # phone position
    hand = (600, 880)   # phone held over the chest, facing the head
    stand = (165, 1162)
    pos = None
    if phone == 'hand': pos = hand
    elif phone == 'stand': pos = stand
    if put_down is not None:
        k = ease((t - T(sc, put_down)) / 0.5) if t >= T(sc, put_down) else 0
        pos = (nl(hand[0], stand[0], k), nl(hand[1], stand[1], k) - math.sin(math.pi * k) * 120); ev(sc, T(sc, put_down) + 0.5, 'thud')
    if reach is not None:
        k = ease((t - T(sc, reach)) / 0.55) if t >= T(sc, reach) else 0
        pos = (nl(stand[0], hand[0], k), nl(stand[1], hand[1], k) - math.sin(math.pi * k) * 100); ev(sc, T(sc, reach), 'swipe')
    if stuff is not None and t >= T(sc, stuff):
        k = ease((t - T(sc, stuff)) / 0.4); pos = (nl(hand[0], 300, k), nl(hand[1], 1060, k))
        if k >= 1: pos = None
    if pos is not None:
        px, py = pos; held = py < 1100
        if held or (put_down is not None and px > stand[0] + 5) or (reach is not None and px > stand[0] + 5):
            sl = cast.CAST['mo']['tc']; d.line([(640, 1040), (px + 10, py + 60)], fill=sl, width=46)
            d.ellipse([640 - 23, 1040 - 23, 640 + 23, 1040 + 23], fill=sl)
        rr = 0.0
        if ring is not None and T(sc, ring[0]) <= t < T(sc, ring[1]) and not held: rr = 1.0
        jx = math.sin(t * 95) * 7 * rr
        if held:
            d.rounded_rectangle([px - 46, py - 86, px + 46, py + 86], 16, fill=(30, 30, 36), outline=(100, 104, 120), width=5)
            d.rounded_rectangle([px - 30, py - 70, px - 4, py - 42], 8, fill=(20, 20, 26), outline=(90, 92, 108), width=3)
            d.ellipse([px - 30, py + 40, px + 34, py + 100], fill=(244, 206, 168), outline=(120, 80, 60), width=4)   # hand
            if gl > 0:
                g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([px - 200, py - 200, px + 120, py + 140], fill=(120, 190, 255, int(75 * gl)))
                fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
        else:
            draw_phone(fr, px + jx, py, t, 'up', 0, 0.9 if rr else 0.0, s=0.8, buzz=rr)
            if rr:   # cartoon ring lines (big, yellow), alternate every 0.12 s
                dd = ImageDraw.Draw(fr); ph_ = int(t / 0.12) % 2
                for a_ in (-60, -30, 0, 30, 60, 200, 230, 260, 290):
                    ca, sa = math.cos(math.radians(a_ - 90)), math.sin(math.radians(a_ - 90)); r1 = 95 + 12 * ph_
                    dd.line([(px + ca * r1, py - 30 + sa * r1), (px + ca * (r1 + 45), py - 30 + sa * (r1 + 45))], fill=(255, 225, 80), width=8)
    if stuff is not None:   # phone pushed under the pillow: it keeps ringing, muffled, the pillow shakes
        st = T(sc, stuff); ev(sc, st, 'rustle')
        if t >= st + 0.4 and ring is not None and T(sc, ring[0]) <= t < T(sc, ring[1]):
            ph_ = int(t / 0.12) % 2
            for i in (1, 2, 3):
                r = 60 * i + 20 * ph_
                d.arc([300 - 180 - r, 1050 - 60 - r * 0.5, 300 + 180 + r, 1050 + 60 + r * 0.5], 160, 240, fill=(255, 225, 80), width=7)
    for sl_t in slaps:   # arm shoots out from the blanket and slaps the phone on the nightstand
        s0 = T(sc, sl_t); ev(sc, s0 + 0.12, 'thud'); ev(sc, s0 + 0.12, 'click')
        u = t - s0
        if 0 <= u < 0.45:
            k = ease(u / 0.12) if u < 0.12 else (1.0 if u < 0.22 else 1 - ease((u - 0.22) / 0.23))
            sx, sy = 420, 1110; ex_, ey_ = nl(sx, 175, k), nl(sy, 1125, k)
            d.line([(sx, sy), (ex_, ey_)], fill=cast.CAST['mo']['tc'], width=44)
            d.ellipse([ex_ - 40, ey_ - 24, ex_ + 40, ey_ + 24], fill=(244, 206, 168), outline=(120, 80, 60), width=4)
            if 0.1 < u < 0.25:
                for a_ in range(0, 360, 45):
                    r1, r2 = 50, 90; ca, sa = math.cos(math.radians(a_)), math.sin(math.radians(a_))
                    d.line([(175 + ca * r1, 1130 + sa * r1), (175 + ca * r2, 1130 + sa * r2)], fill=(255, 240, 120), width=7)
    if zzz is not None:
        z0, z1 = zzz if isinstance(zzz, list) else (0, 99)
        if T(sc, z0) <= t < T(sc, z1):
            for i in range(3):
                ph = ((t - T(sc, z0)) * 0.6 + i / 3) % 1
                lay = text_layer('z', int(50 + 40 * ph), 'x', fill=(255, 255, 255))
                fr.alpha_composite(alpha(lay, 1 - ph), (int(470 + 120 * ph + 20 * math.sin(ph * 9)), int(860 - 260 * ph)))
    if ring is not None: ev(sc, T(sc, ring[0]), 'alarm_m' if stuff is not None else 'alarm')
    c = clock
    if clocks:
        for a, v in clocks:
            if t >= T(sc, a): c = v
            ev(sc, T(sc, a), 'tick')
    if c:
        lay = text_layer(c, 92, 'x', fill=col(clock_color) if clock_color else WHITE, maxw=900)
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sh.alpha_composite(text_layer(c, 92, 'x', fill=(0, 0, 0), maxw=900))
        sh = sh.filter(ImageFilter.GaussianBlur(5))
        x0 = int(W / 2 - lay.size[0] / 2); fr.alpha_composite(sh, (x0 + 3, 455 + 5)); fr.alpha_composite(lay, (x0, 455))
    if zoom != 1:   # tighter framing: the bed fills the frame (no empty floor)
        cw, ch = W / zoom, H / zoom; cy = 930; cx = max(cw / 2, 470)
        fr.paste(fr.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.LANCZOS), (0, 0))
    if dark:
        a = kf_val(sc, dark, t)
        if a > 0: fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * min(1, a)))))

def b_alarmset(fr, t, sc, alarms=(), bg=(34, 38, 60), **_):
    """Close-up: hand holds the phone, alarm app; alarms [{time, at}] pop in one by one with the toggle switching on (tap)."""
    fr.alpha_composite(Image.new('RGBA', (W, H), bg + (255,)))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([140, 300, 940, 1500], fill=(120, 190, 255, 60))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    pw, ph = 600, 1180; x0, y0 = int(W / 2 - pw / 2), 300
    phone = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle([0, 0, pw - 1, ph - 1], 74, fill=(20, 20, 24)); pd.rounded_rectangle([18, 18, pw - 19, ph - 19], 58, fill=(8, 8, 10))
    pd.rounded_rectangle([pw / 2 - 70, 34, pw / 2 + 70, 66], 16, fill=(0, 0, 0))
    pd.text((50, 130), 'Alarm', font=ui.font('x', 56), fill=WHITE, anchor='lm'); pd.text((pw - 60, 130), '+', font=ui.font('b', 70), fill=(255, 160, 60), anchor='mm')
    tap_y = None; last = None
    for i, a in enumerate(alarms):
        at = T(sc, a['at']); ev(sc, at, 'pop'); ev(sc, at + 0.25, 'click')
        if t < at: continue
        k = ease((t - at) / 0.25); on = ease((t - at - 0.25) / 0.15) if t > at + 0.25 else 0
        ry = 230 + i * 150; pd.line([(40, ry + 140), (pw - 40, ry + 140)], fill=(40, 40, 46), width=2)
        tl = Image.new('RGBA', (pw, 150), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
        td.text((50, 62), a['time'], font=ui.font('r', 84), fill=ui.lerp((120, 120, 128), WHITE, on), anchor='lm')
        td.text((52, 118), 'Alarm', font=ui.font('m', 26), fill=(130, 130, 140), anchor='lm')
        sx = pw - 160; td.rounded_rectangle([sx, 40, sx + 110, 104], 32, fill=ui.lerp((60, 60, 66), (52, 199, 89), on))
        kx = sx + 32 + 46 * on; td.ellipse([kx - 27, 45, kx + 27, 99], fill=WHITE)
        phone.alpha_composite(alpha(tl, k), (0, int(ry + 30 * (1 - k))))
        if t < at + 0.55: tap_y, last = ry, at
    fr.alpha_composite(phone, (x0, y0))
    d = ImageDraw.Draw(fr); skin, ol, sl = (244, 206, 168), (120, 80, 60), cast.CAST['mo']['tc']
    d.polygon([(x0 - 40, y0 + ph - 30), (x0 + pw + 40, y0 + ph - 60), (x0 + pw + 160, H), (x0 - 140, H)], fill=skin, outline=ol)
    d.polygon([(x0 - 160, H - 170), (x0 + pw + 170, H - 170), (x0 + pw + 200, H), (x0 - 200, H)], fill=sl)
    for k in range(3):
        fy = y0 + 700 + k * 120; d.rounded_rectangle([x0 + pw - 30, fy, x0 + pw + 40, fy + 110], 34, fill=skin, outline=ol, width=5)
    # thumb: goes to the toggle of the newest alarm, presses
    tx, ty = x0 + 250, y0 + 1000
    if tap_y is not None:
        u = t - last; kk = ease(min(1, u / 0.22)); tx, ty = nl(x0 + 250, x0 + pw - 105, kk), nl(y0 + 1000, y0 + tap_y + 100, kk)
        if 0.22 < u < 0.32: ty += 10
    bx_, by_ = tx - 0.45 * (H + 60 - ty), H + 60
    d.line([(bx_, by_), (tx, ty)], fill=ol, width=106); d.line([(bx_, by_), (tx, ty)], fill=skin, width=96)
    d.ellipse([tx - 52, ty - 52, tx + 52, ty + 52], fill=skin, outline=ol, width=5)

FEED = [((255, 120, 80), (255, 200, 90)), ((90, 120, 255), (160, 90, 255)), ((40, 200, 160), (40, 120, 200)),
        ((255, 90, 150), (255, 160, 120)), ((250, 210, 60), (250, 120, 60)), ((120, 220, 255), (60, 120, 255))]
def _feed_card(i, w, h):
    a, b = FEED[i % len(FEED)]; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): d.line([(0, y), (w, y)], fill=ui.lerp(a, b, y / h) + (255,))
    rnd = __import__('random').Random(i)
    for _ in range(3):   # abstract "video" shapes
        r = rnd.randrange(40, 110); x = rnd.randrange(40, w - 40); y = rnd.randrange(120, h - 220)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 70))
    for k, yy in enumerate((h - 420, h - 320, h - 220)):   # like / comment / share
        d.ellipse([w - 90, yy, w - 30, yy + 60], fill=(255, 255, 255, 200))
    d.rounded_rectangle([30, h - 120, w - 160, h - 96], 10, fill=(255, 255, 255, 210)); d.rounded_rectangle([30, h - 80, w - 260, h - 60], 8, fill=(255, 255, 255, 150))
    return im

def b_phonefeed(fr, t, sc, swipes=(), start=0, bg=(40, 44, 70), **_):
    """Close-up: a hand holds the phone, short-video feed on the screen; swipes [t...] = the next video slides up."""
    fr.alpha_composite(Image.new('RGBA', (W, H), bg + (255,)))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([140, 300, 940, 1500], fill=(120, 190, 255, 70))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    pw, ph = 560, 1140; x0, y0 = int(W / 2 - pw / 2), 360
    phone = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle([0, 0, pw - 1, ph - 1], 70, fill=(20, 20, 24)); sw, sh_ = pw - 36, ph - 36
    n = start; off = 0.0
    for s_ in swipes:
        s0 = T(sc, s_); ev(sc, s0, 'swipe')
        if t >= s0 + 0.35: n += 1
        elif t >= s0: off = ease((t - s0) / 0.35)
    scr = Image.new('RGBA', (sw, sh_)); scr.alpha_composite(_feed_card(n, sw, sh_), (0, int(-off * sh_)))
    if off > 0: scr.alpha_composite(_feed_card(n + 1, sw, sh_), (0, int(sh_ - off * sh_)))
    m = Image.new('L', (sw, sh_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sw - 1, sh_ - 1], 54, fill=255)
    phone.paste(scr, (18, 18), m); pd.rounded_rectangle([pw / 2 - 70, 30, pw / 2 + 70, 62], 16, fill=(10, 10, 12))
    fr.alpha_composite(phone, (x0, y0))
    d = ImageDraw.Draw(fr); skin, sl = (244, 206, 168), cast.CAST['mo']['tc']
    ol = (120, 80, 60)
    d.polygon([(x0 - 40, y0 + ph - 30), (x0 + pw + 40, y0 + ph - 60), (x0 + pw + 160, H), (x0 - 140, H)], fill=skin, outline=ol)   # palm
    d.polygon([(x0 - 160, H - 170), (x0 + pw + 170, H - 170), (x0 + pw + 200, H), (x0 - 200, H)], fill=sl)                    # sleeve
    for k in range(3):   # fingers wrapping the right edge
        fy = y0 + 640 + k * 120; d.rounded_rectangle([x0 + pw - 30, fy, x0 + pw + 40, fy + 110], 34, fill=skin, outline=ol, width=5)
    # thumb from the left: rests on the screen, flicks up on every swipe
    ty = y0 + 900 - 180 * math.sin(math.pi * off)
    d.line([(x0 - 60, y0 + ph - 40), (x0 + 200, ty)], fill=ol, width=96); d.line([(x0 - 60, y0 + ph - 40), (x0 + 200, ty)], fill=skin, width=86)
    d.ellipse([x0 + 150, ty - 50, x0 + 250, ty + 50], fill=skin, outline=ol, width=5)


BLOCKS = {k[2:]: v for k, v in globals().items() if k.startswith('b_')}

# ---------------- scenes / frames ----------------
FX_SFX = {'punch': 'snap', 'hold': 'whoosh', 'shake': 'impact', 'glitch': 'glitch', 'flash': 'impact', 'whip': 'whip'}
SPEC = None; SPEC_DIR = '.'; WORK = '.'; CUSTOM = None; NAME = 'reel'

def load(path):
    global SPEC, SPEC_DIR, CUSTOM, NAME
    SPEC = yaml.safe_load(open(path)); SPEC_DIR = os.path.dirname(os.path.abspath(path))
    NAME = SPEC.get('name') or os.path.splitext(os.path.basename(path))[0]
    # cast look: yaml `cast: line|pixel` (default line); `--cast X` on the command line overrides it (A/B test, output <name>_X)
    cast.STYLE = os.environ.get('REEL_CAST') or SPEC.get('cast', 'line')
    if os.environ.get('REEL_CAST'): NAME += '_' + os.environ['REEL_CAST']
    cp = os.path.join(SPEC_DIR, f"{SPEC.get('name') or os.path.splitext(os.path.basename(path))[0]}_custom.py")
    if os.path.exists(cp):
        s = importlib.util.spec_from_file_location('custom', cp); CUSTOM = importlib.util.module_from_spec(s)
        s.loader.exec_module(CUSTOM); CUSTOM.__dict__.update({k: v for k, v in globals().items() if not k.startswith('__')})

def timing_path(): return os.path.join(SPEC_DIR, SPEC.get('timing', f"{NAME.removesuffix('_' + os.environ.get('REEL_CAST', '~'))}_timing.json"))

SPEED_DEFAULT = 1.08   # user, 9 Dec: narration a bit faster, whole video in proportion (atempo, pitch kept)
def speed(): return 1.0 if SPEC.get('silent') else float(SPEC.get('speed', SPEED_DEFAULT))
def silent(): return bool(SPEC.get('silent'))

def silent_timing():
    """SILENT mode: scene lengths come from `dur` (no voice)."""
    st, t = [], 0.0
    for s in SPEC['scenes']: st.append(round(t, 3)); t += float(s['dur'])
    return {'starts': st, 'total': round(t, 3), 'words': [[] for _ in SPEC['scenes']]}

def scenes():
    tm = silent_timing() if silent() else json.load(open(timing_path())); sp = speed()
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
    if silent(): return fx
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
        fr = ui.ken_burns(fr, t, sc['dur'], 1.0, 1.0 + float(sc['spec'].get('kb_amt', 0.02 if silent() else 0.035)))
    return fr

def draw_content(fr, t, sc):
    s = sc['spec']; blocks = s.get('blocks') or [{'block': s['block'], **(s.get('args') or {})}]
    for b in blocks:
        b = dict(b); name = b.pop('block'); BLOCKS[name](fr, t, sc, **b)
    if s.get('pill'): pop(fr, sc, pill(s['pill'], sc['bg'] == 'dark', dot=col(s.get('pill_color')), size=40), W / 2, s.get('pill_y', 560), t, 0.05)
    if silent(): story_text(fr, t, sc); day_pill(fr, t, sc)
    day66_meter(fr)
    if sc['i'] == 0 and SPEC.get('series'):
        pop(fr, sc, pill(SPEC['series'], sc['bg'] == 'dark', dot=BLUE, size=36), W / 2, 150, t, 0.05, sfx=None)

def frame(sc, t):
    fr = ui.background(sc['bg']).copy()
    draw_content(fr, t, sc)
    fr = apply_fx(fr, t, sc)
    if not silent():
        ui.caption(fr, t, sc['words'], sc['keys'], sc['bg'] == 'dark')
        if sc['section'] and sc['i']: fr = ui.section_flash(fr, t)
    elif sc['spec'].get('fade_in'):
        k = min(1.0, t / float(sc['spec']['fade_in'])); fr = Image.blend(Image.new('RGBA', fr.size, (0, 0, 0, 255)), fr, k)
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
def enemy_track(S, total):
    """SILENT mode voice = only the enemy's whispers: scene `enemy: [[time, clip]]`, clip = wav name in SPEC `enemy_dir`
    (cut from ONE ElevenLabs take, already pitched down). Returns a wav of the whole length (silence elsewhere)."""
    import wave
    SR = 44100; buf = np.zeros(int(total * SR)); ed = os.path.join(SPEC_DIR, SPEC.get('enemy_dir', '.'))
    for sc in S:
        for a, clip in sc['spec'].get('enemy', []):
            p = os.path.join(ed, clip)
            if not os.path.exists(p): print('missing enemy clip', p); continue
            with wave.open(p) as wf: x = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float64) / 32768
            i = int((sc['start'] + T(sc, a)) * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]
    out = os.path.join(WORK, f'{NAME}_enemy.wav')
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    return out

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
    bf = SPEC.get('bright_from', int(len(S) * 0.7))
    acts = None
    if silent():
        acts = []
        for sc in S:
            for a in sc['spec'].get('acts', []) or ([[0, sc['spec']['act']]] if sc['spec'].get('act') else []):
                acts.append((sc['start'] + T(sc, a[0]), a[1]))
        sections = set()
    ui.build_audio(total, tm['starts'], sections, sfx, bg, bright_from=tm['starts'][bf],
                   cut_fx=False if silent() else not SPEC.get('auto_whip', True), acts=acts, fx_out=os.path.join(WORK, 'sfx.wav'))
    voice = SPEC.get('voice'); vp = os.path.join(SPEC_DIR, voice) if voice and not os.path.isabs(voice) else voice
    if silent(): vp = enemy_track(S, total)
    if not vp or not os.path.exists(vp):   # preview without a voice yet
        vp = os.path.join(WORK, 'silence.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(total), vp], check=True)
    elif speed() != 1 and not silent():
        fast = os.path.join(WORK, f'{NAME}_voice_x{speed():g}.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vp, '-filter:a', f'atempo={speed()}', '-b:a', '192k', fast], check=True)
        vp = fast
    out = os.path.join(WORK, f'{NAME}.mp4')
    subprocess.run(['bash', os.path.join(HERE, 'mix.sh'), vid, vp, bg, out, str(total), os.path.join(WORK, 'sfx.wav')], check=True, cwd=WORK)
    if silent():   # no narrator -> the mix is quiet; bring it to the reels' level (~-16 LUFS)
        tmp = out + '.ln.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                        '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', tmp], check=True); os.replace(tmp, out)
    print(out, f'{total} s, {len(S)} scenes, sfx events: {sum(len(v) for v in sfx.values())}')
    if not 44 <= total <= 58: print(f'WARNING: {total} s outside 45-55 s (rule 2.3, user 13 Dec) - cut or add a REAL beat')

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--cast' in args:
        k = args.index('--cast'); os.environ['REEL_CAST'] = args[k + 1]; del args[k:k + 2]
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
