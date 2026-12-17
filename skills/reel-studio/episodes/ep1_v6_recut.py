"""EP1 v6 RE-CUT (user 17 Dec: "too slow, shots max 5 s, writing faster, drop the hand at 22 s, footsteps, softer pen, clock ticks").
No new drawing: the v5 frames (WORK/parts2.txt, crf 14) are trimmed / sped up by SEGS, the sound is rebuilt on the new timeline.
  python3 ep1_v6_recut.py WORK OUT.mp4
SEGS = (orig_start, orig_end, speed). Voice lines only inside speed-1.0 segments (lip sync stays on the frames).
"""
import os, sys, types, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import style_e
EP5 = style_e.load_episode(os.path.join(HERE, 'ep1_v5_e.py'))

SEGS = [(0.0, 4.0, 1.6), (4.0, 7.0, 1.0), (8.0, 15.0, 1.0), (15.0, 20.5, 1.3), (23.0, 26.0, 1.7),
        (26.0, 35.0, 1.0), (36.0, 40.0, 1.0), (41.0, 46.5, 1.0), (48.0, 58.0, 1.6), (58.0, 64.0, 1.0),
        (66.5, 77.0, 1.0), (80.0, 83.5, 1.0), (84.5, 88.6, 1.0), (88.6, 92.0, 1.8), (92.0, 97.5, 1.0),
        (99.5, 105.3, 1.0), (106.0, 110.0, 1.0), (110.0, 112.0, 1.6), (112.0, 118.0, 1.0), (120.3, 129.0, 1.0),
        (130.0, 134.6, 1.0), (134.6, 138.0, 1.8), (138.0, 140.4, 1.3), (140.4, 148.5, 1.0), (150.0, 157.0, 2.5),
        (157.0, 160.4, 1.2), (160.4, 167.0, 1.0), (169.5, 180.0, 1.0), (181.5, 185.4, 1.0), (187.0, 202.0, 1.0)]

def mapt(t):
    n = 0.0
    for a, b, sp in SEGS:
        if a <= t < b: return n + (t - a) / sp
        n += (b - a) / sp
    return None
TOT = sum((b - a) / sp for a, b, sp in SEGS)

# ---- sound on the new timeline ----
VO = [(mapt(t), k, x) for t, k, x in EP5.VO]
assert all(v[0] is not None for v in VO), 'a voice line fell in a cut'
OLD = [(t, k) for t, k in EP5.SFX if k != 'pen']
NEW = []
for t in (0.1, 2.0, 23.1, 88.7, 110.1, 134.7, 150.1, 152.0, 154.0): NEW.append((t, 'pen'))          # writing (sped up shots)
for t in (17.0, 49.8, 54.0): NEW.append((t, 'clock'))                                              # the wall clock on screen
for t in (4.3, 106.2, 138.3): NEW.append((t, 'clock'))                                             # timers counting
for a, b in ((8.0, 9.6), (15.0, 16.9), (58.0, 59.0), (99.5, 101.2), (103.6, 105.3), (159.0, 160.0)):    # Dee walks: 1.8 steps / s
    t = a
    while t < b: NEW.append((t, 'step')); t += 0.55
SFX = sorted((m, k) for m, k in ((mapt(t), k) for t, k in OLD + NEW) if m is not None)
SFX_GAIN = dict(EP5.SFX_GAIN, pen=0.14, step=0.3, clock=0.2)
CUES = [(0.0, mapt(63.99), 'dark_tense_pulse', 0.28), (mapt(66.5), mapt(80.0), 'dark_tense_pulse', 0.12),
        (mapt(80.0), mapt(169.5), 'hopeful_felt_piano', 0.30), (mapt(169.5), mapt(181.5), 'resolve_piano_strings', 0.30)]
QUIET = [(mapt(187.0), TOT)]
MUSIC = []

if __name__ == '__main__':
    work, out = sys.argv[1], sys.argv[2]
    ep = types.SimpleNamespace(TOT=TOT, VO=VO, SFX=SFX, SFX_GAIN=SFX_GAIN, CUES=CUES, QUIET=QUIET, MUSIC=MUSIC)
    style_e.audio(ep, work, 'ep1_v6')
    full = os.path.join(work, 'full14.mp4')                     # one file of the v5 frames (stream copy), then one piece at a time (low memory)
    if not os.path.exists(full):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(work, 'parts2.txt'), '-c', 'copy', full], check=True)
    segs = []
    for i, (a, b, sp) in enumerate(SEGS):
        o = os.path.join(work, f'seg{i:02d}.mp4'); segs.append(o)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a), '-i', full, '-t', str(b - a), '-an', '-vf', f'setpts=PTS/{sp},fps=24',
                        '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o], check=True)
    lst = os.path.join(work, 'segs.txt'); open(lst, 'w').write(''.join(f"file '{x}'\n" for x in segs))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', os.path.join(work, 'ep1_v6_mix.wav'),
                    '-map', '0:v', '-map', '1:a', '-vf', 'scale=1920:1080:flags=lanczos',
                    '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', out], check=True)
    print('done', out, round(TOT, 1))
