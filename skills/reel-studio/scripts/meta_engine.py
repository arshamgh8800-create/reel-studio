#!/usr/bin/env python3
"""meta_engine.py - ENGINE 4b: builds the metadata.md SKELETON from the real material, so nothing is typed by hand twice.
  python3 meta_engine.py project.json            -> writes metadata.md (only if missing) + titles.md stub, prints chapters
  python3 meta_engine.py project.json --chapters -> only print chapters (to paste after a re-cut)
Automatic, from the material: chapters (longs: "## " headings of script.md -> first word time in words.json),
sources (every [CARD STUDY/BOOK]), credits ("credit:" lines of the scenario), settings block, file list, publish time.
Creative parts (titles, description story, captions) are left as <<WRITE ...>> - meta_gate.py FAILS while any is left.
"""
import argparse, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def norm(w): return re.sub(r"[^a-z0-9%']", '', w.lower())


NUM = {'1': 'one', '2': 'two', '66': 'sixty-six', '90': 'ninety', '0': 'zero', '100%': 'one hundred percent'}


def chapters(script_md, words_json, end_hold=0.0):
    W = json.load(open(words_json)); wn = [norm(w) for w, _ in W]
    out, pos = [], 0
    cur = None
    for line in open(script_md, encoding='utf-8'):
        s = line.strip()
        if s.startswith('## '):
            cur = re.sub(r'\s*\(.*\)\s*$', '', s[3:]).strip(); continue
        if cur is None or not s or s.startswith(('#', '>', '|', '[', '-', '*')) or re.search(r'[؀-ۿ]', s): continue
        first = [norm(x) for x in s.split()[:3]]
        hit = next((i for i in range(pos, len(wn) - 2) if wn[i:i + 3] == first), None)
        if hit is None: hit = next((i for i in range(pos, len(wn) - 1) if wn[i:i + 2] == first[:2]), None)
        if hit is not None:
            t = 0.0 if not out else float(W[hit][1])
            title = re.sub(r'^(COLD OPEN|CH\d+)\s*', '', cur).strip().title() or 'Intro'
            out.append((t, title)); pos = hit + 1
        cur = None
    return [(f'{int(t // 60)}:{int(t % 60):02d}', n) for t, n in out]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--chapters', action='store_true')
    a = ap.parse_args(); P = json.load(open(a.project)); kind = P['kind']; name = P['name']
    ch = chapters(P['voice_script'], P['words']) if kind == 'long' and os.path.exists(P.get('words', '')) else []
    if a.chapters:
        for t, n in ch: print(t, n)
        return
    meta = P['meta']; os.makedirs(os.path.dirname(meta), exist_ok=True)
    src = open(P['voice_script'], encoding='utf-8').read() + open(P['scenario'], encoding='utf-8').read()
    cards = sorted(set(re.findall(r'\[CARD (?:STUDY|BOOK):\s*([^\]]+)\]', src)))
    credits = re.findall(r'(?im)^\s*credit:\s*(.+)$', open(P['scenario'], encoding='utf-8').read())
    tags_hint = 'discipline, habit building'
    L = [f'# {name} - posting text (skeleton by meta_engine.py; fill every <<WRITE>>, then meta_gate.py)',
         f'File: {os.path.basename(P.get("video", name + ".mp4"))} · Publish: **{P.get("publish", "<<WRITE publish time, rule 1.5>>")}**', '']
    L += ['## YouTube',
          '### Titles (Test & compare: title A goes with thumbnail A; winner = watch time)' if kind == 'long' else '### Titles',
          'A: <<WRITE from titles.md>>'] + (['B: <<WRITE>>', 'C: <<WRITE>>'] if kind == 'long' else []) + ['']
    L += ['### Description', '<<WRITE first 150 chars = hook + title word, no link / hashtag>>', '', '<<WRITE 2-3 short story lines>>', '']
    if ch: L += ['Chapters'] + [f'{t} {n}' for t, n in ch] + ['']
    for c in credits: L += [c]
    if credits: L += ['']
    if cards: L += ['Sources'] + [f'- {c}' for c in cards] + ['']
    L += ['<<WRITE one-word-answer question>>', '', '#66days #discipline ' + ('#buildinpublic' if kind == 'long' else '#shorts'), '']
    L += ['### Tags', f'<<WRITE main keyword of title A first>>, {tags_hint}', '']
    L += ['### Settings', 'Category People & Blogs · Not made for kids · Altered or synthetic content: **Yes** (AI voice, animation) · Language English'
          + (' · Playlist **"66 Days"** · End screen on the last 15 s' if kind == 'long' else ''), '']
    L += ['### Pinned comment', '<<WRITE>>', '', '## Instagram', '<<WRITE hook line <= 125 chars>>', '', '<<WRITE story + numbered system>>', '',
          '<<WRITE one-word-answer question>>', '', 'Save this for <<WRITE>>', '', '#66days #discipline #habits #selfimprovement #buildinpublic', '',
          'Alt text: <<WRITE>>', 'Pinned first comment: <<WRITE>>', '', '## TikTok', '<<WRITE hook + question>> #66days #discipline #habits', '']
    if os.path.exists(meta):
        print('metadata.md exists - not overwritten. Chapters from the material:'); [print(t, n) for t, n in ch]
    else:
        open(meta, 'w').write('\n'.join(L)); print('wrote', meta)
    tl = P.get('titles')
    if tl and not os.path.exists(tl):
        open(tl, 'w').write(f'# {name} title candidates (meta gate input) - >= {8 if kind == "long" else 5}, one per line, "- " prefix\n')
        print('wrote', tl)


if __name__ == '__main__':
    main()
