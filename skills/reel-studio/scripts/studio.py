#!/usr/bin/env python3
"""studio.py - THE PIPELINE (rule 1.11, skill /studio). One command switches the 5 engines on IN ORDER.
Each engine takes our raw material, makes the output with the rulebook, and runs its GATE; the next engine
refuses to start until the gate before it says PASS (auto checks + critic >= 8 + sign).

  python3 studio.py new NAME --kind short|long [--day N] [--publish "Tue 15 Dec 18:00 Istanbul"]
  python3 studio.py status NAME
  python3 studio.py run NAME STAGE        STAGE = script | footage | voice | build | package | export
  python3 studio.py next NAME             run the first stage that is not PASS yet

  1 SCRIPT  engine: scenario + script/yaml (scenario-architect, parts library)  -> script_gate.py   (rule 2.2)
  2 FOOTAGE engine: his raw clips -> trim, crop, grade, clean, faceless          -> footage_engine.py (rule 6.3)
  3 VOICE + BUILD engine: voice (ElevenLabs, hook-guarded) -> words -> edit + captions + music + SFX + mix
                    (reelkit.py for Shorts / epkit.py for longs)      -> qa_gate.py       (rule 1.10)
  4 PACKAGE engine: covers (>= 6 / >= 3 candidates) + metadata skeleton (chapters, sources, credits auto)
                    + titles / description / tags / captions                    -> thumb_gate.py (5.7) + meta_gate.py (2.6)
  5 EXPORT: only when every gate is PASS -> final files in media/, delivery package (rule 1.4), checklist.
Manifests: skills/library/projects/<name>.json. Raw clips + renders live in WORK (scratch), never in the repo.
"""
import argparse, glob, hashlib, json, os, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(ROOT, 'skills', 'library', 'projects')
QA = os.path.join(ROOT, 'skills', 'library', 'qa')
STAGES = ['script', 'footage', 'voice', 'build', 'package', 'export']
EPKIT = 'EP_CLIPS={work}/raw python3 epkit.py ../episodes/{name}.yaml render {work} && cp {work}/{name}.mp4 {work}/{name}_hq.mp4'  # longs: episodes/<name>.yaml
THUMBKIT = 'if [ -f ../thumbs/{name}.yaml ]; then EP_CLIPS={work}/raw python3 thumbkit.py ../thumbs/{name}.yaml {work}/thumbs; else echo write thumbs/{name}.yaml first; fi'  # longs: thumbs/<name>.yaml
VOICE = dict(voice_id='kqVT88a5QfII1HNAEPTJ', voice='Declan Sage', model='eleven_v4', generations_count=1)  # rule 3.1


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest() if p and os.path.exists(p) else None
def R(p): return p if not p or os.path.isabs(p) else os.path.join(ROOT, p)
def load(name): return json.load(open(os.path.join(PROJ, f'{name}.json')))
def jload(p):
    try: return json.load(open(p))
    except Exception: return {}


def py(script, *args):
    print('$', os.path.basename(script), ' '.join(map(str, args)))
    return subprocess.run([sys.executable, os.path.join(HERE, script), *map(str, args)]).returncode


def gate_state(P):
    n = P['name']; st = {}
    s = jload(os.path.join(QA, 'script', f'{n}_script.json'))
    st['script'] = s.get('status', 'TODO') if s.get('voice_sha256') in (sha(R(P['voice_script'])), None) or not s else 'STALE'
    if s and s.get('voice_sha256') != sha(R(P['voice_script'])): st['script'] = 'STALE'
    if not P.get('clips'): st['footage'] = 'NONE' if P.get('no_footage_reason') else 'TODO'
    else: st['footage'] = jload(os.path.join(QA, 'footage', f'{n}_footage.json')).get('status', 'TODO')
    st['voice'] = 'DONE' if os.path.exists(R(P['voice'])) and os.path.exists(R(P['words'])) else 'TODO'
    vid = R(P.get('video_hq') or ''); vs = sha(vid); st['build'] = 'TODO'
    for p in glob.glob(os.path.join(QA, '*.json')):
        j = jload(p)
        if vs and j.get('sha256') == vs: st['build'] = j.get('status', 'TODO')
    t = jload(os.path.join(QA, 'thumbs', f'{n}_thumbs.json')).get('status', 'TODO')
    m = jload(os.path.join(QA, 'meta', f'{os.path.basename(os.path.dirname(R(P["meta"])))}_meta.json'))
    ms = m.get('status', 'TODO') if m.get('sha256') == sha(R(P['meta'])) or not m else 'STALE'
    st['package'] = 'PASS' if t == 'PASS' and ms == 'PASS' else f'thumbs {t} / meta {ms}'
    st['export'] = 'DONE' if os.path.exists(R(P['video'])) and P.get('exported_sha') == vs and vs else 'TODO'
    return st


def ok(v): return v in ('PASS', 'NONE', 'DONE')


def need(P, upto):
    st = gate_state(P)
    for s in STAGES[:STAGES.index(upto)]:
        if not ok(st[s]):
            sys.exit(f'BLOCKED: stage "{upto}" needs "{s}" = PASS first (now {st[s]}). Run: studio.py run {P["name"]} {s}')


def cmd_new(a):
    os.makedirs(PROJ, exist_ok=True); n = a.name; long_ = a.kind == 'long'
    work = os.path.join(os.environ.get('STUDIO_WORK', '/tmp/studio'), n)
    sc_dir = f'skills/library/scenarios/longs/{n}' if long_ else 'skills/library/scenarios/shorts'
    media = f'media/{"longs" if long_ else "shorts"}/{n}'
    P = dict(name=n, kind=a.kind, day=a.day, publish=a.publish or '', work=work, clips_dir=os.path.join(work, 'raw'),
             scenario=f'{sc_dir}/scenario.md' if long_ else f'{sc_dir}/{n}.md',
             voice_script=f'{sc_dir}/script.md' if long_ else f'skills/reel-studio/reels/{n}.yaml',
             titles=f'{sc_dir}/titles.md' if long_ else f'{sc_dir}/{n}_titles.md',
             voice=f'{media}/{n}_voice.mp3', words=f'{media}/{n}_words.json',
             video_hq=os.path.join(work, f'{n}_hq.mp4'), video=f'{media}/{n}.mp4', meta=f'{media}/metadata.md',
             thumb_spec=os.path.join(work, 'thumbs', 'spec.json'), thumb_cmd=THUMBKIT if long_ else '', build_cmd=EPKIT if long_ else 'reelkit',
             clips=[], no_footage_reason='', refs=[])
    pj = os.path.join(PROJ, f'{n}.json')
    if os.path.exists(pj): sys.exit(f'{pj} exists')
    json.dump(P, open(pj, 'w'), indent=1)
    os.makedirs(R(os.path.dirname(P['scenario'])), exist_ok=True); os.makedirs(R(media), exist_ok=True)
    if not os.path.exists(R(P['scenario'])):
        open(R(P['scenario']), 'w').write(f"""# {n} - <<format / working title>> ({a.kind}) {'· DAY ' + str(a.day) + '/66' if a.day is not None else ''}
Publish: {a.publish or '<<rule 1.5>>'} · Length: {'45-55 s' if not long_ else '<<min>>'} · Origin: <<his words / request>>

## Real facts
- <<every number / date / event used in the voice, with where it comes from (his message, his data, a study)>>

## Hooks
- <<score>> "<<hook 1>>" (T..)
- <<score>> "<<hook 2>>" (T..)
- <<score>> "<<hook 3>>" (T..) <- PICKED

tool: <<the 1 tool the viewer can use today>>
parts: hook T.. / setup S.. / open loop L.. / body B.. / re-hook R.. / twist W.. / payoff P.. / ending E..
credit: <<only if another creator's video is used: "Title" by Name: link>>

## Beats
| # | voice | visual | FX + SFX |
|---|---|---|---|
""")
    print('created', pj, '\nnext: write the scenario + voice script, then  studio.py run', n, 'script')


def cmd_status(a):
    P = load(a.name); st = gate_state(P)
    for s in STAGES: print(f'{s:<8} {st[s]}')
    nxt = next((s for s in STAGES if not ok(st[s])), None)
    print('NEXT:', nxt or 'nothing - delivered')
    if P.get('handoff'): print('HANDOFF:', P['handoff'] if isinstance(P['handoff'], str) else '\n  '.join(P['handoff']))
    return nxt


def body_gate(P):
    """rule 5.9: a STYLE E episode drawn with rig.py must pass body_gate.py (text only) BEFORE the full render"""
    import re as _re
    m = _re.search(r'([\w./-]+_e\.py)', P.get('build_cmd', '')) ; ep = P.get('episode_py') or (m.group(1) if m else None)
    if not ep: return
    path = ep if os.path.isabs(ep) else os.path.normpath(os.path.join(HERE, ep))
    if not os.path.exists(path) or 'import rig' not in open(path).read():
        print(f'body gate: skipped ({os.path.basename(path)} does not use rig.py - legacy drawing, rule 5.9 needs rig for new videos)'); return
    r = subprocess.run([sys.executable, 'body_gate.py', path], cwd=HERE)
    if r.returncode: sys.exit('BLOCKED: body gate FAIL - fix the lines above (numbers, not stills), run body_gate.py again, then build')


def run(P, stage):
    n = P['name']
    if stage == 'script':
        for k in ('scenario', 'voice_script'):
            if not os.path.exists(R(P[k])): sys.exit(f'write the {k} first: {P[k]} (scenario-architect + parts library, rule 2.2)')
        args = ['--kind', P['kind'], '--voice', R(P['voice_script']), '--scenario', R(P['scenario'])]
        if P.get('refs'): args += ['--refs'] + [R(x) for x in P['refs']]
        py('script_gate.py', *args)
        print('-> critic pass (cold viewer, sound on + off), then: script_gate.py', *args, '--sign manual.json')
    elif stage == 'footage':
        need(P, 'footage')
        if not P.get('clips'):
            if P.get('no_footage_reason'): print('no footage in this video:', P['no_footage_reason']); return
            sys.exit('add "clips" to the manifest (rule 6) or set "no_footage_reason"')
        os.makedirs(P['clips_dir'], exist_ok=True)
        miss = [c['file'] for c in P['clips'] if not os.path.exists(os.path.join(P['clips_dir'], c['file']))]
        if miss: sys.exit(f'download these raw clips from Drive 66days into {P["clips_dir"]}: {miss}')
        pj = os.path.join(P['work'], 'project.json'); os.makedirs(P['work'], exist_ok=True); json.dump(P, open(pj, 'w'))
        py('footage_engine.py', pj)
        print('-> look at the raw vs graded sheet (faceless by eye!), then: footage_engine.py', pj, '--sign manual.json')
    elif stage == 'voice':
        need(P, 'voice')
        rep = jload(os.path.join(QA, 'script', f'{n}_script.json'))
        print(f'VOICE (rule 3.1): {VOICE}. ONE take, never retry; the hook only lets PASS-script text through.')
        print(f'save mp3 -> {P["voice"]};  word timings (scribe) -> {P["words"]}')
        print('TEXT:\n' + rep.get('voice_text', ''))
    elif stage == 'build':
        need(P, 'build')
        os.makedirs(P['work'], exist_ok=True)
        if P['kind'] == 'short' and P.get('build_cmd') in ('', 'reelkit'):
            spec = R(P['voice_script'])
            subprocess.run([sys.executable, 'reelkit.py', spec, 'timing', R(P['words'])], cwd=HERE, check=True)
            subprocess.run([sys.executable, 'reelkit.py', spec, 'render', '--work', P['work']], cwd=HERE, check=True)
            out = os.path.join(P['work'], f'{n}.mp4')
            if os.path.exists(out) and out != P['video_hq']: shutil.copy(out, P['video_hq'])
        else:
            if not P.get('build_cmd'): sys.exit('set "build_cmd" in the manifest (longs: ' + EPKIT + ')')
            body_gate(P)
            subprocess.run(P['build_cmd'].format(work=P['work'], name=n), shell=True, cwd=HERE, check=True)
        if not os.path.exists(P['video_hq']): sys.exit(f'build made no {P["video_hq"]}')
        py('qa_gate.py', P['video_hq'], '--kind', P['kind'], '--words', R(P['words']), '--script', R(P['voice_script']), '--out', P['work'])
        print('-> reel-critic self-pass on the sheet + hook frames + sound, then: qa_gate.py', P['video_hq'], '--sign manual.json')
    elif stage == 'package':
        need(P, 'package')
        if P.get('thumb_cmd'):
            subprocess.run(P['thumb_cmd'].format(work=P['work'], name=n), shell=True, cwd=HERE, check=True)
        pj = os.path.join(P['work'], 'project.json'); json.dump({**P, **{k: R(P[k]) for k in ('voice_script', 'words', 'scenario', 'meta', 'titles')}}, open(pj, 'w'))
        py('meta_engine.py', pj)
        if os.path.exists(P['thumb_spec']): py('thumb_gate.py', P['thumb_spec'])
        else: print(f'cover: write candidates + {P["thumb_spec"]} (write thumbs/<name>.yaml for thumbkit.py), then rerun package')
        dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', P['video_hq']], capture_output=True, text=True).stdout.strip()
        args = [R(P['meta']), '--kind', P['kind'], '--script', R(P['voice_script']), '--titles', R(P['titles']), '--dur', dur or '0']
        if P['kind'] == 'long': args += ['--thumbs', os.path.join(QA, 'thumbs', f'{n}_thumbs.json')]
        py('meta_gate.py', *args)
        print('-> critic + sign both: thumb_gate.py SPEC --sign m.json ; meta_gate.py', R(P['meta']), '--sign m.json')
    elif stage == 'export':
        need(P, 'export')
        dst = R(P['video']); os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.getsize(P['video_hq']) > 95 * 1024 * 1024:   # GitHub limit: repo copy re-encoded, the HQ file is what we send
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', P['video_hq'], '-c:v', 'libx264', '-crf', '21', '-preset', 'medium',
                            '-c:a', 'copy', '-movflags', '+faststart', dst], check=True)
        else: shutil.copy(P['video_hq'], dst)
        P['exported_sha'] = sha(P['video_hq']); json.dump(P, open(os.path.join(PROJ, f'{n}.json'), 'w'), indent=1)
        th = jload(os.path.join(QA, 'thumbs', f'{n}_thumbs.json')).get('finalists', [])
        print('EXPORT OK. Delivery package (rule 1.4) - ALL in ONE reply:')
        print('  SendUserFile:', P['video_hq'], *[t['file'] for t in th])
        print('  + publish time:', P.get('publish'), '+ the full posting text from', P['meta'], 'written IN the chat')
        print('  + one line: "QA: PASS (script / footage / video / cover / metadata) + what I fixed"')
        print('  then: library STATUS + requests.md + video-list, commit + push main + branch')


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    n = sub.add_parser('new'); n.add_argument('name'); n.add_argument('--kind', choices=['short', 'long'], required=True)
    n.add_argument('--day', type=int); n.add_argument('--publish')
    s = sub.add_parser('status'); s.add_argument('name')
    r = sub.add_parser('run'); r.add_argument('name'); r.add_argument('stage', choices=STAGES)
    x = sub.add_parser('next'); x.add_argument('name')
    a = ap.parse_args()
    if a.cmd == 'new': cmd_new(a)
    elif a.cmd == 'status': cmd_status(a)
    elif a.cmd == 'run': run(load(a.name), a.stage)
    elif a.cmd == 'next':
        nxt = cmd_status(a)
        if nxt: run(load(a.name), nxt)


if __name__ == '__main__':
    main()
