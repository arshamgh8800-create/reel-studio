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
| 16 Dec | 5.2 + 6.1 | Dee = full copy of his real face (green eyes, tattoos); real footage stays faceless, tattoos allowed |
| 16 Dec | 2.2 | Approval send = full script in chat, line by line with Persian translation, never a summary |
| 16 Dec | 2.2 + 1.1 | Final script approval = the user, after the gates; `--approve` flag, hook + video gate enforce it |
| 15 Dec | all | Rules condensed (same numbers, duplicates + history notes removed); 3.1 renamed "Voices" |
| 15 Dec | 2.6 | Shorts hashtags = #shorts #selfimprovement #discipline + 2 |
| 15 Dec | 2.3 | Silent story clarity checklist (9 points, lessons of #16) |
| 15 Dec | 3.1 + 5.1 | Glow: no cap, voiced (Grav) + black cloud red text; Dee heard (Lip) + white cloud |
| 15 Dec | 5.1 + 3.5 + 3.6 | STORY LOOK (glow.py), real foley, ElevenLabs music in cues |
| 15 Dec | 3.1 | No-narrator test on Shorts #16 / #18 / #19 |
| 15 Dec | 1.8 | Token saving: epkit / thumbkit YAML, critic = one gate sheet, new chat per episode |
| 16 Dec | 5.2 | Dee final = dee_2d_A (AI 2D from his photo) + smoke villain from his body (no arms/legs) |
| 16 Dec | 5.2 + 2.2 + 4.1 | Look B + cut-out code animation; 66-day = no narrator, dialogue only (Dee/shadow), facts read by Dee from a book/laptop; captions only on dialogue |
| 16 Dec | 5.2 | Style D (2nd ref film) test: cutout.py now rig-driven (rig.json per scene), iris eyes, rain, letterbox counters |
| 16 Dec | 2.2 + 4.1 + 5.2 | Style D final; only the shadow speaks, Dee silent (face acting); no captions at all; gate kind `dialogue` |
| 16 Dec | 2.2 | Dee speaks too: only Dee + the shadow talk (no narrator, still no captions); gate kind `dialogue_long` for full episodes; EP1 script v2 = dialogue |
| 16 Dec | 5.2 | Dee = puppet from rig sheets (parts, pivots, mouths), not cut from a scene image; `puppet.py` |
| 16 Dec | 5.2 | STYLE E: cap Dee (cream legs) in dark code-drawn rooms + red-glow shadow; puppet/AI looks rejected |
| 16 Dec | 5.1 + 5.2 | STYLE E = the ONLY look (pink phone in one hand); STORY LOOK, look B, style D, puppet rig + their files deleted |
| 16 Dec | 2.2 | 66-day: FEW WORDS - speak only where needed, shadow tempts in 1-2 sentences, real clips ~35 %; gate kind `silent_long` |
| 16 Dec | 3.5 | SOUND LIBRARY `assets/sound/` (sfx + music + index.md): search first, every new sound saved once and reused |
| 16 Dec | 3.5 | sound library: 10 SFX made (8 cr each), files peak -1 dB + SFX_GAIN per episode; DRIVE COPY of the library in `66days/Voidmind sound library/` |
| 16 Dec | 5.7 | STORY COVER: shadow says the temptation in a speech bubble, looms over stunned Dee (thumbkit `shadow:` + `bubble:`) |
| 16 Dec | 2.2 | script gate kind `story_long` (E&S story film: few words, 0.3 wps, hook by voice or picture) |
| 16 Dec | 1.3 | channel logo = HIS NEW LOGO (Dee + humanoid shadow); old logos deleted, never used again |
| 16 Dec | 5.6b | NO real footage of his in any video from now; subtitles only while someone speaks; vertical Style E (`STYLE_E_VERT`), gate kind `story_short` |
| 16 Dec | 1.11 | STORYBOARD before any voice credit for a long: one still per beat + its line (`episodes/ep1_v4_board.py`, parts `kit_v4.py`) |
| 17 Dec | 1.8 | one chat per STAGE (script / build+QA / package / export) + handoff in the manifest; unused plugins/connectors off (~40-50k tokens per message) |
| 17 Dec | 5.9 | BODY RIG: rig.py skeleton (IK, held props sized in hand lengths, planted-feet walk, personalities, shadow moves) + body_gate.py text gate before every render |
| 17 Dec | 5.9 | LIP SYNC (rig.voices from the voice wavs, shadow eyes pulse) + PHONE MOCAP (mocap.py -> motions/, actor.play) |
| 17 Dec | 5.9 | ACTING BEATS library (beats.py: offer_cig, light_up, drag, cough, refuse, scroll_phone, sigh, tempt...) + pack prop, lighter flame, smoke puffs/wisps |
| 17 Dec | 5.2 | THE SHADOW HAS NO ARMS: head + body only, it tempts and sometimes talks (kit_v4 / rig.Shadow draw no arms, touch() ignored) |
| 17 Dec | 5.2 | THE SHADOW v2 = floating smoke ghost from his drawing (round head + curling tail, red oval eyes, toothy grin that talks), character size, peeks from behind the boy's head (`kit_v4.smoke_ghost`, `Shadow.peek`) |
| 17 Dec | 5.2 | shadow main move rise_over: from behind his head, up like smoke, floats ABOVE him looking down, never hidden (gate shadow_hidden) |
