#!/usr/bin/env python3
"""script_gate.py - STRICT gate for the SCRIPT + HOOK, before ANY voice credit is spent (rules 2.1-2.5).
Works for Shorts (voice = reels/<name>.yaml "say:" lines) and longs (voice = scenarios/longs/<name>/script.md).

1. AUTO:  python3 script_gate.py --kind short|long --voice <yaml|script.md> --scenario <scenario.md> [--refs refs/*.txt]
   scenario.md must hold:  "## Hooks" (>= 3 options, 3 families, one marked "<- PICKED", each with its template id T..),
   a "parts:" line (T.. / L.. / R.. / B.. / W.. / P.. / E.. ids), a "tool:" line (the 1 tool to use today),
   "## Real facts" (every number in the voice must be in it or on a [CARD]).
2. CRITIC: read it as a cold viewer (sound on AND sound off), every score >= 8, then
3. SIGN:  python3 script_gate.py --kind .. --voice .. --scenario .. --sign manual.json -> PASS in skills/library/qa/script/
The hook .claude/hooks/qa_guard.py refuses ElevenLabs speech for text that is not in a PASS script,
and qa_gate.py (video) requires this PASS too.
"""
import argparse, datetime, glob, hashlib, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
QA = os.path.join(ROOT, 'skills', 'library', 'qa', 'script')
HOOKSCORE = os.path.join(ROOT, 'skills', 'instagram-agent', 'ig-reel', 'hookscore.py')
HUMAN = os.path.join(ROOT, 'skills', 'instagram-agent', 'ig-human', 'humanize.py')
ORIG = os.path.join(ROOT, 'skills', 'reel-studio', 'scripts', 'originality.py')
SPEC = {
    'short': dict(wps=2.7, words=(120, 150), hook_words=10, rehook_by_s=5.0, rehook_gap_s=8.0, sent_max=16, hook_min=70),
    'long':  dict(wps=2.25, words=(500, 1100), hook_words=12, rehook_by_s=15.0, rehook_gap_s=45.0, sent_max=20, hook_min=60),
    # no-narrator format (66-day series, user 16 Dec): only the shadow speaks, Dee acts in silence -> few words, long silent beats
    'dialogue': dict(wps=1.5, words=(40, 200), hook_words=10, rehook_by_s=8.0, rehook_gap_s=15.0, sent_max=14, hook_min=70),
    # full 66-day episode in that format (user 16 Dec: Dee AND the shadow speak, no narrator): dialogue + silent acting beats
    'dialogue_long': dict(wps=1.6, words=(300, 750), hook_words=12, rehook_by_s=12.0, rehook_gap_s=40.0, sent_max=14, hook_min=60),
    # few-words episode (user 16 Dec, v2 "they talk too much"): pictures + real clips carry it; they speak only to make it clear,
    # the shadow tempts in 1-2 short sentences -> ~0.9 spoken words per second of video
    'silent_long': dict(wps=0.9, words=(120, 400), hook_words=12, rehook_by_s=15.0, rehook_gap_s=60.0, sent_max=14, hook_min=60),
    # E&S STORY FORMULA (user 16 Dec, `library/archive/references/esarchives-formula.md`): a short film told by picture, ~60-150
    # spoken words in ~3:20, lines of 2-9 words (villain permission / hero admission / helper kindness), ~0.3 words per second
    # story SHORT (user 16 Dec, "IT STARTS WITH ONE"): a ~40 s film told by picture, 4-6 spoken lines (shadow tempts, Dee answers once)
    'story_short': dict(wps=0.6, words=(12, 60), hook_words=8, rehook_by_s=12.0, rehook_gap_s=30.0, sent_max=9, hook_min=70),
    'story_long': dict(wps=0.3, words=(40, 220), hook_words=10, rehook_by_s=15.0, rehook_gap_s=60.0, sent_max=9, hook_min=60),
}
GREETING = re.compile(r"^(hi|hey|hello|welcome|what's up|so,? today|today i|in this video|in today's|let me|before we start)", re.I)
BANNED = ["10 habits", "wake up at 5", "weak men", "strong men", "dopamine detox", "1% better", "nobody is coming to save you"]
CLICHE = ["here's the thing", "let's dive", "game changer", "game-changer", "level up", "unlock", "journey", "hustle",
          "grind", "no excuses", "comfort zone", "mindset is everything", "the secret", "life-changing", "trust the process",
          "consistency is key", "be the best version", "at the end of the day", "it's not rocket science"]
ENDING_BAN = ["follow for part", "follow for more", "subscribe for more", "like and subscribe", "smash that", "see you in the next"]
LOOP = ["?", "but ", "until", "here's why", "wait", "the reason", "what happened", "later", "by the end", "turns out",
        "except", "the problem", "the one ", "what actually", "how not", "why ", "nobody", "then ", "so what", "instead",
        "the part", "something"]
MONEY = re.compile(r"[$€£]\s?\d|\b\d+\s?(usd|dollars?|euros?|k)\b|\bbalance\b|\bprofit\b|\bmy account\b", re.I)
MANUAL = ['hook_stops_the_thumb', 'open_loop_strength', 'retention_every_beat', 'clarity_one_idea', 'originality_our_angle',
          'value_mechanism_plus_tool', 'ending', 'honesty_only_real']
CHECKS = ['sound_off_works_hook_on_screen', 'payoff_closes_the_hook_loop', 'every_fact_checked_with_source',
          'only_his_real_life_nothing_dramatised', 'no_filler_beat_left', 'new_technique_tried_or_named',
          'one_comment_ask_only', 'parts_library_used']
NUMWORDS = {'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8',
            'nine': '9', 'ten': '10', 'eleven': '11', 'twelve': '12', 'fifteen': '15', 'twenty': '20', 'thirty': '30',
            'forty': '40', 'fifty': '50', 'sixty': '60', 'ninety': '90', 'hundred': '100'}


def voice_lines(path):
    t = open(path, encoding='utf-8').read()
    if path.endswith(('.yaml', '.yml')):
        return [m.group(1) for m in re.finditer(r'^\s*-?\s*say:\s*"(.*)"\s*$', t, re.M)], {}
    lines, chapters, cur = [], {}, None
    for l in t.splitlines():
        s = l.strip()
        if s.startswith('## '): cur = s[3:]; chapters[cur] = len(lines); continue
        if not s or s.startswith(('#', '>', '|', '[', '-', '*', '`')) or re.search(r'[؀-ۿ]', s): continue
        if re.match(r'^(True story|calm\.|Each line|Format:|Origin:)', s): continue
        if cur is None: continue
        s = re.sub(r'^[A-Z][A-Z ]{1,14}:\s*', '', s)      # dialogue scripts: drop the speaker tag (SHADOW: ...)
        if s: lines.append(s)
    return lines, chapters


def wl(s):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'%-]*", s)


def sentences(text):
    return [x.strip() for x in re.split(r'(?<=[.!?])\s+', text) if x.strip()]


def nums(text):
    out = set(re.findall(r'\d+', text))
    for w in wl(text.lower()):
        if w in NUMWORDS: out.add(NUMWORDS[w])
    return out


def hookscore(h):
    try:
        return json.loads(subprocess.run([sys.executable, HOOKSCORE, '--hook', h, '--json'], capture_output=True, text=True).stdout)
    except Exception:
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kind', choices=['short', 'long', 'dialogue', 'dialogue_long', 'silent_long', 'story_long', 'story_short'], required=True); ap.add_argument('--voice', required=True)
    ap.add_argument('--scenario', required=True); ap.add_argument('--refs', nargs='*', default=[]); ap.add_argument('--sign')
    ap.add_argument('--approve', help='rule 2.2: the USER\'s own final OK, his words quoted; only after he said it')
    a = ap.parse_args(); sp = SPEC[a.kind]
    name = os.path.splitext(os.path.basename(a.voice))[0]
    if name == 'script': name = os.path.basename(os.path.dirname(os.path.abspath(a.voice)))
    os.makedirs(QA, exist_ok=True); rp = os.path.join(QA, f'{name}_script.json')
    vsha = hashlib.sha256(open(a.voice, 'rb').read()).hexdigest(); ssha = hashlib.sha256(open(a.scenario, 'rb').read()).hexdigest()

    if a.approve:
        rep = json.load(open(rp))
        if rep.get('status') != 'PASS' or (rep['voice_sha256'], rep['scenario_sha256']) != (vsha, ssha):
            sys.exit('approve refused: needs a signed PASS for this exact script + scenario first')
        rep['user_approved'] = {'quote': a.approve, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
        json.dump(rep, open(rp, 'w'), indent=1); print('APPROVED by user', rp); sys.exit(0)
    if a.sign:
        rep = json.load(open(rp)); man = json.load(open(a.sign)); errs = []
        if (rep['voice_sha256'], rep['scenario_sha256']) != (vsha, ssha): errs.append('script / scenario changed after the auto check - run again')
        if rep['status'] == 'FAIL': errs.append('auto stage FAILED')
        for k in MANUAL:
            if man.get('scores', {}).get(k, 0) < 8: errs.append(f'{k} = {man.get("scores", {}).get(k, 0)} < 8')
        for k in CHECKS:
            if man.get('checks', {}).get(k) is not True: errs.append(f'check not done: {k}')
        if len(man.get('critic_notes', '')) < 80: errs.append('critic_notes missing (beat-by-beat cold read)')
        rep.update(manual=man, sign_errors=errs, status='FAIL' if errs else 'PASS', signed=datetime.datetime.now().isoformat(timespec='seconds'))
        json.dump(rep, open(rp, 'w'), indent=1); print('STATUS', rep['status'], rp)
        for e in errs: print('  ', e)
        sys.exit(1 if errs else 0)

    lines, chapters = voice_lines(a.voice)
    text = ' '.join(lines); low = text.lower(); W = wl(text); sc = open(a.scenario, encoding='utf-8').read()
    fails, warns, info = [], [], {}
    info.update(words=len(W), est_seconds=round(len(W) / sp['wps'], 1), lines=len(lines))
    if not lines: fails.append('no voice lines found'); lines = ['']

    # ---------- HOOK ----------
    hook = sentences(lines[0])[0] if lines[0] else ''
    if a.kind in ('long', 'dialogue_long', 'silent_long', 'story_long', 'story_short'): hook = ' '.join(sentences(' '.join(lines[:2]))[:2])
    info['hook'] = hook
    hw = len(wl(sentences(hook)[0] if hook else ''))
    if hw > sp['hook_words']: fails.append(f'hook first sentence {hw} words > {sp["hook_words"]} (must land in < 3 s)')
    if GREETING.search(hook): fails.append('hook starts with a greeting / preamble')
    hs = hookscore(hook); info['hookscore'] = hs.get('score'); info['hook_weakest'] = hs.get('weakest')
    if hs.get('score', 0) < sp['hook_min']: fails.append(f'hookscore {hs.get("score")} < {sp["hook_min"]} (weakest: {hs.get("weakest")}) - rewrite or pick another')
    hsec = re.search(r'^## Hooks[^\n]*\n(.*?)(?=^## |\Z)', sc, re.S | re.M)
    opts = re.findall(r'^\s*-\s*(.+)$', hsec.group(1), re.M) if hsec else []
    info['hook_options'] = len(opts)
    if len(opts) < 3: fails.append(f'{len(opts)} hook options in scenario (need >= 3 from 3 families, rule 01-hook)')
    fam = set(re.findall(r'\bT\d+\b', hsec.group(1))) if hsec else set()
    if len(fam) < 3: fails.append(f'hook options name {len(fam)} template ids (need 3 different T.. ids)')
    if hsec and 'PICKED' not in hsec.group(1): fails.append('no hook marked "<- PICKED"')
    scored = []
    for o in opts:
        q = re.search(r'"([^"]+)"', o)
        if q: scored.append((hookscore(q.group(1)).get('score', 0), q.group(1), 'PICKED' in o))
    info['hook_option_scores'] = scored
    if scored and max(scored)[0] > max((s for s in scored if s[2]), default=(0,))[0] + 8:
        warns.append('picked hook scores > 8 below the best option - justify in critic_notes')

    # ---------- OPEN LOOP + RE-HOOKS ----------
    first = ' '.join(wl(low)[: int(sp['rehook_by_s'] * sp['wps']) + 3])
    head15 = low[: max(80, int(len(low) * 0.15))]
    if not any(m in head15 for m in LOOP): fails.append('no open loop in the first 15 %')
    t_words, marks = 0, [0.0]
    for l in lines:
        for s in sentences(l):
            t_words += len(wl(s))
            if any(m in s.lower() for m in LOOP) or s.endswith('?'): marks.append(t_words / sp['wps'])
    first_re = next((m for m in marks[1:] if m > len(wl(hook)) / sp['wps']), None)
    info['first_rehook_s'] = round(first_re, 1) if first_re else None
    if a.kind in ('short', 'dialogue') and (first_re is None or first_re > sp['rehook_by_s'] + 2.0):
        fails.append(f'no re-hook / new question by second {sp["rehook_by_s"]:.0f} (found at {first_re and round(first_re, 1)} s, rule 2.2)')
    gaps = [(round(x, 1), round(y - x, 1)) for x, y in zip(marks, marks[1:] + [t_words / sp['wps']]) if y - x > sp['rehook_gap_s']]
    info['rehook_gaps'] = gaps
    if gaps: fails.append(f'stretches without a re-hook / loop > {sp["rehook_gap_s"]:.0f} s: {gaps[:5]}')
    if a.kind in ('long', 'dialogue_long', 'silent_long', 'story_long', 'story_short') and chapters:
        for ch, i in chapters.items():
            if i < len(lines) and not any(m in ' '.join(lines[i:i + 2]).lower() for m in LOOP):
                warns.append(f'chapter "{ch}" opens without a loop / question (R8)')
    # payoff closes the hook loop: words of the hook come back in the last 25 %
    tail = ' '.join(wl(low)[int(len(W) * 0.75):]); hk = {w for w in wl(hook.lower()) if len(w) > 3}
    if hk and not any(w in tail for w in hk): fails.append('ending never calls back the hook (big loop not closed)')

    # ---------- LENGTH + LINES ----------
    lo, hi = sp['words']
    if not lo <= len(W) <= hi: fails.append(f'{len(W)} words outside {lo}-{hi} (~{len(W) / sp["wps"]:.0f} s, rule 2.3)')
    longs = [s for s in sentences(text) if len(wl(s)) > sp['sent_max']]
    if longs: fails.append(f'{len(longs)} sentence(s) > {sp["sent_max"]} words (hard to say / hear): {longs[0][:70]}...')

    # ---------- CONTENT ----------
    b = [x for x in BANNED if x in low]
    if b: fails.append(f'banned topics (rule 2.1): {b}')
    c = [x for x in CLICHE if x in low]
    if c: fails.append(f'cliches: {c}')
    if MONEY.search(text): fails.append('money in the script (rule 1.2)')
    try:
        hr = json.loads(subprocess.run([sys.executable, HUMAN, '-', '--json'], input=text, capture_output=True, text=True).stdout)['report']
        hi_ = [x.get('find') for x in hr['lexical']] + [x if isinstance(x, str) else x.get('name') for x in hr.get('structures', [])]
        if hi_: fails.append(f'humanizer finds: {hi_}')
    except Exception as e:
        warns.append(f'humanizer not run: {e}')
    cards = re.findall(r'\[CARD (?:STUDY|BOOK):[^\]]+\]', open(a.voice, encoding='utf-8').read() + sc)
    study = cards or re.findall(r'(?i)study:\s*[A-Z][a-z]+.*\d{4}', sc)
    if not study: fails.append('no named study / book (rule 2.2: every video = 1 real mechanism with its source)')
    for cd in cards:
        if not re.search(r'\d{4}', cd): fails.append(f'card without a year: {cd[:60]}')
    if not re.search(r'(?im)^.*\btool\b.*:', sc): fails.append('scenario has no "tool:" line (1 tool to use today)')
    facts = re.search(r'^## Real facts[^\n]*\n(.*?)(?=^## |\Z)', sc, re.S | re.M)
    pool = nums((facts.group(1) if facts else '') + ' '.join(cards) + ' ' + sc)
    unbacked = sorted(n for n in nums(text) - pool if n not in ('0', '1', '2', '3'))
    if unbacked: fails.append(f'numbers in the voice not backed in "## Real facts" or a card: {unbacked}')
    if not facts: (fails if 'his' in sc.lower() or a.kind in ('long', 'dialogue_long', 'silent_long', 'story_long', 'story_short') else warns).append('no "## Real facts" section')
    if not re.search(r'(?im)^\s*parts?:.*\bT\d+', sc): fails.append('no "parts:" line with template ids (rule 2.2)')
    if a.refs:
        r = subprocess.run([sys.executable, ORIG, a.voice] + a.refs, capture_output=True, text=True)
        info['originality'] = r.stdout[-300:]
        if 'FAIL' in r.stdout or 'REVIEW' in r.stdout: fails.append('originality.py: REVIEW / FAIL vs the references')
    else:
        warns.append('no --refs: originality not checked (fine only when nothing was used as inspiration)')

    # ---------- ENDING ----------
    last = sentences(lines[-1])[-1] if lines[-1] else ''
    eb = [x for x in ENDING_BAN if x in low]
    if eb: fails.append(f'banned ending lines: {eb}')
    if low.count('comment') > 1: fails.append('more than one comment ask')
    if not (last.endswith('?') or len(wl(last)) <= 10): fails.append(f'ending is neither a one-word-answer question nor a short strong line: "{last}"')
    if a.voice.endswith(('.yaml', '.yml')):
        m = re.search(r'^tail:\s*([\d.]+)', open(a.voice).read(), re.M)
        if m and float(m.group(1)) > 1.0: fails.append(f'end tail {m.group(1)} s > 1 s (rule 2.5)')

    rep = dict(name=name, kind=a.kind, voice=os.path.abspath(a.voice), scenario=os.path.abspath(a.scenario), voice_sha256=vsha,
               scenario_sha256=ssha, voice_text=text, checked=datetime.datetime.now().isoformat(timespec='seconds'),
               fails=fails, warns=warns, info=info, status='FAIL' if fails else 'NEEDS_CRITIC')
    json.dump(rep, open(rp, 'w'), indent=1)
    print(f'{info["words"]} words ~{info["est_seconds"]} s · hook "{hook[:70]}" hookscore {info["hookscore"]}')
    for f in fails: print('FAIL', f)
    for w in warns: print('warn', w)
    print('STATUS', rep['status'], rp)
    print('MANUAL TEMPLATE (every score >= 8):')
    print(json.dumps(dict(critic_notes='', scores={k: 0 for k in MANUAL}, checks={k: False for k in CHECKS}), indent=1))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
