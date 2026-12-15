# Content library - map + current status

## STATUS (update at the end of every session) - 15 Dec 2026
- HANDOFF 15 Dec (end of chat): #16 'LATER' APPROVED-candidate, posting pack ready (`media/shorts/glow16/metadata.md`, cover) - he schedules it Sat 19 Dec 03:00.
  NEXT: (1) EP1 long - waits for his D01+D03 sheet rows + 'EP1 done' (upload Thu 17 Dec 22:00); (2) Short #18 BRAIN LAB = no-narrator test 2/3 -
  read `archive/videos/short16/lessons.md` + rule 2.3 clarity checklist FIRST; engines `later16v3_build.py` (patch/remux = cheap fixes).
- 15 DEC #16 FINAL candidate: washer removed, Voice reacts to every no, tally after each answer, 4-cue film score (music_d1-4). ElevenLabs ~23.8k left.
- 15 DEC #16 v3 got a CUSTOM cinematic score (music_c, 412 cr) - audio swapped only (`later16v3_build.py remux`, no video render). Scribe check cost 302 cr (not free). ElevenLabs ~24.3k left.
- 15 DEC video 16 v3 'LATER clear cut' DONE (55 s): goal sticky frame 1, dream bubble, LAST VIDEO counter x3, Dee HEARD (3 lines). Engine `scripts/later16v3_build.py`. Ref deep pass 2 in `archive/references/ill-start-tomorrow.md`. ElevenLabs ~25.1k left.
- 15 DEC video 16 REBUILT as v2 'LATER' (his new order: pro script, clear story, the Voice speaks, Dee lines = white cloud text). Engine `scripts/later16_build.py`, scenario `scenarios/shorts/glow16.md` v2. ~155 credits (~25.2k left). Publish Sat 19 Dec 03:00.
- 15 DEC video 16 EDIT v2 (his notes): Glow has NO cap, its lines are VOICED (ElevenLabs Grav, whisper) + black smoke cloud with red text, red grin when it talks/laughs, laughs + Dee's sigh + growl heard on screen (~190 credits; ~25.4k left). Re-rendered `media/shorts/glow16/glow16.mp4` (52 s, -15.0 LUFS).
- 15 DEC video 16 'The Glow' DONE `media/shorts/glow16/` (52 s silent story, NEW STORY LOOK glow.py, ElevenLabs music + 9 SFX ~880 credits; ElevenLabs ~25.6k left). Publish Sat 19 Dec 03:00 = no-narrator test 1/3. Next: EP1 (Thu 17 Dec 22:00) needs his D01 + D03 sheet rows + 'EP1 done'.
- 15 DEC EP0 POSTED on YouTube (~18:00). His verdict: music bad, SFX repetitive, animation/motion weak -> archived in `archive/videos/ep0/feedback/` (read ONLY when he asks; solve before EP1 Thu 17 Dec 22:00). EP1 clips D03 + EP1_01/02 in Drive `66days/EP1/`, shot list `scenarios/longs/ep1/shots.md`.
- 15 DEC TOKEN SAVING (user approved 4 fixes): longs / episodes = ONE YAML `skills/reel-studio/episodes/<name>.yaml` -> `epkit.py` (EP0 ported, same frames), covers = `thumbs/<name>.yaml` -> `thumbkit.py` (EP0 7 covers identical); critic looks only at the ONE gate contact sheet + hook strip; per-gate yes/no lists `skills/studio/gates.md` (no RULEBOOK reading in a critic pass); NEW chat per 66-day episode (story bible = memory). ep0_full.py / thumb_ep0b.py = legacy, frozen.
- 14 DEC PACE + CLEANUP: EP0 v6 = pauses <= 0.4 s + 1.08x (retime.py, rules 2.3/5.6). Checklist of every EP0 mistake: `skills/studio/checklist.md` (use before every video gate). Old scripts / samples / pixel engine removed.
- 14 DEC QUALITY GATE (rule 1.10): qa_gate.py -> critic self-pass (all >= 7) -> sign; hook blocks SendUserFile without PASS. EP0 v4 = first video through it: PASS (fixed empty frame 1:25, cliche line 1:47, 2-line caption, cut timer digits, journey tag). Open: his real line for "internet hands out chances".
- 14 DEC THUMBNAIL GATE (rule 5.7): >= 6 candidates -> thumb_gate.py -> critic (>= 8) -> sign; hook blocks non-PASS thumbs. EP0 old A/B/C all FAILED (5-7 words, melt into dark mode); new PASS finalists A monkey / B plans kept 0 / C 2 weeks again.
- 14 DEC METADATA GATE (rule 2.6): titles (>= 8 candidates -> 3 finals A/B/C paired with thumbs), description, tags, captions -> meta_gate.py -> critic >= 8 -> sign; qa_gate.py --meta requires PASS. EP0 PASS. vidIQ title scores pending (4 credits left).
- 14 DEC SCRIPT + HOOK GATE (rule 2.2) for Shorts + longs, before voice (hook blocks ElevenLabs without PASS). All 4 gates now for Shorts too (order: script -> video -> cover -> metadata). Old Short 14 + EP0 fail it (EP0 already shipped, grandfathered; Short 14 text weak spots: hookscore 55, re-hook at 7.8 s, 3 gaps > 8 s).
- 14 DEC STUDIO PIPELINE (rule 1.11, /studio): every video = studio.py new -> next ... -> export; engines: script (gate 2.2) -> footage (footage_engine, gate 6.3) -> voice + build (qa_gate 1.10) -> package (thumb 5.7 + meta_engine/meta_gate 2.6) -> export. Manifests skills/library/projects/. Next video (EP1 / Short) is the first to go through it end to end.
- 14 DEC EP0 v5 (logo end screen, real monkey-video clip at 0:07, SFX track) - - 14 DEC EP0 'Day 0 of 66' DONE `media/longs/ep0/ep0.mp4` (4:06, 2560x1440 upscaled from 1080p, 23 windows of his real clips, 3 A/B thumbnails, metadata.md). Publish Tue 15 Dec 18:00. Engine `scripts/ep0_full.py` (template for EP1+). ElevenLabs ~26.5k left. Drive files: remind him -> Restricted.
- 13 DEC video 14 VERSUS 'Perfectionist me vs Action me' DONE `media/shorts/perfect14/` (~52 s, his real clips EP0_10 + EP0_13, DAY 4/66 meter, publish Wed 16 Dec 03:00; re-check the '4 views' line before posting). New rules: 2.3 Shorts 45-55 s; 2.1 own creativity + real life, no cliches. ElevenLabs ~28.7k left.
- 13 DEC NEW PLAN (user approved): weekly grid Mon EP CUT / Tue BRAIN LAB / Wed VERSUS / Thu LONG 22:00 / Fri EP CUT / Sat RACE / Sun LONG 18:00. EP0 moved to Tue 15 Dec 18:00 (shots left: 01 02 07 08 12 + full voice). Next Short = 14 VERSUS Wed 16 Dec (ready Mon 14). ElevenLabs Creator plan needed before EP1. Rules book `skills/RULEBOOK.md`.
- Shorts (checked on the YouTube channel 13 Dec, full log in `shorts/made.md` "Posted log"): videos 1-4 POSTED on IG only (not on YT); 5-10 POSTED on YT (5 Tue 08 Dec, 6+7 Wed 09 Dec, 8 Thu 10 Dec, 9 Fri 11 Dec 01:46, 10 Fri 11 Dec 18:27); video 11 "The wall" POSTED (IG 12 Dec, YT Sun 13 Dec 04:00) `media/shorts/wall11/`. video 12 "How to stop overthinking" (YOU ASKED, first Short with his real clips) DONE `media/shorts/overthink/` - SCHEDULED by him on Instagram for MON 14 DEC 03:00 Istanbul (12 Dec). PUBLISH ORDER (his, 12 Dec): Sun 13 Dec 03:00 = video 13 "Why your brain quits on day 3" (`media/shorts/day3/`); Mon 14 Dec 03:00 = video 12 overthink (IG scheduled); Tue 15 Dec 03:00 = next on the list = VERSUS "Perfectionist vs Action Taker" (NOT made - wait for his order). From 15 Dec the reels follow the LIST order one a day (roadmap.py LIST_FROM). Longs = 66-day episodes only.
- Long videos = the 66-day series. EP0 uploads Sun 13 Dec 18:00 = Day 1. EP0 scenario + script + shots in `scenarios/longs/ep0/`, final `media/longs/ep0/ep0.mp4`.
  He films the 19 EP0 shots on 11-12 Dec (Drive `66days`, `EP0_01`...).
- ElevenLabs: STARTER plan since 12 Dec (30,290 credits / month); videos 12 + 13 used 541 + 585 -> ~29.2k left. Enough for the full EP0 voice (~6.2k).
- Cast A/B test (line vs pixel, IG Trial Reels, 48 h): BLOCKED - Trial Reels unlock at 200 IG followers (12 Dec). IG account = Professional, but the app has no "Schedule" -> schedule reels in Meta Business Suite.
  | reel | line: 3s hold / avg % / shares+saves per 1k | pixel: same | winner |
  |---|---|---|---|

- THE VIDEO LIST (the only one, edit it directly): `video-list.md`.
- YOUTUBE = the source of truth (13 Dec): Mon 14 = video 12, Tue 15 = video 13 (made, not on YT yet), Wed 16 = video 14 VERSUS (ready by Mon 14), then the list one a day.
- NEXT CHAT (handoff 12 Dec): start with `/library`. Open items:
  1. Tue 15 Dec 03:00 = VERSUS "Perfectionist vs Action Taker" - NOT made; build ONLY when he orders it.
  2. Video 13 pinned comment = the "Today is day 1 of my own 66-day test" version (`media/shorts/day3/metadata.md`).
  3. Mon 14 after video 12 goes live: reply to @oolly234 on video 11 + send him the reel by DM.
  4. Drive `EP0_11.mp4`, `EP0_16b.MOV` were set to "Anyone with the link" for download -> remind him to set back to Restricted.
  5. (closed 13 Dec: he checked video 8, no restriction)
  6. Analytics proposals: CONFIRMED by him 13 Dec -> rules 2.2 (re-hook at 5 s), 2.5 (end card ~1 s, subscribe reason), 5.5 (DAY n/66 meter).
     used in video 13 but NOT yet confirmed by him as rules; ask once.
  7. vidIQ credits: 4 left (analytics + Studio access work, more needs a paid top-up). ElevenLabs Starter ~29.2k left.
  8. EP0 (66-day long) planned Sun 13 Dec 18:00: check where it stands (his clips + full voice) before anything else on longs.

## Where everything is
Filing table (one place per kind of thing): `SKILL.md` in this folder. Short version:
`requests.md` requests · `ideas.md` ideas · `topics/` plans + roadmap + trends · `shorts/made.md` Shorts made ·
`longs/66-days/` series plan + story bible · `scenarios/` EVERY scenario (index `scenarios/README.md`) · `archive/` history ·
`media/` finished files + posting text · `skills/rules-*` rules.
