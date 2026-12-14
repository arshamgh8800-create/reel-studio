#!/usr/bin/env python3
"""retime.py - TIGHTEN step of the build engine (rule 2.3 pace, user 14 Dec: "faster, no empty waiting, get to the point").
Cuts the middle of every voice pause longer than --max-pause (video + mixed audio together, so captions stay in sync),
then speeds everything before the end-screen hold by --speed (pitch kept). No frame re-render needed.

  python3 retime.py in.mp4 voice.mp3 out.mp4 [--hold 15] [--max-pause 0.4] [--speed 1.08] [--words w.json --words-out w2.json]
                    [--chapters "0:00,0:19,..."]   -> prints the chapter times on the new clock
"""
import argparse, json, re, subprocess


def pauses(voice, min_d):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', voice, '-af', f'silencedetect=noise=-38dB:d={min_d}', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    return list(zip(st, en))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('voice'); ap.add_argument('out')
    ap.add_argument('--hold', type=float, default=15.0); ap.add_argument('--max-pause', type=float, default=0.4)
    ap.add_argument('--speed', type=float, default=1.08); ap.add_argument('--words'); ap.add_argument('--words-out')
    ap.add_argument('--chapters'); ap.add_argument('--keep-before', type=float, default=0.15)
    a = ap.parse_args()
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.inp],
                               capture_output=True, text=True).stdout)
    end0 = dur - a.hold
    cuts = []
    for s, e in pauses(a.voice, a.max_pause):
        if s < 0.3 or e > end0 - 0.3: continue
        c0, c1 = s + a.keep_before, e - (a.max_pause - a.keep_before)   # keep the start + the end of the pause (SFX lead-ins)
        if c1 - c0 > 0.05: cuts.append((c0, c1))
    keep, t = [], 0.0
    for c0, c1 in cuts: keep.append((t, c0)); t = c1
    keep.append((t, end0))

    def new_t(x):   # old time -> new time
        if x >= end0: return sum(b - a_ for a_, b in keep) / a.speed + (x - end0)
        out = 0.0
        for a_, b in keep:
            if x <= a_: break
            out += min(x, b) - a_
        return out / a.speed

    # streaming cut (select/aselect, no frame buffering), then speed the body, keep the end-screen hold at 1x
    import os, shutil, tempfile
    tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(a.out)))
    cond = '+'.join(f'between(t,{c0:.3f},{c1:.3f})' for c0, c1 in cuts) or '0'
    enc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
    body = f'{tmp}/body.mp4'; hold = f'{tmp}/hold.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-t', f'{end0:.3f}', '-i', a.inp,
                    '-vf', f"select='not({cond})',setpts=N/30/TB,setpts=PTS/{a.speed}",
                    '-af', f"aselect='not({cond})',asetpts=N/SR/TB,atempo={a.speed}", '-r', '30'] + enc + [body], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{end0:.3f}', '-i', a.inp, '-r', '30'] + enc + [hold], check=True)
    open(f'{tmp}/l.txt', 'w').write(f"file '{body}'\nfile '{hold}'\n")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy',
                    '-movflags', '+faststart', a.out], check=True)
    shutil.rmtree(tmp)
    saved = sum(c1 - c0 for c0, c1 in cuts)
    print(f'{len(cuts)} pauses tightened (-{saved:.1f} s), speed x{a.speed}: {dur:.1f} s -> {new_t(dur):.1f} s')
    if a.words and a.words_out:
        w = json.load(open(a.words)); json.dump([[x, round(new_t(float(t_)), 3)] for x, t_ in w], open(a.words_out, 'w'))
    if a.chapters:
        for c in a.chapters.split(','):
            m, s_ = c.split(':'); t_ = new_t(int(m) * 60 + int(s_)); print(f'{c} -> {int(t_ // 60)}:{int(t_ % 60):02d}')


if __name__ == '__main__':
    main()
