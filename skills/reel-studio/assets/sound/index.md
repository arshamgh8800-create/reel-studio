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

## Code-made fallbacks (0 credits, `style_e.py` audio()): boom buzz whoosh ding pop scratch tick beep thud chime + synth pad.
Basic quality - replace each with a library file when it is made.
