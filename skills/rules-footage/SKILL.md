---
name: rules-footage
description: Rules for the user's REAL footage in Voidmind_SRD videos - how he must film (phone, light, angles, faceless, lengths), how clips are named and delivered (Drive 66days), and how they are edited into the animation (frosted glass window, grade, denoise), plus stock footage and DaVinci Resolve. Use when giving him a shot list or editing his clips.
---

# Chapter 6 - Real footage
> Contents: 6.1 How he films · 6.2 Files · 6.3 How his clips are edited in · 6.4 Real clips in SHORTS too · 6.5 Stock footage / AI clips · 6.6 DaVinci Resolve
> Index of all chapters: `skills/RULEBOOK.md`


## 6.1 How he films
- Faceless: hands, desk, screens, room, feet; never his face, never private data (blur prices, names, balances).
- LANDSCAPE 16:9 for long videos (action in the centre third, so it also crops to 9:16); highest resolution, 30 fps.
- Weak phone camera (user 11 Dec) - the fix is light, not a new phone: wipe the lens; lamp ~50 cm from hands / desk; "dark room"
  shots still have a lamp on low + screen light (darkness is made in the edit); tap-and-hold to lock focus / exposure; no zoom
  (move closer); phone rests on books or a cheap tripod; same marked spot every day.
- Screen content (YouTube feed, channel page, editor, AI tools) = SCREEN RECORDING, never filmed off a screen.
- Film each shot ~3x longer than it is used (spare takes, steady start and end); 2-3 takes.
- Every shot list I give him has: number, where it goes in the video, what to film, seconds ON SCREEN, seconds to FILM, total
  of both, and groups by location (night / desk / outside / screen recording) so he films in few sessions.
- Real footage in a long video = ~35-40% of the runtime (EP0: ~2:40 of ~7:00); the rest is animation + cards.

## 6.2 Files
- Google Drive folder `66days` (id 1Is2Kf47_RB66_f9YcbE3QFzsKDweGwC_). Folders (13 Dec): one per episode `EP0/`, `EP1/`...
  (EP0 id 1N-AP8tar0fVqIXMvIe4XitoSa2AlqgLV), `DAILY/` for day clips, `_REJECTED/` (id 18Lg_3TPiSeAL-HFwzjf5BJz3SGziMfjJ)
  for unusable takes (face / tilt / too short) - never delete raw. Nothing loose in the root; no `IMG_xxxx` names left.
  The connector can NOT rename or move his files (only ones it made) -> I give him a rename table, he renames + drags.
  Names: `EP0_01.mp4`..., one clip holding 2 shots = `EP0_05-06`, daily `D05_timer.mp4`,
  extra take not in the list = `EP0_X1`, `EP0_X2`... (+ one line in `shots.md` saying what it is). Several takes of one shot = letters: `EP0_10a.mp4`, `EP0_10b.mp4`, `EP0_10c.mp4` (a = first take);
  his favourite take gets `_best` (`EP0_10b_best.mp4`) - optional, I pick myself otherwise. Read / list with the Drive connector before each episode. Never commit raw footage to the repo.
- His own stock / SFX library on his PC (`reel-assets/footage`, `reel-assets/sfx`): reach it through Remote Control
  (`list_computer_folders` / `request_computer_folder`); catalogue once with `skills/reel-studio/scripts/footage_catalog.py` -> `skills/reel-studio/references/assets.md`.

## 6.3 How his clips are edited in
- Clip plays inside a frosted GLASS window (rounded, blur behind, white rim, ~40% of the frame), pill "● REAL · DAY n · hh:mm:ss".
  Animation first: Dee does the same action, then the real clip appears as proof. Never full-screen footage.
- Every clip: denoise + light sharpen + colour grade to the scene mood; trim to the best 3-12 s; slow push-in allowed.
  Grades = `NIGHT` / `DAY` presets in `scripts/epkit.py` (`grade: night|day` per clip in the episode YAML) (user 14 Dec: weak grade looked flat, colours off, low quality).
  NIGHT (bed / red LED / TV light): strong denoise, pull the red cast, lift mids (gamma 1.3-1.7), S-curve, sharpen, soft vignette.
  DAY: light denoise, +contrast +saturation, clarity curve, sharpen. Check one graded still per clip before the full render.
- Faceless check AFTER grading: lifting shadows can reveal a profile / ear (07e did) -> crop it out.
- ENGINE + GATE (user 14 Dec): `scripts/footage_engine.py project.json` does trim / crop / grade / clean for every clip and
  FAILS any clip with a face (YuNet every 0.5 s), < 3 or > 12 s, blur (sharpness < 40), exposure out of range
  (night 38-200, day 45-200), > 5 % blown highlights, crushed black (> 40 % night / 30 % day), < 600 px short side.
  Then raw-vs-graded sheet -> critic by eye (profile / ear / neck tattoo, other faces, private info on screens) every
  score >= 8 -> `--sign`. The build stage of `/studio` refuses to start without this PASS.
- Until clips exist, the glass window shows a striped "YOUR CLIP" placeholder with the shot name (rule 5.6: never in a delivered video - use a real clip).

## 6.4 Real clips in SHORTS too
_user decision 12 Dec_
- Why: the niche is full of faceless animation channels giving tips; his real clips = PROOF, nobody can copy them.
- GRADUALLY and ONLY WHERE THE STORY NEEDS IT (user 12 Dec): NOT in every Short, no quota. When used: 1-2 clips (~20-30% of the runtime);
  don't reuse the same clip in back-to-back Shorts. Hybrid, never a replacement: Dee + animation stay the brand.
- Same pattern as the longs: Dee does the action -> his real clip appears as proof in the glass window, pill "● REAL · DAY n".
- No extra filming: reuse the 66-day series footage (action in the centre third so it crops to 9:16); faceless rules above.
- Test, don't guess: IG Trial Reels are LOCKED until 200 followers (checked 12 Dec) -> until then compare with vs without real clip
  across consecutive Shorts (avg % watched, 6-9 s drop, end drop) in YouTube Studio analytics; switch to Trial Reels at 200.
- First one: "How to stop overthinking" (`skills/library/ideas.md`) - ~5 s clip of his hand writing the brain-dump on paper.

## 6.5 Stock footage / AI clips
- `vidiq_find_broll` (landscape, credit the photographer in the description) or his own stock; AI images / clips only where no
  footage exists (they cost credits). No clips of other creators.

## 6.6 DaVinci Resolve
_he has Studio, Windows_
- No MCP by default. For hand-tuning a long video: deliver a DaVinci-ready package (rendered scenes + voice + music + SFX stems +
  FCPXML/EDL). Live control is possible via Remote Control + Resolve scripting API (Preferences > General > External scripting: Local).
- PC-only tools (GPU): Real-ESRGAN upscale, RIFE slow-mo.
