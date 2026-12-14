#!/usr/bin/env python3
"""PreToolUse hook (SendUserFile): no video leaves without a PASS QA report (rule 1.10).
Blocks (exit 2) any .mp4/.mov whose exact sha256 has no PASS report in skills/library/qa/."""
import glob, hashlib, json, os, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
files = (data.get('tool_input') or {}).get('files') or []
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
bad = []
for f in files:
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
if bad:
    sys.stderr.write(
        'QA GATE (rule 1.10): blocked - no PASS report for: ' + ', '.join(bad) + '\n'
        'Run: python3 skills/reel-studio/scripts/qa_gate.py VIDEO --kind short|long --words .. --script .. --meta ..\n'
        'then the reel-critic pass on the contact sheet, fix everything < 7, then --sign manual.json. '
        'The report must be for this EXACT file (re-encoded = new sha = run again).\n')
    sys.exit(2)
sys.exit(0)
