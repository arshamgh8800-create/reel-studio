#!/usr/bin/env python3
"""qa_gate.py - mandatory self-check BEFORE any video is delivered (rule 1.10).

Step 1 (auto):  python3 qa_gate.py VIDEO --kind short|long [--words W.json] [--script S.md] [--meta M.md]
   -> measures the render against the rulebook, writes contact sheet + hook frames
      and skills/library/qa/<name>_<sha12>.json (status FAIL or NEEDS_CRITIC).
Step 2 (critic): watch the contact sheet / hook frames as a cold viewer (reel-critic),
   fill a manual json (template printed by step 1), fix anything < 7, re-render, re-run.
Step 3 (sign):  python3 qa_gate.py VIDEO --sign manual.json  -> status PASS.
The hook .claude/hooks/qa_guard.py refuses SendUserFile for any .mp4 without a PASS report
whose sha256 matches the exact file being sent.
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
QA_DIR = os.path.join(ROOT, 'skills', 'library', 'qa')

SPEC = {
    'short': dict(res=(1080, 1920), dur=(44, 58), lufs=(-15.5, -12.5), still=2.5, hold=0),
    # story Short (user 16 Dec, startone): a ~40 s film told by picture, first word may come late (hook = the picture)
    'story_short': dict(res=(1080, 1920), dur=(30, 58), lufs=(-15.5, -12.5), still=2.5, hold=0),
    'long':  dict(res=(1920, 1080),   # 1K export (user 17 Dec, rule 5.1)
                 dur=(120, 3600), lufs=(-15.0, -13.0), still=4.0, hold=14),
}
BANNED = ["10 habits", "wake up at 5", "weak men", "strong men", "dopamine detox", "1% better",
          "nobody is coming to save you"]  # rule 2.1 ban list = FAIL
CLICHES = BANNED + ["in today's video", "let's dive in", "game changer",
           "unlock your", "level up", "grind", "hustle", "the secret to", "here's the thing",
           "buckle up", "journey", "delve"]
MONEY = re.compile(r"[$€£]\s?\d|\b\d+\s?(usd|dollars?|euros?)\b|\bbalance\b|\bprofit of\b", re.I)
LOOP_MARKERS = ["?", "but ", "until", "here's why", "wait", "the reason", "what happened", "later",
                "by the end", "turns out", "except", "nobody", "the problem", "the one ", "what actually",
                "how not", "why ", "secret", "mistake"]
MANUAL_KEYS = {
    'scores': ['hook', 'retention', 'originality', 'clarity', 'shareability', 'edit', 'script', 'closing'],
    'checks': ['faceless_no_face_ear_neck_tattoo', 'no_money_on_screen', 'facts_real_with_named_source',
               'only_his_real_life_nothing_invented', 'open_loop_in_hook_paid_off_later',
               're_hook_every_6_8s_(shorts)_or_each_chapter_(longs)', 'parts_library_ids_used',
               'captions_readable_no_overlap_no_cut_words', 'sound_voice_clear_music_audible_sfx',
               'cover_thumbnail_ready', 'delivery_text_all_3_platforms_humanized',
               'no_other_creators_clips_or_thumbs', 'new_technique_tried_or_named'],
}


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def probe(path):
    r = sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration',
            '-of', 'json', path])
    j = json.loads(r.stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    has_a = any(s['codec_type'] == 'audio' for s in j['streams'])
    return v['width'], v['height'], float(j['format']['duration']), has_a


def gray_frames(path, fps=2, w=64, h=36):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={w}:{h},format=gray',
                        '-f', 'rawvideo', '-'], capture_output=True)
    n = w * h
    data = r.stdout
    return [data[i:i + n] for i in range(0, len(data) - n + 1, n)]


def stills(frames, fps, min_len, end_skip):
    """runs of (near) identical frames longer than min_len seconds."""
    out, start = [], 0
    diffs = [sum(abs(a - b) for a, b in zip(frames[i], frames[i - 1])) / len(frames[i]) for i in range(1, len(frames))]
    for i, d in enumerate(diffs + [99], start=1):
        if d > 0.6:
            ln = (i - start) / fps
            if ln > min_len and start / fps < (len(frames) / fps - end_skip):
                out.append([round(start / fps, 1), round(i / fps, 1)])
            start = i
    return out


def loudness(path):
    r = sh(['ffmpeg', '-hide_banner', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'])
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S)
    return float(json.loads(m.group(0))['input_i']) if m else None


def silences(path, dur):
    r = sh(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=noise=-45dB:d=1.5', '-f', 'null', '-'])
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)] + [dur]
    return [[round(a, 1), round(b, 1)] for a, b in zip(st, en) if a > 0.5 and b < dur - 0.5]


def text_checks(txt, kind):
    res = {}
    low = txt.lower()
    res['banned_found'] = [c for c in BANNED if c in low]
    res['cliches_found'] = [c for c in CLICHES if c in low and c not in BANNED]
    res['money_mentions'] = MONEY.findall(txt)[:5]
    words = re.findall(r"[A-Za-z0-9']+", txt)
    first = re.split(r'(?<=[.!?])\s', txt.strip(), maxsplit=1)[0]
    res['hook_first_sentence'] = first[:160]
    res['hook_words'] = len(re.findall(r"[A-Za-z0-9']+", first))
    head = low[:max(80, int(len(low) * 0.15))]
    res['open_loop_in_first_15pct'] = [m for m in LOOP_MARKERS if m in head]
    res['questions'] = txt.count('?')
    res['word_count'] = len(words)
    return res


def contact_sheet(path, dur, out_dir, stem):
    os.makedirs(out_dir, exist_ok=True)
    cs = os.path.join(out_dir, f'{stem}_qa_sheet.jpg')
    n = 24
    sh(['ffmpeg', '-y', '-v', 'error', '-i', path, '-vf',
        f"fps={n / dur:.5f},scale=480:-2,drawtext=text='%{{pts\\:hms}}':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x4",
        '-frames:v', '1', cs])
    hk = os.path.join(out_dir, f'{stem}_qa_hook.jpg')
    sh(['ffmpeg', '-y', '-v', 'error', '-t', '3', '-i', path, '-vf', 'fps=2,scale=480:-2,tile=6x1',
        '-frames:v', '1', hk])
    return cs, hk


def run_auto(a):
    sp = SPEC[a.kind]
    w, h, dur, has_a = probe(a.video)
    fails, warns, info = [], [], {}
    info.update(width=w, height=h, duration=round(dur, 2))
    if (w, h) != sp['res']:
        fails.append(f'resolution {w}x{h} != {sp["res"][0]}x{sp["res"][1]}')
    if not sp['dur'][0] <= dur <= sp['dur'][1]:
        (fails if a.kind in ('short', 'story_short') else warns).append(f'duration {dur:.1f}s outside {sp["dur"]}')
    if not has_a:
        fails.append('no audio stream')

    frames = gray_frames(a.video)
    if frames:
        luma0 = sum(frames[0]) / len(frames[0])
        info['first_frame_luma'] = round(luma0, 1)
        if luma0 < 12:
            fails.append(f'first frame is black (luma {luma0:.1f}) - rule 5.6')
        st = stills(frames, 2, sp['still'], sp['hold'] + 1)
        info['still_runs'] = st
        if st:
            fails.append(f'{len(st)} static stretch(es) > {sp["still"]}s (dead zones): {st[:6]}')

    if has_a:
        L = loudness(a.video)
        info['lufs'] = L
        if L is None or not sp['lufs'][0] <= L <= sp['lufs'][1]:
            fails.append(f'loudness {L} LUFS outside {sp["lufs"]}')
        sil = silences(a.video, dur)
        info['silences'] = sil
        if sil:
            fails.append(f'silent gaps > 1.5s mid-video: {sil[:6]}')

    if a.words:
        wl = json.load(open(a.words))
        last = max(float(x[1]) for x in wl)
        info['last_word_t'] = round(last, 2)
        if a.kind == 'long' and dur - last < sp['hold']:
            fails.append(f'end-screen hold {dur - last:.1f}s < {sp["hold"]}s after last word (rule 5.6)')
        toks = [str(x[0]) for x in wl]
        bad = [t for t in toks if re.fullmatch(r'\d+(st|nd|rd|th)', t, re.I) or (re.search(r'[.,!?]{2,}', t) and not re.search(r'(\.\.\.|\?!)$', t))]
        if bad:
            fails.append(f'caption tokens to fix: {bad[:8]}')
        if a.kind == 'short' and wl and float(wl[0][1]) > 0.6:
            warns.append(f'voice starts at {wl[0][1]}s - hook should start < 0.5s')

    if a.script:
        sraw = open(a.script, 'rb').read(); ssha = hashlib.sha256(sraw).hexdigest()
        sp_ok = False
        for pth in glob.glob(os.path.join(QA_DIR, 'script', '*.json')):
            try:
                j = json.load(open(pth)); sp_ok |= (j.get('status') == 'PASS' and j.get('voice_sha256') == ssha and bool(j.get('user_approved')))
            except Exception:
                pass
        if not sp_ok:
            fails.append('script gate (rule 2.2) has no PASS + user approval for this exact script - script_gate.py, critic, --sign, his OK, --approve')
        raw = open(a.script, encoding='utf-8').read().splitlines()
        if a.script.endswith(('.yaml', '.yml')):   # Shorts: the voice = the "say:" lines
            raw = [m.group(1) for m in re.finditer(r'^\s*-?\s*say:\s*"(.*)"\s*$', '\n'.join(raw), re.M)]
        # voice lines only: no headings, notes, Persian, tables, cards
        t = '\n'.join(l for l in raw if l.strip() and not l.lstrip().startswith(('#', '>', '|', '[', '-', '*', '`'))
                      and not re.search(r'[\u0600-\u06FF]', l) and not re.match(r'^(True story|calm\.|Each line)', l))
        tc = text_checks(t, a.kind)
        info['script'] = tc
        if tc['banned_found']:
            fails.append(f'banned topics/phrases in script (rule 2.1): {tc["banned_found"]}')
        if tc['cliches_found']:
            warns.append(f'cliche phrases in script - replace or justify: {tc["cliches_found"]}')
        if tc['money_mentions']:
            fails.append(f'money in script (rule 1.2): {tc["money_mentions"]}')
        if not tc['open_loop_in_first_15pct']:
            warns.append('no open-loop marker in the first 15% of the script')
        hs = os.path.join(ROOT, 'skills', 'instagram-agent', 'ig-reel', 'hookscore.py')
        if os.path.exists(hs):
            r = sh([sys.executable, hs, '--hook', tc['hook_first_sentence'], '--json'])
            try:
                info['hookscore'] = json.loads(r.stdout)
            except Exception:
                info['hookscore'] = r.stdout[-400:]

    if a.meta:
        m = open(a.meta, encoding='utf-8').read()
        mr = os.path.join(QA_DIR, 'meta', os.path.basename(os.path.dirname(os.path.abspath(a.meta))) + '_meta.json')
        mj = json.load(open(mr)) if os.path.exists(mr) else {}
        if mj.get('status') != 'PASS' or mj.get('sha256') != hashlib.sha256(m.encode('utf-8')).hexdigest():
            fails.append('metadata gate (rule 2.6) not PASS for this exact metadata.md - run meta_gate.py + critic + sign')
        ml = m.lower()
        for p in ['instagram', 'youtube', 'tiktok']:
            if p not in ml:
                fails.append(f'delivery text missing {p} (rule 1.4)')
        if a.kind == 'long' and not re.search(r'\b0:00\b', m):
            fails.append('long: no chapters (0:00 ...) in the description (rule 1.4)')
        mc = [c for c in CLICHES if c in ml]
        if mc:
            warns.append(f'cliches in posting text: {mc}')
        if MONEY.search(m):
            fails.append('money in posting text (rule 1.2)')
    else:
        warns.append('no --meta given: delivery text (rule 1.4) not checked')

    stem = os.path.splitext(os.path.basename(a.video))[0]
    cs, hk = contact_sheet(a.video, dur, a.out or os.path.dirname(os.path.abspath(a.video)), stem)
    digest = sha256(a.video)
    rep = dict(video=os.path.abspath(a.video), kind=a.kind, sha256=digest,
               checked=datetime.datetime.now().isoformat(timespec='seconds'),
               auto=dict(fails=fails, warns=warns, info=info), contact_sheet=cs, hook_frames=hk,
               manual=None, status='FAIL' if fails else 'NEEDS_CRITIC')
    os.makedirs(QA_DIR, exist_ok=True)
    rp = os.path.join(QA_DIR, f'{stem}_{digest[:12]}.json')
    json.dump(rep, open(rp, 'w'), indent=1)
    print(f'REPORT  {rp}\nSTATUS  {rep["status"]}')
    for f in fails:
        print('  FAIL ', f)
    for f in warns:
        print('  warn ', f)
    print(f'LOOK AT {cs}\n        {hk}')
    tmpl = dict(critic_notes='timestamps + what a cold viewer feels',
                scores={k: 0 for k in MANUAL_KEYS['scores']},
                checks={k: False for k in MANUAL_KEYS['checks']},
                waived_auto=[], fixed=[])
    print('MANUAL TEMPLATE (fill after the reel-critic pass, every score >= 7, every check true):')
    print(json.dumps(tmpl, indent=1))
    return 1 if fails else 0


def run_sign(a):
    digest = sha256(a.video)
    stem = os.path.splitext(os.path.basename(a.video))[0]
    rp = os.path.join(QA_DIR, f'{stem}_{digest[:12]}.json')
    if not os.path.exists(rp):
        sys.exit(f'no auto report for this exact file ({rp}) - run step 1 first')
    rep = json.load(open(rp))
    man = json.load(open(a.sign))
    errs = []
    waived = set(man.get('waived_auto', []))
    open_fails = [f for f in rep['auto']['fails'] if not any(w and w in f for w in waived)]
    if open_fails:
        errs.append(f'auto fails not fixed / not waived with reason: {open_fails}')
    for k in MANUAL_KEYS['scores']:
        if man.get('scores', {}).get(k, 0) < 7:
            errs.append(f'score {k} = {man.get("scores", {}).get(k, 0)} < 7')
    for k in MANUAL_KEYS['checks']:
        if man.get('checks', {}).get(k) is not True:
            errs.append(f'check not done: {k}')
    if len(man.get('critic_notes', '')) < 40:
        errs.append('critic_notes too short - write the real cold-viewer pass with timestamps')
    rep['manual'] = man
    rep['status'] = 'FAIL' if errs else 'PASS'
    rep['signed'] = datetime.datetime.now().isoformat(timespec='seconds')
    rep['sign_errors'] = errs
    json.dump(rep, open(rp, 'w'), indent=1)
    print(f'STATUS {rep["status"]}  {rp}')
    for e in errs:
        print('  ', e)
    return 0 if not errs else 1


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('--kind', choices=['short', 'long', 'story_short'])
    p.add_argument('--words')
    p.add_argument('--script')
    p.add_argument('--meta')
    p.add_argument('--out')
    p.add_argument('--sign')
    a = p.parse_args()
    if a.sign:
        sys.exit(run_sign(a))
    if not a.kind:
        sys.exit('--kind short|long is required')
    sys.exit(run_auto(a))
