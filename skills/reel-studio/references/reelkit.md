# REELKIT - one YAML file per reel (since 8 Dec)

Engine: `scripts/reelkit.py` (on top of `ui.py` + `cast.py`). Spec: `reels/<name>.yaml`. Full example of every block:
`reels/_demo.yaml`. Do NOT write per-reel Python; a one-off scene = `block: custom` in `reels/<name>_custom.py`.

## Workflow (all commands from `scripts/`, work dir in the scratchpad)
1. scenario-architect table -> `reels/<name>.yaml` (one scene = one beat: `say`, `bg`, `keys`, `block`, `args`, `fx`).
2. `python3 reelkit.py ../reels/<name>.yaml timing --fake` + `stills --work <scratch>` -> ONE contact sheet, fix
   the YAML (free, before paying for the voice).
3. `python3 reelkit.py ../reels/<name>.yaml script` -> paste into ElevenLabs (fixed voice, one take). Save the mp3 as
   `media/<name>/<name>_voice.mp3`, set `voice:` in the YAML (path relative to `reels/`, e.g. `../../../media/<name>/<name>_voice.mp3`).
4. Save the word timings (`[[word, start], ...]` or ElevenLabs JSON) to `<scratch>/words.json` ->
   `reelkit.py SPEC timing <scratch>/words.json` (auto-aligned; numbers said as words are interpolated).
5. `reelkit.py SPEC render --work <scratch>` (~40 s) -> critic pass on the mp4 -> fix scene N:
   `reelkit.py SPEC scene N --work <scratch>` then `render --reuse` (only concat + audio + mix).

## Spec keys
Top: `name`, `series` (pill on scene 0), `voice`, `bright_from` (scene index where music brightens), `speed` (voice + video tempo, default 1.08), `tail` (s of end
silence, 2.4), `voice_prompt` (default `[confident, conversational]`), `auto_punch` / `auto_whip` / `kb` (default on).
Scene: `say` (voice text; `[faster]` tags allowed), `bg` dark|light (change = section flash), `keys` (caption words in
the blue box), `block` + `args` (or `blocks: [{block: ..., ...}, ...]` to stack), `pill`, `fx`, `sfx`, `no_sfx`,
`kb_amt`, `cut: none` (no whip into this scene).
Times: number = s into the scene, `"word"`, `"word#2"`, `"word+0.3"`, `"end-0.5"`.
fx: `[punch, word, {amt}]`, `[hold, word, {amt, cx, cy}]`, `[shake, word]`, `[glitch, word]`, `[flash, word]`,
`[whip]`, `[vignette]` - each adds its own SFX. sfx: `[[word, impact], [1.2, riser]]` (kinds in `ui.build_audio`).

## Blocks (args)
| block | use | args |
|---|---|---|
| cast_row | the cast side by side | who, y, scale, poses (str / {mo: pose} / {mo: [[time, pose]...]}), enter, labels, bubbles [{who,text,at,until}], focus {who,at,scale} |
| hero | one character big | who, pose, scale, bubble, bubble_at, card (intro card), card_at |
| cards | stacked text cards | items [{title, sub, at, color, who, strike, check}], y0, w |
| counter | big number counting | to, frm, start, end, label, prefix, suffix, color, decimals |
| bars | 3D bar race / compare | items [{label, value, at, color, who}], unit, values (false = shape only) |
| list | numbered rules | title, items [{text, at}] |
| versus | split screen + VS | left/right {who, title, color, pose, lines [{text, at, good}]}, vs_at |
| phone | phone, feed scroll, badge | feed {start, end}, notif [[at, n]], text, who |
| grid | streak / 100 / 365 days | n, cols, fill_to, start, end, miss [cell numbers], color, label ("DAY {n}") |
| quote | big statement | lines, at [per line], hi (yellow words), who |
| race | horizontal race | track {mo: [[time, progress 0-1, pose]...]} |
| progress | bar with % | label, frm, to, start, end, color, badge |
| end | question + buttons + real channel card | question, options, at, follow_at, sub |
| footage | user's own clip / photo | path, start, dim, card, speed, glass (pill text: 16:9 clip in a frosted glass window, rules-footage), at, y |
| curve | habit-strength curve (shape only, no fake numbers) | label, days, tau, start, end, marks [{day, text, at, color}], note, color, y |
| custom | one-off Python scene | fn + any args |
New reusable block = add `b_<name>` to reelkit.py (register sounds with `ev(sc, time, kind)` / `pop()`), document here.

## SILENT mode (10 Dec, no narrator - rules in SKILL.md "SILENT STORY Shorts", example `reels/wolf10.yaml`)
Top: `silent: true`, `enemy_dir` (folder of the enemy's whisper wavs, cut from ONE ElevenLabs take, pitched x0.8 + echo).
Scene: `dur` (s, replaces `say`), `text: [{s, at, until, red, y, size}]` (white story lines, RED = enemy with glow),
`day: n` or `[[t, n]]` + `day_color` (DAY pill top-left), `act: drone|piano|beat|swell|silence` or `acts: [[t, kind]]`
(score in `ui.score_acts`), `enemy: [[t, clip.wav]]`, `fade_in`. No captions / auto punch / auto whip; light ken burns;
final mix loudnorm -16 LUFS. New SFX kinds: door, steps, clink, notif, clock.
| block | use | args |
|---|---|---|
| room | Dee at the desk at night, phone face-down (Lu's red eyes), wolf shadow on the wall | phone desk/none, eyes_at, eyes_k, shadow (0-1 or keys), lu_shadow, pose, timer {frm,to,start,end,at}, work {frm,to,start,end,at,color,label}, link {at, drain_to}, glance [t], lamp |
| wolves | the fable: Dee's wolf vs Lu's wolf with bowls | push_at, bowl_out_at, lu_scale [[t, scale]], at |
| hall | Dee walks to a door (kitchen) | path [[t, x, pose]], door_open [[t, k]], glow [[t, a]], phone_until (tossed through the door), hand_at |
| kitchen | counter, phone face-up lights up, Dee walks past with water | notif_at, path |
| place | a REAL PLACE backdrop from `scripts/scenes.py` (19 places x morning/day/sunset/night) + people | place, time, crowd (n small extras = busy), people [{who, x, pose, scale, flip, enter, path}], seed |
| places | ranked rows with a FOCUS bar each (no fake %) | items [{label, sub, level, at, color}], y0 |

## Persian version (10 Dec)
Any text with Persian letters is drawn right-to-left with Vazirmatn (Farsi digits, OFL, `assets/fonts`). Spec `tr: {"FOCUS": "...", "DAY {n}": "روز {n}"}` translates fixed UI labels. Example `reels/wolf10_fa.yaml`. Persian needs ~10% bigger sizes; check long lines do not wrap into the line below.

## Places + extras (user 10 Dec)
`scripts/scenes.py`: bedroom kitchen office study living dining bathroom gym library cafe bus street park beach forest
mountain rooftop track classroom x morning|day|sunset|night (76 combos) + `crowd` (busy) + extras = 50+ situations.
Sheet: `python3 scenes.py sheet OUT.png` (saved `assets/places_sheet.png`, demo `assets/places_demo.png`).
Missing place for a story -> add a function to `scenes.PLACES` (same flat style, ground at `GROUND`).
Extras (`cast.EXTRAS`, never named on screen, never lead): x_mom x_dad x_sis x_grandpa x_boss x_coworker x_friend
x_stranger1 x_stranger2. Leads stay Mo / Dee / Ob / Lu forever.
```yaml
- dur: 4
  blocks: [{place: {place: dining, time: night, people: [{who: x_dad, x: 230, pose: happy}, {who: dee, x: 640, pose: sad}]}}]
```

## room block additions (10 Dec)
`buzz: [t...]` phone vibrates + light + arcs + notif sfx, Dee's eyes follow after 0.25 s; `glance: [t...]` eyes + lean to the
phone for ~1 s; `think: [t0, t1]` thought bubble with a phone (red 3); `typing: true` small typing bob. Any sprite pose can end in
`:r :l :dr :dl :d :u` = gaze direction (cast2.GAZES).


## Cast look (11 Dec)
`cast.STYLE = 'line'` (default, A LINE `cast5.py`) or `'pixel'`. Poses in YAML: the usual names (idle walk run cheer tired down + moods)
or any A LINE body pose as `body/mood`: idle hip hips wave phone phoneup think cross shock cheer point shrug facepalm sad walk walk2 run
sit sitphone reach stretch  x  idle happy calm smirk think determined shock scared sad angry tired sleep zombie (+ `:r :l :u :d` gaze).

## WALL room (12 Dec, video 11) - boredom / focus / "sit with nothing" stories
| block | use | args |
|---|---|---|
| wall | Dee (or `who`) on a chair at a blank wall with a taped "spot" | time day/night, pose (str or [[t, pose]]; a standing pose = he got up, empty chair stays), timer {frm, to, start, end, at, stop, label} (minutes count down, `stop` freezes red), ghost {at, until} (dashed phone that isn't there), lu {at, until, text} (Lu rises on the wall + red whisper), thoughts [{text, at, color, ding}] (notes on the wall), button {press [t]} (red ZAP button, flash + impact), spot, scale (15), dee_x |
New A LINE poses: `sitreach` (seated, hand reaching out), `sitthink` (seated, hand on chin); `cast.chair_sprite(scale)` = the empty chair.
