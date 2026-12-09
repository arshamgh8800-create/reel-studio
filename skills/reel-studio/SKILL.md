---
name: reel-studio
description: Use for the user's Instagram reels / YouTube Shorts (discipline and habit-building niche, Voidmind_SRD) - making the next reel with the UI-explainer engine and the fixed ElevenLabs narrator, writing captions/titles/tags, planning topics, or continuing the project from an earlier chat.
---

# Reel Studio: vertical reels (9:16, 1080x1920, ~60 s)

Start: the "START HERE" block in `references/project.md` says which reel is next and its publish date.
Long YouTube videos (16:9) use `skills/longform-studio/SKILL.md` instead.

## AUTOPILOT (new chat = do this without asking the user anything)
1. `bash skills/reel-studio/scripts/setup.sh` (installs scenedetect + rembg, copies voice.md; the user declined an
   environment setup script on 9 Dec, so run it by hand once per session, ~20 s).
2. Read `references/requests.md` (what was asked, what is NEXT) + START HERE of `references/project.md`.
3. Today's job = the row for today in `references/roadmap.md` (reel at 03:00 Istanbul, Short cuts 16:00/21:00,
   long Sun 18:00 / Thu 22:00). Log the request -> commit + push `main` -> work.
4. Reel: scenario-architect (hook score, originality.py PASS vs 3-5 source transcripts from vidIQ, critic on text)
   -> reelkit YAML -> fake-timing stills -> voice (Declan Sage, 1 take) -> render -> critic on video -> cover.
   Long: same, with longform-studio rules; footage via `scripts/footage_catalog.py` (once per new folder).
5. Text: ig-human -> humanizer -> ig-caption. Titles / thumbnails: marketing-psychology (no fake urgency).
6. Deliver in ONE reply: mp4 + cover + IG caption + alt text + YT title/description/tags/settings + publish time.
   Plans and roadmaps for the user = Persian (`roadmap_fa.py`).
7. Update requests.md / project.md / roadmap, commit + push `main`.
Tools: `scripts/originality.py` (copy check), `scripts/footage_catalog.py` (shots -> `references/assets.md`),
`scripts/cutout.py` (background removal), `scripts/roadmap.py` + `roadmap_fa.py` (plan pages).
PC-only (needs the user's PC attached via Remote Control + a GPU; ask once): ACE-Step music, Real-ESRGAN upscale,
RIFE slow-mo, DaVinci Resolve (see longform-studio).

## FIXED RULES (same for reels and long videos - never break, never re-ask)
- **Request log (user, 8 Dec):** at the start of every session read `references/requests.md`. When the user asks for a video ("video 6", "the next video", "EP 2"...), add/update its row there and commit + push to `main` BEFORE working; update its Status at every step and mark DONE / POSTED at the end.
**Talk:** Persian, short, no filler. Do every step yourself; if the user must act, give exactly ONE action.
**Content language:** English (script, voice, on-screen text).
**Narrator:** ElevenLabs `creative_generate_speech`, voice **Declan Sage `kqVT88a5QfII1HNAEPTJ`**, model `eleven_v4`,
`generations_count: 1`, prompt starts `[confident, conversational]`, `[faster]` before a list of steps. Never switch,
test or suggest another voice. Never re-run a generation to retry (it charges again). ~890 credits per 60 s.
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
**Cast (8 Dec):** 4 fixed characters Mo / Dee / Ob / Lu (`scripts/cast.py`, card `references/cast.md`) appear in at
least half of the scenes of every reel and on the cover; they keep their personalities; they never get a voice
(speech-bubble text only). Dee = the viewer's avatar (replaces the old orange mascot).
**Scenario:** every video is designed first with `scenario-architect` (attention psychology: hook, open loops,
re-hooks, payoff; filler, cliches and boring beats cut), critic-checked on the text, built, then critic-checked again on the rendered video. Never ask the user
to approve the scenario (8 Dec) - decide, fix and deliver.
**Formats:** choose the format first from `references/formats.md` (race, versus, fable, list, quote, experiment,
explainer); topics + proof in `references/trends-2026-12.md`. Lust / NoFap topics are allowed (non-graphic).
**Captions:** sentence grows word by word at the top; no full stops; numbers as digits ("zero" stays a word);
one sentence at a time; key words in the blue box. Everything inside the safe area.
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
**Deliver, ALWAYS, unasked, in one reply:** the video (SendUserFile) + cover + full posting text:
Instagram caption (hook, 3-line story, numbered system, one-word question, "Save this for...", exactly 5 hashtags)
+ alt text; YouTube title + description + tags + settings (People & Blogs, not for kids, Altered content: **Yes**).
Also save it as `media/<name>/metadata.md`. Before delivering, run the caption through `instagram-agent/ig-human`
(humanize.py + detect.py) and `ig-caption/caption.py` (first 125 chars must carry the hook; fix every FAIL).
**Repo:** finished files in `media/<name>/`, scripts in `skills/reel-studio/scripts/`; update
`reel-studio/references/project.md` (START HERE, Made so far, plan table); commit + push to `main` without asking.

## Token-saving workflow (the user asked for it)
- Read only this SKILL.md + the "START HERE" block and plan table of `reel-studio/references/project.md`. Open other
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
6. Cover (`thumbN.py`), metadata, deliver, update project.md, commit + push `main`.

## Other skills / references
- `references/formats.md` - viral format library. `references/cast.md` - the 4 characters.
- `references/style-ui-explainer.md` - the style card. `references/pixel-pipeline.md` - old pixel style (reels 1-2).
- `skills/reel-style-cloner` - copy a style from a link. `skills/reel-critic` - honest viewer critique.
- `references/brand-style.md` - 7 signatures (>= 5 per video), banned look, originality check (`scripts/originality.py`).
- `references/roadmap.md` + `media/roadmap/roadmap_fa.html` (Persian, send this one to the user) - 59-day plan.

## External skills: checked 9 Dec 2026 (the "10 skills" carousel by @thesanskaarsingh)
Installed (vetted: MIT, Markdown only, no network; folders in `skills/`, slash commands via `.claude/skills/`):
- **humanizer** (blader/humanizer) - removes STRUCTURAL AI tells (not-X-but-Y, one-line closers, triads, fake-deep
  sayings). Use on every caption / YT description / script AFTER `ig-human` (word level). Spoken punch lines that
  correct a real belief may stay.
- **marketing-psychology** (coreyhaines31/marketingskills) - 70+ biases and mental models. Use for titles, thumbnails,
  hooks (loss aversion, curiosity gap, framing, peak-end, goal-gradient) and as the BRAIN LAB topic bank (Zeigarnik,
  sunk cost, hyperbolic discounting, IKEA effect...). Never fake scarcity / urgency / social proof.
Not installed (reason):
- copywriting - landing / pricing page copy for products; we sell nothing yet (re-check when a product launches).
- social - B2B / brand organic posting; hooks and calendar are covered better by the instagram-agent pack + roadmap.
- content-strategy - B2B SEO + buyer-stage keywords; our plan = trend-scout + roadmap.
- remotion - already installed as a plugin; our engine (PIL reelkit) is faster for our look.
- canvas-design (art posters), theme-factory (slide / doc themes), frontend-design (web UI) - not our output.
- skill-creator - already installed.

## External tools: checked 9 Dec 2026 ("60 video tools" carousel by @shwetacreates, #16-60, + "9 things to study")
Facts: this cloud box has NO GPU and youtube.com is blocked (yt-dlp fails); transcripts come from vidIQ (5 credits).
Use:
- **PySceneDetect** (`pip install scenedetect opencv-python-headless`, BSD) - split the user's stock footage into
  shots when building `references/assets.md` (one row per shot, not per file). Tested: installs and imports here.
- **ACE-Step** (Apache-2.0, open music model) - later, on the user's PC if it has a GPU: own music beds per series
  (brand-style signature 5), no licence risk. NOT MusicGen (weights non-commercial).
- **Real-ESRGAN / RIFE** - only on the user's PC with a GPU, only if a footage clip is < 1440p or needs slow-mo.
- **rembg** (MIT, CPU ok) - cut-outs for thumbnails if we ever use a photo.
Skip (reason):
- TTS / voice clones (Kokoro, Coqui, Bark, CosyVoice, Fish Speech) - fixed narrator Declan Sage (never switch).
- Lip sync / AI faces / local video models (LatentSync, LivePortrait, Wan 2.2, FramePack, ComfyUI, Comfy Pilot) -
  need a GPU, and AI faces are banned in brand-style.md.
- Whisper / WhisperX / whisper.cpp / YouTube transcript MCPs - ElevenLabs scribe (free) gives our word timings;
  vidIQ gives transcripts. Keep WhisperX as a fallback only.
- Editors (ffmpeg-skill, auto-editor, editly, MoviePy, Revideo, Motion Canvas, OpenMontage, FrameJam,
  HyperFrames) - reelkit already does this in our look; TTS has no silences to cut.
- App MCPs (DaVinci, After Effects, Premiere, VectCut/CapCut, OBS, Blender, Manim, TouchDesigner, Nakkas) - we
  render in code, not in desktop apps. VectCut (CapCut drafts) only if the user wants to hand-edit in CapCut.
"9 things to study" (storytelling, hook psychology, editing rhythm, pattern interrupts, curiosity gaps, emotional
triggers, open loops, captions): all already enforced by scenario-architect + hookscore + reelkit FX + ig-caption.
Lesson from both carousels: comment-KEYWORD -> auto-DM (2,680 / 17.8K comments). Plan: a free "Dee's 3 rules"
checklist sent by DM for a keyword (needs the user to set up ManyChat, free tier) - offer it with L1.
