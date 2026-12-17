"""THUMBKIT - thumbnail / cover candidates from ONE YAML file (16:9 longs), never a new Python file per video.
Example: `thumbs/ep0.yaml` (EP0's 7 candidates). Gate after it: thumb_gate.py (rule 5.7).

usage (from scripts/):  EP_CLIPS=/raw/clips python3 thumbkit.py ../thumbs/<name>.yaml OUT_DIR [only_name]
  -> OUT_DIR/<video>_thumb_<name>.jpg + OUT_DIR/spec.json  ->  python3 thumb_gate.py OUT_DIR/spec.json

Candidate: name, concept (one idea per candidate), bg (colour name or [r,g,b]), items:
  {text: "WORDS", x, y, size, color, max_w, kind: x, bar: red}      bar = accent bar under the word
     strike: {color, width, rise}                                   line through the word (rise = tilt in px)
  {dee: pose/mood, h, x (centre), bottom}                           cartoon (who: "mo:idle/happy" for another cast)
  {photo: FILE, ss, crop: 'w:h:x:y', w, h, x, y, vf: ',eq=...'}     a real frame from his clip, rounded corners
  {shadow: {cx, base, size, lean}}                                  the STYLE E red-glow shadow (lean = px its head tilts right)
  {bubble: [[WORD, size, color], ...], box: [x0,y0,x1,y1], tail: [x,y], fill: yellow}  speech bubble (default white), tail points at who says it"""
import io, json, os, subprocess, sys
import yaml
from PIL import Image, ImageDraw
import ui, cast5
import numpy as np, cv2
cast5.LEG_FILL = 'skin'                                  # STYLE E = the only look (user 16 Dec)
cast5.POSES.setdefault('bedphone', dict(cast5.POSES['sitphone'], chair=False))
from ui import font
W, H = 2560, 1440
ui.W, ui.H = W, H
COL = {'ink': (17, 17, 20), 'white': (255, 255, 255), 'red': (226, 38, 52), 'yellow': (255, 200, 40), 'blue': (34, 92, 232),
       'green': (22, 168, 92), 'darkgreen': (12, 120, 60), 'sky': (40, 190, 240), 'orange': (240, 120, 40)}
def col(c): return COL[c] if isinstance(c, str) else tuple(c)

def dee(spec, h):
    who, pose, mood = 'dee', spec, 'idle'
    if '/' in spec: pose, mood = spec.split('/', 1)
    if ':' in pose: who, pose = pose.split(':', 1)
    im = cast5.figure(who, pose, mood); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def real(path, ss, crop, w, h, vf=''):
    b = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', path, '-frames:v', '1', '-vf',
                        (f'crop={crop},' if crop else '') + f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}{vf}',
                        '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    if not b: return Image.new('RGBA', (w, h), (90, 90, 100, 255))   # clip not here: grey box (layout check only)
    return Image.open(io.BytesIO(b)).convert('RGBA')

def rmask(im, r=60):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); return m

class T:   # writer that records every text line (ink box + height) and every object box for the gate
    def __init__(self, fr): self.fr = fr; self.d = ImageDraw.Draw(fr); self.lines, self.px, self.boxes, self.objs = [], [], [], []
    def text(self, xy, s, size, fill, kind='x', anchor='lm', max_w=None):
        f = font(kind, size)
        while max_w and self.d.textbbox(xy, s, font=f, anchor=anchor)[2] - xy[0] > max_w: size -= 6; f = font(kind, size)
        self.d.text(xy, s, font=f, fill=fill, anchor=anchor)
        b = self.d.textbbox(xy, s, font=f, anchor=anchor); self.lines.append(s); self.px.append(b[3] - b[1]); self.boxes.append(list(b))
        return b
    def obj(self, im, x, y, kind, mask=None):
        if mask is None: self.fr.alpha_composite(im, (x, y))
        else: self.fr.paste(im, (x, y), mask)
        bb = im.getbbox() if mask is None else (0, 0, im.width, im.height)
        self.objs.append(dict(kind=kind, box=[x + bb[0], y + bb[1], x + bb[2], y + bb[3]]))

def shadow_item(fr, sp):          # the STYLE E shadow drawn by style_e.shadow at 2560x1440, then leaned over (shear)
    import style_e
    if 'h' in sp:                 # rule 5.2 (17 Dec): THE fixed shadow = the logo-shaped man (kit_v4.shadow_man); h = full height px
        import kit_v4 as K
        K.W, K.H = W, H
        a = np.zeros((H, W, 3), np.float32); a[:] = np.asarray(fr.convert('RGB'))[..., ::-1]
        lay = a.copy(); arms = {k: [tuple(p) for p in v] for k, v in sp['arms'].items()} if sp.get('arms') else None
        K.shadow_man(lay, 2.0, sp['cx'], sp['base'], sp['h'], lean=sp.get('lean', 0), arms=arms, eyes=1.3)
        im = Image.fromarray(np.clip(lay[..., ::-1], 0, 255).astype(np.uint8)).convert('RGBA'); fr.paste(im, (0, 0))
        hx, hy = K.head_xy(sp['cx'], sp['base'], sp['h'], sp.get('lean', 0))
        return [int(sp['cx'] - 0.25 * sp['h']), int(hy - 0.1 * sp['h']), int(sp['cx'] + 0.25 * sp['h']), int(sp['base'])]
    style_e.W, style_e.H = W, H
    a = np.zeros((H, W, 3), np.float32); a[:] = np.asarray(fr.convert('RGB'))[..., ::-1]
    lay = a.copy(); style_e.shadow(lay, 2.0, sp['cx'], sp['base'], sp['size'], eyes=1.0)
    lean = sp.get('lean', 0)
    if lean:                                                    # shear: bottom fixed, top moves right by `lean`
        k = lean / sp['base']; M = np.float32([[1, -k, k * sp['base']], [0, 1, 0]])
        lay = cv2.warpAffine(lay, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        lay = np.where(np.abs(lay - a).sum(2, keepdims=True) > 0, lay, a)
    if sp.get('arm'):                                           # a reaching arm (list of [x, y, radius]) in the same dark + red glow
        m = np.zeros((H, W), np.float32); pts = sp['arm']
        for (xa, ya, ra), (xb, yb, rb) in zip(pts, pts[1:]):
            for f in np.linspace(0, 1, 40): cv2.circle(m, (int(xa + (xb - xa) * f), int(ya + (yb - ya) * f)), int(ra + (rb - ra) * f), 1, -1, cv2.LINE_AA)
        for xa, ya, ra in sp.get('claws', []):
            cv2.ellipse(m, (int(xa), int(ya)), (int(ra * 0.35), int(ra)), sp.get('claw_ang', 20), 0, 360, 1, -1, cv2.LINE_AA)
        glow = cv2.GaussianBlur(m, (0, 0), 26)[..., None] * (lay.sum(2, keepdims=True) > 60)   # no red rim inside the body
        lay = np.minimum(255, lay + glow * np.array([25, 25, 210], np.float32) * 0.9)
        al = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; lay = lay * (1 - al) + np.array([5, 5, 7], np.float32) * al
    im = Image.fromarray(np.clip(lay[..., ::-1], 0, 255).astype(np.uint8)).convert('RGBA'); fr.paste(im, (0, 0))
    sz = sp['size']; hy = sp['base'] - 290 * sz * 1.62 - 82 * sz * 0.2; hx = sp['cx'] + lean * (sp['base'] - hy) / sp['base']
    return [int(sp["cx"] - 150 * sz), int(hy - 95 * sz), int(hx + 100 * sz), int(sp["base"])]      # head + body box (the arm is not counted)

def bubble_item(fr, t, it):     # white speech bubble with an ink outline; tail points at the speaker
    x0, y0, x1, y1 = it['box']; tx, ty = it['tail']; d = ImageDraw.Draw(fr)
    bx = min(max(tx, x0 + 160), x1 - 160); edge = y1 - 40 if ty > y1 else y0 + 40
    if x0 - 40 < tx < x1 + 40: tail = [(bx - 80, edge), (bx + 80, edge), (tx, ty)]
    else:                                                   # speaker to the side: tail from the side edge
        ex = x0 + 40 if tx < x0 else x1 - 40; my = min(max(ty, y0 + 140), y1 - 140); tail = [(ex, my - 70), (ex, my + 70), (tx, ty)]
    d.rounded_rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), 104, fill=(17, 17, 20))
    d.polygon(tail, fill=(17, 17, 20), outline=(17, 17, 20), width=28)
    bg = col(it.get('fill', 'white')); d.rounded_rectangle((x0, y0, x1, y1), 90, fill=bg); d.polygon(tail, fill=bg)
    words = []
    for word, size, color in it['bubble']:                  # fit each word in the bubble, then centre the block (cap height)
        f = font('x', size)
        while d.textbbox((0, 0), word, font=f)[2] > (x1 - x0) - 120: size -= 6; f = font('x', size)
        words.append((word, size, color))
    gap = 40; tot = sum(0.72 * w[1] for w in words) + gap * (len(words) - 1); y = (y0 + y1) / 2 - tot / 2; cx = (x0 + x1) / 2
    for word, size, color in words:
        y += 0.72 * size; t.text((int(cx), int(y)), word, size, col(color), 'x', anchor='ms'); y += gap
    t.objs.append(dict(kind='bubble', box=[x0, y0, x1, y1]))

def build(c, S, out, clipdir):
    fr = Image.new('RGBA', (W, H), col(c['bg']) + (255,)); t = T(fr)
    for it in c['items']:
        if 'photo' in it:
            f = it['photo']; p = f if f.startswith('/') else os.path.join(clipdir, f)
            ph = real(p, it.get('ss', 0), it.get('crop'), it['w'], it['h'], it.get('vf', '')); t.obj(ph, it['x'], it['y'], 'photo', rmask(ph))
        elif 'shadow' in it:
            t.objs.append(dict(kind='cartoon', box=shadow_item(fr, it['shadow'])))
        elif 'bubble' in it:
            bubble_item(fr, t, it)
        elif 'dee' in it:
            s = dee(it['dee'], it.get('h', 1000)); t.obj(s, int(it['x'] - s.width // 2), int(it['bottom'] - s.height), 'cartoon')
        elif 'text' in it:
            b = t.text((it['x'], it['y']), it['text'], it['size'], col(it.get('color', 'ink')), it.get('kind', 'x'), max_w=it.get('max_w'))
            if 'bar' in it:
                pad = it.get('bar_pad', [0, 0])
                ImageDraw.Draw(fr).rounded_rectangle((b[0] + pad[0], b[3] + 40, b[2] + pad[1], b[3] + 105 + it.get('bar_extra', 0)), 18, fill=col(it['bar']))
            if 'strike' in it:
                s = it['strike']; mid = (b[1] + b[3]) // 2; r = s.get('rise', 40)
                if r == 'corner': r = (b[3] - b[1]) // 2 - 40   # corner to corner
                ImageDraw.Draw(fr).line([(b[0] - 20, mid + r), (b[2] + 20, mid - r)], fill=col(s.get('color', 'red')), width=s.get('width', 60))
    p = os.path.join(out, f"{S['video']}_thumb_{c['name']}.jpg")
    fr.convert('RGB').resize((1280, 720), Image.LANCZOS).save(p, quality=92)
    return dict(file=p, concept=c['concept'], text=t.lines, text_px=t.px, src_h=H, text_boxes=t.boxes, objects=t.objs)

if __name__ == '__main__':
    S = yaml.safe_load(open(sys.argv[1])); out = sys.argv[2]; only = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(out, exist_ok=True)
    clipdir = os.environ.get('EP_CLIPS', os.environ.get('EP0_CLIPS', S.get('clips_dir', '')))
    spec = [build(c, S, out, clipdir) for c in S['candidates'] if not only or c['name'] == only]
    json.dump(dict(video=S['video'], kind=S.get('kind', 'long'), title=S['title'], candidates=spec), open(os.path.join(out, 'spec.json'), 'w'), indent=1)
    print('ok', len(spec), '->', os.path.join(out, 'spec.json'))
