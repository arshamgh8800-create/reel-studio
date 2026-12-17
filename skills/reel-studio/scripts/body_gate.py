#!/usr/bin/env python3
"""body_gate.py - BODY + PROP + FRAMING gate for rig.py episodes (rule 5.9, user 17 Dec: "no 10 rounds of picture fixes").
Runs the episode's shots at N samples / s WITHOUT writing video, reads every joint the rig logged, and prints TEXT only:
hands cut by the frame, cuts at a joint, props through a face, a face hidden behind another actor, feet sliding
(moving without walking), teleports, poses that snap without in-betweens, hands that can't reach their target,
props jumping between hands, broken perspective, the shadow over his face, faces in the phone UI zones.

  python3 body_gate.py ../episodes/NAME_e.py [--fps 6] [--from 0 --to 12] [--out REPORT.json]
  -> exit 0 = PASS (warnings allowed), 1 = FAIL. Report: skills/library/qa/body/<name>.json (studio build reads it).
Fix the numbers it names (move an actor, raise a hand, re-stage), run it again: no stills needed until it says PASS.
"""
import os, sys, json, math, argparse, hashlib, re, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('--fps', type=float, default=4.0)
    ap.add_argument('--from', dest='t0', type=float, default=0.0); ap.add_argument('--to', dest='t1', type=float, default=None)
    ap.add_argument('--out'); a = ap.parse_args()
    src = open(a.episode).read()
    if "STYLE_E_VERT'] = '1'" in src or 'STYLE_E_VERT"] = "1"' in src: os.environ['STYLE_E_VERT'] = '1'
    import numpy as np
    import style_e, rig
    EP = style_e.load_episode(a.episode)
    rig.LOGGING = True; dt = 1.0 / a.fps
    class Stub:                                                     # clips are not needed to check bodies
        def frame(self, key, ct): return np.full((style_e.H, style_e.W, 3), 60, np.float32)
    t1 = a.t1 if a.t1 is not None else EP.TOT; n = int((t1 - a.t0) * a.fps) + 1
    for i in range(n):
        t = a.t0 + i * dt
        if t >= EP.TOT: break
        k = next((j for j, s in enumerate(EP.SHOTS) if s[0] <= t < s[1]), len(EP.SHOTS) - 1); s = EP.SHOTS[k]
        rig.FRAME.update(t=round(t, 3), shot=k, dt=dt)
        s[2](t, t - s[0], s[1] - s[0], Stub())
    issues = check(rig.LOG, dt, EP)
    legacy = [w for w in ('cig(', 'fist_cig(', 'actor(', 'cast5.figure(', 'fg(') if re.search(r'(?<![\w.])' + re.escape(w), src)]
    if legacy: issues.append(('WARN', 0, EP.TOT, '-', 'legacy', f"old free drawing in the file ({', '.join(legacy)}): not checked - move it to rig.Actor"))
    said = {L.key for _, L in rig.SAYS}
    for t0_, key, txt in getattr(EP, 'VO', []):
        if key not in said: issues.append(('WARN', t0_, t0_, '-', 'no_lips', f"voice line '{key}' has no lip sync - rig.voices(VO, dee=dee, shadow=sh)"))
    if not rig.LOG: issues.append(('FAIL', 0, EP.TOT, '-', 'no_rig', 'no rig.Actor / rig.Shadow drawn: nothing to check (use rig.py, rule 5.9)'))
    lines = group(issues)
    fails = sum(1 for l in lines if l[0] == 'FAIL'); warns = len(lines) - fails
    status = 'FAIL' if fails else 'PASS'
    name = os.path.splitext(os.path.basename(a.episode))[0]
    print(f'BODY GATE {name}: {status}  ({fails} fail, {warns} warn, {n} samples @ {a.fps:g}/s, {len(rig.LOG)} bodies)')
    for lv, t0, t1, who, code, msg in lines[:45]:
        print(f'{lv:4} {t0:6.2f}-{t1:6.2f}s  {who:<8} {msg}')
    if len(lines) > 45: print(f'... {len(lines) - 45} more in the report')
    out = a.out or os.path.join(ROOT, 'skills', 'library', 'qa', 'body', f'{name}.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(dict(episode=os.path.relpath(a.episode, ROOT) if a.episode.startswith('/') else a.episode, status=status,
                   sha256=hashlib.sha256(src.encode()).hexdigest(), fps=a.fps,
                   issues=[dict(level=l[0], t0=l[1], t1=l[2], who=l[3], code=l[4], msg=l[5]) for l in lines]), open(out, 'w'), indent=1)
    print('report:', os.path.relpath(out, ROOT))
    sys.exit(1 if fails else 0)

# ---------------- checks ----------------
def inside(p, W, H, m=0): return -m <= p[0] <= W + m and -m <= p[1] <= H + m
def edge_dist(p, W, H): return min(p[0], W - p[0], p[1], H - p[1])
def seg_circle(p0, p1, c, r):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L2 = dx * dx + dy * dy or 1
    k = max(0, min(1, ((c[0] - p0[0]) * dx + (c[1] - p0[1]) * dy) / L2)); q = (p0[0] + k * dx, p0[1] + k * dy)
    return math.hypot(q[0] - c[0], q[1] - c[1]) < r
def circ_overlap(c1, r1, c2, r2):
    """fraction of circle 2 covered by circle 1 (approx)"""
    d = math.hypot(c1[0] - c2[0], c1[1] - c2[1])
    if d >= r1 + r2: return 0.0
    if d <= abs(r1 - r2): return 1.0 if r1 >= r2 else (r1 / r2) ** 2
    a = r1 * r1 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1)) + r2 * r2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2)) \
        - 0.5 * math.sqrt(max(0, (-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2)))
    return a / (math.pi * r2 * r2)

LIMBS = [('shoulder_{s}', 'elbow_{s}', 'arm'), ('hip_{s}', 'knee_{s}', 'leg')]

def check(LOG, dt, EP):
    HID = {}
    out = []; prev = {}; by_t = {}
    for i, e in enumerate(LOG): e['_i'] = i; by_t.setdefault(e['t'], []).append(e)
    for t in sorted(by_t):
        frame = by_t[t]; acts = [e for e in frame if e['kind'] == 'actor']; shs = [e for e in frame if e['kind'] == 'shadow']
        for arm in (e for e in frame if e['kind'] == 'shadow_arm'):            # an arm drawn over the actors
            for e in acts:
                J = e['joints']; r = J['head_r'] * J['scale'] * 0.8 + arm['width'] * 0.5
                if any(seg_circle(p0, p1, J['eye'], r) for p0, p1 in zip(arm['pts'][:-1], arm['pts'][1:])):
                    out.append(('FAIL', t, 'shadow', 'arm_face', f"the shadow's arm crosses {e['name']}'s face - touch(side='auto') or move the shadow to that side"))
        for e in acts:
            W, H, J, nm, sc = e['W'], e['H'], e['joints'], e['name'], e['sc']
            hl = 59.5 * sc; hr = J['head_r'] * J['scale']
            def add(lv, code, msg): out.append((lv, t, nm, code, msg))
            # framing: hands / joints / head
            for side in 'lr':
                hp = J['hand_' + side]; sh, el = J['shoulder_' + side], J['elbow_' + side]
                pts = [hp['wrist'], hp['tip'], hp['palm']]
                if inside(sh, W, H) and inside(el, W, H) and any(not inside(p, W, H) for p in pts):
                    add('FAIL', 'hand_cut', f'{side} hand cut by the frame edge - move him in or cut above the elbow')
                for jn in ('elbow_' + side, 'knee_' + side):
                    p = J[jn]
                    if 0 <= edge_dist(p, W, H) < 0.12 * hl and inside(sh if 'elbow' in jn else J['hip_' + side], W, H):
                        add('WARN' if e['walking'] else 'FAIL', 'joint_cut', f'frame edge cuts exactly at the {jn.split("_")[0]} ({side}) - cut mid-limb or show it whole')
                g = hp.get('geom')
                if g:
                    p0, p1 = g['seg']
                    if inside(hp['palm'], W, H) and (not inside(p0, W, H) or not inside(p1, W, H)):
                        add('FAIL', 'prop_cut', f"{hp.get('prop')} in the {side} hand cut by the frame edge")
                    for o in acts:
                        oh, orr = o['joints']['head'], o['joints']['head_r'] * o['joints']['scale']
                        if o is e: hit = seg_circle(p0, p1, o['joints']['eye'], 0.3 * orr)          # own face: only across the eyes (lips are fine)
                        else: hit = e['_i'] > o['_i'] and abs(e['feet'] - o['feet']) < 40 and seg_circle(p0, p1, oh, orr * 0.92)   # same depth, drawn in front
                        if hit:
                            add('FAIL', 'prop_face', f"{hp.get('prop')} ({side} hand) goes through {'his own' if o is e else o['name'] + chr(39) + 's'} face")
                    tb = J['torso']; mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    if tb[0] + 8 < mid[0] < tb[2] - 8 and (tb[1] + tb[3]) / 2 < mid[1] < tb[3] - 8 and not e['walking']:
                        add('WARN', 'prop_belly', f"{hp.get('prop')} ({side} hand) sits on his belly - raise the hand (reach) or hold it outside the body")
            hc = J['head']
            if inside(J['neck'], W, H) and not inside(hc, W, H): add('FAIL', 'head_cut', 'head out of frame while the body is in')
            elif inside(hc, W, H) and edge_dist(hc, W, H) < 0.55 * hr and hc[1] > 0.55 * hr: add('WARN', 'head_edge', 'head touching the frame edge')
            if H > W:                                                   # vertical Short: phone UI
                if inside(hc, W, H) and (hc[1] > 0.80 * H or (hc[0] > 0.86 * W and hc[1] > 0.45 * H)):
                    add('WARN', 'ui_zone', 'face under the Reels/Shorts buttons or caption zone')
                if hr < 0.03 * H and inside(hc, W, H): add('WARN', 'too_small', f'face {2 * hr:.0f} px: too small to read on a phone (>= {0.06 * H:.0f})')
            for side, miss in e['misses']:
                if miss > 0.18 * hl: add('FAIL', 'reach', f"{side} hand can't reach its target: {miss:.0f} px short - move closer by ~{miss:.0f} px")
            for ev in e.get('events', []):
                if ev['kind'] == 'give':
                    A, B = ev['a'], ev['b']
                    pa, pb = A.screen_joints(ev['t'], True)['hand_' + ev['sa']]['palm'], B.screen_joints(ev['t'], True)['hand_' + ev['sb']]['palm']
                    gap = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                    if gap > 0.9 * hl: add('FAIL', 'handoff', f"{A.name} -> {B.name}: hands {gap:.0f} px apart when the prop changes hands - stand closer")
            # motion vs previous sample
            p = prev.get(nm)
            if p and p['shot'] == e['shot']:
                gap_t = t - p['t']
                mv = math.hypot(e['x'] - p['x'], e['feet'] - p['feet'])
                if mv > 0.35 * H: add('FAIL', 'teleport', f'jumps {mv:.0f} px inside one shot - cut to a new shot or walk()')
                elif mv > 20 * gap_t + 2 and not e['walking'] and not p['walking'] and not e['slide']:
                    add('FAIL', 'glide', f'slides {mv:.0f} px without walking (feet glued) - use walk() or slide() for a car / chair')
                if abs(e['sc'] - p['sc']) / p['sc'] > 0.08 and not e['slide'] and not e['walking']:
                    add('WARN', 'scale_jump', f'size changes {p["sc"]:.2f} -> {e["sc"]:.2f} inside a shot')
                rate = max(abs(e['pose'][c] - p['pose'][c]) for c in ('la1', 'la2', 'ra1', 'ra2', 'll1', 'll2', 'rl1', 'rl2')) / max(gap_t, 1e-6)
                if rate > 1500 and not e['walking']: add('FAIL', 'snap', f'pose snaps ({rate:.0f} deg/s) - give the move a dur (in-betweens)')
            prev[nm] = dict(t=t, shot=e['shot'], x=e['x'], feet=e['feet'], sc=e['sc'], pose=e['pose'], walking=e['walking'])
        # between actors
        for i, a in enumerate(acts):
            for b in acts[i + 1:]:
                ja, jb = a['joints'], b['joints']; ra, rb = ja['head_r'] * ja['scale'], jb['head_r'] * jb['scale']
                # who is in front = drawn later (later in LOG)
                front, back = (b, a) if b['_i'] > a['_i'] else (a, b)
                jf, jbk = front['joints'], back['joints']
                cov = circ_overlap(jf['head'], jf['head_r'] * jf['scale'], jbk['head'], jbk['head_r'] * jbk['scale'])
                if cov > 0.35: out.append(('WARN' if front['walking'] else 'FAIL', t, back['name'], 'face_hidden', f"{back['name']}'s face {cov * 100:.0f}% hidden behind {front['name']} - re-stage"))
                if abs(a['feet'] - b['feet']) > 12:
                    near, far = (a, b) if a['feet'] > b['feet'] else (b, a)
                    if near['sc'] < far['sc'] * 0.98: out.append(('FAIL', t, near['name'], 'perspective', f"{near['name']} stands nearer (feet lower) but is smaller than {far['name']}"))
                elif abs(a['sc'] - b['sc']) / min(a['sc'], b['sc']) > 0.18:
                    out.append(('WARN', t, a['name'], 'size', f"{a['name']} and {b['name']} on the same floor line but {a['sc']:.2f} vs {b['sc']:.2f} in size"))
        for s in shs:
            for e in acts:
                if e['key'] != 'dee' and len([x for x in acts if x['key'] == 'dee']): continue
                J = e['joints']; cov = circ_overlap(s['head'], s['head_r'], J['head'], J['head_r'] * J['scale'])
                if cov > 0.2 and s['_i'] > e['_i']: out.append(('FAIL', t, 'shadow', 'shadow_face', f"the shadow's head covers {e['name']}'s face ({cov * 100:.0f}%)"))
                cov2 = circ_overlap(s['head'], s['head_r'], J['head'], J['head_r'] * J['scale'] * 1.1)
                if cov2 > 0.4 and s['_i'] < e['_i'] and s['alpha'] > 0.5: HID.setdefault(s['name'], []).append(t)
            for side, miss in s['misses']:
                if miss > 0.03 * s['h']: out.append(('FAIL', t, 'shadow', 'reach', f"shadow's {side} hand {miss:.0f} px short of its target - move it closer"))
            if s['alpha'] > 0.5 and not inside(s['head'], s['W'], s['H']): out.append(('WARN', t, 'shadow', 'head_out', "the shadow's head (its eyes) is out of frame"))
    for nm, ts in HID.items():                                                   # hidden behind his head for > 0.6 s = FAIL (user 17 Dec)
        run = [ts[0]]
        for a_, b_ in zip(ts, ts[1:] + [None]):
            if b_ is not None and b_ - a_ <= dt * 1.5: run.append(b_); continue
            if run[-1] - run[0] >= 0.6: out += [('FAIL', x, 'shadow', 'shadow_hidden', f"{nm} hidden behind his head - rise_over() puts it above him") for x in run]
            if b_ is not None: run = [b_]
    return out

def group(issues):
    """(level, t, who, code, msg) samples -> ranges"""
    issues = [i if len(i) == 5 else (i[0], i[1], i[3], i[4], i[5]) for i in issues if len(i) in (5, 6)] if issues else []
    rows = {}
    for lv, t, who, code, msg in sorted(issues, key=lambda z: (z[2], z[3], re.sub(r'\d+', '#', z[4]), z[1])):
        k = (lv, who, code, re.sub(r'\d+', '#', msg))
        r = rows.get(k)
        if r and t - r[-1][1] <= 0.5: r[-1][1] = t; r[-1][2] = msg
        else: rows.setdefault(k, []).append([t, t, msg])
    out = [(k[0], a, b, k[1], k[2], m) for k, rs in rows.items() for a, b, m in rs]
    return sorted(out, key=lambda z: (z[0] != 'FAIL', z[1]))

if __name__ == '__main__':
    main()
