"""THUMBKIT - thumbnail / cover candidates from ONE YAML file (16:9 longs), never a new Python file per video.
Example: `thumbs/ep0.yaml` (EP0's 7 candidates). Gate after it: thumb_gate.py (rule 5.7).

usage (from scripts/):  EP_CLIPS=/raw/clips python3 thumbkit.py ../thumbs/<name>.yaml OUT_DIR [only_name]
  -> OUT_DIR/<video>_thumb_<name>.jpg + OUT_DIR/spec.json  ->  python3 thumb_gate.py OUT_DIR/spec.json

Candidate: name, concept (one idea per candidate), bg (colour name or [r,g,b]), items:
  {text: "WORDS", x, y, size, color, max_w, kind: x, bar: red}      bar = accent bar under the word
     strike: {color, width, rise}                                   line through the word (rise = tilt in px)
  {dee: pose/mood, h, x (centre), bottom}                           cartoon (who: "mo:idle/happy" for another cast)
  {photo: FILE, ss, crop: 'w:h:x:y', w, h, x, y, vf: ',eq=...'}     a real frame from his clip, rounded corners"""
import io, json, os, subprocess, sys
import yaml
from PIL import Image, ImageDraw
import ui, cast5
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

def build(c, S, out, clipdir):
    fr = Image.new('RGBA', (W, H), col(c['bg']) + (255,)); t = T(fr)
    for it in c['items']:
        if 'photo' in it:
            f = it['photo']; p = f if f.startswith('/') else os.path.join(clipdir, f)
            ph = real(p, it.get('ss', 0), it.get('crop'), it['w'], it['h'], it.get('vf', '')); t.obj(ph, it['x'], it['y'], 'photo', rmask(ph))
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
