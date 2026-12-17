# RULEBOOK - Voidmind_SRD
Every rule lives in exactly ONE numbered section; cite by number ("rule 2.5"). New rule from the user -> its section + one change-log row.

## Chapters
| ch | file | sections |
|---|---|---|
| 1 Core | `skills/rules-core/SKILL.md` | 1.1 talking · 1.2 content · 1.3 request log · 1.4 delivery package · 1.5 publish times · 1.6 monetization · 1.7 repo · 1.8 tokens · 1.9 the user · 1.10 quality gate · 1.11 studio pipeline |
| 2 Script & text | `skills/rules-script/SKILL.md` | 2.1 topic source · 2.2 scenario + script gate · 2.3 length & pace · 2.4 lines · 2.5 endings · 2.6 posting text + metadata gate |
| 3 Voice & sound | `skills/rules-voice/SKILL.md` | 3.1 voices · 3.2 file + timings · 3.3 pace · 3.4 mix · 3.5 SFX · 3.6 music |
| 4 Captions | `skills/rules-captions/SKILL.md` | 4.1 karaoke · 4.2 silent story · 4.3 Persian · 4.4 labels |
| 5 Look & edit | `skills/rules-animation/SKILL.md` | 5.1 look · 5.2 cast · 5.3 places · 5.4 problem object · 5.5 Shorts edit · 5.6 longs edit · 5.7 cover gate · 5.8 check · 5.9 body rig |
| 6 Footage (RETIRED 17 Dec, rule 5.6b) | `skills/rules-footage/SKILL.md` | 6.1 filming · 6.2 files · 6.3 edit + footage gate · 6.4 in Shorts · 6.5 stock · 6.6 DaVinci |

Appendices (read only the one needed): parts library `rules-script/references/parts/`, formats `formats.md`, value `value-strategy.md`,
comments `comment-playbook.md` (all in `rules-script/references/`), cast / brand `rules-animation/references/`, benchmarks `library/topics/niche-analysis-2026-12.md`.

## Which chapters for which task
any task: 1 · script / posting text: 2 + parts + value · Short: 1-5, `/reel-studio` · long / episode: 1-5, `/series-66` or `/longform-studio` ·
shot list / clips: 6 · voice / mix: 3 · captions: 4 · cover / look: 5.

## Change log (newest first; older rows in `library/archive/project-history.md`)
| date | rule | change |
| 17 Dec | 5.2 | SAM = second character (hand-inked look); parts sheets of Dee + Sam in `reel-studio/assets/characters/` |
| 17 Dec | 5.10 | STORYBOARD FIRST for character Shorts: intent per shot (sound off), one still each, his yes, then animate; beats reach_halfway + dizzy |
|---|---|---|
| 17 Dec | 5.6b + 3.5 | Hard cap 5 s per shot, fast writing, no idle gestures; footsteps on every walk, clock ticks, soft pen |
| 17 Dec | 4.1 | CONTEXT LINE from EP2: one short top-centre line where the feeling / event is unclear (<= 8 words, max ~1 per 30 s, never over speech) |
| 17 Dec | 5.1 | Export = 1K always (1920x1080 / 1080x1920), crf 21 max 8 Mb/s, small file |
| 17 Dec | 5.3 | Day scenes = bright room; morning = sun visible in Dee's window (new rooms bedday/bedmorning/deskday/deskmorning/hallday) |
| 17 Dec | 2.2 | 66-day: shadow = laziness monster = Dee's enemy; Dee fights back (fooled sometimes), says "I", never "we" |
| 17 Dec | 5.6b | Story-film pace: change every 1.5-2.5 s, beat = 4-6 shots, characters always moving (rig beats), motion graphics that are part of the story |
| 17 Dec | 3.1 + 4.1 + 5.2 + 5.3 | Shadow voice fixed forever (Grav, soft + deceiving, one take per video); NO subtitles in story films; cast = 4 + shadow, fixed; places fixed, new place saved to the library first |
| 17 Dec | 5.6b (+2.2, 5.6, ch 6) | FINAL: 100 % animation, he films nothing; no real clip anywhere (no small window either); chapter 6 retired |
| 17 Dec | 1.8 | one chat per STAGE (script / build+QA / package / export) + handoff in the manifest; unused plugins/connectors off (~40-50k tokens per message) |
| 17 Dec | 5.9 | BODY RIG: rig.py skeleton (IK, held props sized in hand lengths, planted-feet walk, personalities, shadow moves) + body_gate.py text gate before every render |
| 17 Dec | 5.9 | LIP SYNC (rig.voices from the voice wavs, shadow eyes pulse) + PHONE MOCAP (mocap.py -> motions/, actor.play) |
| 17 Dec | 5.9 | ACTING BEATS library (beats.py: offer_cig, light_up, drag, cough, refuse, scroll_phone, sigh, tempt...) + pack prop, lighter flame, smoke puffs/wisps |
| 17 Dec | 5.2 | THE SHADOW HAS NO ARMS: head + body only, it tempts and sometimes talks (kit_v4 / rig.Shadow draw no arms, touch() ignored) |
| 17 Dec | 5.2 | THE SHADOW v2 = floating smoke ghost from his drawing (round head + curling tail, red oval eyes, toothy grin that talks), character size, peeks from behind the boy's head (`kit_v4.smoke_ghost`, `Shadow.peek`) |
| 17 Dec | 5.2 | shadow main move rise_over: from behind his head, up like smoke, floats ABOVE him looking down, never hidden (gate shadow_hidden) |
| 17 Dec | skill story-to-long | his story -> long video in 5 one-minute parts; approvals: structure, script, storyboard per part, final |
