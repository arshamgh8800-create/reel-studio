---
name: reel-studio
description: Use for the user's Instagram reels / YouTube Shorts / TikToks (9:16, Voidmind_SRD, discipline niche) - making the next Short step by step with the REELKIT engine, covers, and the engine code itself. Rules live in the skills/rules-* skills.
---

# Reel Studio: Shorts workflow + engine (9:16, 1080x1920, 45-55 s - rule 2.3)

Rules are split by topic - read only the ones the step needs:
`skills/rules-core` (always) · `rules-script` (text) · `rules-voice` (voice + sound) · `rules-captions` · `rules-animation` (look, cast, editing, cover) · `rules-footage` (real clips).
Long videos: `skills/longform-studio`; the 66-day series: `skills/series-66`.

PIPELINE: every Short runs through `/studio` (`scripts/studio.py`, rule 1.11) - the steps below are what its engines do.

## AUTOPILOT (new chat = do this without asking)
1. `bash skills/reel-studio/scripts/setup.sh` once per session (scenedetect, rembg, voice.md; ~20 s).
2. Read `skills/library/requests.md` + the STATUS block of `skills/library/README.md`. Today's slot: `grep "$(date +'%a %d %b')" skills/library/topics/roadmap.md`.
3. Log the request -> commit + push -> work.
4. Topic (rules-script source pipeline; pick from `skills/library/ideas.md`) -> scenario in `skills/library/scenarios/shorts/<name>.md` (scenario-architect, hook score, originality PASS, critic on text).
5. Build (steps below) -> critic on video -> cover -> posting text -> deliver package (rules-core) -> mark the scenario DONE in `skills/library/scenarios/README.md`,
   update `skills/library/shorts/made.md`, `skills/library/README.md`, `skills/library/requests.md`; commit + push `main`.

## Making the Short (REELKIT, saves ~2/3 of the tokens)
1. Write the scenario table as `reels/<name>.yaml` (blocks + fx, guide `references/reelkit.md`, example `reels/_demo.yaml`). Never a new per-reel Python script.
2. `python3 reelkit.py ../reels/X.yaml timing --fake` + `stills` -> ONE contact sheet -> fix (free, before the voice).
3. `reelkit.py SPEC script` -> voice (rules-voice, one take) -> words json -> `reelkit.py SPEC timing words.json`.
4. `reelkit.py SPEC render --work <scratch>` (run in the background) -> critic -> fix single scenes with `scene N` + `render --reuse`.
   A/B cast: add `--cast pixel --work DIR2`. reelkit warns when a render is outside 45-55 s.
5. Cover: adapt `scripts/thumb_wolf10.py` (Short template), then `thumb_gate.py` (rule 5.7).
Commands run from `skills/reel-studio/scripts/`.

## Engine map (`skills/reel-studio/`)
- `scripts/reelkit.py` (YAML -> video), `ui.py` (look, captions, FX, `build_audio`), `cast.py` (pixel + dispatcher) + `cast5.py` (A LINE),
  `scenes.py` (places), `mix.sh` (final mix, 3 tracks), `epkit.py` (longs / episodes from `episodes/<name>.yaml`, 16:9), `thumbkit.py` (long covers from `thumbs/<name>.yaml`),
  `thumb.py` / `thumb_wolf10.py` (Short covers), `ep0_full.py` + `thumb_ep0b.py` (EP0 legacy, frozen - don't copy),
  `retime.py` (tighten pauses + speed, rule 2.3), `originality.py`, `footage_catalog.py`, `roadmap.py` + `roadmap_fa.py`. Old per-reel scripts were removed 14 Dec (git history).
- `reels/` YAML specs + timing json. `assets/` profile, fonts, cast sheets, scene catalogue, mockups.
- `references/reelkit.md` (block table), `references/epkit.md` (episode elements), `references/external-tools.md` (tool verdicts).
- PC-only (his PC via Remote Control + GPU, ask once): ACE-Step music, Real-ESRGAN, RIFE, DaVinci Resolve.
