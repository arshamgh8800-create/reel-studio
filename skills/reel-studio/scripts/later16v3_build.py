"""Short #16 v3 'LATER - clear cut' (9:16, 55 s). Scenario: skills/library/scenarios/shorts/glow16.md (v3).
Reuses later16_build.py (v2) shots via time offsets. Run: python3 later16v3_build.py [sheet T..|frames|audio|final]"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import glow as G
import later16_build as L
from glow import W, H, SS, C, S, shape, rrect, ell, wobble, glow_char, finish, text, meter, FONT

B = L.B; OUT = L.OUT; AUD = L.AUD; FPS, TOTAL = 24, 55.0
INK, RED, GREEN = L.INK, L.RED, (40, 150, 70)
ease = L.ease
OFF = [0.0]                                  # current shot offset (old v2 time = new time + OFF)

# the Voice (black cloud, red) and Dee (white cloud, ink, HEARD): (file, voice start, bubble from, to, text)
VL = [('r1', 1.9, 1.8, 4.6, 'Tomorrow. Do it properly.'), ('v1', 6.9, 6.8, 8.6, 'Just one look.'),
      ('v3', 13.7, 13.6, 17.9, 'It has to be perfect first.'), ('q4', 22.6, 22.5, 26.8, "You're tired. Rest."),
      ('q5', 29.8, 29.7, 30.7, 'Tomorrow.'), ('v5', 32.6, 32.5, 34.0, 'Just check once.'),
      ('q6', 37.6, 37.5, 39.2, "Today doesn't count."), ('r2', 47.9, 47.8, 49.3, 'Just check once?')]
DEE = [('d1', 8.7, 8.6, 10.0, 'Okay... tomorrow.'), ('d2', 30.8, 30.7, 32.0, 'No. Today.'), ('d5', 34.2, 34.1, 35.2, 'Not now.'),
       ('d4', 39.4, 39.3, 40.6, 'It counts.'), ('d3', 49.5, 49.4, 50.8, 'Later.')]
# every 'no' hurts the Voice: it shrinks + growls (angry) or whimpers (sad). After each answer Dee draws a line at URGES.
HURT = [('growl', 31.3, 0.8), ('whimper', 34.9, 1.0), ('growl', 40.1, 0.7), ('whimper', 50.1, 1.0)]
TALLY = {1: 35.8, 2: 41.0, 3: 51.2}
hurt = lambda t, t0: ease((t - t0) / 0.5)
LAUGH = [('laugh1', 11.7, 0.9)]
L.TAILS = [(0, 3, (60, 1960)), (3, 6, (330, 700)), (6, 10, (300, 760)), (13, 18, (60, 1960)), (21, 27, (700, 960)),
           (29, 32, (300, 820)), (32, 35.2, (560, 1500)), (37, 40.6, (170, 1300)), (47.5, 50.8, (690, 930))]
VDUR = {}


def grin_new(t):
    g = 0.0
    for n, v, a, b, s in VL:
        if v <= t <= v + VDUR.get(n, 1.5): g = max(g, 0.45 + 0.35 * abs(math.sin((t - v) * 11)))
    for n, a, ln in LAUGH:
        if a <= t <= a + ln: g = max(g, 0.7 + 0.3 * abs(math.sin((t - a) * 16)))
    return g


L.grin_at = lambda t_old: grin_new(t_old - OFF[0])       # v2 shots ask with their old time


def at(fn, off, **kw):
    def f(t, k):
        OFF[0] = off; out = fn(t + off, k, **kw); OFF[0] = 0.0; return out
    return f


def talk(img, t):
    for n, v, a, b, s in VL:
        if a <= t <= b: img = L.cloud(img, s, 1640 if 32 <= t < 35.2 else 1520, t, a, b, size=64 if n == 'v5' else 76)
    for n, v, a, b, s in DEE:
        if a <= t <= b: img = L.cloud(img, s, 1520, t, a, b, size=76, fill=(250, 247, 240), col=INK, tail=False)
    return img


# ---------------- new shots ----------------
GOAL = [('START MY', 190, 430, 104), ('YOUTUBE CHANNEL', 190, 550, 96), ('from tomorrow:', 210, 720, 64),
        ('- 1 video a week', 210, 810, 70), ('- film every day', 210, 900, 70), ('- 1,000 subs', 210, 990, 70)]


def goal_sticky(d, frac=1.0, strike=0.0):
    shape(d, rrect(*S(140, 360), *S(940, 1360), 10 * SS), (244, 214, 104), 310, 3.4)
    tip = B.write(d, GOAL, frac)
    for i, (s, x, y, sz) in enumerate(GOAL):          # red strikes, line by line
        q = min(1, max(0, strike * len(GOAL) - i))
        if q > 0: d.line(wobble([S(x - 10, y + sz * 0.6), S(x - 10 + (len(s) * sz * 0.48 + 20) * q, y + sz * 0.55)], 330 + i, 1), fill=C['red'], width=int(8 * SS))
    return tip


def sh_goal(t, k):
    im, d = B.sticky_bg(); tip = goal_sticky(d, min(1, t / 2.0))
    if t > 2.2:
        c = min(1, (t - 2.2) / 0.6); pts = ell(370, 480, 230, 75, -60, -60 + 360 * c, 40)
        if len(pts) > 2: d.line(wobble([S(x, y) for x, y in pts], 321, 1.4), fill=C['red'], width=int(7 * SS)); tip = pts[-1]
    if tip: B.pov_hand(d, tip)
    return B.push(finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.3), t / 3, 0.04)


def dream(img, a):
    """thought bubble: Dee filming, upload bar 100%, heart."""
    d = ImageDraw.Draw(img); cx, cy = 620, 470
    for x, y, r in [(400, 900, 18), (450, 840, 28)]: d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 247, 240))
    d.ellipse([cx - 330, cy - 250, cx + 330, cy + 250], fill=(250, 247, 240), outline=INK, width=4)
    d.rectangle([cx - 210, cy - 120, cx - 40, cy - 10], fill=(40, 40, 46)); d.ellipse([cx - 160, cy - 100, cx - 90, cy - 30], fill=(120, 150, 190))
    d.ellipse([cx - 60, cy - 110, cx - 40, cy - 90], fill=C['red'])
    for dx in (-190, -125, -60): d.line([(cx - 125, cy - 10), (cx + dx, cy + 120)], fill=INK, width=6)
    ft = ImageFont.truetype(FONT, 44); d.text((cx + 10, cy - 130), 'UPLOAD', font=ft, fill=INK)
    d.rounded_rectangle([cx + 10, cy - 70, cx + 280, cy - 30], radius=12, outline=INK, width=4)
    d.rounded_rectangle([cx + 14, cy - 66, cx + 14 + 262 * a, cy - 34], radius=10, fill=GREEN)
    if a >= 1:
        hx, hy = cx + 150, cy + 60
        d.ellipse([hx - 50, hy - 40, hx, hy + 10], fill=C['red']); d.ellipse([hx, hy - 40, hx + 50, hy + 10], fill=C['red'])
        d.polygon([(hx - 48, hy - 6), (hx + 48, hy - 6), (hx, hy + 60)], fill=C['red'])
    return img


def sh_dream(t, k):
    rise = ease((t - 4.4) / 1.4)
    out = G.scene_night_bed(t=t, rise=0.05 + 0.95 * rise, whisper=None, size=0.35 + 0.65 * rise, grin=grin_new(t))
    return L.label(dream(out, max(0.02, min(1, (t - 3.2) / 1.6))), 'NIGHT')


def tripod(img, rec=False):
    d = ImageDraw.Draw(img)
    for x in (930, 1010, 1060): d.line([(1000, 820), (x, 1320)], fill=INK, width=7)
    d.rounded_rectangle([950, 740, 1060, 820], radius=10, fill=(40, 40, 46)); d.ellipse([930, 755, 980, 805], fill=(120, 150, 190), outline=INK, width=4)
    if rec: d.ellipse([1030, 750, 1052, 772], fill=C['red']); d.text((960, 690), 'REC', font=ImageFont.truetype(FONT, 40), fill=C['red'])
    return img


def sh_desk19(t, k):
    picked = t > 8.4
    out = L.room_desk(t, face='tired' if picked else 'focus', phone=not picked, glow_char_on=ease((t - 6.5) / 1.2),
                      lines=[('VIDEO 1', 22, C['ink']), ('script...', 22, None)])
    OFF[0] = 0.0
    if not picked and 6.0 < t < 8.4: ImageDraw.Draw(out).ellipse([690 + 4 * math.sin(t * 60), 970, 708 + 4 * math.sin(t * 60), 988], fill=C['red'])
    return L.label(tripod(out), '19:00')


def counter(n, col, lab, k):
    out = L.laptop_close([('my channel', 70, None), ('', 20, None), ('LAST VIDEO:', 90, C['ink']), ('', 10, None),
                          (n, 120, col)])
    return L.label(B.push(out, k, 0.05), lab)


def sh_counter(t, k):
    n = int(30 + 116 * ease((t - 18.4) / 2.0))
    return counter(f'{n} DAYS AGO', C['red'], 'DECEMBER', k)


def sh_low(t, k):
    out = at(L.sh_low, -1.0)(t, k)
    d = ImageDraw.Draw(out); a = min(1, (t - 21.6) / 0.8)
    if a > 0:
        for s, x, y, sz in [('lazy', 120, 560, 70), ('again?', 620, 480, 66), ('146 days', 560, 780, 60), ('why can\'t you just start', 90, 380, 52)]:
            g = int(140 + 60 * a); d.text((x, y + 6 * math.sin(t * 2 + x)), s, font=ImageFont.truetype(FONT, sz), fill=(g, g + 10, g + 40))
    return out


def sh_rewrite(t, k):
    im, d = B.sticky_bg()
    goal_sticky(d, 1.0, strike=min(1, (t - 27.0) / 1.0))
    tip = None
    if t > 28.0:
        tip = B.write(d, [('TODAY: 90 MIN', 190, 1110, 84), ('PHONE: OTHER ROOM', 190, 1220, 76)], min(1, (t - 28.0) / 1.3), col=C['red'])
    if tip: B.pov_hand(d, tip)
    return L.label(finish(im, grade=(1, 0.96, 0.9), paper=1, vign=0.5, bloom=0.3), 'DECEMBER')


def sh_door1(t, k):
    """Day 1: door shut on the Voice; it begs, he says 'Not now.', it whimpers and shrinks."""
    im, d = B.day_room(1500)
    shape(d, rrect(*S(220, 180), *S(860, 1502), 8 * SS), (150, 112, 80), 800, 3.6)
    shape(d, rrect(*S(270, 240), *S(810, 1470), 6 * SS), (166, 126, 92), 801, 2.8)
    d.ellipse([*S(760, 860), *S(800, 900)], fill=C['ink']); d.rectangle([*S(230, 1484), *S(850, 1502)], fill=(14, 16, 26))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); h = hurt(t, 34.9)
    leak = np.exp(-((xx - 540) ** 2 / (2 * 300 ** 2) + (yy - 1510) ** 2 / (2 * 30 ** 2)))[..., None] * np.array([0.25, 0.45, 0.95], np.float32) * (1 - 0.6 * h)
    gl, ga = G.glow_layer((420, 1500), (600 - 120 * h, 1494), t=t, size=0.3 * (1 - 0.6 * h), spread=0.4, eye=1.0 - 0.5 * h, look=(0.3, 0.1))
    out = finish(im, light=leak + gl, glow_alpha=ga, grade=(1, 0.97, 0.92), paper=1, vign=0.5, bloom=0.4)
    dd = ImageDraw.Draw(out); dd.rounded_rectangle([90, 170, 990, 310], radius=18, fill=(250, 247, 240), outline=INK, width=3)
    dd.text((120, 182), 'Ward et al., 2017:', font=ImageFont.truetype(FONT, 40), fill=C['red'])
    dd.text((120, 236), 'a phone in sight lowers focus, even when off', font=ImageFont.truetype(FONT, 40), fill=INK)
    return meter(L.label(B.push(out, (t - 32) / 3.2, 0.05), 'DAY 1'), 1)


def notebook(t, day, t0):
    """after every answer: one line at URGES (tallies = day number; today's line drawn at TALLY[day])."""
    out = G.scene_notebook(day=day, tallies=(day - 1) + (1 if t > TALLY[day] else 0), tick=False)
    return meter(L.label(B.push(out, (t - t0) / 1.5, 0.04), f'DAY {day} - EVERY NO = 1 LINE'), day)


def sh_day2(t, k):
    """Day 2 at the desk: the Voice grows at the door gap 'Today doesn't count.' -> 'It counts.' -> it growls and shrinks."""
    h = hurt(t, 40.1); grow = ease((t - 37.0) / 0.8)
    out = L.room_desk(t, phone=False, timer=f'{90 - int((t - 37) * 4)}:00', door_glow=(0.25 + 0.4 * grow) * (1 - 0.75 * h),
                      sticky=['DAY 2', '90 min.', 'phone out.'], lines=[('VIDEO 1 - EDIT', 22, C['ink'])])
    return meter(L.label(out, 'DAY 2'), 2)


def sh_day3(t, k):
    if t < 45.0:
        out = L.room_desk(t, phone=False, timer='00:00', door_glow=0.1, lines=[('UPLOADING', 22, C['ink']), ('100%', 24, GREEN)])
        return meter(L.label(tripod(out, rec=t > 42.8), 'DAY 3'), 3)
    return meter(counter('TODAY', GREEN, 'DAY 3', (t - 45) / 2.5), 3)


def sh_payoff(t, k):
    out = L.room_desk(t, phone=True, timer='00:00', lines=[('VIDEO 2', 22, C['ink']), ('script...', 22, None)])
    h = hurt(t, 50.1)
    gl, ga, _ = glow_char((690, 960 + 30 * h), src=(660, 990), sc=0.42 * (1 - 0.55 * h), flip=True, t=t, rot=0, eye=1 - 0.6 * h, grin=grin_new(t))
    f = np.asarray(out, np.float32) / 255
    f = f * (1 - ga[..., None]) + np.array((6, 8, 16), np.float32) / 255 * ga[..., None]
    f = 1 - (1 - f) * (1 - np.clip(gl, 0, 1))
    out = Image.fromarray((f * 255).clip(0, 255).astype(np.uint8))
    return meter(L.label(tripod(out), 'DAY 3'), 3)


def sh_end(t, k):
    out = finish(Image.new('RGB', (W * SS, H * SS), (20, 20, 28)), paper=0.4, vign=0.6, bloom=0.1)
    out = text(out, 'Later never comes.', 760, 96, col=(250, 247, 240), glow=False)
    if t > 53.4: out = text(out, 'Start today.', 920, 120, col=RED, glow=False)
    return text(out, 'DAY 3 / 66', 1400, 64, col=(170, 165, 160), glow=False)


SHOTS = [(0, 3, sh_goal), (3, 6, sh_dream), (6, 10, sh_desk19), (10, 13, at(L.sh_clock, -2.0)), (13, 18, at(L.sh_calendar, 2.0)),
         (18, 21, sh_counter), (21, 27, sh_low), (27, 29.5, sh_rewrite), (29.5, 32, at(L.sh_low, -3.8, turn=True)),
         (32, 35.2, sh_door1), (35.2, 37, lambda t, k: notebook(t, 1, 35.2)), (37, 40.6, sh_day2),
         (40.6, 42.5, lambda t, k: notebook(t, 2, 40.6)), (42.5, 47.5, sh_day3), (47.5, 50.8, sh_payoff),
         (50.8, 52, lambda t, k: notebook(t, 3, 50.8)), (52, 55, sh_end)]


def frame(i):
    t = i / FPS; G.BOIL = (i // 3) % 3
    for a, b, fn in SHOTS:
        if a <= t < b or (b == TOTAL and t >= a):
            return np.asarray(talk(fn(t, (t - a) / (b - a)).convert('RGB'), t), np.uint8).tobytes()


SFX = [('pen', 0.1, 0.9), ('pen', 2.2, 0.7), ('buzz', 6.1, 0.9), ('tick', 10.1, 0.6), ('tick', 10.5, 0.6), ('tick', 10.9, 0.6),
       ('erase', 14.2, 0.9), ('erase', 15.1, 0.9), ('erase', 15.9, 0.8), ('flip', 16.0, 0.7), ('flip', 16.4, 0.7), ('flip', 16.8, 0.7),
       ('flip', 17.2, 0.7), ('tick', 18.4, 0.5), ('tick', 18.9, 0.5), ('tick', 19.4, 0.5), ('tick', 19.9, 0.5), ('pen', 27.1, 0.8),
       ('pen', 28.1, 0.9), ('door', 32.1, 1.0), ('tick', 37.1, 0.6), ('beep', 42.8, 0.9), ('tick', 45.1, 0.8)] + [('pen', a, 1.0) for a in TALLY.values()]
VO = [(n, v, 1.0) for n, v, a, b, s in VL] + [(n, v, 1.05) for n, v, a, b, s in DEE] + [(n, a, 0.9) for n, a, ln in LAUGH] + [('sigh', 21.3, 0.9)] + [(n, a, v) for n, a, v in HURT]


def audio():
    duck = '+'.join(f'between(t,{a - 0.1:.2f},{a + 2.2:.2f})' for n, a, v in VO)
    mus = f'{AUD}/music_d.wav'          # score in 4 cues: 0 tempt / 13 sad / silence / 30.7 boom on 'No. Today.' / 47.5 resolve
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + sum([['-i', f'{AUD}/music_d{i}.mp3'] for i in range(1, 5)], []) + ['-filter_complex',
                    '[0]afade=t=out:st=12.9:d=0.6[a];[1]afade=t=in:d=0.5,afade=t=out:st=15.6:d=0.9,adelay=13000|13000[b];'
                    '[2]afade=t=out:st=16.8:d=1.2,adelay=30700|30700[c];[3]afade=t=in:d=0.8,adelay=47500|47500[e];'
                    '[a][b][c][e]amix=inputs=4:normalize=0,apad,atrim=0:55[m]', '-map', '[m]', mus], check=True)
    inp = ['-i', mus, '-stream_loop', '-1', '-i', f'{AUD}/room.mp3']; fl = []
    fl.append(f"[0:a]volume='if({duck},0.42,1)':eval=frame,volume=0.85[m]")
    fl.append("[1:a]atrim=0:55,volume='if(lt(t,32),0.5,0)':eval=frame[r]")
    mix = ['[m]', '[r]']
    for j, (n, a, v) in enumerate(SFX + [(n, a, v * 1.9) for n, a, v in VO]):
        inp += ['-i', f'{AUD}/{n}.mp3']; idx = j + 2
        extra = ',lowpass=f=900' if n == 'v5' else ''
        fl.append(f'[{idx}:a]volume={v * 1.6}{extra},adelay={int(a * 1000)}|{int(a * 1000)}[s{j}]'); mix.append(f'[s{j}]')
    fl.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 1.5}:d=1.5,'
              'loudnorm=I=-14:TP=-1.5:LRA=11,volume=2.5dB,alimiter=limit=0.89[a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000',
                    f'{OUT}/v3_audio.wav'], check=True)


for n, *_ in VL:
    p = f'{AUD}/{n}.mp3'
    if os.path.exists(p):
        VDUR[n] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 1.5)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'frames'
    if cmd == 'sheet':
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.frombytes('RGB', (W, H), frame(int(t * FPS))).resize((240, 427)) for t in ts]
        c = Image.new('RGB', (240 * len(ims), 427)); [c.paste(im, (i * 240, 0)) for i, im in enumerate(ims)]
        c.save('/tmp/claude-0/s/207575187869/scratchpad/v3_sheet.png'); print('ok')
    elif cmd == 'frames':
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/v3_video.mp4'], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for b in pool.imap(frame, range(int(TOTAL * FPS)), chunksize=4): p.stdin.write(b)
        p.stdin.close(); p.wait(); print('video ok')
    elif cmd == 'audio':
        audio(); print('audio ok')
    elif cmd == 'remux':     # swap ONLY the sound of the finished mp4 (no video render)
        src = f'{OUT}/glow16.mp4'; os.replace(src, f'{OUT}/_old.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/_old.mp4', '-i', f'{OUT}/v3_audio.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', src], check=True); os.remove(f'{OUT}/_old.mp4'); print('remux ok')
    elif cmd == 'patch':     # re-render ONLY seconds A..B and lay them over the finished mp4 + new sound
        a0, b0 = float(sys.argv[2]), float(sys.argv[3]); seg = f'{OUT}/_seg.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', seg], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for b in pool.imap(frame, range(int(a0 * FPS), int(b0 * FPS)), chunksize=4): p.stdin.write(b)
        p.stdin.close(); p.wait(); src = f'{OUT}/glow16.mp4'; os.replace(src, f'{OUT}/_old.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/_old.mp4', '-i', seg, '-i', f'{OUT}/v3_audio.wav', '-filter_complex',
                        f"[1:v]setpts=PTS+{a0}/TB[s];[0:v][s]overlay=enable='between(t,{a0},{b0 - 0.01})'[v]", '-map', '[v]', '-map', '2:a',
                        '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', src], check=True)
        os.remove(f'{OUT}/_old.mp4'); os.remove(seg); print('patch ok')
    elif cmd == 'final':
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/v3_video.mp4', '-i', f'{OUT}/v3_audio.wav',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{OUT}/glow16.mp4'], check=True); print('final ok')
