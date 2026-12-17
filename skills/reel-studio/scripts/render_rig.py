#!/usr/bin/env python3
"""render_rig.py - render a STYLE E episode's PICTURE and lay an EXISTING audio track under it (remakes: same sound, no credits).
  python3 render_rig.py EPISODE.py WORK AUDIO_SOURCE.mp4      -> WORK/<name>.mp4
Voice lines (EP.VO) are cut from the source audio into WORK/vo/<key>.wav first, so lip sync / shadow eyes follow them."""
import os, sys, subprocess
ep, work, src = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(os.path.join(work, 'vo'), exist_ok=True); os.environ['STYLE_E_WORK'] = work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if "STYLE_E_VERT'] = '1'" in open(ep).read(): os.environ['STYLE_E_VERT'] = '1'
import style_e
EP = style_e.load_episode(ep); name = os.path.splitext(os.path.basename(ep))[0]
ends = {s[2]: s[3] for s in getattr(getattr(EP, 'S', None), 'SUBS', [])}
for t0, key, txt in EP.VO:
    t1 = ends.get(txt, t0 + 2.5)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', src, '-ac', '1', '-ar', '44100',
                    '-af', 'highpass=f=150,lowpass=f=4000', os.path.join(work, 'vo', key + '.wav')], check=True)
n = int(EP.TOT * style_e.FPS); K = int(os.environ.get('JOBS', 4)); parts = []; ps = []
from multiprocessing import Process
for k in range(K):
    a, b = n * k // K, n * (k + 1) // K; out = os.path.join(work, f'part{k}.mp4'); parts.append(out)
    pr = Process(target=style_e.render_range, args=(EP, work, a, b, out)); pr.start(); ps.append(pr)
for pr in ps: pr.join()
lst = os.path.join(work, 'parts.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
out = os.path.join(work, f'{name}.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', src, '-map', '0:v', '-map', '1:a',
                '-vf', 'scale=1080:1920:flags=lanczos' if style_e.VERT else 'scale=2560:1440:flags=lanczos',
                '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], check=True)
print('done', out)
