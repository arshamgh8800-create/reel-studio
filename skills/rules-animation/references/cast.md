# THE CAST - 4 fixed characters (decided 8 Dec 2026)

> **11 Dec: TWO looks only - `cast.STYLE='line'` (A LINE, `scripts/cast5.py`, default) and `'pixel'`. All states: `assets/cast_all_states.png`. See SKILL.md "CAST = TWO GROUPS ONLY". Names, roles, colours below unchanged.**
Code: `scripts/cast.py` (`cast.draw(frame, key, x, y_feet, t, pose, scale, label)`, `cast.card(key)`, `cast.tag(key)`).
Preview: `assets/cast_sheet.png` (`python3 cast.py sheet out.png`). Poses: idle, walk, run, cheer, tired, down.
Look v2 (8 Dec, user's reference image of pixel "people" sprites; v1 chibi look was rejected as ugly): tall
18x38-pixel people (~2.5 heads), eyes with whites + pupils, brows, real clothes, coloured outlines, light-left /
dark-right shading. Draw at `scale=6` (~240 px tall), 4 for crowds, 9-10 for close-ups. Colours come from `ui.py` - never invent new ones.

| Key | Name | Is | Look | Always behaves like this | Catchphrase |
|---|---|---|---|---|---|
| mo | **Mo** | Motivation | orange hoodie, spiky blond hair, big grin | starts first and loudest, fades by day 3-10, quits when the feeling is gone | "LET'S GOOO!" |
| dee | **Dee** | Discipline | blue zip jacket, black cap, wristwatch | slow, same pace every day, never stops, usually wins quietly | "Same time tomorrow." |
| ob | **Ob** | Obsession | red tank top, long dark hair, white headband, eye bags, gritted teeth | never stops, no sleep; either wins huge or burns out (show both endings) | "Again." |
| lu | **Lu** | Lust / cheap dopamine | purple open shirt, gold chain, slick hair, pink eyes, glowing phone | tempts the others off the road, gets stuck scrolling, can be beaten | "Just one more..." |

Guests (only when a topic needs them; same engine): `ego` (crown, black suit, gold tie), `anger` "Rage" (spiky, teeth),
`talent` "Tal" (green), `rich` "Rich" (sunglasses, cream suit, the joke twist: starts at the finish line).

## Rules
- Characters keep their personality in EVERY video (viewers learn them: that is the point of a fixed cast).
- They never speak with a voice. The narrator (Declan Sage) tells the story; characters "talk" with short speech-bubble
  text (catchphrases, 1-4 words) and poses.
- Dee is the viewer's avatar in "you" stories (replaces the old orange mascot); Mo shows the "old you".
- Lu is the face of all lust / porn / doomscroll / cheap-dopamine topics.
- Name tags (`label=True`) the first time a character appears in a video; later without.
- Use the cast in at least HALF of the scenes of every reel / Short (rule from 8 Dec), and on the cover.
- Recurring series: **"MINDSET RACE"** - EP pill top-left ("EP 1", "EP 2"...), one new challenge per episode.
