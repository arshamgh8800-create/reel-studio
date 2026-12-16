#!/usr/bin/env python3
"""footage_engine.py - ENGINE 2: his raw clips -> trimmed, cropped, graded, cleaned, checked clips (rules 6.1-6.4).

  python3 footage_engine.py project.json            -> WORK/clips/<key>.mp4 + raw-vs-graded sheet + gate report
  python3 footage_engine.py project.json --sign manual.json   -> PASS (skills/library/qa/footage/<name>_footage.json)
project.json "clips": [{"key": "bed", "file": "EP1_01.MOV", "start": 11, "dur": 8, "crop": "1080:608:640:160",
                        "grade": "night|day|none", "gamma": 1.4, "speed": 1.0, "stab": false}]
Raw clips are read from project "clips_dir" (scratch, from Drive) and NEVER copied into the repo.
"blur": ["w:h:x:y", ...] = privacy boxes in raw pixels.
Hard checks per graded clip: no face (YuNet every 0.5 s; our cast is not in raw clips), 3-12 s, sharp enough,
exposure in range, no blown highlights / crushed shadows, >= 600 px on the short side after crop.
"""
import argparse, datetime, hashlib, json, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
QA = os.path.join(ROOT, 'skills', 'library', 'qa', 'footage')
CV = os.path.join(ROOT, 'skills', 'reel-studio', 'assets', 'cv', 'yunet.onnx')
# rule 6.3 presets (same grades EP0 used): night = clean noise, pull the red LED cast, lift mids, S-curve, sharpen, vignette
NIGHT = "hqdn3d=5:4:6:6,colorbalance=rs=-0.22:gs=0.02:bs=0.15:rm=-0.15:bm=0.08:rh=0.03,eq=contrast=1.15:gamma={g}:saturation=1.0," \
        "curves=all='0/0 0.08/0.04 0.5/0.56 1/1',unsharp=7:7:1.0,vignette=PI/6"
DAY = "hqdn3d=3:3:5:5,eq=contrast=1.08:saturation=1.08:gamma=1.02,curves=all='0/0 0.06/0.04 0.5/0.52 1/1',unsharp=5:5:0.8"
MANUAL = ['colour_and_mood', 'clarity_quality', 'story_value_of_each_clip', 'trim_best_seconds']
CHECKS = ['faceless_profile_ear_neck_tattoo_checked_by_eye', 'no_other_people_faces', 'no_private_info_on_screens',
          'no_prices_balances_money', 'raw_not_in_repo']


def frames(path, fps=2, w=640):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={w}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                       capture_output=True).stdout
    out, i = [], 0
    while True:
        j = r.find(b'\x89PNG', i + 1)
        chunk = r[i:j] if j > 0 else r[i:]
        if chunk.startswith(b'\x89PNG'):
            out.append(cv2.imdecode(np.frombuffer(chunk, np.uint8), cv2.IMREAD_COLOR))
        if j < 0: break
        i = j
    return [f for f in out if f is not None]


def grade_chain(c):
    g = c.get('grade', 'day')
    if g == 'night': return NIGHT.format(g=c.get('gamma', 1.4))
    if g == 'day': return DAY
    return 'null'


def process(c, src_dir, out_dir):
    src = os.path.join(src_dir, c['file']); dst = os.path.join(out_dir, f"{c['key']}.mp4")
    vf = []
    for i, bx in enumerate(c.get('blur', [])):     # privacy: blur boxes "w:h:x:y" in RAW pixels (names, numbers, chats)
        w, h, x, y = bx.split(':'); vf.append(f"split[a{i}][b{i}];[b{i}]crop={w}:{h}:{x}:{y},boxblur=40:6[c{i}];[a{i}][c{i}]overlay={x}:{y}")
    if c.get('crop'): vf.append(f"crop={c['crop']}")
    if c.get('stab'): vf.append('deshake')
    vf.append(grade_chain(c))
    if c.get('speed', 1.0) != 1.0: vf.append(f"setpts=PTS/{c['speed']}")
    vf += ['fps=30', 'format=yuv420p']
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', str(c.get('start', 0)), '-t', str(c.get('dur', 6) * c.get('speed', 1.0)), '-i', src,
           '-vf', ','.join(vf), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return dst, r.stderr.strip()[-300:]


def measure(path, c):
    fails, info = [], {}
    fr = frames(path)
    if not fr: return ['could not read graded clip'], info
    h, w = fr[0].shape[:2]
    pr = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', path],
                        capture_output=True, text=True)
    pj = json.loads(pr.stdout); W, H = pj['streams'][0]['width'], pj['streams'][0]['height']; dur = float(pj['format']['duration'])
    info.update(size=[W, H], dur=round(dur, 2))
    if min(W, H) < 600: fails.append(f'only {min(W, H)} px on the short side after crop (soft when scaled)')
    if not 3.0 <= dur <= 12.5: fails.append(f'{dur:.1f} s outside the best 3-12 s (rule 6.3)')
    det = cv2.FaceDetectorYN.create(CV, '', (w, h), 0.75)
    faces = []
    for i, f in enumerate(fr):
        _, fc = det.detect(f)
        if fc is not None: faces += [round(i / 2, 1)]
    info['face_at_s'] = faces
    if faces: fails.append(f'FACE visible at {faces[:6]} s -> crop / trim it out (faceless channel)')
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    sharp = float(np.median([cv2.Laplacian(x, cv2.CV_64F).var() for x in g])); info['sharpness'] = round(sharp, 1)
    if sharp < 40: fails.append(f'blurry (sharpness {sharp:.0f} < 40): pick steadier seconds or another take')
    mean = float(np.mean([x.mean() for x in g])); info['mean_luma'] = round(mean, 1)
    lo_l, crush = (38, 0.40) if c.get('grade') == 'night' else (45, 0.30)   # night scenes may stay dark, not black
    if not lo_l <= mean <= 200: fails.append(f'exposure off (mean luma {mean:.0f}, want {lo_l}-200): raise gamma')
    hi = float(np.mean([(x > 250).mean() for x in g])); lo = float(np.mean([(x < 6).mean() for x in g]))
    info.update(blown=round(hi, 3), crushed=round(lo, 3))
    if hi > 0.05: fails.append(f'{hi:.0%} blown highlights')
    if lo > crush: fails.append(f'{lo:.0%} crushed black (> {crush:.0%}, detail lost)')
    return fails, info


def sheet(rows, out):
    tw, th = 320, 180; S = Image.new('RGB', (40 + tw * 4, 30 + len(rows) * (th + 30)), (20, 20, 24)); d = ImageDraw.Draw(S)
    for i, (key, raw, graded) in enumerate(rows):
        y = 20 + i * (th + 30); d.text((10, y - 14), key, fill=(255, 220, 80))
        for j, im in enumerate(raw[:2] + graded[:2]):
            if im is None: continue
            p = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); p.thumbnail((tw, th)); S.paste(p, (20 + j * (tw + 2), y))
        d.text((20, y + th - 12), 'RAW', fill=(255, 255, 255)); d.text((20 + 2 * (tw + 2), y + th - 12), 'GRADED', fill=(120, 255, 140))
    S.save(out, quality=90); return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--sign'); ap.add_argument('--only')
    a = ap.parse_args(); P = json.load(open(a.project)); name = P['name']
    os.makedirs(QA, exist_ok=True); rp = os.path.join(QA, f'{name}_footage.json')
    if a.sign:
        rep = json.load(open(rp)); man = json.load(open(a.sign)); errs = []
        if rep['status'] == 'FAIL': errs.append('auto stage FAILED')
        for k in MANUAL:
            if man.get('scores', {}).get(k, 0) < 8: errs.append(f'{k} = {man.get("scores", {}).get(k, 0)} < 8')
        for k in CHECKS:
            if man.get('checks', {}).get(k) is not True: errs.append(f'check not done: {k}')
        if len(man.get('critic_notes', '')) < 60: errs.append('critic_notes missing (look at the raw vs graded sheet)')
        for c in rep['clips']:
            if os.path.exists(c['out']) and hashlib.sha256(open(c['out'], 'rb').read()).hexdigest() != c['sha256']:
                errs.append(f'{c["key"]} changed after the check')
        rep.update(manual=man, sign_errors=errs, status='FAIL' if errs else 'PASS', signed=datetime.datetime.now().isoformat(timespec='seconds'))
        json.dump(rep, open(rp, 'w'), indent=1); print('STATUS', rep['status'], rp); [print('  ', e) for e in errs]
        sys.exit(1 if errs else 0)
    work = os.path.join(P['work'], 'clips'); os.makedirs(work, exist_ok=True)
    res, rows = [], []
    for c in P.get('clips', []):
        if a.only and c['key'] not in a.only.split(','): continue
        out, err = process(c, P['clips_dir'], work)
        fails, info = measure(out, c) if os.path.exists(out) else ([f'ffmpeg failed: {err}'], {})
        res.append(dict(key=c['key'], file=c['file'], out=out, fails=fails, info=info,
                        sha256=hashlib.sha256(open(out, 'rb').read()).hexdigest() if os.path.exists(out) else None))
        src = os.path.join(P['clips_dir'], c['file'])
        raw = frames_at(src, c); gr = frames(out, fps=1)[:1] + frames(out, fps=1)[-1:]
        rows.append((c['key'], raw, gr))
        print(f"{'PASS' if not fails else 'FAIL'}  {c['key']:<10} {info.get('dur')} s  sharp {info.get('sharpness')}  luma {info.get('mean_luma')}")
        for f in fails: print('        -', f)
    sh = sheet(rows, os.path.join(P['work'], f'{name}_footage_sheet.jpg')) if rows else None
    rep = dict(name=name, checked=datetime.datetime.now().isoformat(timespec='seconds'), clips=res, sheet=sh,
               status='FAIL' if any(r['fails'] for r in res) or not res else 'NEEDS_CRITIC')
    json.dump(rep, open(rp, 'w'), indent=1)
    print('STATUS', rep['status'], rp, '\nLOOK AT', sh)
    print(json.dumps(dict(critic_notes='', scores={k: 0 for k in MANUAL}, checks={k: False for k in CHECKS}), indent=1))
    sys.exit(1 if rep['status'] == 'FAIL' else 0)


def frames_at(src, c):
    out = []
    for t in (c.get('start', 0) + 0.3, c.get('start', 0) + c.get('dur', 6) * c.get('speed', 1.0) - 0.3):
        vf = (f"crop={c['crop']}," if c.get('crop') else '') + 'scale=640:-2'
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', vf, '-f', 'image2pipe', '-vcodec', 'png', '-'],
                           capture_output=True).stdout
        out.append(cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR) if b else None)
    return out


if __name__ == '__main__':
    main()
