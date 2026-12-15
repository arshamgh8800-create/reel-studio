# Fix list after EP0 (user 15 Dec, EP0 published ~18:00) - solve one by one before EP1 (Thu 17 Dec 22:00)
| # | problem (his words) | real cause in the engine | fix options | status |
|---|---|---|---|---|
| 1 | background music was not good at all | `ep0_full.py score()` = numpy sine pad, Am-F-C-G every 4 s on a loop for 4 min (no melody, no build) | real music: ElevenLabs music / vidIQ music (made for us) or a licensed library track (YouTube Audio Library); one theme, 2-3 moods per chapter, drop before the realisation | open |
| 2 | SFX repetitive, annoying | the SAME synthetic 900 Hz blip on every pop-in + the same low hit on every cut (also breaks rule 3.5: longs = ambient, not a pop on every motion) | few real recorded SFX, each different (paper, pen, drawer, clock, steps, room tone); max ~1 accent per 20-30 s; no sound on every motion | open |
| 3 | animation + motion graphics very weak, simple, broken | frames drawn with PIL (line doll Dee, flat rooms, linear slides), no easing / depth / camera | (a) Remotion (springs, kinetic type, camera moves, real motion graphics) (b) AI clips for story scenes (c) upgrade current style. Decide style first, then 1 test scene | open |
