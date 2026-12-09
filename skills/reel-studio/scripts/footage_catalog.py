"""Footage catalog: split every clip in a folder into shots (PySceneDetect) and write/append
references/assets.md rows (file, shot start-end, length, resolution) + a contact sheet per clip for tagging.
Usage: python3 footage_catalog.py <footage_dir> [--sheets <out_dir>]
Then look at the sheets ONCE and fill the 'shows / tags' column (saves tokens: never re-scan a catalogued file)."""
import sys, os, glob, cv2
from scenedetect import detect, ContentDetector
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CAT = os.path.join(ROOT, 'references', 'assets.md')

def main(src, sheets=None):
    done = open(CAT).read() if os.path.exists(CAT) else "# Footage + SFX catalog\n| file | shot | in-out (s) | len | res | shows / tags | used in |\n|---|---|---|---|---|---|---|\n"
    rows = []
    for f in sorted(glob.glob(os.path.join(src, '**', '*.*'), recursive=True)):
        if not f.lower().endswith(('.mp4', '.mov', '.mkv', '.webm', '.m4v')): continue
        rel = os.path.relpath(f, src)
        if f"| {rel} |" in done: continue
        cap = cv2.VideoCapture(f); w, h = int(cap.get(3)), int(cap.get(4))
        fps = cap.get(5) or 30; n = cap.get(7); cap.release()
        shots = detect(f, ContentDetector(threshold=27)) or []
        spans = [(a.seconds, b.seconds) for a, b in shots] or [(0.0, n / fps)]
        thumbs = []
        for i, (a, b) in enumerate(spans, 1):
            rows.append(f"| {rel} | {i} | {a:.1f}-{b:.1f} | {b - a:.1f} | {w}x{h} |  |  |")
            if sheets:
                cap = cv2.VideoCapture(f); cap.set(cv2.CAP_PROP_POS_MSEC, (a + b) / 2 * 1000); ok, fr = cap.read(); cap.release()
                if ok: thumbs.append(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((320, 180)))
        if sheets and thumbs:
            os.makedirs(sheets, exist_ok=True)
            cols = 6; sh = Image.new('RGB', (cols * 320, ((len(thumbs) - 1) // cols + 1) * 180))
            for i, t in enumerate(thumbs): sh.paste(t, ((i % cols) * 320, (i // cols) * 180))
            sh.save(os.path.join(sheets, rel.replace('/', '_') + '.jpg'), quality=80)
        print(f"{rel}: {len(spans)} shots, {w}x{h}")
    with open(CAT, 'w') as o: o.write(done + "\n".join(rows) + ("\n" if rows else ""))

if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[a.index('--sheets') + 1] if '--sheets' in a else None)
