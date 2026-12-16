# SOUND LIBRARY (user 16 Dec): every sound we make goes here ONCE and is reused in every later video.
Before making a new sound: search this table (name / tags). Only if nothing fits -> make it (ElevenLabs SFX ~25 cr, music ~12.5 cr/s),
save it as `sfx/<name>.mp3` or `music/<name>.mp3` (short, lowercase, one idea) and add ONE row here. Never store sounds in a video folder.
Engines: `style_e.py` plays `sfx/<kind>.mp3` when it exists (SFX list in the episode file uses the same name), else its code-made fallback.

## SFX
| name | file | what it sounds like | tags | made with (prompt / model) | credits | first used |
|---|---|---|---|---|---|---|

## MUSIC (cues, rule 3.6: one short cue per emotion, instrumental)
| name | file | mood | length | made with (prompt / model) | credits | first used |
|---|---|---|---|---|---|---|
| dark_tense_pulse | `music/dark_tense_pulse.mp3` | dark, uneasy, heartbeat pulse + eerie piano (temptation, the shadow) | 30 s loop | "Dark tense ambient cue ... low pulsing synth drone, slow heartbeat-like bass pulse, distant eerie piano" / eleven_music_v2_5 instrumental | 225 | EP1 0:00-2:20 |
| hopeful_felt_piano | `music/hopeful_felt_piano.mp3` | quiet hope, calm determination, felt piano + pad (work, coming back) | 30 s loop | "Quiet hopeful ambient cue: warm soft felt piano melody over a gentle analog pad" / eleven_music_v2_5 instrumental | 225 | EP1 2:20-3:54 |
| resolve_piano_strings | `music/resolve_piano_strings.mp3` | bittersweet resolve, piano chords + soft strings (ending, logo) | 30 s | "Reflective resolve cue ... slow cinematic piano chords with a soft string pad" / eleven_music_v2_5 instrumental | 225 | EP1 3:54-end |

## Code-made fallbacks (0 credits, `style_e.py` audio()): boom buzz whoosh ding pop scratch tick beep thud chime + synth pad.
Basic quality - replace each with a library file when it is made.
