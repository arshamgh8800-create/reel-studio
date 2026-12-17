---
name: rules-footage
description: Rules for the user's REAL footage in Voidmind_SRD videos - how he films (faceless, light, angles, lengths), file names and Drive 66days folders, how clips are graded and edited in (glass window, footage engine + gate), real clips in Shorts, stock footage and DaVinci Resolve. Use when giving him a shot list or editing his clips.
---

# Chapter 6 - Real footage   · index: `skills/RULEBOOK.md`

**RETIRED 17 Dec (rule 5.6b): he films nothing, no real clip in any video. This chapter is history only; use it only if he brings real footage back himself.**

## 6.1 How he films
- Faceless real footage (hands, desk, screens, room, feet); no private data on screen. His tattoos may show (Dee carries them too, user 16 Dec); his real face never. LANDSCAPE 16:9, action in the centre third (crops to 9:16), max resolution, 30 fps.
- Weak camera -> fix with light: clean lens, lamp ~50 cm away, "dark" shots still lit low (darkness is made in the edit), lock focus / exposure, no zoom, phone on books / tripod, same spot daily.
- Screen content = screen recording, never filmed off a screen. Film each shot ~3x longer than used, 2-3 takes.
- Shot list format: number, where in the video, what to film, seconds on screen, seconds to film, totals; grouped by location.
- Long videos = ~35-40 % real footage.

## 6.2 Files
- Drive `66days` (id 1Is2Kf47_RB66_f9YcbE3QFzsKDweGwC_): one folder per episode (`EP0/` id 1N-AP8tar0fVqIXMvIe4XitoSa2AlqgLV, `EP1/` ...), `DAILY/`, `_REJECTED/` (id 18Lg_3TPiSeAL-HFwzjf5BJz3SGziMfjJ). Never delete raw; nothing loose; no `IMG_xxxx` names.
- The connector can't rename / move his files -> give him a rename table.
- Names: `EP1_01.mp4`, 2 shots in one clip `EP1_05-06`, daily `D05_timer.mp4`, extra take `EP1_X1` (+ a line in `shots.md`), takes `EP1_10a/b/c`, his favourite `_best`.
- Never commit raw footage. His PC library (`reel-assets/footage`, `/sfx`) via Remote Control; catalogue with `scripts/footage_catalog.py` -> `references/assets.md`.

## 6.3 Editing his clips in + FOOTAGE GATE
- Clip plays in a frosted GLASS window (~40 % of frame, white rim) with pill "● REAL · DAY n · hh:mm:ss"; Dee does the action first, the clip is the proof. Never full screen.
- Every clip: denoise, sharpen, grade (`grade: night|day` in the episode YAML, presets in `epkit.py`), best 3-12 s, slow push-in ok.
  NIGHT: strong denoise, pull red cast, lift mids, S-curve, vignette. DAY: light denoise, + contrast / saturation, clarity. Check one graded still per clip first.
- Re-check faceless AFTER grading (lifted shadows can show a profile / ear) -> crop.
- `scripts/footage_engine.py project.json` FAILS faces (YuNet), < 3 or > 12 s, blur, bad exposure, blown / crushed areas, < 600 px; then raw-vs-graded sheet -> critic >= 8 -> `--sign`. Build waits for PASS.
- Placeholder "YOUR CLIP" only in drafts, never delivered.

## 6.4 Real clips in Shorts
Only where the story needs it: 1-2 clips (~20-30 % of runtime), same glass window + pill, reuse 66-day footage, not the same clip in back-to-back Shorts. Dee + animation stay the brand.

## 6.5 Stock / AI clips
`vidiq_find_broll` (credit the photographer) or his stock; AI clips only where no footage exists. Never clips of other creators.

## 6.6 DaVinci Resolve (Studio, Windows)
For hand-tuning deliver a package (scenes + voice + music + SFX stems + FCPXML/EDL); live control via Remote Control + Resolve scripting (External scripting: Local). PC-only: Real-ESRGAN, RIFE.
