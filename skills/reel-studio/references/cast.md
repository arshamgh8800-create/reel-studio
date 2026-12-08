# THE CAST - 4 fixed characters (decided 8 Dec 2026)
Code: `scripts/cast.py` (`cast.draw(frame, key, x, y_feet, t, pose, scale, label)`, `cast.card(key)`, `cast.tag(key)`).
Preview: `assets/cast_sheet.png` (`python3 cast.py sheet out.png`). Poses: idle, walk, run, cheer, tired, down.
Pixel style, 1-px dark outline (reads on dark and cream backgrounds). Colours come from `ui.py` - never invent new ones.

| Key | Name | Is | Look | Always behaves like this | Catchphrase |
|---|---|---|---|---|---|
| mo | **Mo** | Motivation | orange shirt, spiky yellow hair, open mouth | starts first and loudest, fades by day 3-10, quits when the feeling is gone | "LET'S GOOO!" |
| dee | **Dee** | Discipline | blue shirt, black cap, wristwatch | slow, same pace every day, never stops, usually wins quietly | "Same time tomorrow." |
| ob | **Ob** | Obsession | red shirt, white headband, gritted teeth | never stops, no sleep; either wins huge or burns out (show both endings) | "Again." |
| lu | **Lu** | Lust / cheap dopamine | purple shirt, pink heart eyes, glowing phone | tempts the others off the road, gets stuck scrolling, can be beaten | "Just one more..." |

Guests (only when a topic needs them; same engine): `ego` (crown, black suit), `anger` "Rage" (spiky, teeth),
`talent` "Tal" (green), `rich` "Rich" (sunglasses, the joke twist: starts at the finish line).

## Rules
- Characters keep their personality in EVERY video (viewers learn them: that is the point of a fixed cast).
- They never speak with a voice. The narrator (Declan Sage) tells the story; characters "talk" with short speech-bubble
  text (catchphrases, 1-4 words) and poses.
- Dee is the viewer's avatar in "you" stories (replaces the old orange mascot); Mo shows the "old you".
- Lu is the face of all lust / porn / doomscroll / cheap-dopamine topics.
- Name tags (`label=True`) the first time a character appears in a video; later without.
- Use the cast in at least HALF of the scenes of every reel / Short (rule from 8 Dec), and on the cover.
- Recurring series: **"MINDSET RACE"** - EP pill top-left ("EP 1", "EP 2"...), one new challenge per episode.
