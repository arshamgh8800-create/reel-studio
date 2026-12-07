---
name: reel-studio
description: Use for the user's Instagram/YouTube discipline and habit-building reels - making the next pixel-art story reel with an ElevenLabs voice, writing captions/titles/tags, planning topics, or continuing the reel project from an earlier chat.
---

# Reel Studio: discipline & habit-building reels

This skill carries the full context of the reel project so a new chat can continue without re-explaining.
Talk to the user in Persian (Farsi), short and precise, no filler. All on-screen text and voiceover are in English.

Read `references/project.md` first: it holds the user's preferences, decisions, the 10-topic plan with dates,
voice settings, caption templates and what has been made so far.

## Current style (since 7 Dec 2026)
New reels use the **UI-explainer style**: `references/style-ui-explainer.md`, engine `scripts/ui.py`, copy
`scripts/reel3.py` as the template (LINES = (scene fn, 'dark'|'light' background, key words, sfx)). Voice prompt tag
`[confident, conversational]`, `[faster]` before the steps. Render: `seq 0 N | xargs -P4 -I{} python3 reelX.py scene {}`,
`python3 reelX.py audio`, concat, `mix.sh`. The pixel pipeline below is kept for reference.

Every new reel, check:
- End card = the real channel (`ui.channel_card()`, Voidmind_SRD / @voidmind_srd, `assets/profile.png`).
- Never end with "Follow for part N": end on a strong story line or a one-word-answer question (e.g. "Are you Mo, Dee, or Ob?").
- Captions: no full stops, numbers as digits, one sentence at a time.
- Cover: adapt `scripts/thumb.py` (9:16 + 3:4 grid check; never reveal the payoff on the cover).
- **ALWAYS deliver the posting text with the reel, unasked** (the user had to ask twice): Instagram caption + alt text,
  YouTube title + description + tags + settings, saved as `media/reelN/metadata.md` and pasted in the reply.
- Before delivering, run the `reel-critic` skill (`skills/reel-critic/SKILL.md`).

## The pipeline (what worked)

1. **Script**: second-person thriller story ("You..."), 16-18 short lines, about 60 s, ends with a very fast recap
   (5 items) and "Follow for part two." Hook line in the first 2 seconds.
2. **Voice** (ElevenLabs connector): `creative_generate_speech`, model `eleven_v4`, voice **Declan Sage**
   `kqVT88a5QfII1HNAEPTJ` (deep, American). **FIXED - the user wants this same narrator in every reel, always.
   Never switch, test or suggest another voice unless the user explicitly asks.** `generations_count: 1`, prompt starts with `[serious, low]`,
   one line per paragraph, `[faster]` before the recap. Costs about 845 credits per 60 s.
   Then call `creative_get_flow_run_status` once it finishes: the result has **word timestamps** (`words`) - use them
   for scene cuts (scene starts 0.12 s before its first word) and word-by-word captions. See `scripts/winter_timing.json`
   for the format and `winter.py` for how it is used.
3. **Getting the MP3 into the workspace**: the sandbox cannot reach elevenlabsusercontent.com, and the Claude desktop
   browser pane will not save downloads. Give the user the generation's `url` (valid ~2 h) and ask them to open it on
   the phone and upload the MP3 into the chat (this worked). If their computer is linked and they download it into
   ~/Downloads, stage it from there with `device_stage_files`.
4. **Picture**: `scripts/` holds the pixel engine. Logical layout 180x320; `fine.py` renders it on a 360x640 canvas
   (x3 to 1080x1920) with a crisp DejaVu Sans Mono Bold pixel font and EPX-smoothed sprites - the user asked for
   these smaller pixels; keep them. Copy `winter.py` as the template for a new reel: change `LINES` (voice line, draw
   function, HUD values), `SFX`, `RECAP`, and the timing JSON. Render scenes in parallel
   (`python3 winter.py scene N`), concat with ffmpeg, `python3 winter.py audio` for music+SFX.
5. **Mix**: `scripts/mix.sh` - voice +6 dB, music+SFX at 0.28 and sidechain-ducked under the voice (voice ~16 dB above
   the bed). The user explicitly wants the background quiet so the narrator is clear.
6. Deliver with SendUserFile; if the computer is linked, also `device_commit_files` to `C:\Users\arsha\Claude\reel\`.
7. Write Instagram + YouTube Shorts metadata (templates in `references/project.md`).

## Caption rules (user's corrections - must keep)
- No full stops (.) in on-screen captions; keep ? ! , and : where they help.
- Numbers the narrator says appear as digits (24, 5 AM, DAY 6, 10, 31ST, RULE 1, PART 2); "zero" in "no zero days" stays a word.
- One sentence at a time: a sentence ends, then the next appears; never join the end of one sentence to the start of the next.
- Motion: each sentence chunk slides up, the word being spoken is yellow and pops; max 3 words per chunk.
- Keep all text inside Instagram's safe area (main content y 30-245 of 320; captions at y 240).

## Visual language of the reels
Stats HUD at top (DAY / STREAK / WILL bar / clock), comic sound words with shake (BEEP BEEP, BZZT, CRACK),
black RULE cards, cream info cards, speech bubbles, slam-in titles, pixel dissolve cuts every 2-3 s, 8-bit chiptune
(tense minor section, bright major from the turning point), whoosh on every cut.

## Related skill
`reel-style-cloner`: when the user pastes a YouTube/Instagram link, watch it with vidIQ
(`vidiq_watch_shortform_content`, 10 credits) and copy only its editing/sound style.

## Limits to remember
- No image generator in the sandbox. The user liked an AI-illustrated sample (Nano Banana style); that needs Gemini
  sign-in (user must sign in themselves) or Claude Code on their PC. Claude never solves CAPTCHAs or types passwords.
- Sandbox has no internet and no package installs; the PC's Linux VM (device_bash) is also blocked from most hosts.
- Claude Code on the user's Windows PC (folder `C:\Users\arsha\Claude\reel`, has `CLAUDE.md` and `Story Reel Brief.md`)
  has internet and the Kokoro voice; use it for anything needing downloads.
