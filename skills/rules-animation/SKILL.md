---
name: rules-animation
description: Visual rules for Voidmind_SRD videos - the UI-explainer look and the STORY LOOK (glow.py), the 4 fixed characters, places, problem-object clarity, editing for Shorts and longs, covers / thumbnails with their strict gate. Use when designing, animating, editing or checking any visual.
---

# Chapter 5 - Animation, look & editing   · index: `skills/RULEBOOK.md`

## 5.1 Look
- UI-EXPLAINER (default, `scripts/ui.py`): dark / cream grid backgrounds per section, rounded cards with soft shadow, Inter, key word in italic serif in a blue box, counters / bars / pills, cursor clicks.
  Palette = `ui.py` constants only. Style card `references/style-ui-explainer.md`; 7 brand signatures (>= 5 per video) + banned look in `references/brand-style.md`. Footage only inside UI windows (Ch 6).
- STORY LOOK (silent stories, next the longs' animation; `scripts/glow.py`): warm paper texture, wobbly hand lines that boil every 3 frames, night dark blue / day warm beige, bloom, vignette, PatrickHand;
  accents only phone-blue / notification-red / lamp-amber. Dee v2 = profile, filled body, acting face.
  The Glow (his phone urge) = smoky dark copy of Dee, NO cap, one red eye, legs melt into smoke from the phone, SIZE = the habit's state; red jagged grin while it talks / laughs (`glow_char(grin=)`).
  Its lines = black smoke cloud + red words (`cloud()`), Dee's = white cloud. Dee always in front (`dee_mask`). References in `library/archive/references/`.

## 5.2 The cast (4 fixed characters, 2 looks)
- Mo / Dee / Ob / Lu: names, looks, roles fixed (`references/cast.md`). Dee = the viewer / the user in the 66-day series.
- DEE = A FULL COPY OF HIS REAL FACE (user 16 Dec, his choice after the faceless trade-off was explained): built from his photos -
  light GREEN eyes, his hair / beard / skin tone, his real neck + hand tattoos. FINAL (16 Dec, 2nd pick, replaces "2d-a") = LOOK B `assets/dee_real/dee_B_final.jpg`
  (style ref `style_ref_B.png`): hand-drawn flat 2D, thick dark-brown wobbly outlines, warm orange flat colours, paper grain.
  STYLE D (16 Dec, his 2nd reference film, "copy only the style"): smooth vector, big round head + big white eyes with
  PUPPET RIG (user 16 Dec): Dee is built from PARTS, never cut from one scene image (the head split at the shoulders looked ugly). Sheets `assets/dee_real/rig/head_sheet.png` + `body_sheet.png` (transparent): blank-face heads, eye whites, irises, lids, brows, 10 mouths (lip-sync), torso WITH long neck under the head, upper arms behind the torso, forearms + hands in front. Engine `scripts/puppet.py`; rooms = empty plates.
  STYLE E (user 16 Dec, latest): puppet + AI-image looks REJECTED. Character = the CAP Dee (`cast5.py`, key 'dee') with arms + legs in his FACE colour + ink outline (`cast5.LEG_FILL = "skin"`, sheet `assets/dee_real/style_e/dee_cap_sheet.jpg`); DARK minimal rooms drawn in code so he reads; the shadow = tall black figure, red glow, red slit eyes, grows out of him. Ref film 3 (Day One Films) = inspiration only. 0 credits per video except voices. Test: `scripts/style_e_test.py`.
  moving iris/pupils, dark rainy-night cinematic rooms, warm lamp light, letterbox, small DAY/FOCUS counters top-left, no line boil;
  villain = dark silhouette with a neon-pink rim + yellow eyes. Scene `cutout/scene_D_night.jpg`, rig `cutout/rig_D.json` = FINAL LOOK (his pick 16 Dec). No real footage in the sample.
  MOVES = CUT-OUT ANIMATION IN CODE (`scripts/cutout.py`, his choice over AI video: AI video ~2.4k-23k credits per 10 s = unaffordable):
  1 AI scene + the same room EMPTY (plate) -> body / head / forearm layers; breathing, blinks + eyes in code, head turns, arm, line boil. Scenes = AI image edit with that sheet as reference (nano-banana-3, ~150 cr, ~200 with 2 refs).
  THE VILLAIN (66-day series) = his own dark thoughts: black shadow, spiky head, glowing yellow eyes, NO arms, NO legs, a body of black smoke
  that pours OUT OF HIS OWN BODY (ref `assets/dee_real/villain_ref.jpg`); grows when he spirals, shrinks / breaks into wisps when he acts.
  Smoke ribbons out of his shoulders/back merge into it (metaballs, `cutout.py`); angry yellow eyes. Others = `cast.EXTRAS`, never new leads.
- Cast in >= half the scenes of a Short and on the cover.
- `cast.STYLE = 'line'` (default, `cast5.py`) or `'pixel'` (`cast.py`). Reference `assets/cast_all_states.png`.
- A LINE: round head, thick ink outline; Mo soft blond fringe (never spikes), Dee black cap brim right, Ob dark hair + white headband, Lu slick purple; oval torso in its colour;
  rubber-hose arms + stick legs with FIXED bone lengths (bend, never stretch); skin-colour hands, 4 fingers + thumb, no gloves; outlined shoes.
- API: pose `'body/mood'` (`wave/happy`) + gaze `:r :l :u :d :dr :dl`; bed scenes `cast5.head`.
- A/B line vs pixel: `reelkit.py SPEC render --cast pixel`; IG Trial Reels (locked until 200 followers), decide after 3 reels.
- TODO: rebuild `reels/onemore.yaml` bed arms with fixed lengths.

## 5.3 Places
>= 3 places / times of day per video (`scripts/scenes.py`, 20 places x 4 times x alone / crowd; 50 vertical scenes `scenes.FIFTY`, catalogue `assets/scenes_50.png`). A missing place goes into the library, never a one-off.

## 5.4 Clarity of the problem object
First 3 s: the viewer SEES the distraction act (phone buzz: shake, light, sound), the character reacts (glance), the mind shows it (think bubble). Props readable in 0.5 s. Characters never frozen; mood change every 2-3 s.

## 5.5 Editing - Shorts
- One edit technique every 2-3 s, each with its SFX: `punch_zoom`, `hold_zoom`, `ken_burns` (never static), `shake`, `whip`, `glitch`, `flash`, `vignette`, beat cuts. No shot > 3 s without a change.
- SILENT STORY: pace changes on purpose (slow trap, 0.5-0.8 s montage, 3-5 s payoff hold); first shot = last shot changed.
- DAY n/66 meter in a top corner on every Short; end card max ~1 s.

## 5.6 Editing - long videos (calm style)
- Something new every 3-4 s (cut, pop-in, punch-in, caption change); shots 2-4 s with slow pans, Ken Burns 1.0 -> 1.04-1.1; punch zoom only on 1-2 key moments per chapter; soft dip cuts.
- Rotate footage window -> card / chart -> cast moment, never 3 of one type in a row. ONE running meter (`DAY n / 66`).
- No card still > 4 s (animate it); hook (first 30 s) = real clips, not a title card; same card never twice; source cards >= 42 px body, >= 4 s; first frame never black.
- End: 15 s hold = empty page + channel logo centred only (he adds end-screen cards). A video we mention = his real footage of it with a credit pill, never a placeholder.

## 5.7 Cover / thumbnail (STRICT GATE, hook-enforced)
- Shorts: >= 3 candidates -> 1 finalist 1080x1920, all words in the centre 3:4 crop, headline >= 10 % width, smallest >= 6 %. Adapt `scripts/thumb_wolf10.py`.
- Longs: >= 6 candidates with 6 different ideas in `thumbs/<name>.yaml` -> `scripts/thumbkit.py` (1280x720 from 2560x1440) -> 3 finalists.
- Design: max 4 words; headline >= 14 % height, smallest >= 8 %; contrast >= 4.5:1 (also at 168 px); nothing touches the edge / collides; coloured background that doesn't melt into YouTube dark or light mode;
  1 accent, max 3 colours; nothing in the bottom-right timestamp corner; no real face (cartoon cast ok); no money / clickbait; adds to the title (<= 50 % shared words); never reveals the payoff; true to the video.
- `python3 skills/reel-studio/scripts/thumb_gate.py spec.json` -> critic on the feed mock (every score >= 8) -> `--sign manual.json` -> PASS in `qa/thumbs/`.
- After upload: `vidiq_score_thumbnail` each finalist (< 60 -> replace); YouTube Test & compare (winner = watch time), log it in `metadata.md`.

## 5.8 Check before delivering
Rule 1.10. `/reel-critic` on ONE contact sheet + first 3 s + sound; re-render only the weak scenes.
