---
name: reel-studio
description: Use for the user's Instagram reels / YouTube Shorts (discipline and habit-building niche, Voidmind_SRD) - making the next reel with the UI-explainer engine and the fixed ElevenLabs narrator, writing captions/titles/tags, planning topics, or continuing the project from an earlier chat.
---

# Reel Studio: vertical reels (9:16, 1080x1920, ~60 s)

Start: the "START HERE" block in `skills/library/README.md` says which reel is next and its publish date.
Long YouTube videos (16:9) use `skills/longform-studio/SKILL.md` instead.

## AUTOPILOT (new chat = do this without asking the user anything)
Token rules: ONE chat per video / task (a long chat re-sends everything every turn - the biggest cost). Read files
with `sed -n` / `grep`, never whole big files; stills = ONE small contact sheet; never re-vet listed tools.
1. `bash skills/reel-studio/scripts/setup.sh` (installs scenedetect + rembg, copies voice.md; the user declined an
   environment setup script on 9 Dec, so run it by hand once per session, ~20 s).
2. Read `skills/library/requests.md` (what was asked, what is NEXT) + ONLY the START HERE block of `skills/library/README.md`
   (`sed -n '/START HERE/,/^## /p'`).
3. Today's job = ONE row: `grep "$(date +'%a %d %b')" skills/library/topics/roadmap.md` (never read the whole roadmap).
   Times: reel 03:00 Istanbul, Short cuts 16:00/21:00, long Sun 18:00 / Thu 22:00. Log the request -> commit + push -> work.
4. Reel: scenario-architect (hook score, originality.py PASS vs 3-5 source transcripts from vidIQ, critic on text)
   -> reelkit YAML -> fake-timing stills -> voice (Declan Sage, 1 take) -> render -> critic on video -> cover.
   Long: same, with longform-studio rules; footage via `scripts/footage_catalog.py` (once per new folder).
5. Text: `python3 skills/instagram-agent/ig-human/humanize.py` (script, cheap) -> the HUMANIZER-LITE list below ->
   ig-caption. Comment ask = ONE per video from `skills/rules-script/references/comment-playbook.md` (series default). Load the full `/humanizer` (5.4k words) only for long-video descriptions. Titles / thumbnails: use the
   bias list in `skills/marketing-psychology/SKILL.md` via `grep -A4 '### <Bias>'`, never the whole file.
   HUMANIZER-LITE (fix on sight): not-X-but-Y used only for weight; one-line closer repeating the point; row of
   fragments; "the real question / at its core"; "let's dive in / here's the thing"; forced triads; em dashes;
   delve, crucial, pivotal, testament, landscape, robust, showcase, underscore; chatbot leftovers; fake first-person claims.
   Spoken punch lines that correct a real belief may stay ("Not willpower. Distance.").
6. Deliver in ONE reply: mp4 + cover + IG caption + alt text + YT title/description/tags/settings + publish time.
   Plans and roadmaps for the user = Persian (`roadmap_fa.py`).
7. Update skills/library/requests.md / skills/library/README.md / roadmap, commit + push `main`.
Tools: `scripts/originality.py` (copy check), `scripts/footage_catalog.py` (shots -> `references/assets.md`),
`scripts/cutout.py` (background removal), `scripts/roadmap.py` + `roadmap_fa.py` (plan pages).
PC-only (needs the user's PC attached via Remote Control + a GPU; ask once): ACE-Step music, Real-ESRGAN upscale,
RIFE slow-mo, DaVinci Resolve (see longform-studio).

## FIXED RULES (same for reels and long videos - never break, never re-ask)
- **Request log (user, 8 Dec):** at the start of every session read `skills/library/requests.md`. When the user asks for a video ("video 6", "the next video", "EP 2"...), add/update its row there and commit + push to `main` BEFORE working; update its Status at every step and mark DONE / POSTED at the end.
**Talk:** Persian, short, no filler. Do every step yourself; if the user must act, give exactly ONE action.
**Content language:** English (script, voice, on-screen text).
**Narrator (all formats except SILENT STORY):** ElevenLabs `creative_generate_speech`, voice **Declan Sage `kqVT88a5QfII1HNAEPTJ`**, model `eleven_v4`,
`generations_count: 1`, prompt starts `[confident, conversational]`, `[faster]` before a list of steps. Never switch,
test or suggest another voice. Never re-run a generation to retry (it charges again). ~890 credits per 60 s (~1.07 credits per character). **Credit alarm (user, 10 Dec):** before every voice call run `account_get_usage`; if what is left will not cover the job (reel ~1,150, long-video part ~2,100-2,600), STOP and tell the user in ONE line: "credits are out, refresh the ElevenLabs account" (+ left / needed).
**Length (user, 9 Dec):** every reel / Short is AT LEAST 65 s (final mp4, after the x1.08 pace) - plan scripts for
68-75 s (`beats.py --target 70 --wpm 162`, about 185-200 words). Never reach 65 s with padding or silence: add a real beat
(re-hook, twist, value). reelkit warns when a render is < 65 s.
**Pace (user, 9 Dec):** narration x1.08 faster (reelkit `speed: 1.08` default: ffmpeg atempo on the voice, pitch kept,
all word times / scenes scaled, end card length kept). No new paid voice needed to change it.
**Voice file + timings:** curl the `content_url` (env allows elevenlabsusercontent.com). Word timings:
`creative_transcribe_audio` (scribe, free) with `connect_from` = the speech node on the same flow, then curl
`words_download_url`. Drop `[tag]` words, merge spoken numbers into one token ("a hundred forty-two" -> "142").
Scene start = first word - 0.12 s.
**Look (UI-explainer, `scripts/ui.py`):** dark / cream grid backgrounds switched per section, rounded cards with soft
shadow, Inter font, key word in italic serif inside a blue selection box, pixel cast (Mo/Dee/Ob/Lu), counters/bars/pills,
cursor clicks, soft pops/whooshes. Palette = constants in `ui.py` (never invent new brand colours).
**Places (user 10 Dec - "why always the same scene?"):** every video moves through >= 3 different places / times of day from the backdrop library (`scripts/scenes.py`, block `place`: bedroom, kitchen, office, study desk, street, park, beach, forest, family dinner... x morning/day/sunset/night x alone/crowd). A story needs a place that is not there -> add it to the library (reusable), never a one-off. **The 4 characters Mo / Dee / Ob / Lu keep their names, looks and roles forever**; other people = extras (family, crowd, coworkers), never new named leads.
**Clarity of the problem object (user 10 Dec on video 10: "Dee barely moves, the viewer can't tell what distracts him, the phone shape is vague"):** in the first 3 s the viewer must SEE the distraction: it acts (phone `buzz`: shakes, light leaks, buzz arcs, notif sound), the character reacts (`glance` = pupils + head lean toward it, `pose:dr` gaze suffix), and his mind shows it (`think` = thought bubble with the object). Props must read in 0.5 s at phone size: draw recognisable details (phone = camera bump with 3 lenses, angled top view), never a plain bar. Characters never sit frozen: typing bob, glances, mood changes every 2-3 s.

**CAST = TWO GROUPS ONLY (user 11 Dec):** `cast.STYLE = 'line'` (DEFAULT, A LINE, `scripts/cast5.py`) or `'pixel'` (`cast.py`, HD faces).
All other cast trials were deleted (cast2 smooth, cast3 flat, cast4, styles.py). Full reference image: `assets/cast_all_states.png`
(`python3 cast5.py all OUT.png`): 4 leads x 21 poses + 13 faces each + 9 extras.
A LINE look (FINAL, "اینا عالین، همینا بمونه"): round head with thick ink outline + hair marks (Mo soft messy blond fringe - NEVER
upward spikes = crown; Dee black cap brim right; Ob dark hair + white headband; Lu slick purple), OVAL torso in the character colour
(never a rectangle), rubber-hose black arms (smooth curve through the elbow) + stick legs, FIXED bone lengths (limbs bend, NEVER stretch),
REAL skin-colour hands with 4 slim fingers + thumb (relax / open / point / fist; NO gloves, NO cuffs), outlined shoes.
Wired into reelkit: every `cast.draw` / `cast.sprite` pose works (pixel names map via `cast.LINE_MAP`); for any A LINE pose write
`'body/mood'`, e.g. `wave/happy`, `reach/determined`, `phoneup/think`, `sitphone/zombie` (+ gaze `:r :l :u :d`). Bed scenes use
`cast5.head`. TODO: rebuild the 5-alarms skit (`reels/onemore.yaml`): its bed arms are still the old stretching sleeves -> redo them
as cast5 rubber-hose arms with fixed length (lean / sit up to reach, never stretch).
**CAST A/B TEST (user 11 Dec: "تست کنیم کدوم بهتر جواب میگیره"):** every reel can be built in both looks:
`reelkit.py SPEC render` (line) + `reelkit.py SPEC render --cast pixel --work DIR2` (-> `<name>_pixel.mp4`, same timing/voice) or yaml
`cast: pixel`. Test = post both as Instagram TRIAL REELS (shown to non-followers only), same hour, same caption; after 48 h compare
3-s hold, average watch %, shares + saves per 1k views; log results in `skills/library/README.md` ("Cast A/B"). Run on 3 reels before deciding.
**SCENES:** 50 ready vertical scenes = `scenes.FIFTY`, catalogue `assets/scenes_50.png` (block `place` with place/time; built on the
fly in <1 s, no files to store). HORIZONTAL (16:9) scenes are built when the first long video needs them (layouts differ, not a crop).
**Cast (8 Dec):** 4 fixed characters Mo / Dee / Ob / Lu (`scripts/cast.py`, card `skills/rules-animation/references/cast.md`) appear in at
least half of the scenes of every reel and on the cover; they keep their personalities; they never get a voice
(speech-bubble text only). Dee = the viewer's avatar (replaces the old orange mascot).
**Scenario:** every video is designed first with `scenario-architect` (attention psychology: hook, open loops,
re-hooks, payoff; filler, cliches and boring beats cut), critic-checked on the text, built, then critic-checked again on the rendered video. Never ask the user
to approve the scenario (8 Dec) - decide, fix and deliver.
**Formats:** choose the format first from `skills/rules-script/references/formats.md` (race, versus, fable, list, quote, experiment,
explainer); topics + proof in `skills/library/topics/trends-2026-12.md`. Lust / NoFap topics are allowed (non-graphic).
**SILENT STORY Shorts (user, 10 Dec - "no narrator can be great, but the story must be VERY strong"; ref
youtube.com/shorts/TLBR9uUSXXc, Day One Films, 2:39, 2.5M views; details `skills/rules-animation/references/brand-style.md`, format 8 in
`skills/rules-script/references/formats.md`):** a Short with NO narrator. Story told by short on-screen lines (1-6 words, near the subject,
each held long enough to read: 0.35 s per word + 0.6 s, min 1.2 s), Lu / the enemy's lines in glowing RED with a slow
deep whisper SFX, a `DAY n` counter top-left the whole video, 4-act music (drone stuck -> solo piano at rock bottom ->
beat on the new DAY 1 -> warm swell at the payoff -> silence on the end card), pace changes on purpose (slow holds in the
trap, 0.5-0.8 s montage cuts in the grind, 3-5 s hold at the payoff), first shot = last shot changed. Costs ~0 credits.
Story gate is HARDER than for narrated reels: a hook paradox, >= 2 twists the viewer cannot predict, 1 real study as the
mechanism, 1 tool for today. If the story is not that strong, make a narrated format instead. Still >= 65 s.
Narrated Shorts keep the rules below (pace 1.08, FX every 2-3 s); the calm long-video style is in longform-studio.
**Captions (changed AGAIN 10 Dec, user: "from now on like this" - ref instagram.com/reel/DfnkYAoBJgR):** `ui.CAPTION_MODE = "karaoke"` (default, shorts AND long): short phrase of 2-6 words (1-2 lines) sits STILL at the top (~y 300), clean Inter SemiBold, sentence case, no box, no outline, soft shadow only; all words ~40% opacity, the word being spoken snaps to 100% white + bold. Text never moves (keeps the calm rule). Older modes kept: `sentence`, `grow`. No full stops; numbers as digits ("forty eight" -> 48; "zero" stays a word);
SILENT STORY text uses the same look (`ui.lit_words`): the line sits still, words start dim and light up one by one at reading pace (0.18-0.3 s/word); RED enemy lines and Persian text keep the old glow style; `plain: true` on a text item = old style.
one sentence at a time. Everything inside the safe area.
**Sound (user, 8 Dec - music was inaudible):** `scripts/mix.sh` - voice +6 dB, music+SFX `BGVOL` 0.6 (default), light
ducking (ratio 2.5). SFX +6 dB on top (`build_audio(sfx_gain=2.0)`, user 8 Dec: SFX must be clearly heard). Music must be clearly heard but never cover a word. **SFX on every motion**: each pop-in, slide,
zoom, shake, counter, reveal gets its own sound (`ui.build_audio` kinds: pop click ding thud tick whoosh whip snap
impact riser glitch swipe type cash heartbeat; a soft swish is added on every cut automatically). Riser ~1 s before a
reveal, impact on the reveal, glitch on temptation / phone, cash/ding on a win.
**Editing (user, 8 Dec):** use real edit techniques, ~1 every 2-3 s, each paired with its SFX - `ui.punch_zoom`
(key word / reveal, +snap/impact), `ui.hold_zoom` (cut-in to a detail, +whoosh), `ui.ken_burns` (no static shot ever),
`ui.shake` (fail / impact), `ui.whip` (scene change, +whip), `ui.glitch` (temptation, +glitch), `ui.flash` (payoff),
`ui.vignette` (tense beat), hard cuts on the beat, jump-cut zoom on repeated words. Scenario table lists the edit +
SFX per beat; reel-critic checks there is no motion without sound and no shot over 3 s without a change.
**Source pipeline (user rule, 9 Dec):** every video starts from TRENDING videos (`trend-scout` / vidIQ outliers) ->
take only the TOPIC + FORMAT + the angle that made it work (never their script, lines, story or visuals - rewriting a
competitor's script line by line = "reused content", demonetization risk) -> get the facts from the ORIGINAL source
(the study / book / data the trend points to, named in the video or caption) -> write a NEW script in the channel's own
voice (`skills/instagram-agent/voice.md`) with THE CAST and our own story -> scenario-architect -> build.
Log the trend video(s) used as inspiration + the fact source in `media/<name>/scenario.md`.
**YouTube monetization safety (research 9 Dec, YPP "inauthentic content" policy, clarified July 2026):** AI voice /
animation / faceless are allowed; what gets channels demonetized is content that feels generic, repetitive, templated,
mass-produced, off-putting, or AI "experts" on health / finance / legal. So: every video = a NEW story + new visual
idea (never the same format 2 videos in a row, never re-skinned scripts); the user posts ~2 videos a DAY (9 Dec) - so variety matters even more: rotate the 7 formats, new story + new visual each time, never two videos that feel interchangeable; facts only with a real
source named (no invented studies, no fake doctors / experts); no reused clips of other creators; lust topics stay
non-graphic (else limited ads); only our own synthesized music or properly licensed tracks. Altered-content toggle:
our pixel animation is not realistic, so disclosure is not required - keep "Yes" only as a harmless safety habit
(the label does not affect reach or money).
**Ending:** real channel only (`ui.channel_card()`: Voidmind_SRD / @voidmind_srd / `assets/profile.png`), on screen
~2 s silent. NEVER "follow for part N". End on a strong story line or a one-word-answer question (YES/NO, Mo/Dee/Ob).
**Cover/thumbnail:** adapt `scripts/thumb4.py`; never reveal the payoff; check the crop.
**Before delivering (mandatory):** run `reel-critic` on the rendered video (contact sheet, first 3 s, sound), fix
weak / static / unreadable scenes, re-render those scenes, check again.
**Deliver, ALWAYS, unasked, in the SAME reply as the video file (user angry 10 Dec when the text was missing - never send the mp4 alone):** the video (SendUserFile) + cover + full posting text for ALL 3 platforms (IG + YouTube + TikTok caption) + pinned comment + publish time:
Instagram caption (hook, 3-line story, numbered system, one-word question, "Save this for...", exactly 5 hashtags)
+ alt text; YouTube title + description + tags + settings (People & Blogs, not for kids, Altered content: **Yes**).
Also save it as `media/<name>/metadata.md`. Before delivering, run the caption through `instagram-agent/ig-human`
(humanize.py + detect.py) and `ig-caption/caption.py` (first 125 chars must carry the hook; fix every FAIL).
**Repo:** finished files in `media/<name>/`, scripts in `skills/reel-studio/scripts/`; update
`skills/library/README.md` (START HERE, Made so far, plan table); commit + push to `main` without asking.

## Token-saving workflow (the user asked for it)
- Read only this SKILL.md + the "START HERE" block and plan table of `skills/library/README.md`. Open other
  files (ui.py, the last reel script) only when you edit them; use `grep`/`sed -n` for parts, not whole files.
- Write the reel as `reels/<name>.yaml` for `scripts/reelkit.py` (block table in `references/reelkit.md`); do not re-read the engine.
- Check stills with ONE tiled contact sheet (small tiles), not many images. Re-render only the scenes you fixed.
- No long explanations to the user: result + one line of what changed + the posting text.
- Never repeat paid generations; poll status with few calls.

## Making the next reel (steps)
1. **Scenario first (rule from 8 Dec, never skip):** run `skills/scenario-architect/SKILL.md` -> hook / loops /
   re-hooks / payoff table, boredom + cliche pass, critic pass on the text (no user approval). Only then voice it. The final table = LINES
   (one beat = one scene, 2-5 s).
2. **Build with REELKIT (since 8 Dec, saves ~2/3 of the tokens):** write the table as `reels/<name>.yaml`
   (blocks + fx, see `references/reelkit.md`, example `reels/_demo.yaml`). Never copy a 400-line reel script again.
3. `reelkit.py SPEC timing --fake` + `stills` -> one contact sheet -> fix (free, before the voice).
4. `reelkit.py SPEC script` -> voice (rules above, one take) -> words json -> `reelkit.py SPEC timing words.json`.
5. `reelkit.py SPEC render --work <scratch>` (~40 s, video + SFX + music + mix) -> critic pass -> fix single scenes
   with `scene N` + `render --reuse`.
6. Cover (`thumbN.py`), metadata, deliver, update skills/library/README.md, commit + push `main`.

## Other skills / references
- `skills/rules-script/references/formats.md` - viral format library. `skills/rules-animation/references/cast.md` - the 4 characters.
- `skills/rules-animation/references/style-ui-explainer.md` - the style card. `skills/rules-animation/references/pixel-pipeline-old.md` - old pixel style (reels 1-2).
- `skills/reel-style-cloner` - copy a style from a link. `skills/reel-critic` - honest viewer critique.
- `skills/rules-animation/references/brand-style.md` - 7 signatures (>= 5 per video), banned look, originality check (`scripts/originality.py`).
- `skills/library/topics/roadmap.md` + `media/plans/roadmap/roadmap_fa.html` (Persian, send this one to the user) - 59-day plan.
- `references/external-tools.md` - verdicts on every outside skill / tool already checked (read only when the user
  sends a new tool or asks about one; never re-vet what is listed there).
