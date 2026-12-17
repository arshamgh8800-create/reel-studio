# SOUND LIBRARY (user 16 Dec): every sound we make goes here ONCE and is reused in every later video.
Before making a new sound: search this table (name / tags). Only if nothing fits -> make it (ElevenLabs SFX 8 cr each, music 225 cr per 30 s cue),
save it as `sfx/<name>.mp3` or `music/<name>.mp3` (short, lowercase, one idea) and add ONE row here. Never store sounds in a video folder.
Library standard: every SFX file is peak -1 dB, trailing silence cut; set its level per video in the episode's SFX_GAIN.
Drive copy: Google Drive folder `Voidmind sound library` (sfx/ + music/ + index.md); add new files there too.
Engines: `style_e.py` plays `sfx/<kind>.mp3` when it exists (SFX list in the episode file uses the same name), else its code-made fallback.

## SFX
| name | file | what it sounds like | tags | made with (prompt / model) | credits | first used |
|---|---|---|---|---|---|---|
| boom | `sfx/boom.mp3` | deep cinematic horror boom, sub-bass hit + dark rumble tail (4.4 s) | impact, horror, reveal, shadow, villain | "Deep cinematic horror boom: a heavy sub-bass impact with a dark rumbling tail, monster reveal hit" / eleven_text_to_sound_v3 | 8 | EP1 |
| whoosh | `sfx/whoosh.mp3` | short soft air swish (0.5 s) | transition, cut, swipe, move | "Short soft cinematic whoosh transition, air swish passing quickly, clean, 0.7 seconds" / eleven_text_to_sound_v3 | 8 | EP1 |
| buzz | `sfx/buzz.mp3` | phone vibrating twice on a wooden desk (3 s) | phone, notification, distraction, temptation | "Smartphone vibrating twice on a wooden desk, buzz buzz notification, close up, quiet room" / eleven_text_to_sound_v3 | 8 | EP1 |
| pop | `sfx/pop.mp3` | single soft bubble pop (0.4 s) | UI, bubble, speech bubble, icon appears | "Single soft bubble pop, small and clean, cartoon UI pop, very short" / eleven_text_to_sound_v3 | 8 | EP1 |
| scratch | `sfx/scratch.mp3` | ballpoint pen drawing one line on paper (2 s) | pen, write, notebook, tally, checklist | "Ballpoint pen drawing one quick line on paper in a notebook, close foley scratch, short" / eleven_text_to_sound_v3 | 8 | EP1 |
| ding | `sfx/ding.mp3` | soft bright single bell (1.4 s) | info card, fact, stat, notification | "Soft bright notification ding, a single clean bell tone, gentle, information card appears" / eleven_text_to_sound_v3 | 8 | EP1 |
| tick | `sfx/tick.mp3` | wall clock, 8 fast ticks (2 s) | time, clock, waiting, time passing | "Wall clock ticking fast, eight quick ticks, time passing quickly, quiet room, 2 seconds" / eleven_text_to_sound_v3 | 8 | EP1 |
| beep | `sfx/beep.mp3` | digital timer, 3 short beeps (2.5 s) | timer, alarm, done, focus session | "Digital countdown timer alarm finishing, three short beeps, clean electronic beep beep beep" / eleven_text_to_sound_v3 | 8 | EP1 |
| thud | `sfx/thud.mp3` | soft low muffled hit (0.8 s) | text slam, title, punch, emphasis | "Soft low thud impact, muffled punchy hit for text appearing on screen, short, cinematic" / eleven_text_to_sound_v3 | 8 | EP1 |
| chime | `sfx/chime.mp3` | warm shimmering bells resolving (1.6 s) | logo, ending, win, success, resolve | "Gentle warm logo chime, soft shimmering bells resolving, calm ending sting, 2 seconds" / eleven_text_to_sound_v3 | 8 | EP1 |
| v_* | `sfx/v_<name>.mp3` | one real sound per action: fridge, coin, jar, crumple, stinger, projector, chalk, heart, inhale, static, breath, satchel | story, foley | vidIQ sound library (s3 host allowed by user 17 Dec) | 0 | smoke2 v2 |

## MUSIC (cues, rule 3.6: one short cue per emotion, instrumental)
| name | file | mood | length | made with (prompt / model) | credits | first used |
|---|---|---|---|---|---|---|
| dark_tense_pulse | `music/dark_tense_pulse.mp3` | dark, uneasy, heartbeat pulse + eerie piano (temptation, the shadow) | 30 s loop | "Dark tense ambient cue ... low pulsing synth drone, slow heartbeat-like bass pulse, distant eerie piano" / eleven_music_v2_5 instrumental | 225 | EP1 0:00-2:20 |
| hopeful_felt_piano | `music/hopeful_felt_piano.mp3` | quiet hope, calm determination, felt piano + pad (work, coming back) | 30 s loop | "Quiet hopeful ambient cue: warm soft felt piano melody over a gentle analog pad" / eleven_music_v2_5 instrumental | 225 | EP1 2:20-3:54 |
| resolve_piano_strings | `music/resolve_piano_strings.mp3` | bittersweet resolve, piano chords + soft strings (ending, logo) | 30 s | "Reflective resolve cue ... slow cinematic piano chords with a soft string pad" / eleven_music_v2_5 instrumental | 225 | EP1 3:54-end |

## Code-made fallbacks (0 credits, `style_e.py` audio()): used only for a kind with no library file (all 10 EP1 kinds now have one).
