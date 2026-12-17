---
name: rules-animation
description: Visual rules for Voidmind_SRD videos - the UI-explainer look (cards / charts) and STYLE E (the ONLY character look), the 4 fixed characters, places, problem-object clarity, editing for Shorts and longs, covers / thumbnails with their strict gate. Use when designing, animating, editing or checking any visual.
---

# Chapter 5 - Animation, look & editing   · index: `skills/RULEBOOK.md`

## 5.1 Look
- UI-EXPLAINER (default, `scripts/ui.py`): dark / cream grid backgrounds per section, rounded cards with soft shadow, Inter, key word in italic serif in a blue box, counters / bars / pills, cursor clicks.
  Palette = `ui.py` constants only. Style card `references/style-ui-explainer.md`; 7 brand signatures (>= 5 per video) + banned look in `references/brand-style.md`. Footage only inside UI windows (Ch 6).
- STYLE E = THE ONLY CHARACTER LOOK (user 16 Dec: "save this style, delete the old ones, keep only this"). All code, 0 credits per video except voices.
  Character = the CAP Dee (`cast5.py`, key 'dee', `cast5.LEG_FILL = "skin"`): arms + legs in his FACE colour with an ink outline; PINK phone held in ONE hand (`phone='hand'`; blue melted into his blue top).
  Sheet `assets/dee_real/style_e/dee_cap_sheet.jpg`. Engine / test `scripts/style_e_test.py`.
  EXPORT (user 17 Dec): EVERY video = 1K (1920x1080 long / 1080x1920 Short), 24 fps, H.264 crf 21 max 8 Mb/s, AAC 160k, faststart -> small file (~40-60 MB per 3-4 min). No 1440p / 4K.
  Rooms = minimal rooms drawn in code (light by time of day, rule 5.3) so he reads (cold window light, pink phone light on his face, vignette, grain, letterbox 96 px, small HUD `DAY n / 66` top-left).
  THE SHADOW (his inner monster) = tall black figure drawn in code, red glow, red slit eyes; grows out of him when he spirals, shrinks when he acts.
  Only DEE and the SHADOW speak (no narrator). Ref film 3 (Day One Films) = inspiration only.
  Old looks (STORY LOOK / glow.py, real-face Dee look B, STYLE D cut-out, puppet rig) = DELETED 16 Dec (git history only); never use them again.

## 5.2 The cast (4 fixed characters + THE SHADOW, ONE look: the line cast of `cast5.py`)
- FIXED FOREVER (user 17 Dec): Mo, Dee, Ob, Lu + the shadow (logo-shaped smoky man, red eyes + red rim: `kit_v4.shadow_man` / `rig.Shadow`).
  THE SHADOW v2 (user 17 Dec, his drawing): a FLOATING SMOKE GHOST about the size of the character - round head, tail tapering down
  and curling, black smoke body, red oval eyes, crescent grin with jagged teeth, NO ARMS. It only tempts and sometimes talks (grin opens).
  MAIN MOVE (user 17 Dec): out from BEHIND the boy's head, flows UP like smoke, floats ABOVE his head (fully visible, never hidden
  behind him), looks DOWN at him and tempts; pours back behind his head at the end: `sh.rise_over(t0, t1, dee)`. Gate FAILs if it hides > 0.6 s. Code: `rig.Shadow` -> `kit_v4.smoke_ghost`. No new characters, no redesigns; extras only as `cast.EXTRAS` in the background.
- Mo / Dee / Ob / Lu: names, looks, roles fixed (`references/cast.md`). Dee = the viewer / the user in the 66-day series.
- DEE = the user in the 66-day series = the CAP Dee in STYLE E (5.1). Others = `cast.EXTRAS`. SECOND CHARACTER = SAM (user 17 Dec, hand-inked look, sheets `skills/reel-studio/assets/characters/`); no other new leads.
- Cast in >= half the scenes of a Short and on the cover.
- `cast.STYLE = 'line'` only (`cast5.py`; the pixel look is retired). Reference `assets/cast_all_states.png`.
- A LINE: round head, thick ink outline; Mo soft blond fringe (never spikes), Dee black cap brim right, Ob dark hair + white headband, Lu slick purple; oval torso in its colour;
  rubber-hose arms + stick legs with FIXED bone lengths (bend, never stretch); skin-colour hands, 4 fingers + thumb, no gloves; outlined shoes.
- API: pose `'body/mood'` (`wave/happy`) + gaze `:r :l :u :d :dr :dl`; bed scenes `cast5.head`.
- TODO: rebuild `reels/onemore.yaml` bed arms with fixed lengths.

## 5.3 Places
FIXED PLACES (user 17 Dec): reuse the saved rooms, same look every video (Style E rooms `style_e.bg_of`: bed, bednight, desk, deskeve, hall, dark; sheet `assets/places_style_e.png`, 11 rooms).
LIGHT BY TIME (user 17 Dec): DAY = a BRIGHT room (`bedday`, `deskday`, `hallday`), never the dark theme; MORNING = the sun visible in Dee's window
(`bedmorning`, `deskmorning`); dark rooms only for night / evening / the shadow's low moments. Relight any room with `style_e.daylight(bg, room, morning)`.
A new place = drawn ONCE in the same style, added to `style_e.bg_of` + the sheet, then reused; never a one-off room inside an episode file.
>= 3 places / times of day per video (`scripts/scenes.py`, 20 places x 4 times x alone / crowd; 50 vertical scenes `scenes.FIFTY`, catalogue `assets/scenes_50.png`). A missing place goes into the library, never a one-off.

## 5.4 Clarity of the problem object
First 3 s: the viewer SEES the distraction act (phone buzz: shake, light, sound), the character reacts (glance), the mind shows it (think bubble). Props readable in 0.5 s. Characters never frozen; mood change every 2-3 s.

## 5.5 Editing - Shorts
- One edit technique every 2-3 s, each with its SFX: `punch_zoom`, `hold_zoom`, `ken_burns` (never static), `shake`, `whip`, `glitch`, `flash`, `vignette`, beat cuts. No shot > 3 s without a change.
- SILENT STORY: pace changes on purpose (slow trap, 0.5-0.8 s montage, 3-5 s payoff hold); first shot = last shot changed.
- DAY n/66 meter in a top corner on every Short; end card max ~1 s.

## 5.10 STORYBOARD FIRST (user 17 Dec, approved on startone v4)
Every Short with characters: 1) per shot, write what the viewer must understand WITH SOUND OFF; 2) draw ONE still per shot
(example `episodes/startone_v4_board.py`), send one numbered sheet; 3) fix by his panel numbers; 4) animate only after his yes;
5) he reviews the video by seconds, all notes at once.
What worked: two characters far enough apart that heads never touch; a visible gap between hands = hesitation; the shadow
rises fully above the cap (grin visible); cough smoke goes to the empty side; dizzy = body sways + hand on head, not only blur;
memory = bubble over a face close-up; OLD / SEATED character = upper body only, the seat hides everything below the waist.
Example of the animation: `episodes/startone_v4_e.py`. Moves: `beats.reach_halfway`, `beats.dizzy`.

## 5.6b STORY FILMS (user 16 Dec, "IT STARTS WITH ONE"; FINAL 17 Dec): NO real footage of his, ever - 100 % animation
His own clips are OUT of every video from 16 Dec on (long, Short, series): not full screen, not in a small window, not as a proof insert.
17 Dec (EP1 v4 boards): he FILMS NOTHING any more; the story is told only by animation. Real-life proof (his numbers) = things in the scene (notebook, timer, tally) + description / pinned comment text. Never write a shot list for him. We only take inspiration from the E&S films
(`archive/references/esarchives-formula.md`). NO subtitles at all (user 17 Dec, rule 4.1).
PACE (user 17 Dec, "faster so the eye never gets tired"): a change every 1.5-2.5 s (cut, camera move, character action or motion-graphic beat); no shot > 3 s without one.
A story beat of 8-15 s = 4-6 shots (wide -> close-up -> object insert -> reaction), never one held still. Characters never stand frozen: rig beats
(`beats.py`: breathe, blink, look, gesture, walk, tempt) so they feel real. MOTION GRAPHICS welcome when they ARE the story: threads that draw / snap,
timer and tally that tick, notebook text that writes itself, shadow that grows / shrinks, light that spills, whip / match cuts between places.
Only the planned emotional holds (the low, the payoff) may run 3-4 s, max 2 per video.
HARD CAP (user 17 Dec, EP1 v5 'boring, silly'): NO shot over 5 s (end screen aside); writing on paper = fast (a line in <= 1 s), montages ~0.6-1 s per cut;
no idle gestures without a reason (EP1 hand wave cut). Too slow after a render = re-cut the frames (`episodes/ep1_v6_recut.py`: trim + speed per piece, sound rebuilt) instead of re-rendering.
Short canvas = 1080x1920: `STYLE_E_VERT=1`, engine `scripts/style_e.py` + `scripts/kit_v4.py` (logo-shaped shadow, thread, smoke) + episode file
`episodes/startone_e.py` (cards, bust close-ups, aged Dee, party / street / living room). Gate kinds: `story_short` (script_gate + qa_gate, 30-58 s,
first word may come late: the hook is the picture). Render is slow (~25 min, smoke): re-render only the shot you change (`render_range`).

## 5.6 Editing - long videos (calm style)
- Something new every 3-4 s (cut, pop-in, punch-in, caption change); shots 2-4 s with slow pans, Ken Burns 1.0 -> 1.04-1.1; punch zoom only on 1-2 key moments per chapter; soft dip cuts.
- Rotate scene -> card / chart -> cast moment, never 3 of one type in a row. ONE running meter (`DAY n / 66`).
- No card still > 4 s (animate it); hook (first 30 s) = animated scene, not a title card; same card never twice; source cards >= 42 px body, >= 4 s; first frame never black.
- End: 15 s hold = empty page + channel logo centred only (he adds end-screen cards). A video we mention = an animated still of it with a credit pill, never a placeholder.

## 5.7 Cover / thumbnail (STRICT GATE, hook-enforced)
- Shorts: >= 3 candidates -> 1 finalist 1080x1920, all words in the centre 3:4 crop, headline >= 10 % width, smallest >= 6 %. Adapt `scripts/thumb_wolf10.py`.
- Longs: >= 6 candidates with 6 different ideas in `thumbs/<name>.yaml` -> `scripts/thumbkit.py` (1280x720 from 2560x1440) -> 3 finalists.
- Design: max 4 words; headline >= 14 % height, smallest >= 8 %; contrast >= 4.5:1 (also at 168 px); nothing touches the edge / collides; coloured background that doesn't melt into YouTube dark or light mode;
  1 accent, max 3 colours; nothing in the bottom-right timestamp corner; no real face (cartoon cast ok); no money / clickbait; adds to the title (<= 50 % shared words); never reveals the payoff; true to the video.
- STORY COVER (user 16 Dec, EP1 C): show the villain SAYING the temptation - the smoke ghost (rule 5.2) peeks over Dee's shoulder,
  the words in its speech bubble (thumbkit items `shadow:` + `bubble:`, yellow bubble = the accent), Dee stunned. Words inside a bubble = allowed by the gate.
- `python3 skills/reel-studio/scripts/thumb_gate.py spec.json` -> critic on the feed mock (every score >= 8) -> `--sign manual.json` -> PASS in `qa/thumbs/`.
- After upload: `vidiq_score_thumbnail` each finalist (< 60 -> replace); YouTube Test & compare (winner = watch time), log it in `metadata.md`.

## 5.8 Check before delivering
Rule 1.10. `/reel-critic` on ONE contact sheet + first 3 s + sound; re-render only the weak scenes.

## 5.9 BODY RIG - every body, prop and shadow move in code (user 17 Dec, STRICT GATE)
- New videos draw people ONLY with `rig.Actor` and the shadow with `rig.Shadow` (`reel-studio/scripts/rig.py`, guide
  `reel-studio/references/rig.md`, example `episodes/rig_demo_e.py`). Never paste a pose picture and never draw a prop by pixels.
- Props are HELD: `hold()` puts them in a hand, size from `rig.PROPS` in hand lengths (cigarette = 1.1 hands, not bigger).
  Hand to mouth / ear / another person = `reach()` (IK, fixed bone lengths); passing = `give()`; moving = `walk()` (feet planted).
- Each character moves in his own way (`rig.PROFILES`: Dee steady, Mo bouncy, Ob snappy + fidgety, Lu slow + smooth);
  the shadow (smoke ghost) peeks from behind his head, floats, leans BESIDE his ear, whispers / laughs, never covers his face (rule 5.2).
- Framing: show a limb whole or cut it mid-limb, never at a wrist / elbow / knee; hands and props inside the frame.
- Acting = `beats.py` first (offer_cig, light_up, drag, cough, refuse, scroll_phone, sigh, tempt...): one line per beat; write a new beat
  only when none fits, and add it to beats.py for next time.
- Speaking = `rig.voices(VO, dee=dee, shadow=sh)` (lip sync from the voice files; the shadow's eyes pulse). Hard or personal moves
  (refusing, lighting up, collapsing) = he acts them on his phone -> `mocap.py` -> `actor.play()`; never invent big acting by guessing angles.
- Gate: `body_gate.py episodes/NAME_e.py` = PASS before any full render (studio build blocks on FAIL). Fix the numbers it names;
  look at ONE stills sheet only after PASS (token rule 1.8).
- ACTING (user 17 Dec, smoke2 notes): the face changes with every beat (never one mood per shot); mouth follows the voice audio (`episodes/smoke2_v2.py` vis()); props that set the scene (empty packs) are there from frame 1; every memory uses the old-film look (vintage()); tempo fast, a cut every 2-6 s; no subtitles on story Shorts.
