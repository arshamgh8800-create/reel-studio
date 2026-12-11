---
name: longform-studio
description: Use for the user's long YouTube videos (16:9, 2K, 6-12 min) on Voidmind_SRD - planning, scripting, voicing, footage, motion graphics, rendering, thumbnail and posting text - in the same look as the reels.
---

# Longform Studio: long YouTube videos (16:9, 2560x1440, 6-12 min)

Same brand as the reels (rules below are shared with `skills/reel-studio/SKILL.md`), calmer pace for long watching.
Status (8 Dec 2026): 16:9 sample made (`media/long1/`, `scripts/long1.py` + `scripts/lui.py`), waiting for approval;
then the full video. `lui.caption_small()` = key-phrase captions, `lui.chapter_card()`, `lui.ken_burns()`. Suggested first topic: a deep version of "7 Days in Monk Mode" (cut Shorts from it later).

## FIXED RULES (same for reels and long videos - never break, never re-ask)
- **Request log (user, 8 Dec):** at the start of every session read `skills/reel-studio/references/requests.md`. When the user asks for a video ("video 6", "the next video", "EP 2"...), add/update its row there and commit + push to `main` BEFORE working; update its Status at every step and mark DONE / POSTED at the end.
**Talk:** Persian, short, no filler. Do every step yourself; if the user must act, give exactly ONE action.
**Scenario first:** design every video with `skills/scenario-architect/SKILL.md` (chapters, each with its own
loop chain inside the big loop; re-hook every 45-60 s) critic-check the text, build, critic-check the video (never ask the user to approve).
**Content language:** English (script, voice, on-screen text).
**Narrator:** ElevenLabs `creative_generate_speech`, voice **Declan Sage `kqVT88a5QfII1HNAEPTJ`**, model `eleven_v4`,
`generations_count: 1`, prompt starts `[confident, conversational]`, `[faster]` before a list of steps. Never switch,
test or suggest another voice. Never re-run a generation to retry (it charges again). ~890 credits per 60 s.
**Voice file + timings:** curl the `content_url` (env allows elevenlabsusercontent.com). Word timings:
`creative_transcribe_audio` (scribe, free) with `connect_from` = the speech node on the same flow, then curl
`words_download_url`. Drop `[tag]` words, merge spoken numbers into one token ("a hundred forty-two" -> "142").
Scene start = first word - 0.12 s.
**Look (UI-explainer, `scripts/ui.py`):** dark / cream grid backgrounds switched per section, rounded cards with soft
shadow, Inter font, key word in italic serif inside a blue selection box, pixel cast Mo/Dee/Ob/Lu (`reel-studio/scripts/cast.py`, `references/cast.md`), counters/bars/pills,
cursor clicks, soft pops/whooshes. Palette = constants in `ui.py` (never invent new brand colours).
**Captions (changed AGAIN 10 Dec, user: "from now on like this" - ref instagram.com/reel/DfnkYAoBJgR):** `ui.CAPTION_MODE = "karaoke"` (default, shorts AND long): short phrase of 2-6 words (1-2 lines) sits STILL at the top (~y 300), clean Inter SemiBold, sentence case, no box, no outline, soft shadow only; all words ~40% opacity, the word being spoken snaps to 100% white + bold. Text never moves (keeps the calm rule). Older modes kept: `sentence`, `grow`. No full stops; numbers as digits ("forty eight" -> 48; "zero" stays a word);
one sentence at a time; key words in the blue box. Everything inside the safe area.
**Sound:** `scripts/mix.sh` - voice +6 dB, music+SFX `BGVOL` 0.6 and lightly ducked (music must be heard, user 8 Dec).
**CALM LONG STYLE (user, 10 Dec - ref youtu.be/80Xk-RqnDJA, Day One Films; details `reel-studio/references/brand-style.md`):**
the user said fast edits + fast captions make the eye chase text and miss the content. For LONG videos:
1. Captions = karaoke phrase (above; text never moves).  2. Voice `speed: 1.0` (not 1.08), ~130-140 wpm, real pauses (`...` / short
lines) before the key line; fewer words per minute = tighter script.  3. Shots 3-5 s with holds and slow pans; punch zoom
ONLY on the 1-2 key moments of a chapter, no FX every 2-3 s.  4. SFX = diegetic/ambient (clock, rain, steps, door, room
tone), NOT a pop on every motion; silence (music drops) right before the realisation.  5. Music = slow ambient piano that
swells warm at the resolution.  6. ONE running meter for the whole video (e.g. "FOCUS %", "DAY n/66") that moves with the
story - the viewer stays to see its last value.
**Ending:** real channel only (`ui.channel_card()`: Voidmind_SRD / @voidmind_srd / `assets/profile.png`), on screen
~2 s silent. NEVER "follow for part N". End on a strong story line or a one-word-answer question (YES/NO, Mo/Dee/Ob).
**Cover/thumbnail:** adapt `scripts/thumb4.py`; never reveal the payoff; check the crop.
**Before delivering:** watch it yourself (contact sheet at 1 fps, ONE image) and fix layout bugs; run `reel-critic`
only if the user asks (saves tokens).
**Deliver, ALWAYS, unasked, in one reply:** the video (SendUserFile) + cover + full posting text:
Instagram caption (hook, 3-line story, numbered system, one-word question, "Save this for...", exactly 5 hashtags)
+ alt text; YouTube title + description + tags + settings (People & Blogs, not for kids, Altered content: **Yes**).
Also save it as `media/<name>/metadata.md`.
**Repo:** finished files in `media/<name>/`, scripts in `skills/reel-studio/scripts/`; update
`reel-studio/references/project.md` (START HERE, Made so far, plan table); commit + push to `main` without asking.

## Token-saving workflow (the user asked for it)
- Read only this SKILL.md + the "START HERE" block and plan table of `reel-studio/references/project.md`. Open other
  files (ui.py, the last reel script) only when you edit them; use `grep`/`sed -n` for parts, not whole files.
- Copy the newest reel script as the template and change only scenes/LINES; do not re-read the engine.
- Check stills with ONE tiled contact sheet (small tiles), not many images. Re-render only the scenes you fixed.
- No long explanations to the user: result + one line of what changed + the posting text.
- Never repeat paid generations; poll status with few calls.

## Long-video rules (only here)
- **Resolution:** render 2560x1440, 30 fps (YouTube gives 2K uploads the better VP9 codec). Footage at least 1080p.
- **Engine:** reuse `skills/reel-studio/scripts/ui.py` with W, H = 2560, 1440 (make `lui.py` that imports ui and
  overrides sizes/positions; scale fonts x1.33). Same cards, colours, mascot, caption box.
- **Pace (eyes must not tire):** one visual per 4-8 s, slow motion only (Ken Burns zoom 1.0->1.1, gentle slide-ins);
  only the number / key word animates. Alternate 3 scene types: real footage with a small card on it -> clean static
  card or chart -> cast story moment. Never 3 of the same type in a row.
- **Structure:** hook + promise in the first 10 s, intro under 30 s, chapters of 2-3 min, each opens with a chapter
  card and a dark/light background switch; a mini-recap and a reason to keep watching before each new chapter;
  ending = strong line + question + channel card. Chapters with timestamps go in the description.
- **Captions:** small, key words / short phrase only (not full sentences), top third.
- **Footage:** `vidiq_find_broll` (1 credit/search, landscape, credit the photographer in the description) or the
  user's own stock clips; AI images/clips (ElevenLabs / vidIQ) only where no footage exists (they cost credits).
- **Optional tools:** Remotion plugin (installed) for React-based motion; vidIQ `youtube_video_idea`,
  `keyword_research`, `score_title`, `generate_video_chapters`, `generate_thumbnail`, `score_thumbnail`.
- **Cost check before voicing:** ~890 ElevenLabs credits per minute (10 min ~ 9,000). Get the 45 s sample approved first.
- **Thumbnail:** 1280x720 (export from a 2560x1440 render), 3-4 big words, a cast character or one object, no payoff.
- **Posting text:** YouTube title (< 60 chars, no #Shorts), description (hook, chapters with timestamps, system,
  question, footage credits, 3 hashtags), tags, settings as above; plus an Instagram teaser caption for a cut Short.

## DaVinci Resolve (the user has it on his PC) - decision 9 Dec 2026
- MCP options checked: `samuelgursky/davinci-resolve-mcp` (MIT) needs Resolve **Studio** for external scripting;
  `flamexnreal/davinci-resolve-ai-bridge-mcp` (MIT) works with **Free 21.1+** via a Lua bridge, but is live-tested on
  macOS only (Windows unverified). Both run on the user's PC, so they only reach this cloud session through
  Remote Control (folder attach) - fragile, and they add nothing our engine cannot render.
- Decision: no MCP for now. If the user wants to hand-tune a long video, deliver a **DaVinci-ready package**:
  rendered card/cast scenes as separate clips + voice + music + SFX stems + an FCPXML/EDL timeline that places
  them and his footage (works in Free, any OS). He opens it, tweaks colour / cuts, exports.
- 9 Dec: the user HAS **Resolve Studio** -> live control is possible. Best path (no extra MCP): attach his PC folder
  via Remote Control, then run Python on his PC (`_host`) against Resolve's own scripting API
  (Preferences > General > External scripting using: Local). `samuelgursky/davinci-resolve-mcp` (MIT) is the
  ready-made version of the same API if he prefers Claude Desktop on the PC. Use it for LONG videos only: build the
  timeline from his footage on disk (no upload), apply one LUT/grade, render on his GPU. Reels stay in reelkit.
  Still to ask once when the first long video with footage starts: Windows or Mac.

## Voice in parts (user, 10 Dec)
Long videos are voiced in 3 parts, split at chapter boundaries (never mid-chapter): same voice, same model, same
`[confident, conversational]` prompt start, `generations_count: 1`. After download: loudness-match the parts
(ffmpeg loudnorm, same target), join with a 0.4 s gap; the chapter change (bg switch + whoosh) hides any tone change.
L1 "7 Days of Monk Mode" (~6,960 spoken chars, ~7,400 credits): P1 = hook + ch 1-2 (~2,600), P2 = ch 3-4 (~2,300),
P3 = ch 5 + 3 rules + end (~2,100). Check credits before each part (credit alarm in reel-studio SKILL.md).
