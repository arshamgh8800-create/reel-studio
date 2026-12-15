# LEGACY (15 Dec): frozen EP0 covers. New covers = thumbs/<name>.yaml + thumbkit.py; do not copy this file.
"""EP0 thumbnail CANDIDATES v2 (strict gate, rule 5.7): 7 candidates, coloured backgrounds (no melting into
YouTube dark mode), <= 4 words, big type, nothing in the timestamp corner, every idea is shown in the video.
usage: EP0_CLIPS=/raw/clips python3 thumb_ep0b.py OUT_DIR TITLE   -> OUT_DIR/cand_*.jpg + OUT_DIR/spec.json
then: python3 thumb_gate.py OUT_DIR/spec.json"""
import io, json, os, subprocess, sys
from PIL import Image, ImageDraw
import ui, cast5
from ui import font
W, H = 2560, 1440
ui.W, ui.H = W, H
INK = (17, 17, 20); WHITE = (255, 255, 255); RED = (226, 38, 52); YEL = (255, 200, 40); BLUE = (34, 92, 232); GREEN = (22, 168, 92)
CLIPS = os.environ.get('EP0_CLIPS', '')
SPEC = []


def dee(pose, mood, h):
    im = cast5.figure('dee', pose, mood); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def real(fn, ss, crop, w, h, vf=''):
    b = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', os.path.join(CLIPS, fn), '-frames:v', '1', '-vf',
                        f'crop={crop},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}{vf}', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                       capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGBA')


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


def save(fr, t, name, concept, out):
    p = os.path.join(out, f'ep0_thumb_{name}.jpg')
    fr.convert('RGB').resize((1280, 720), Image.LANCZOS).save(p, quality=92)
    SPEC.append(dict(file=p, concept=concept, text=t.lines, text_px=t.px, src_h=H, text_boxes=t.boxes, objects=t.objs))


def rmask(im, r=60):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); return m


def bar(fr, box, col):   # accent bar under a word (gives the one strong colour without hurting legibility)
    ImageDraw.Draw(fr).rounded_rectangle(box, 18, fill=col)


def c_kept(out):        # "Plans kept? Zero." (script CH1)
    fr = Image.new('RGBA', (W, H), YEL + (255,)); t = T(fr)
    t.text((160, 330), "PLANS KEPT:", 210, INK, max_w=1300)
    z = t.text((150, 900), "0", 760, INK); bar(fr, (z[0] - 10, z[3] + 40, z[2] + 30, z[3] + 110), RED)
    s = dee('shrug', 'sad', 1000); t.obj(s, 1950 - s.width // 2, 1150 - s.height, 'cartoon')
    save(fr, t, 'kept0', 'receipt-zero', out)


def c_monkey(out):      # "how not to be a monkey" - he saw himself in it
    fr = Image.new('RGBA', (W, H), BLUE + (255,)); t = T(fr)
    t.text((160, 400), "AM I THE", 230, WHITE, max_w=1350)
    m = t.text((150, 760), "MONKEY?", 330, WHITE, max_w=1450); bar(fr, (m[0], m[3] + 40, m[2], m[3] + 105), YEL)
    s = dee('sitphone', 'tired', 900); t.obj(s, 2080 - s.width // 2, 1150 - s.height, 'cartoon')
    save(fr, t, 'monkey', 'question-monkey', out)


def c_torn(out):        # every plan lasted about two weeks (real torn page)
    fr = Image.new('RGBA', (W, H), RED + (255,)); t = T(fr)
    ph = real('EP0_03-04.MOV', 19.5, '1600:900:160:180', 1060, 1180); t.obj(ph, 1380, 70, 'photo', rmask(ph))
    t.text((140, 470), "2 WEEKS.", 300, WHITE, max_w=1150)
    g = t.text((140, 860), "AGAIN.", 300, WHITE, max_w=1150); bar(fr, (g[0], g[3] + 40, g[2], g[3] + 105), YEL)
    save(fr, t, 'torn', 'pattern-two-weeks', out)


def c_day0(out):        # series identity + real night scroll (hands + phone only)
    fr = Image.new('RGBA', (W, H), YEL + (255,)); t = T(fr)
    ph = real('EP0_01d.MOV', 14, '1080:608:640:160', 1100, 1000, ',eq=contrast=1.1:gamma=1.25'); t.obj(ph, 1340, 120, 'photo', rmask(ph))
    t.text((140, 430), "DAY 0", 400, INK, max_w=1100)
    o = t.text((150, 850), "OF 66", 300, INK, max_w=1100); bar(fr, (o[0], o[3] + 40, o[2], o[3] + 105), RED)
    save(fr, t, 'day0', 'series-day0', out)


def c_rule(out):        # one rule: phone into the drawer (real)
    fr = Image.new('RGBA', (W, H), (12, 120, 60, 255)); t = T(fr)
    ph = real('EP0_15.MOV', 4.0, '1600:900:320:180', 1150, 1100); t.obj(ph, 1300, 100, 'photo', rmask(ph))
    t.text((140, 450), "ONE", 380, WHITE, max_w=1080)
    r = t.text((140, 860), "RULE.", 380, WHITE, max_w=1080); bar(fr, (r[0], r[3] + 40, r[2], r[3] + 105), YEL)
    save(fr, t, 'rule', 'one-rule', out)


def c_fiveyear(out):    # the 5-year plans he never kept (crossed out)
    fr = Image.new('RGBA', (W, H), (40, 190, 240, 255)); t = T(fr)
    a = t.text((140, 420), "5-YEAR", 330, INK, max_w=1300); b = t.text((140, 800), "PLAN", 330, INK, max_w=1300)
    ImageDraw.Draw(fr).line([(110, 1010), (max(a[2], b[2]) + 40, 1010)], fill=RED, width=1)
    ImageDraw.Draw(fr).line([(a[0] - 20, (a[1] + a[3]) // 2 + 40), (a[2] + 20, (a[1] + a[3]) // 2 - 40)], fill=RED, width=60)
    s = dee('facepalm', 'tired', 1000); t.obj(s, 1950 - s.width // 2, 1150 - s.height, 'cartoon')
    save(fr, t, 'fiveyear', 'crossed-plan', out)


def c_tired(out):       # "I wasn't lazy. I was tired."
    fr = Image.new('RGBA', (W, H), (240, 120, 40, 255)); t = T(fr)
    a = t.text((140, 420), "LAZY?", 330, INK, max_w=1300)
    ImageDraw.Draw(fr).line([(a[0] - 20, a[3] - 40), (a[2] + 20, a[1] + 40)], fill=WHITE, width=50)
    t.text((140, 830), "TIRED.", 330, INK, max_w=1300)
    s = dee('sad', 'tired', 1000); t.obj(s, 1950 - s.width // 2, 1150 - s.height, 'cartoon')
    save(fr, t, 'tired', 'lazy-vs-tired', out)


if __name__ == '__main__':
    out, title = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    for fn in (c_kept, c_monkey, c_torn, c_day0, c_rule, c_fiveyear, c_tired): fn(out)
    json.dump(dict(video='ep0', kind='long', title=title, candidates=SPEC), open(os.path.join(out, 'spec.json'), 'w'), indent=1)
    print('ok', len(SPEC))
