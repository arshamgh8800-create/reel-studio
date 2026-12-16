#!/usr/bin/env python3
"""PreToolUse hook (SendUserFile): no video leaves without a PASS QA report (rule 1.10) and no thumbnail
without a PASS thumbnail-gate report (rule 5.7). Blocks (exit 2) by exact sha256."""
import glob, hashlib, json, os, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
ti = data.get('tool_input') or {}
root0 = os.environ.get('CLAUDE_PROJECT_DIR') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if 'generate_speech' in str(data.get('tool_name', '')) and not ti.get('estimate_only'):
    # SCRIPT GATE (rule 2.2): no voice credit for text that is not part of a PASS script
    import re
    said = re.findall(r"[a-z0-9']+", re.sub(r'\[[^\]]*\]', ' ', ti.get('prompt', '').lower()))
    ok = False
    for p in glob.glob(os.path.join(root0, 'skills', 'library', 'qa', 'script', '*.json')):
        try:
            r = json.load(open(p))
        except Exception:
            continue
        if r.get('status') != 'PASS' or not r.get('user_approved'): continue
        vw = set(re.findall(r"[a-z0-9']+", r.get('voice_text', '').lower()))
        if said and sum(w in vw for w in said) / len(said) >= 0.95: ok = True; break
    if not ok:
        sys.stderr.write('SCRIPT GATE (rule 2.2): blocked - this voice text is not in a PASS script that HE approved. Run '
                         'script_gate.py .. -> critic (>= 8) -> --sign -> show him the script -> after his OK: --approve "his words".\n')
        sys.exit(2)
    sys.exit(0)
files = ti.get('files') or []
root = os.environ.get('CLAUDE_PROJECT_DIR') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
cwd = data.get('cwd') or root
passed = {}
for p in glob.glob(os.path.join(root, 'skills', 'library', 'qa', '*.json')):
    try:
        r = json.load(open(p))
        if r.get('status') == 'PASS':
            passed[r.get('sha256')] = p
    except Exception:
        pass
thumbs = set()
for p in glob.glob(os.path.join(root, 'skills', 'library', 'qa', 'thumbs', '*.json')):
    try:
        r = json.load(open(p))
        if r.get('status') == 'PASS':
            thumbs |= {x.get('sha256') for x in r.get('finalists', [])}
    except Exception:
        pass
bad, badt = [], []
for f in files:
    low = os.path.basename(str(f)).lower()
    if 'thumb' in low and low.endswith(('.jpg', '.jpeg', '.png', '.webp')):
        path = f if os.path.isabs(f) else os.path.join(cwd, f)
        if os.path.exists(path) and hashlib.sha256(open(path, 'rb').read()).hexdigest() not in thumbs:
            badt.append(path)
        continue
    if not str(f).lower().endswith(('.mp4', '.mov', '.m4v', '.webm')):
        continue
    path = f if os.path.isabs(f) else os.path.join(cwd, f)
    if not os.path.exists(path):
        continue
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    if h.hexdigest() not in passed:
        bad.append(path)
if badt:
    sys.stderr.write('THUMBNAIL GATE (rule 5.7): blocked - not a PASS finalist: ' + ', '.join(badt) + '\n'
                     'Run: python3 skills/reel-studio/scripts/thumb_gate.py spec.json (>= 6 candidates for a long), critic pass on the feed mock '
                     '(every score >= 8), then --sign manual.json.\n')
    sys.exit(2)
if bad:
    sys.stderr.write(
        'QA GATE (rule 1.10): blocked - no PASS report for: ' + ', '.join(bad) + '\n'
        'Run: python3 skills/reel-studio/scripts/qa_gate.py VIDEO --kind short|long --words .. --script .. --meta ..\n'
        'then the reel-critic pass on the contact sheet, fix everything < 7, then --sign manual.json. '
        'The report must be for this EXACT file (re-encoded = new sha = run again).\n')
    sys.exit(2)
sys.exit(0)
