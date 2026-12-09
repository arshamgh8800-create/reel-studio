"""Originality check: is our script copied from the viral videos it was inspired by?
Compares OUR script with 1..N reference transcripts (vidIQ `vidiq_video_transcript`, saved as .txt).
Usage: python3 originality.py our_script.txt refs/*.txt     (our script may be a scenario .md: table voice lines are used)
Verdict per reference:
  PASS   - < 3% shared 5-word chunks AND no shared run of 8+ words
  REVIEW - 3-8% or a run of 8-11 words (rewrite the listed lines)
  FAIL   - > 8% or a run of 12+ words (that is copying, not inspiration)
Common phrases ("one of the", "at the end of the day") are ignored via STOP_RUNS."""
import re, sys

STOP_RUNS = {"at the end of the day", "one of the most", "in the first place", "for the rest of your life",
             "a lot of people", "more than you think", "every single day"}

def words(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace("’", "'"))

def load_ours(path):
    t = open(path, encoding='utf-8').read()
    rows = [l.split('|') for l in t.splitlines() if re.match(r'\| *\d+b? *\|', l)]
    if rows:  # scenario table: column 3 = voice line
        t = "\n".join(r[3] for r in rows if len(r) > 3)
    return t

def grams(w, n):
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

def runs(a, b, min_len=6):
    """Shared word runs >= min_len (dynamic programming, longest common substrings)."""
    pos = {}
    for j, x in enumerate(b): pos.setdefault(x, []).append(j)
    prev, out = {}, []
    for i, x in enumerate(a):
        cur = {}
        for j in pos.get(x, []):
            cur[j] = prev.get(j - 1, 0) + 1
        for j, L in prev.items():
            if L >= min_len and cur.get(j + 1, 0) == 0:
                out.append((L, " ".join(a[i - L:i])))
        prev = cur
    for j, L in prev.items():
        if L >= min_len: out.append((L, " ".join(a[len(a) - L:])))
    out = [(L, s) for L, s in out if s not in STOP_RUNS]
    return sorted(set(out), reverse=True)

def check(ours, ref_path):
    a = words(ours); b = words(open(ref_path, encoding='utf-8').read())
    ga, gb = grams(a, 5), grams(b, 5)
    share = 100 * len(ga & gb) / max(1, len(ga))
    r = runs(a, b)
    top = r[0][0] if r else 0
    v = 'FAIL' if share > 8 or top >= 12 else 'REVIEW' if share >= 3 or top >= 8 else 'PASS'
    return v, share, top, r[:8]

if __name__ == '__main__':
    ours = load_ours(sys.argv[1]); worst = 'PASS'
    print(f"OUR SCRIPT: {len(words(ours))} words\n")
    for ref in sys.argv[2:]:
        v, share, top, r = check(ours, ref)
        print(f"{v:6}  {share:4.1f}% shared 5-word chunks  longest shared run {top:2} words   <- {ref}")
        for L, s in r: print(f"          {L:2}w: \"{s}\"")
        worst = max(worst, v, key=['PASS', 'REVIEW', 'FAIL'].index)
    print(f"\nOVERALL: {worst}")
    sys.exit(0 if worst == 'PASS' else 1)
