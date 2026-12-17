# RIG - bodies, props, the shadow (rule 5.9, user 17 Dec)

Why: the old way pasted fixed pose pictures and drew props at GUESSED pixels (`cig(fr, t, hx, hy + 6, 95, 150)`).
Result: giant cigarettes, cigarettes stuck to bellies, hands cut by the frame, 10 rounds of picture fixes.
Now: every body is a skeleton (`scripts/rig.py`), props hang on the hand, and `body_gate.py` checks it all in TEXT.

Reference episode with every move: `episodes/rig_demo_e.py` (passes the gate).

## Write a scene
```python
import rig
dee = rig.Actor('dee', x=360, feet=1500, sc=1.0)            # mo / dee / ob / lu / x_friend ... (cast.py keys)
ob  = rig.Actor('ob',  x=650, feet=1500, sc=1.0, flip=True)  # flip mirrors the whole body
sh  = rig.Shadow(cx=150, base=1540, h=1050)

dee.walk(0.0, 2.2, to_x=360)                 # planted feet: step length + bob come from the leg bones
ob.hold(0.0, 'r', 'cig', lit=True)           # prop IN the hand; size from rig.PROPS (hand lengths), never pixels
ob.give(3.0, 'r', dee, 'r')                  # both hands meet at chest height, the prop changes hands at 3.0
dee.reach(4.2, 6.2, 'r', 'mouth').drag(5.0, 5.8)   # IK: the filter goes to HIS lips, hand drawn in front of the face
dee.key(6.5, 'shrug', mood='tired')          # any cast5 pose or a dict, reached with the profile's timing
sh.emerge(1.0, 2.6).lean_to(3.4, 9.8, dee, 'ear_l').whisper(3.6, 5.0)

def shot(t, u, d, c):
    fr = bg(t)
    sh.draw(fr, t)                           # 1. the shadow body (behind everyone)
    for a in (mo, lu, ob, dee): a.draw(fr, t)    # 2. actors, back row first
    return finish(fr, t)
```
**Sam** = `rig.Actor('sam', ...)`, drawn by `scripts/sam.py` (hand-inked, from the parts sheet). Head views by gaze:
`idle` front, `idle:r` / `idle:l` 3/4, `idle:R` / `idle:L` side (walking turns it on by itself). Example: `episodes/sam_demo_e.py`.

All times are GLOBAL episode seconds. Sides `l` / `r` = the character's own hands as drawn unflipped.

## Moves (Actor)
| call | what it does |
|---|---|
| `key(t, pose, mood=, dur=, la=(a1,a2), ra=, tilt=, hand_r='open')` | go to a pose over `dur` (default = profile) with wind-up + overshoot |
| `face(t, mood)` / `turn(t, flip)` / `lean(t, deg)` | face (`happy:r` = gaze right), facing side, body lean around the feet |
| `walk(t0, t1, to_x, feet=, sc=)` | walk there; feet never slide; arms swing against the legs |
| `slide(t0, t1, x=, feet=, sc=)` | moved by something else (car, chair, camera push) - allowed by the gate |
| `place(t, x=, feet=, sc=)` | jump to a new spot ONLY at a cut |
| `hold(t, side, prop, lit=, tip=)` / `hold(t, side, None)` | take / let go of a prop |
| `reach(t0, t1, side, target)` | hand (or the prop's use point) to `'mouth'`, `'ear_r'`, `'look'` (phone to read), `(other, 'shoulder_l')`, `(x, y)` or `f(t)` |
| `give(t, side, other, side2)` | hand-to-hand pass |
| `mouth(t, 'cig')` / `drag(t0, t1)` | cigarette in the lips / ember glows |
| `tip(t, side)` | screen point of the prop tip (for `wisp()` smoke) |
| `joint(t, name)` | screen point of a joint: head mouth eye ear_l/r neck shoulder_l/r elbow_l/r hand_l/r hip knee foot |

Automatic (no code): feet always on the floor (any pose), breathing, blinking, idle weight shift (lean around the
feet, never sliding), head follow-through when moving, cups tip toward the mouth when drinking, the cigarette points
out + down (away from face and body), a hand at the mouth / ear is drawn in front of the face.

## Dee turned heads (`scripts/dee_head.py`, user 17 Dec)
Same gaze letters as Sam: `:r`/`:l` = 3/4 head, `:R`/`:L` = side head (cap brim forward); `:u`/`:d`/none = old front head. Walking/running Dee auto-uses the side head. NOTE: `:r`/`:l` on Dee now TURNS the head (before: eyes only). Flag is `CAST['dee']['turn']`.

## Move library (`scripts/acts.py`, user 17 Dec) - Sam + Dee, look here FIRST
37 one-line moves, each returns its end time: `t = acts.run(sam, 0, to_x=800); t = acts.fall_forward(sam, t); acts.get_up(sam, t)`.
walk run jump fall_back fall_forward get_up sit stand_up look_back smile laugh excited sly sad cry scared surprised angry regret
think talk shout wave nod shake_head shrug point phone read drink yawn sleep cheer open_door close_door light_off light_on.
Doors and the light switch: `scripts/stage.py`. After any change: `python3 scripts/acts_catalog.py OUT` (body check + sheets).
Limits: Dee has a front head only (look_back = eyes + lean; Sam turns to side view).

## Ready acting beats (`scripts/beats.py`) - use these first
One line per piece of acting; each returns its END time, so they chain. Timing follows the character (Lu slow, Ob snappy).
```python
import beats
t = beats.offer_cig(ob, dee, 0.5)        # pack out, tap one out, lean in / he looks, pulls back, reaches half way, takes it
t = beats.light_up(dee, t)               # filter to lips, lighter to the tip, flame, first drag, exhale
t = beats.cough(dee, t)                  # 3 coughs: bends, fist to mouth, smoke bursts
beats.tempt(sh, dee, 2.0, 13.5)          # shadow: rise, beside his ear, whisper, hand on shoulder, lets go, sinks
```
All beats: offer_cig, light_up, drag, exhale, cough, refuse, scroll_phone, sigh, shrug, nod, shake_head, laugh, wave,
drink, collapse_sit, look, tempt (shadow), gloat (shadow). Example scene: `episodes/beats_demo_e.py` (gate PASS).
New beat = a function in beats.py built from rig moves (never pixels). Outside mocap libraries (CMU, Bandai Namco...) are 3D,
realistic bodies, no prop/partner timing, and Bandai Namco is non-commercial: not used; our own beats + his phone mocap instead.

## Lip sync (automatic from the voice files)
```python
VO = [(3.6, 'shadow1', 'Take it.'), (6.4, 'dee1', 'It was just one.')]
rig.voices(VO, dee=dee, shadow=sh)          # key prefix -> who speaks
```
Mouth follows WORK/vo/<key>.wav: loudness = how open, the letters = the shape (A wide, E teeth, O round, M closed, S small),
changes on twos (12 / s, no chatter), small talking nods. The shadow has no mouth: its eyes + red glow pulse with its voice.
Before the voices exist (gate, early stills) it flaps from the text. Gate WARN: a voice line with no lip sync.

## Mocap from his phone (`scripts/mocap.py`)
Film: phone on a stand at chest height, 2-3 m away, WHOLE body in frame, plain wall, good light, face the camera, act
slow and big, 3-15 s. Then `python3 mocap.py clip.mp4 refuse --start 1 --end 6` -> `motions/refuse.json` (prints how much
of the body it found + angle ranges). Use: `dee.play(12.0, 'refuse', parts=('arms', 'head', 'lean'), amount=1.0, mirror=False)`.
Like a mirror: his image-left arm = the character's screen-left arm. Legs only with `parts=(..., 'legs')` (feet stay on the
floor anyway). The video is only read for the skeleton: it never goes into a video or the repo (faceless rule).
Example motion: `motions/test_tpose.json` (from a test photo, arms out).

## Personality = how each one MOVES (`rig.PROFILES`)
| who | feel | numbers |
|---|---|---|
| Dee (discipline) | steady, economical, upright | 0.42 s moves, small overshoot, slow sway, 1.8 steps/s |
| Mo (motivation) | bouncy, quick, big wind-up + overshoot | 0.30 s, overshoot 1.5, fast sway, 2.2 steps/s, big bob |
| Ob (obsession) | tense, snappy, leans in, fidgety hands | 0.22 s, almost no overshoot, hand jitter, blinks fast |
| Lu (lust) | slow, smooth, leans back, lazy sway | 0.70 s, big slow sway, 1.5 steps/s |
| extras | neutral | 0.45 s |
| Sam (second character) | clear wind-up before a move, soft overshoot | 0.45 s, antic 0.12, 1.8 steps/s |
| the shadow | floats, sways, blinks; leans beside his ear (never over his face); whisper = narrow eyes + small nods; laugh = shoulders shake | `rig.Shadow` |

## Props (`rig.PROPS`, size in HAND LENGTHS; hand = 59.5 px at sc 1)
cig 1.1 · lighter 0.48 · phone 0.95 · cup 0.66 · bottle 1.3 · book 1.25 · notebook 1.2 · pen 0.9 · dumbbell 1.4 · remote 0.9.
New prop = one row in `PROPS` + a few lines in `draw_prop()`; never draw a prop by pixels in an episode.

## The gate (text only, ~1 min for a Short)
`python3 scripts/body_gate.py episodes/NAME_e.py` -> PASS / FAIL lines with times + the fix. `studio.py run NAME build`
runs it first and blocks the render on FAIL. FAIL: hand / prop cut by the frame, frame edge exactly at a joint,
prop through a face, a face hidden behind someone standing still, sliding without walking, teleports, snapping poses,
a hand that can't reach (says how many px to move), a hand-off with hands apart, nearer-but-smaller (perspective),
the shadow's head over his face. WARN: phone UI zones, faces too small for a phone, prop on the belly, edges.
Workflow: write the scene -> gate -> fix the numbers it names -> gate PASS -> ONE sheet of stills -> build.

## The shadow has NO arms (user 17 Dec, rule 5.2)
Head + body only. Its moves: emerge, loom, lean_to (beside the ear), whisper, laugh, say (eyes pulse), retreat. `touch()` / `draw_front()` exist for old files but draw nothing.

## THE SHADOW v2 = smoke ghost (user 17 Dec drawing)
`sh = rig.Shadow(h=680 * dee_scale)` (h = Dee's height). Draw it BEFORE the actors. Moves:
`sh.peek(t0, t1, dee)` (usual: out from behind his head, back at t1) · `lean_to(t0, t1, dee, 'ear_l')` · `whisper` · `laugh` (grin wide) ·
`say` / `rig.voices(VO, shadow=sh)` (grin opens with the voice) · `emerge` / `retreat` / `loom`. Example + gate PASS: `episodes/ghost_demo_e.py`.
MAIN MOVE: `sh.rise_over(t0, t1, dee)` - from behind his head, up like smoke, floats ABOVE him looking down (`look_at`), back behind at t1. Gate `shadow_hidden` FAILs if it stays hidden behind his head > 0.6 s.
