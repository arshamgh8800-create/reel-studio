#!/usr/bin/env python3
"""meta_gate.py - STRICT gate for titles, description, tags + IG / TikTok captions (rule 2.6).

1. AUTO:  python3 meta_gate.py metadata.md --kind long|short --script script.md [--titles titles.md]
            [--thumbs skills/library/qa/thumbs/<video>_thumbs.json] [--dur SECONDS]
   titles.md = every title candidate, one per line starting with "- " (long: >= 8, short: >= 5).
   metadata.md must hold "### Titles" with lines "A: ...", "B: ...", "C: ..." (long: 3 for Test & compare,
   title A goes with thumbnail A ...; short: only A), "### Description", "### Tags", "## Instagram", "## TikTok".
2. CRITIC: read it as a cold viewer + as YouTube's misleading-metadata reviewer, fill the manual json, every score >= 8.
3. SIGN:  python3 meta_gate.py metadata.md --sign manual.json  -> PASS in skills/library/qa/meta/ (sha of metadata.md).
qa_gate.py (rule 1.10) FAILS a video whose metadata.md has no PASS for its exact sha -> the send hook blocks it.
Sources of the hard rules: YouTube Help (spam + deceptive practices / misleading metadata, hashtags, chapters, tags,
Test & compare titles) + our rulebook (1.2, 1.4, 2.1, 2.6).
"""
import argparse, datetime, hashlib, json, os, re, subprocess, sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
QA = os.path.join(ROOT, 'skills', 'library', 'qa', 'meta')
HUMAN = os.path.join(ROOT, 'skills', 'instagram-agent', 'ig-human', 'humanize.py')
CAPTION = os.path.join(ROOT, 'skills', 'instagram-agent', 'ig-caption', 'caption.py')
STOP = set("""a an the i i'm my me you your is are was were am be been this that it it's of to in on for and or but now
have has had with at so as if do did not no what when how why who all one can just than then there they we our us
he she his her them from by about into out up""".split())
CLICKBAIT = ["shocking", "insane", "you won't believe", "gone wrong", "must watch", "secret", "ultimate", "life-changing",
             "life changing", "100% works", "guaranteed", "nobody tells you", "this will change your life", "mind-blowing",
             "crazy", "exposed", "the truth about", "don't skip", "watch till the end", "watch until the end"]
BANNED = ["10 habits", "wake up at 5", "weak men", "strong men", "dopamine detox", "1% better", "nobody is coming to save you"]
AI_TELLS = ["delve", "journey", "testament", "tapestry", "landscape", "robust", "showcase", "underscore", "pivotal",
            "crucial", "elevate", "embark", "unlock", "game-changer", "game changer", "in today's video", "let's dive",
            "here's the thing", "whether you're", "at its core", "the real question", "navigate", "realm", "harness"]
MONEY = re.compile(r"[$€£]\s?\d|\b\d+\s?(usd|dollars?|euros?)\b|\bbalance\b|\bprofit of\b|\bmade \$", re.I)
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿]')
SPEC = {
    'long':  dict(title_max=60, n_titles=3, min_cands=8, desc_words=200, tags=(8, 15), ig_tags=5),
    'short': dict(title_max=70, n_titles=1, min_cands=5, desc_words=40, tags=(5, 12), ig_tags=5),
}
MANUAL = {
    'title': ['curiosity_gap', 'clarity_in_1s', 'truthful_video_delivers_it', 'search_or_browse_fit', 'adds_to_thumbnail'],
    'description': ['first_2_lines_hook', 'value_and_honesty', 'reads_human'],
    'tags': ['relevance'],
    'captions': ['ig_hook_first_line', 'tiktok_hook'],
}
CHECKS = ['every_title_promise_is_in_the_video', 'no_misleading_metadata', 'sources_named', 'creator_credited_if_used',
          'altered_content_yes_if_ai', 'one_bias_from_marketing_psychology_used', 'humanizer_pass_done',
          'titles_are_big_swings_not_word_swaps']


def words(s):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'%-]*", s)


def content(s):
    return {w.lower().strip("'") for w in words(s)} - STOP


def stem(w):
    for suf in ('ing', 'ed', 'es', 's'):
        if w.endswith(suf) and len(w) > len(suf) + 2: return w[:-len(suf)]
    return w


CORE_TAGS = ['discipline', 'selfimprovement', 'habits']   # rule 2.6: on EVERY video, first, in this order


def section(md, head, level='###'):
    m = re.search(rf'^{level} {re.escape(head)}[^\n]*\n(.*?)(?=^#{{2,3}} |\Z)', md, re.S | re.M)
    return m.group(1).strip() if m else None


def human_issues(text):
    try:
        r = subprocess.run([sys.executable, HUMAN, '-', '--json'], input=text, capture_output=True, text=True)
        rep = json.loads(r.stdout)['report']
        return [x.get('find') or x.get('name') for k in ('lexical', 'typographic', 'invisible') for x in rep[k]] + \
               [x if isinstance(x, str) else x.get('name', str(x)) for x in rep.get('structures', [])]
    except Exception as e:
        return [f'humanize.py failed: {e}']


def title_fails(t, kind, script_c, thumb_text=None):
    sp = SPEC[kind]; f = []; low = t.lower()
    if len(t) > sp['title_max']: f.append(f'{len(t)} chars > {sp["title_max"]} (cut off on phones)')
    if len(t) < 20: f.append('too short to carry a promise (< 20 chars)')
    if kind == 'long' and '#' in t: f.append('hashtag in a long title')
    if kind == 'short' and '#shorts' not in low: f.append('Shorts title needs #Shorts')
    caps = [w for w in words(t) if len(w) > 4 and w.isupper()]
    if caps: f.append(f'ALL-CAPS words {caps} (shouting = spam signal)')
    if re.search(r'[!?]{2,}|!', t): f.append('"!" or "?!" = clickbait tone')
    if EMOJI.search(t): f.append('emoji in title')
    if '|' in t or t.count(':') > 1: f.append('pipe / double colon chain')
    if len(words(t)) > 12: f.append(f'{len(words(t))} words > 12')
    cb = [c for c in CLICKBAIT + BANNED if c in low]
    if cb: f.append(f'clickbait / banned: {cb}')
    ai = [c for c in AI_TELLS if c in low]
    if ai: f.append(f'AI-tell words: {ai}')
    if MONEY.search(t): f.append('money in title (rule 1.2)')
    head = t[:40]
    if not re.search(r'\d', head) and not (content(head) & script_c):
        f.append('first 40 chars have no number and no concrete word from the video')
    tc = {stem(w) for w in content(t.replace('#Shorts', ''))}; sc = {stem(w) for w in script_c}
    miss = sorted(tc - sc)
    if tc and len(miss) / len(tc) > 0.3:
        f.append(f'promise not in the video (misleading-metadata risk): {miss} not said in the script')
    if thumb_text:
        th = content(' '.join(thumb_text))
        if th and len(th & content(t)) / len(th) > 0.5: f.append(f'repeats its thumbnail text {sorted(th & content(t))}')
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('meta'); ap.add_argument('--kind', choices=['long', 'short']); ap.add_argument('--script')
    ap.add_argument('--titles'); ap.add_argument('--thumbs'); ap.add_argument('--dur', type=float); ap.add_argument('--sign')
    a = ap.parse_args()
    os.makedirs(QA, exist_ok=True)
    vid = os.path.basename(os.path.dirname(os.path.abspath(a.meta)))
    rp = os.path.join(QA, f'{vid}_meta.json')
    digest = hashlib.sha256(open(a.meta, 'rb').read()).hexdigest()

    if a.sign:
        rep = json.load(open(rp)); man = json.load(open(a.sign)); errs = []
        if rep['sha256'] != digest: errs.append('metadata.md changed after the auto check - run it again')
        if rep['status'] == 'FAIL': errs.append('auto stage FAILED')
        for grp, keys in MANUAL.items():
            for k in keys:
                v = man.get('scores', {}).get(grp, {}).get(k, 0)
                if v < 8: errs.append(f'{grp}.{k} = {v} < 8')
        for k in CHECKS:
            if man.get('checks', {}).get(k) is not True: errs.append(f'check not done: {k}')
        if len(man.get('critic_notes', '')) < 60: errs.append('critic_notes missing')
        vq = man.get('vidiq_title_scores', {})
        low = {k: v for k, v in vq.items() if isinstance(v, (int, float)) and v < 60}
        if low: errs.append(f'vidIQ title score < 60: {low} - replace from the next-best candidate')
        rep.update(manual=man, sign_errors=errs, status='FAIL' if errs else 'PASS', signed=datetime.datetime.now().isoformat(timespec='seconds'))
        json.dump(rep, open(rp, 'w'), indent=1); print('STATUS', rep['status'], rp)
        for e in errs: print('  ', e)
        sys.exit(1 if errs else 0)

    kind = a.kind or 'long'; sp = SPEC[kind]
    md = open(a.meta, encoding='utf-8').read()
    script = open(a.script, encoding='utf-8').read() if a.script else ''
    script_voice = '\n'.join(l for l in script.splitlines() if not re.search(r'[؀-ۿ]', l))
    script_c = content(script_voice)
    fails, warns, info = {}, [], {}

    def F(group, msg): fails.setdefault(group, []).append(msg)

    left = re.findall(r'<<WRITE[^>]*>>', md)
    if left: F('skeleton', f'{len(left)} <<WRITE>> placeholders left from meta_engine.py')

    # ---------- titles ----------
    tsec = section(md, 'Titles') or section(md, 'Title')
    finals = re.findall(r'^\s*([A-C]):\s*(.+)$', tsec or '', re.M)
    if not finals and tsec: finals = [('A', tsec.splitlines()[0].strip())]
    info['titles'] = finals
    if len(finals) != sp['n_titles']:
        F('title', f'{len(finals)} final title(s); a {kind} needs {sp["n_titles"]} ("A: ..." lines under ### Titles; Test & compare = up to 3, winner by watch time)')
    thumb_txt = {}
    if a.thumbs and os.path.exists(a.thumbs):
        tr = json.load(open(a.thumbs)); by = {c['file']: c for c in tr['candidates']}
        for L, fi in zip('ABC', tr.get('finalists', [])): thumb_txt[L] = by.get(fi['file'], {}).get('text')
    elif kind == 'long':
        F('title', 'no thumbnail gate report given (--thumbs): titles must be checked against their thumbnails')
    for L, t in finals:
        for x in title_fails(t, kind, script_c, thumb_txt.get(L)): F('title', f'{L} "{t}": {x}')
    for i in range(len(finals)):
        for j in range(i + 1, len(finals)):
            A, B = content(finals[i][1]), content(finals[j][1])
            if A and B and len(A & B) / len(A | B) > 0.4:
                F('title', f'titles {finals[i][0]} and {finals[j][0]} are word swaps, not big swings (test gives no winner)')
    cands = []
    if a.titles and os.path.exists(a.titles):
        cands = [l[2:].strip() for l in open(a.titles, encoding='utf-8') if l.startswith('- ')]
    info['title_candidates'] = len(cands)
    if len(cands) < sp['min_cands']:
        F('title', f'only {len(cands)} title candidates (need >= {sp["min_cands"]} in titles.md so the best can win)')
    cand_res = [dict(title=c, fails=title_fails(c, kind, script_c)) for c in cands]
    info['candidates'] = cand_res
    for L, t in finals:
        if cands and t not in cands: F('title', f'{L} is not one of the candidates in titles.md')

    # ---------- description ----------
    d = section(md, 'Description')
    if not d: F('description', 'no ### Description')
    else:
        d = d.strip('`\n ')
        dw = words(d); info['desc_words'] = len(dw)
        if len(d) > 5000: F('description', f'{len(d)} chars > 5000 (YouTube limit)')
        if len(dw) < sp['desc_words']: F('description', f'{len(dw)} words < {sp["desc_words"]}')
        first = d[:150]
        if re.search(r'https?://|#\w', first): F('description', 'link or hashtag in the first 150 chars (the part people see)')
        tw = set().union(*[content(t) for _, t in finals]) if finals else set()
        if tw and not (content(first) & tw): F('description', 'first 150 chars share no word with the title (no search / promise match)')
        tags_line = [l for l in d.splitlines() if l.strip()][-1]
        hs = re.findall(r'#(\w+)', d); info['hashtags'] = hs
        if len(hs) != 5: F('description', f'{len(hs)} hashtags (rule 2.6, user 14 Dec: exactly 5 = 3 core + 2 for this video)')
        core = ['shorts', 'selfimprovement', 'discipline'] if 'shorts' in [h.lower() for h in hs[:1]] else CORE_TAGS   # Shorts core (user 15 Dec)
        if [h.lower() for h in hs[:3]] != core: F('description', f'first 3 hashtags must be the core set #{" #".join(CORE_TAGS)} (same on every video, they show above the title)')
        if hs and not all(h in tags_line for h in hs): F('description', 'hashtags must sit together on the LAST line (first 3 show above the title)')
        if len(set(h.lower() for h in hs)) < len(hs): F('description', 'duplicate hashtag')
        if kind == 'short' and 'shorts' not in [h.lower() for h in hs]: F('description', 'Shorts: include #shorts')
        if kind == 'long' and a.dur:
            ch = [(m.group(1), m.group(2)) for m in re.finditer(r'^\s*((?:\d+:)?\d{1,2}:\d{2})\s+(.+)$', d, re.M)]
            ts = [sum(int(x) * 60 ** i for i, x in enumerate(reversed(c[0].split(':')))) for c in ch]
            info['chapters'] = ch
            if len(ts) < 3: F('description', 'chapters: need >= 3')
            elif ts[0] != 0: F('description', 'chapters: first must be 0:00')
            elif any(b - a_ < 10 for a_, b in zip(ts, ts[1:] + [a.dur])): F('description', 'chapters: each must be >= 10 s')
            elif ts != sorted(ts) or ts[-1] >= a.dur: F('description', 'chapters: not ascending / past the end')
        elif kind == 'long': warns.append('no --dur: chapters not checked')
        studies = re.findall(r'\[CARD (?:STUDY|BOOK):\s*([A-Z][A-Za-z\-]+)', script)
        miss = [s for s in studies if s not in d]
        if miss: F('description', f'source on screen but not named in the description: {miss} (rule 1.2)')
        urls = re.findall(r'https?://\S+', d)
        bad = [u for u in urls if re.search(r'bit\.ly|tinyurl|t\.co/|goo\.gl', u)]
        if bad: F('description', f'shortened links {bad} (spam policy risk)')
        cw = Counter(w.lower() for w in dw if w.lower() not in STOP and len(w) > 3)
        stuffed = [w for w, n in cw.items() if n >= 6 and n / max(1, len(dw)) > 0.03]
        if stuffed: F('description', f'keyword stuffing: {stuffed}')
        if MONEY.search(d): F('description', 'money (rule 1.2)')
        ai = [c for c in AI_TELLS + CLICKBAIT if c in d.lower()]
        if ai: F('description', f'AI-tell / clickbait words: {ai}')
        hi = [x for x in human_issues(d) if 'Hashtag wall' not in str(x)]   # rule 2.6: exactly 5 (user) wins
        if hi: F('description', f'humanizer finds: {hi}')
        if '?' not in '\n'.join(d.splitlines()[-4:]): F('description', 'no one-word-answer question near the end (comments)')
    if kind == 'long' and not re.search(r'Altered or synthetic content:\s*\**Yes', md):
        F('description', 'settings: "Altered or synthetic content: Yes" missing (AI voice)')

    # ---------- tags ----------
    tg = section(md, 'Tags')
    if not tg: F('tags', 'no ### Tags')
    else:
        tags = [x.strip() for x in tg.replace('\n', ',').split(',') if x.strip()]; info['tags'] = tags
        n = sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(0, len(tags) - 1)
        info['tag_chars'] = n
        if n > 500: F('tags', f'{n} chars > 500 (YouTube limit, spaces add quotes)')
        if not (sp['tags'][0] <= len(tags) <= sp['tags'][1]): F('tags', f'{len(tags)} tags (need {sp["tags"][0]}-{sp["tags"][1]})')
        if len({t.lower() for t in tags}) < len(tags): F('tags', 'duplicate tags')
        if any('#' in t for t in tags): F('tags', '"#" inside a tag')
        allc = {stem(w) for w in script_c | content(d or '') | set().union(*[content(t) for _, t in finals] or [set()])}
        off = [t for t in tags if not ({stem(w) for w in content(t)} & allc)]
        if off: F('tags', f'tags not about this video (misleading tags = spam): {off}')
        if finals and tags and not ({stem(w) for w in content(tags[0])} & {stem(w) for w in content(finals[0][1])}):
            F('tags', 'first tag must be the main keyword of title A')
        ai = [t for t in tags if any(b in t.lower() for b in BANNED + CLICKBAIT)]
        if ai: F('tags', f'banned / clickbait tags {ai}')

    # ---------- captions ----------
    ig = section(md, 'Instagram', '##')
    if ig:
        body = ig.split('\nAlt text:')[0].strip()
        try:
            r = subprocess.run([sys.executable, CAPTION, '-', '--json'], input=body, capture_output=True, text=True)
            cj = json.loads(r.stdout); info['ig_caption'] = cj.get('verdict')
            if cj.get('verdict') != 'READY': F('captions', f'IG caption.py verdict {cj.get("verdict")}: {[x for x in cj.get("fails", cj.get("issues", []))][:5]}')
        except Exception as e:
            F('captions', f'caption.py failed: {e}')
        ht = re.findall(r'#\w+', body)
        if len(ht) != sp['ig_tags']: F('captions', f'IG: {len(ht)} hashtags (rule 1.4: exactly {sp["ig_tags"]})')
        if len(body.split('\n')[0]) > 125: F('captions', 'IG: first line > 125 chars (hook cut by "more")')
        if 'Alt text:' not in ig: F('captions', 'IG: alt text missing')
        if 'Save this' not in body: F('captions', 'IG: "Save this for..." line missing (rule 1.4)')
        hi = [x for x in human_issues(body) if 'Hashtag wall' not in str(x)]   # rule 1.4: exactly 5 on IG wins
        if hi: F('captions', f'IG humanizer finds: {hi}')
        if MONEY.search(body): F('captions', 'IG: money')
    else:
        F('captions', 'no ## Instagram section')
    tk = section(md, 'TikTok', '##')
    if tk:
        th = re.findall(r'#\w+', tk)
        if not (3 <= len(th) <= 5): F('captions', f'TikTok: {len(th)} hashtags (3-5)')
        if '?' not in tk: F('captions', 'TikTok: no question')
        hi = human_issues(tk)
        if hi: F('captions', f'TikTok humanizer finds: {hi}')
    else:
        F('captions', 'no ## TikTok section')

    rep = dict(video=vid, kind=kind, meta=os.path.abspath(a.meta), sha256=digest, checked=datetime.datetime.now().isoformat(timespec='seconds'),
               fails=fails, warns=warns, info=info, status='FAIL' if fails else 'NEEDS_CRITIC')
    json.dump(rep, open(rp, 'w'), indent=1)
    for g, fs in fails.items():
        for x in fs: print(f'FAIL [{g}] {x}')
    for w in warns: print('warn', w)
    ok = [c['title'] for c in cand_res if not c['fails']]
    print(f'title candidates: {len(cands)}, auto-PASS: {len(ok)}'); [print('   ok:', t) for t in ok]
    print('STATUS', rep['status'], rp)
    tmpl = dict(critic_notes='', scores={g: {k: 0 for k in ks} for g, ks in MANUAL.items()}, checks={k: False for k in CHECKS},
                vidiq_title_scores={L: None for L, _ in finals})
    print('MANUAL TEMPLATE (every score >= 8):'); print(json.dumps(tmpl, indent=1))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
