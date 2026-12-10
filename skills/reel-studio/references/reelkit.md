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
| bars | 3D bar race / compare | items [{label, value, at, color, who}], unit |
| list | numbered rules | title, items [{text, at}] |
| versus | split screen + VS | left/right {who, title, color, pose, lines [{text, at, good}]}, vs_at |
| phone | phone, feed scroll, badge | feed {start, end}, notif [[at, n]], text, who |
| grid | streak / 100 / 365 days | n, cols, fill_to, start, end, miss [cell numbers], color, label ("DAY {n}") |
| quote | big statement | lines, at [per line], hi (yellow words), who |
| race | horizontal race | track {mo: [[time, progress 0-1, pose]...]} |
| progress | bar with % | label, frm, to, start, end, color, badge |
| end | question + buttons + real channel card | question, options, at, follow_at, sub |
| footage | user's own clip / photo | path, start, dim, card, speed |
| curve | habit-strength curve (shape only, no fake numbers) | label, days, tau, start, end, marks [{day, text, at, color}], note, color, y |
| custom | one-off Python scene | fn + any args |
New reusable block = add `b_<name>` to reelkit.py (register sounds with `ev(sc, time, kind)` / `pop()`), document here.
