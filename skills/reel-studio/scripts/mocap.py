#!/usr/bin/env python3
"""mocap.py - PHONE MOTION CAPTURE (user 17 Dec): he acts a move in front of his phone, a character copies it.

  python3 mocap.py VIDEO.mp4 NAME [--start 1.0 --end 6.5] [--swap]
  -> skills/reel-studio/motions/NAME.json (24 fps angles: arms, legs, head tilt, body lean) + a one-line summary.
  In an episode:  dee.play(12.0, 'NAME', parts=('arms', 'head', 'lean'))      (rig.Actor.play, rule 5.9)

How to film (one take, 3-15 s): phone on a stand at chest height, 2-3 m away, WHOLE body in the frame (head to feet),
plain background, good light, face the camera, act slowly and big. Faceless rule: the video is only read here for
the skeleton, it never goes into a video or the repo (keep it in WORK / Drive).
Mapping = like a mirror: what is on the LEFT of his video is on the LEFT of the character (--swap to change).
The pose model (Google MediaPipe, 9 MB) downloads once to ~/.cache/reel-studio/.
"""
import os, sys, json, math, argparse, urllib.request
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'motions')
MODEL_URL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task'
MODEL = os.path.expanduser('~/.cache/reel-studio/pose_landmarker_full.task')
FPS = 24
# MediaPipe indices (the PERSON's left / right)
NOSE, EAR_L, EAR_R, SH_L, SH_R, EL_L, EL_R, WR_L, WR_R, HIP_L, HIP_R, KN_L, KN_R, AN_L, AN_R = 0, 7, 8, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28

def model():
    if not os.path.exists(MODEL):
        os.makedirs(os.path.dirname(MODEL), exist_ok=True); urllib.request.urlretrieve(MODEL_URL, MODEL)
    return MODEL

def landmarks(video, t0=0.0, t1=None):
    """-> (times, array [n, 33, 3] = x px, y px, visibility)"""
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    lm = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model()), running_mode=vision.RunningMode.VIDEO,
        min_pose_detection_confidence=0.5, min_tracking_confidence=0.5))
    cap = cv2.VideoCapture(video); vf = cap.get(cv2.CAP_PROP_FPS) or 30
    T, L = [], []; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        t = i / vf; i += 1
        if t < t0: continue
        if t1 is not None and t > t1: break
        h, w = fr.shape[:2]
        r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(t * 1000))
        if r.pose_landmarks:
            L.append([(p.x * w, p.y * h, p.visibility) for p in r.pose_landmarks[0]])
        else:
            L.append([(np.nan, np.nan, 0.0)] * 33)
        T.append(t - t0)
    lm.close()
    return np.array(T), np.array(L, np.float64)

def ang(a, b):
    """cast5 angle of the bone a -> b (0 = down, + = toward screen right), degrees"""
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))

def to_channels(T, L, swap=False):
    """landmarks -> rig channels in the character's BODY frame (lean taken out of the limbs)"""
    # mirror mapping: the arm on the LEFT of the image = the character's canvas-left arm (la) = the person's RIGHT arm
    A = dict(la=(SH_R, EL_R, WR_R), ra=(SH_L, EL_L, WR_L), ll=(HIP_R, KN_R, AN_R), rl=(HIP_L, KN_L, AN_L))
    if swap: A = dict(la=A['ra'], ra=A['la'], ll=A['rl'], rl=A['ll'])
    ch = {k: [] for k in ('la1', 'la2', 'ra1', 'ra2', 'll1', 'll2', 'rl1', 'rl2', 'tilt', 'lean', 'root_dx')}; vis = []
    x0 = None
    for P in L:
        v = lambda i: P[i][2]
        sm = (P[SH_L][:2] + P[SH_R][:2]) / 2; hm = (P[HIP_L][:2] + P[HIP_R][:2]) / 2
        torso = np.hypot(*(sm - hm)) if np.all(np.isfinite(sm - hm)) else np.nan
        lean = math.degrees(math.atan2(sm[0] - hm[0], hm[1] - sm[1])) if np.isfinite(torso) else np.nan
        ch['lean'].append(lean)
        for k, (a, b, c) in A.items():
            ok1 = min(v(a), v(b)) > 0.5; ok2 = min(v(b), v(c)) > 0.5
            ch[k + '1'].append(ang(P[a], P[b]) + lean if ok1 and np.isfinite(lean) else np.nan)
            ch[k + '2'].append(ang(P[b], P[c]) + lean if ok2 and np.isfinite(lean) else np.nan)
        el, er = (P[EAR_R], P[EAR_L]) if not swap else (P[EAR_L], P[EAR_R])
        tilt = math.degrees(math.atan2(er[1] - el[1], er[0] - el[0])) - (lean if np.isfinite(lean) else 0) if min(el[2], er[2]) > 0.4 else np.nan
        ch['tilt'].append(tilt)
        if x0 is None and np.isfinite(hm[0]): x0 = hm[0]
        ch['root_dx'].append((hm[0] - x0) / torso if x0 is not None and np.isfinite(torso) and torso > 0 else np.nan)
        vis.append(float(np.nanmean([P[i][2] for i in (SH_L, SH_R, EL_L, EL_R, WR_L, WR_R)])))
    return ch, vis

def clean(T, arr, sigma_s=0.06):
    """fill gaps, unwrap angles, smooth (gaussian ~60 ms), resample to 24 fps"""
    y = np.array(arr, np.float64); ok = np.isfinite(y)
    if ok.sum() < 2: return [0.0] * max(1, int(T[-1] * FPS) + 1) if len(T) else [0.0]
    y = np.interp(T, T[ok], y[ok])
    y = np.degrees(np.unwrap(np.radians(y)))
    dt = np.median(np.diff(T)) if len(T) > 1 else 1 / 30; s = max(0.5, sigma_s / dt)
    k = np.arange(-int(3 * s), int(3 * s) + 1); g = np.exp(-k * k / (2 * s * s)); g /= g.sum()
    yp = np.pad(y, len(k) // 2, mode='edge'); y = np.convolve(yp, g, 'valid')
    tn = np.arange(0, T[-1] + 1e-9, 1 / FPS); return [round(float(v), 2) for v in np.interp(tn, T, y)]

def capture(video, name, t0=0.0, t1=None, swap=False):
    T, L = landmarks(video, t0, t1)
    if not len(T): sys.exit('no frames read')
    ch, vis = to_channels(T, L, swap)
    out = {k: clean(T, v, 0.10 if k in ('tilt', 'lean', 'root_dx') else 0.06) for k, v in ch.items()}
    n = min(len(v) for v in out.values()); out = {k: v[:n] for k, v in out.items()}
    found = float(np.mean([x > 0.5 for x in vis]))
    m = dict(name=name, fps=FPS, n=n, source=os.path.basename(video), start=t0, found=round(found, 2), swap=swap, ch=out)
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, f'{name}.json'); json.dump(m, open(path, 'w'))
    rng = {k: (min(v), max(v)) for k, v in out.items() if k in ('la1', 'la2', 'ra1', 'ra2', 'tilt', 'lean')}
    print(f'{name}: {n / FPS:.1f} s, body found in {found * 100:.0f}% of frames' + ('  <- LOW: film the whole body, better light' if found < 0.8 else ''))
    print('  ranges (deg): ' + ', '.join(f'{k} {a:.0f}..{b:.0f}' for k, (a, b) in rng.items()))
    print('  ->', os.path.relpath(path, os.path.join(HERE, '..', '..', '..')), f"   use: actor.play(T, '{name}')")
    return m

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('name')
    ap.add_argument('--start', type=float, default=0.0); ap.add_argument('--end', type=float, default=None); ap.add_argument('--swap', action='store_true')
    a = ap.parse_args(); capture(a.video, a.name, a.start, a.end, a.swap)
