---
name: reel-style-cloner
description: Use when the user shares a YouTube or Instagram (or TikTok) video link and wants a new reel made in the same editing, pacing, caption and sound style, without copying its content.
---

# Reel style cloner

The user runs an Instagram/YouTube page about discipline and habit building and makes pixel-art story reels
(1080x1920, 30 fps, 45-60 s). When they paste a video link, copy HOW the video is edited and sounds, never WHAT it shows.

## 1. Watch the video
- Short-form (Instagram Reel, TikTok, YouTube Short): `vidiq_watch_shortform_content` with the full URL (10 credits).
- Long YouTube video: `vidiq_video_watch` (25 credits). Tell the user the cost first if more than one video.
- Both are jobs: poll `vidiq_job_poll` with the `mcpJobId` until completed.
- Use this `prompt`: "Break down this video's EDITING STYLE only, not its topic. With timestamps: (1) hook in the first
  3 seconds; (2) average shot length and every cut/transition type; (3) camera motion; (4) on-screen text style,
  position and animation, how sentences are split; (5) recurring graphic elements; (6) voice gender, pitch, pace, tone,
  pauses; (7) music genre, tempo, energy changes, drop-outs; (8) sound effects and where they hit; (9) music level under
  the voice; (10) structure: hook, build, twist, payoff, recap, CTA, loop."
- Private/deleted links fail: ask for another link or an uploaded screen recording.

## 2. Style card
Summarise in a few lines: hook formula, scene length + transitions, caption rules, graphic elements, voice direction
(TTS tags and pace), music tempo/mood per section, SFX list, mix levels, structure template with timestamps.

## 3. Build
Topic from the user or `skills/reel-studio/references/project.md`. Then follow the `reel-studio` pipeline
(ElevenLabs voice with word timestamps, fine pixel engine, ducked mix), applying the style card.

## Never
Copy the sample's footage, characters, logos, brand names, exact script lines or music track.
