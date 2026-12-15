# EPKIT - long videos / 66-day episodes from ONE YAML file (user 15 Dec: token saving)

A new episode = write `episodes/<name>.yaml` (+ `thumbs/<name>.yaml` for covers). Never copy a Python file.
Full working example of every element: `episodes/ep0.yaml` (EP0, matches the old ep0_full.py frame by frame).
Read only the part of `ep0.yaml` you need (grep a scene name / element type), never the whole file.

## Make EP n (new chat per episode)
1. Copy the header of `episodes/ep0.yaml` (name, day, voice, words, clips_dir, end, bgvol, punch, risers, chapters) -> `episodes/ep<n>.yaml`.
2. `clips:` one line per raw clip (file, start, dur, crop 'w:h:x:y', grade day|night, gamma, speed).
3. `cards:` studies / stats / walls / banners / panels. 4. `scenes:` one line per beat (below).
5. From `scripts/`: `python3 epkit.py ../episodes/ep<n>.yaml check` -> `stills WORK` (ONE contact sheet, the only image to look at)
   -> fix -> `still WORK T` for one changed scene -> `render WORK` (4 chunks + final -> `WORK/ep<n>.mp4`).
6. Covers: `thumbs/ep<n>.yaml` (copy `thumbs/ep0.yaml`, >= 6 ideas) -> `python3 thumbkit.py ../thumbs/ep<n>.yaml OUT` -> `thumb_gate.py OUT/spec.json`.
In `/studio`: `studio.py new ep<n> --kind long` sets build_cmd + thumb_cmd to these two engines (clips from `{work}/raw`),
so `studio.py run ep<n> build` / `package` just work. By hand, raw clips come from env `EP_CLIPS=/path` or `clips_dir`.

## Times
A number = seconds on the voice clock. A string = a word in the words json, searched from the scene start:
`"plan"`, `"plan#2"` (2nd one), `"plan+0.3"`. Keys that take times: at, from, until, out, strike, dim, start, end, check_at, wave_at,
fade_at, move.at, steps / items times. An element without `at` is there from the scene start (no fade); with `at` it pops in + a pop SFX.

## Scene
`{at, name, bg, items: [...]}`. bg: grid, bed, bed_dim, desk, desk_dim, street, black (or `[[t, bg], ...]` to switch inside).
Header: `punch` (zoom on key words, max 1 per chapter), `risers`, `chapters` [[t, "1 · NAME"]], `day` (meter), `end` + `end_hold` (logo page),
`bgvol`, `bright_from` (brighter music), `splices` (only if voice lines were re-recorded after timing).

## Elements (one per item, plus x, y)
- `dee: pose/mood` (h, walk, swap [[t, pose]], `who:` other cast) - cartoon.
- `win: CLIP` (label, rise, fade_at, fade) - his real clip in a glass window, graded.
- `pill: TEXT` (style white/blue/red/green/gold/dark/slate/glass, size, fg).
- `text: TEXT` (font, size, color, strike, strike_w, dim, dim_color).
- `card: NAME` (swap [[t, NAME]]) - from `cards:`. `system:` the growing MY SYSTEM card (lit, check_at, new {break, fix, add}, wave_at).
- `counter: {from, to, suffix, color_end}` (start, end). `steps: [[t, text, style]]` (dx, arrows). `pills: [[t, text, style, x, y]]` (rise).
- `ticker`, `glow: {w, h}`, `logo`.
Modifiers on any element: from, until, out, alpha, scale, fade, pop (true / amount), grow [amt, d], move {at, dx, dy, scale},
bob [amp, freq], sway, rise (px).

## Sound (automatic)
Score (synth, brighter after `bright_from`) + SFX track: whoosh on every scene cut, pop on every pop-in, kick on punches,
riser before `risers`, chime on the logo. Mixed by `mix.sh` with `bgvol` (rule 3.4).
