---
name: rules-animation
description: Visual rules for Voidmind_SRD videos - the UI-explainer look, the 4 fixed characters (A LINE / pixel), scenes and places, problem-object clarity, editing techniques (zooms, whips, cuts, pace), covers and thumbnails, brand signatures. Use when designing, animating, editing or checking any visual.
---

# Chapter 5 - Animation, look & editing
> Contents: 5.1 Look · 5.2 The cast = 4 fixed characters, TWO looks only · 5.3 Places · 5.4 Clarity of the problem object · 5.5 Editing - Shorts · 5.6 Editing - long videos · 5.7 Cover / thumbnail (strict gate) · 5.8 Check before delivering
> Index of all chapters: `skills/RULEBOOK.md`


## 5.1 Look
_UI-explainer, engine `skills/reel-studio/scripts/ui.py`_
Dark / cream grid backgrounds switched per section, rounded cards with soft shadow, Inter font, key word in italic serif
inside a blue selection box, counters / bars / pills, cursor clicks. Palette = constants in `ui.py` (never invent brand colours).
Style card `references/style-ui-explainer.md`; 7 brand signatures (>= 5 per video) + banned look in `references/brand-style.md`.
Footage only inside UI windows (never full screen) - see `skills/rules-footage/SKILL.md`.
- **STORY LOOK (user approved 15 Dec, #16 The Glow)** for silent stories (and next the longs' animation): engine `skills/reel-studio/scripts/glow.py`.
  Warm paper texture + wobbly hand lines that boil every 3 frames, mood colours (dark blue night / warm beige day), bloom, vignette,
  PatrickHand font, accents only phone-blue / notification-red / lamp-amber. Dee v2 = profile, filled body, face acts (tired / focus / closed).
  The Glow (his phone urge) = a smoky dark copy of Dee (same cap + body, one red eye), legs melt into smoke from the phone; its SIZE = the habit's state.
  Dee always IN FRONT of the Glow (`dee_mask`). Built from the 2 references in `skills/library/archive/references/`.
- **STORY LOOK (user approved 15 Dec, #16 The Glow)** for silent stories (and next the longs' animation): engine `skills/reel-studio/scripts/glow.py`.
  Warm paper texture + wobbly hand lines that boil every 3 frames, mood colours (dark blue night / warm beige day), bloom, vignette,
  PatrickHand font, accents only phone-blue / notification-red / lamp-amber. Dee v2 = profile, filled body, face acts (tired / focus / closed).
  The Glow (his phone urge) = a smoky dark copy of Dee (same cap + body, one red eye), legs melt into smoke from the phone; its SIZE = the habit's state.
  Dee always IN FRONT of the Glow (`dee_mask`). Built from the 2 references in `skills/library/archive/references/`.

_STORY LOOK - the Glow (user 15 Dec):_ the Glow = smoky dark copy of Dee with **NO cap** (bald round head), red eye; a red
jagged GRIN shows while it speaks or laughs (`glow_char(grin=)`). Its lines = black smoke speech cloud + red words + puff-tail to
it (`cloud()` in `glow16_build.py`); Dee's own lines stay plain ink text.

## 5.2 The cast = 4 fixed characters, TWO looks only
_user 11 Dec_
- Mo / Dee / Ob / Lu keep names, looks, roles and personalities forever (card `references/cast.md`). Dee = the viewer's avatar
  (and the user's avatar in the 66-day series). Other people = extras (`cast.EXTRAS`), never new named leads. No voices (speech bubbles only).
- Cast in at least half of the scenes of every Short and on the cover.
- `cast.STYLE = 'line'` (DEFAULT, A LINE, `scripts/cast5.py`) or `'pixel'` (`cast.py`, HD faces). All other trials deleted.
  Full reference image `skills/reel-studio/assets/cast_all_states.png` (`python3 cast5.py all OUT.png`).
- A LINE (FINAL, "اینا عالین، همینا بمونه"): round head, thick ink outline; Mo soft messy blond fringe (NEVER upward spikes = crown),
  Dee black cap brim right, Ob dark hair + white headband, Lu slick purple; OVAL torso in the character colour; rubber-hose black
  arms (smooth curve through the elbow) + stick legs; FIXED bone lengths (bend, NEVER stretch); REAL skin-colour hands, 4 slim
  fingers + thumb (relax / open / point / fist; NO gloves, NO cuffs); outlined shoes.
- API: any pose as `'body/mood'` (e.g. `wave/happy`, `sitphone/zombie`) + gaze `:r :l :u :d :dr :dl`; pixel names map via `cast.LINE_MAP`; bed scenes use `cast5.head`.
- A/B test: `reelkit.py SPEC render --cast pixel --work DIR2` (or yaml `cast: pixel`); post both as IG Trial Reels, compare
  after 48 h (3-s hold, avg watch %, shares + saves per 1k); log in `skills/library/README.md`; decide after 3 reels.
- TODO: rebuild the 5-alarms skit (`reels/onemore.yaml`) with fixed-length cast5 arms (bed arms in `b_bed` still stretch).

## 5.3 Places
_user 10 Dec - "why always the same scene?"_
- Every video moves through >= 3 places / times of day (`scripts/scenes.py`, block `place`: 20 places x morning/day/sunset/night x alone/crowd).
- 50 ready vertical scenes `scenes.FIFTY` (catalogue `skills/reel-studio/assets/scenes_50.png`). Horizontal scenes are built with the first long that needs them (new layouts, not crops).
- A missing place -> add it to the library (reusable), never a one-off.

## 5.4 Clarity of the problem object
_user 10 Dec on video 10_
In the first 3 s the viewer must SEE the distraction: it acts (phone `buzz`: shakes, light, arcs, sound), the character reacts
(`glance`, gaze suffix), his mind shows it (`think` bubble). Props readable in 0.5 s (phone = camera bump with 3 lenses).
Characters never sit frozen: typing bob, glances, mood change every 2-3 s.

## 5.5 Editing - Shorts
_Shorts, user 8 Dec_
- One real edit technique every 2-3 s, each with its SFX: `ui.punch_zoom` (key word / reveal), `ui.hold_zoom` (cut-in to a detail),
  `ui.ken_burns` (no static shot ever), `ui.shake` (fail), `ui.whip` (scene change), `ui.glitch` (temptation), `ui.flash` (payoff),
  `ui.vignette` (tense beat), hard cuts on the beat, jump-cut zoom on repeated words. No shot over 3 s without a change.
- SILENT STORY: pace changes on purpose (slow holds in the trap, 0.5-0.8 s montage cuts in the grind, 3-5 s hold at the payoff);
  `DAY n` counter top-left; first shot = last shot changed.

- SERIES IDENTITY ON EVERY SHORT (user 13 Dec): DAY n/66 meter in a top corner (same style as the longs); 1 real clip
  only where it fits (`rules-footage`). End card max ~1 s (no long silent tail).

## 5.6 Editing - long videos
_long videos, CALM STYLE, user 10 Dec, ref youtu.be/80Xk-RqnDJA_
Shots 2-4 s (user 14 Dec "faster slide changes": something NEW on screen at least every 3-4 s - cut, pop-in, punch-in or
caption change; never a still wait) with slow pans; Ken Burns 1.0->1.04/1.1; punch zoom ONLY on the 1-2 key moments of a
chapter; soft dip cuts; alternate 3 scene types (real footage window -> clean card / chart -> cast story moment), never 3 of one type
in a row; ONE running meter for the whole video (`DAY n / 66`, "FOCUS %").

- Critic pass 14 Dec (EP0): no card / text scene may sit still > 4 s (animate it: fill, count, highlight; slow push on every scene);
  the hook (first 30 s) shows real clips, not a title card; same card never twice; source cards >= 42 px body text at 1080p,
  on screen >= 4 s; first frame is never black; leave a 15 s end-screen hold = ONLY an empty page with the channel logo in the centre (user 14 Dec: no boxes, text,
  meter or character - he places the end-screen cards himself in YouTube Studio). A clip of a video we talk about is shown
  as his REAL footage of it in the glass window (e.g. his TV playing it) with a credit pill, never an empty placeholder tile.

## 5.7 Cover / thumbnail
_STRICT GATE (user 14 Dec: "very strict, only the best thumbnails come out"; longs = 3 finalists) - hook-enforced_
- Shorts (same gate, `"kind": "short"`): >= 3 cover candidates -> 1 finalist, 1080x1920; every word inside the CENTRE 3:4
  crop (Instagram grid); headline >= 10 % of the width, smallest >= 6 %; feed mock = IG grid (dark + light) + Shorts tile +
  grayscale. Adapt `scripts/thumb_wolf10.py`.
- Longs: make >= 6 candidates, 6 DIFFERENT ideas (question / receipt number / real-proof photo / pattern / series ...), one YAML
  `thumbs/<name>.yaml` for `scripts/thumbkit.py` (it writes `spec.json` with every word + text box + object box). 1280x720 from 2560x1440.
- Design rules (the gate FAILS any break): max 4 words; headline >= 14 % of height, smallest text >= 8 %; text vs its own
  background >= 4.5:1 (also at 168 px); text never touches the edge or collides with a photo / character; coloured
  background (edges must not melt into YouTube dark #0f0f0f or light #f9f9f9 mode); one strong accent colour, max 3
  colours; not cluttered; nothing under the timestamp corner (bottom-right); no real face (YuNet check; our cartoon
  cast is allowed); no money, no clickbait words; it ADDS to the title, never repeats it (<= 50 % shared words);
  never reveal the payoff; every idea must really be in the video.
- Gate: `python3 skills/reel-studio/scripts/thumb_gate.py spec.json` (auto + rank + feed mock: dark / light mode,
  168 px mobile, grayscale) -> critic pass on the feed mock as a cold viewer, may pick other auto-PASS finalists, every
  score >= 8 (clarity in 1 s at phone size, curiosity gap, emotion, feed pop, title synergy, truthful, series brand,
  different from the niche) -> `--sign manual.json` -> PASS report `skills/library/qa/thumbs/`. `.claude/hooks/qa_guard.py`
  blocks sending any *thumb* image that is not a PASS finalist.
- After upload (scheduled / private): `vidiq_score_thumbnail` each finalist with the real title (5 credits each), log the
  scores in `manual.json` "vidiq_after_upload"; any < 60 -> replace it from the next-best candidate.
- YouTube Studio "Test & compare" with the 3 finalists (winner = watch time); log the winner in the episode's `metadata.md`.

## 5.8 Check before delivering
Part of the quality gate (rule 1.10, `qa_gate.py` + sign). `skills/reel-critic` on the rendered video (ONE contact sheet, first 3 s, sound); fix weak / static / unreadable scenes; re-render only those.
