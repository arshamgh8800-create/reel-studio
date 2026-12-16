#!/usr/bin/env python3
"""thumb_gate.py - STRICT thumbnail gate (rule 5.7). Only the best 3 survive for a long video.

spec.json:
{"video": "ep0", "kind": "long", "title": "I Quit Everything This Year. Now I Have 66 Days.",
 "candidates": [{"file": "path/thumb_A.jpg", "concept": "confession",
                 "text": ["DAY 0", "I quit"], "text_px": [400, 230], "src_h": 1440}, ...]}
  text = every word printed on the thumbnail (one item per line), text_px = cap height of each line at src_h.

1. AUTO + RANK:  python3 thumb_gate.py spec.json
   -> every candidate measured (hard FAILs), ranked, best 3 with different concepts = finalists,
      feed mock (dark + light YouTube, desktop + mobile 168 px + grayscale) to LOOK at.
2. CRITIC: look at the feed mock as a cold viewer, fill the manual json (template printed), every score >= 8.
3. SIGN:  python3 thumb_gate.py spec.json --sign manual.json  -> PASS report in skills/library/qa/thumbs/
The hook .claude/hooks/qa_guard.py refuses to send any image named *thumb* without PASS (exact sha256).
"""
import argparse, datetime, hashlib, json, os, re, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
QA = os.path.join(ROOT, 'skills', 'library', 'qa', 'thumbs')
CV = os.path.join(ROOT, 'skills', 'reel-studio', 'assets', 'cv')
MIN_CANDIDATES = {'long': 6, 'short': 3}
FINALISTS = {'long': 3, 'short': 1}
STOP = set('a an the i my me you your is are was am be this that it of to in on for and or but now have has with at so'.split())
MONEY = re.compile(r"[$€£]|\b\d+\s?(k|usd|dollars?)\b|\bprofit\b|\bbalance\b|\bincome\b", re.I)
CLICHE = ["10 habits", "wake up at 5", "dopamine detox", "1% better", "weak men", "strong men", "nobody is coming",
          "secret", "shocking", "you won't believe", "insane", "gone wrong", "must watch"]
MANUAL_SCORES = ['clarity_in_1s_at_mobile_size', 'curiosity_gap', 'emotion', 'feed_pop_dark_and_light',
                 'title_synergy_not_repeat', 'truthful_shown_in_video', 'series_brand', 'different_from_niche']
MANUAL_CHECKS = ['faceless_no_face_ear_neck_tattoo', 'payoff_not_revealed', 'no_money', 'readable_at_168px',
                 'timestamp_corner_clear', 'finalists_test_different_ideas', 'looked_at_feed_mock']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def dhash(im):
    g = np.asarray(im.convert('L').resize((17, 16), Image.LANCZOS), dtype=np.int16)
    return (g[:, 1:] > g[:, :-1]).flatten()


def words(lines):
    return [w for w in re.findall(r"[A-Za-z0-9%']+", ' '.join(lines))]


SIZE = {'long': (1280, 720), 'short': (1080, 1920)}   # short = 9:16 Reel / Shorts cover
MOBILE = {'long': (168, 94), 'short': (120, 213)}       # smallest real feed size


def check(c, title, kind='long'):
    fails, info = [], {}
    OW, OH = SIZE[kind]
    p = c['file']
    im = Image.open(p)
    info['size'] = im.size
    if im.size != (OW, OH):
        fails.append(f'size {im.size} != {OW}x{OH}')
    if os.path.getsize(p) > 2 * 1024 * 1024:
        fails.append('file > 2 MB (YouTube limit)')
    rgb = np.asarray(im.convert('RGB').resize((OW, OH)), dtype=np.uint8)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)

    # 1 contrast at full size and at the mobile feed size
    std = float(gray.std()); small = cv2.resize(gray, MOBILE[kind], interpolation=cv2.INTER_AREA); std_s = float(small.std())
    info.update(contrast=round(std, 1), contrast_168=round(std_s, 1))
    if std < 38: fails.append(f'flat image, no pop (luma std {std:.0f} < 38)')
    if std_s < 34: fails.append(f'flat at 168 px (luma std {std_s:.0f} < 34, mush on phones)')
    # text legibility: WCAG contrast of ink vs background INSIDE every text box (strict 4.5:1, also at 168 px)
    src_w = c.get('src_w') or c.get('src_h', OH) * OW / OH; k = OW / src_w
    tb = [[int(v * k) for v in b] for b in c.get('text_boxes', [])]
    ob = [dict(kind=o['kind'], box=[int(v * k) for v in o['box']]) for o in c.get('objects', [])]
    lin = (rgb / 255.0); lin = np.where(lin <= 0.03928, lin / 12.92, ((lin + 0.055) / 1.055) ** 2.4)
    L = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
    ratios = []
    for (x0, y0, x1, y1), line in zip(tb, c.get('text', [])):
        reg = L[max(0, y0):y1, max(0, x0):x1].ravel()
        if reg.size < 50: continue
        lo, hi = np.percentile(reg, 5), np.percentile(reg, 95); r = (hi + 0.05) / (lo + 0.05); ratios.append(round(float(r), 2))
        if r < 4.5: fails.append(f'text "{line}" contrast {r:.1f}:1 < 4.5:1 against its background')
    info['text_contrast'] = ratios
    if not tb: fails.append('text_boxes missing (gate cannot check legibility / collisions)')
    def inter(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    m = int(OW * 0.02)
    if kind == 'short':   # Instagram profile grid shows the CENTER 3:4 crop: every word must live inside it
        g0 = (OH - OW * 4 / 3) / 2
        for (x0, y0, x1, y1), line in zip(tb, c.get('text', [])):
            if y0 < g0 + m or y1 > OH - g0 - m: fails.append(f'text "{line}" outside the IG grid 3:4 crop')
    for (x0, y0, x1, y1), line in zip(tb, c.get('text', [])):
        if x0 < m or y0 < m or x1 > OW - m or y1 > OH - m: fails.append(f'text "{line}" touches / leaves the frame edge')
        for o in ob:
            b = o['box']
            if o['kind'] == 'bubble' and b[0] <= x0 and b[1] <= y0 and x1 <= b[2] and y1 <= b[3]: continue   # words INSIDE a speech bubble = fine
            if inter([x0, y0, x1, y1], o['box']) > 0.01 * (x1 - x0) * (y1 - y0): fails.append(f'text "{line}" collides with a {o["kind"]}')
    for i in range(len(tb)):
        for j in range(i + 1, len(tb)):
            if inter(tb[i], tb[j]) > 0: fails.append('two text lines overlap')
    # 2 feed pop: the outer ring must not melt into dark (#0f0f0f) or light (#f9f9f9) mode
    b = int(min(OW, OH) * 0.04)
    ring = np.concatenate([gray[:b].ravel(), gray[-b:].ravel(), gray[:, :b].ravel(), gray[:, -b:].ravel()]).astype(float)
    rm = float(ring.mean()); info['edge_ring_luma'] = round(rm, 1)
    if abs(rm - 15) < 22: fails.append(f'edges melt into DARK mode (ring luma {rm:.0f}): add a coloured bg / frame / light area')
    if abs(rm - 249) < 22: fails.append(f'edges melt into LIGHT mode (ring luma {rm:.0f})')
    # 3 one strong accent colour, not a rainbow
    sat = (hsv[..., 1] > 140) & (hsv[..., 2] > 90)
    acc = float(sat.mean()); info['accent_share'] = round(acc, 3)
    if acc < 0.06: fails.append(f'no strong accent colour ({acc:.1%} < 6%)')
    hues = np.bincount((hsv[..., 0][sat] // 15).ravel(), minlength=12) / max(1, sat.sum())
    nh = int((hues > 0.12).sum()); info['main_hues'] = nh
    if nh > 3: fails.append(f'{nh} competing colours (> 3)')
    # 4 clutter + the timestamp corner
    e = cv2.Canny(cv2.resize(gray, (320, 180) if kind == 'long' else (180, 320), interpolation=cv2.INTER_AREA), 80, 180) > 0
    ed = float(e.mean()); info['edge_density'] = round(ed, 3)
    if ed > 0.14: fails.append(f'cluttered (edge density {ed:.2f} > 0.14)')
    corner = float(e[int(e.shape[0] * 0.84):, int(e.shape[1] * 0.80):].mean()); info['corner_edges'] = round(corner, 3)
    if kind == 'long' and corner > 0.05: fails.append(f'something important under the timestamp corner ({corner:.2f})')
    # 5 faces (faceless channel)
    faces = []   # YuNet (opencv_zoo, MIT) - also run on the real face frames of a 'faceless' check
    det = cv2.FaceDetectorYN.create(os.path.join(CV, 'yunet.onnx'), '', (OW, OH), 0.7)
    _, fc = det.detect(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    if fc is not None: faces = [[int(v) for v in f[:4]] + [round(float(f[-1]), 2)] for f in fc]
    cart = [o['box'] for o in ob if o['kind'] == 'cartoon']   # our own cast (Dee) is allowed, a real face never
    faces = [f for f in faces if not any(b[0] <= f[0] + f[2] / 2 <= b[2] and b[1] <= f[1] + f[3] / 2 <= b[3] for b in cart)]
    info['faces'] = faces
    if faces: fails.append(f'FACE found {faces} outside our cartoon cast - faceless channel: never')
    # 6 text rules
    t = c.get('text', []); ws = words(t); info['words'] = len(ws)
    if len(ws) > 4: fails.append(f'{len(ws)} words on the thumbnail (max 4): {" ".join(t)}')
    if not ws: fails.append('no text spec given (list every word printed on it)')
    px = c.get('text_px', []); base = c.get('src_h', OH) if kind == 'long' else src_w
    lim = (0.14, 0.08) if kind == 'long' else (0.10, 0.06)   # long: share of height; short: share of width
    if px:
        r = [x / base for x in px]; info['text_ratio'] = [round(x, 3) for x in r]
        if max(r) < lim[0]: fails.append(f'headline too small ({max(r):.0%}, need >= {lim[0]:.0%})')
        if min(r) < lim[1]: fails.append(f'smallest text {min(r):.0%} (need >= {lim[1]:.0%}, unreadable on phones)')
    else:
        fails.append('text_px missing (sizes of each text line)')
    low = ' '.join(t).lower()
    if MONEY.search(low): fails.append('money on the thumbnail (rule 1.2)')
    cl = [x for x in CLICHE if x in low]
    if cl: fails.append(f'clickbait / cliche words: {cl}')
    tw = {w.lower() for w in words([title])} - STOP; thw = {w.lower() for w in ws} - STOP
    ov = len(tw & thw) / max(1, len(thw)); info['title_overlap'] = round(ov, 2)
    if ov > 0.5: fails.append(f'thumbnail repeats the title ({ov:.0%} of its words) - it must ADD, not repeat')
    # rank score (only for ordering the ones that pass)
    score = min(std, 90) / 90 * 30 + min(std_s, 80) / 80 * 20 + min(acc, 0.2) / 0.2 * 15 + (1 - min(ed, 0.2) / 0.2) * 15 \
        + min(abs(rm - 15), 80) / 80 * 10 + (1 - ov) * 10 - 4 * max(0, len(ws) - 3)
    return fails, info, round(score, 1)


def short_mock(fin, out):
    # Instagram profile grid (centre 3:4 crop, dark + light) + Shorts shelf tile 9:16 + grayscale, at real phone sizes
    rng = np.random.default_rng(3); rows = []
    def noise(w, h): return Image.fromarray((rng.random((8, 6, 3)) * 255).astype(np.uint8)).resize((w, h), Image.NEAREST)
    for bg in ((15, 15, 15), (249, 249, 249)):
        row = Image.new('RGB', (40 + 3 * 132 + 60 + 3 * 130, 210), bg)
        for f in fin[:1]:
            im = Image.open(f['file']).convert('RGB'); g = im.crop((0, (im.height - im.width * 4 // 3) // 2, im.width, (im.height + im.width * 4 // 3) // 2))
            for i, tile in enumerate([noise(128, 170), g.resize((128, 170), Image.LANCZOS), noise(128, 170)]):
                row.paste(tile, (20 + i * 132, 20))
            sh = im.resize((100, 178), Image.LANCZOS)
            row.paste(noise(100, 178), (40 + 3 * 132 + 40, 16)); row.paste(sh, (40 + 3 * 132 + 150, 16))
            row.paste(ImageOps.grayscale(sh).convert('RGB'), (40 + 3 * 132 + 260, 16))
        rows.append(row)
    sheet = Image.new('RGB', (rows[0].width, sum(r.height for r in rows))); y = 0
    for r in rows: sheet.paste(r, (0, y)); y += r.height
    sheet.save(out, quality=92); return out


def feed_mock(fin, title, out):
    f = lambda s: ImageFont.truetype(os.path.join(ROOT, 'skills/reel-studio/assets/fonts/Inter-SemiBold.ttf'), s) \
        if os.path.exists(os.path.join(ROOT, 'skills/reel-studio/assets/fonts/Inter-SemiBold.ttf')) else ImageFont.load_default()
    rows = []
    for bg, fg in (((15, 15, 15), (241, 241, 241)), ((249, 249, 249), (15, 15, 15))):
        row = Image.new('RGB', (40 + 380 * (len(fin) + 2), 300), bg); d = ImageDraw.Draw(row)
        tiles = [None] + [Image.open(x['file']).convert('RGB') for x in fin] + [None]
        for i, tl in enumerate(tiles):
            x = 20 + i * 380
            if tl is None:   # neutral neighbour: busy random tile so ours has to win the fight for attention
                rng = np.random.default_rng(i); arr = (rng.random((9, 16, 3)) * 255).astype(np.uint8)
                tl = Image.fromarray(arr).resize((360, 202), Image.NEAREST)
            row.paste(tl.resize((360, 202), Image.LANCZOS), (x, 20))
            d.text((x, 232), (title if 0 < i <= len(fin) else 'Other video title in the feed')[:44], font=f(18), fill=fg)
        rows.append(row)
    mob = Image.new('RGB', rows[0].size[:1] + (130,), (15, 15, 15))
    for i, x in enumerate(fin):
        im = Image.open(x['file']).convert('RGB').resize((168, 94), Image.LANCZOS)
        mob.paste(im, (20 + i * 380, 18)); mob.paste(ImageOps.grayscale(im).convert('RGB'), (200 + i * 380, 18))
    H = sum(r.height for r in rows) + mob.height
    sheet = Image.new('RGB', (rows[0].width, H)); y = 0
    for r in rows + [mob]:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(out, quality=92)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--sign'); a = ap.parse_args()
    spec = json.load(open(a.spec)); kind = spec.get('kind', 'long'); title = spec['title']; vid = spec['video']
    os.makedirs(QA, exist_ok=True); rp = os.path.join(QA, f'{vid}_thumbs.json')
    if a.sign:
        rep = json.load(open(rp)); man = json.load(open(a.sign)); errs = []
        if man.get('finalists'):   # the critic may pick other finalists, but only auto-PASS ones, different ideas, different looks
            by = {os.path.basename(r['file']): r for r in rep['candidates']}
            pick = [by.get(n) for n in man['finalists']]
            if None in pick: errs.append(f'unknown finalist in {man["finalists"]}')
            else:
                if any(r['fails'] for r in pick): errs.append('a picked finalist FAILED the auto checks')
                if len({r['concept'] for r in pick}) < len(pick): errs.append('picked finalists repeat the same concept')
                for i in range(len(pick)):
                    for j in range(i + 1, len(pick)):
                        if np.count_nonzero(dhash(Image.open(pick[i]['file'])) != dhash(Image.open(pick[j]['file']))) < 18:
                            errs.append('picked finalists look too alike')
                if len(pick) != FINALISTS[kind]: errs.append(f'need exactly {FINALISTS[kind]} finalists')
                rep['finalists'] = [dict(file=r['file'], sha256=r['sha256'], concept=r['concept'], score=r['score']) for r in pick]
                if len(rep['candidates']) >= MIN_CANDIDATES[kind]: rep['errors'] = [e for e in rep['errors'] if 'finalists passed' not in e]
                if not rep['errors']: rep['status'] = 'NEEDS_CRITIC'
        if rep['status'] == 'FAIL': errs.append(f'auto stage FAILED - make new candidates first: {rep.get("errors")}')
        for fi in rep['finalists']:
            if sha(fi['file']) != fi['sha256']: errs.append(f'{fi["file"]} changed after the auto check - run again')
            m = man.get(os.path.basename(fi['file']), {})
            for k in MANUAL_SCORES:
                if m.get('scores', {}).get(k, 0) < 8: errs.append(f'{os.path.basename(fi["file"])}: {k} = {m.get("scores", {}).get(k, 0)} < 8')
            if len(m.get('critic_notes', '')) < 40: errs.append(f'{os.path.basename(fi["file"])}: critic_notes missing')
        for k in MANUAL_CHECKS:
            if man.get('checks', {}).get(k) is not True: errs.append(f'check not done: {k}')
        rep.update(manual=man, sign_errors=errs, status='FAIL' if errs else 'PASS', signed=datetime.datetime.now().isoformat(timespec='seconds'))
        json.dump(rep, open(rp, 'w'), indent=1); print('STATUS', rep['status'], rp)
        for e in errs: print('  ', e)
        sys.exit(1 if errs else 0)

    res = []
    for c in spec['candidates']:
        fails, info, score = check(c, title, kind)
        waived = [w for w in c.get('waive', []) if w.get('reason')]
        fails = [f for f in fails if not any(w['match'] in f for w in waived)]
        res.append(dict(file=os.path.abspath(c['file']), concept=c.get('concept', '?'), text=c.get('text'), fails=fails,
                        info=info, score=score, sha256=sha(c['file']), waived=waived))
    errs = []
    if len(res) < MIN_CANDIDATES[kind]:
        errs.append(f'only {len(res)} candidates - a {kind} needs >= {MIN_CANDIDATES[kind]} so the best can win')
    ok = sorted([r for r in res if not r['fails']], key=lambda r: -r['score'])
    fin, seen = [], set()
    for r in ok:   # best per concept, then pairwise different
        if r['concept'] in seen: continue
        if any(np.count_nonzero(dhash(Image.open(r['file'])) != dhash(Image.open(f['file']))) < 18 for f in fin): continue
        fin.append(r); seen.add(r['concept'])
        if len(fin) == FINALISTS[kind]: break
    if len(fin) < FINALISTS[kind]:
        errs.append(f'only {len(fin)} finalists passed (need {FINALISTS[kind]} with different concepts) - make better candidates')
    mp = os.path.join(os.path.dirname(os.path.abspath(a.spec)), f'{vid}_feedmock.jpg'); pick = fin or ok[:3] or res[:3]
    mock = short_mock(pick, mp) if kind == 'short' else feed_mock(pick, title, mp)
    rep = dict(video=vid, kind=kind, title=title, checked=datetime.datetime.now().isoformat(timespec='seconds'),
               candidates=res, finalists=[dict(file=f['file'], sha256=f['sha256'], concept=f['concept'], score=f['score']) for f in fin],
               errors=errs, feed_mock=mock, status='FAIL' if errs else 'NEEDS_CRITIC')
    json.dump(rep, open(rp, 'w'), indent=1)
    for r in sorted(res, key=lambda r: -r['score']):
        print(f"{'PASS' if not r['fails'] else 'FAIL'}  {r['score']:5.1f}  {os.path.basename(r['file'])}  [{r['concept']}]")
        for f in r['fails']: print('        -', f)
    print('FINALISTS', [os.path.basename(f['file']) for f in fin]); [print('ERROR', e) for e in errs]
    print('STATUS', rep['status'], rp, '\nLOOK AT', mock)
    tmpl = {os.path.basename(f['file']): {'critic_notes': '', 'scores': {k: 0 for k in MANUAL_SCORES}} for f in fin}
    tmpl['checks'] = {k: False for k in MANUAL_CHECKS}; tmpl['vidiq_after_upload'] = {}
    print('MANUAL TEMPLATE (every score >= 8):'); print(json.dumps(tmpl, indent=1))
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
