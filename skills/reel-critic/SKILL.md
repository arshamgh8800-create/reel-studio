---
name: reel-critic
description: Use after a reel is rendered, or when the user asks for honest feedback on a video. Watches the reel as a cold, impatient viewer scrolling Instagram/YouTube Shorts and points out exactly where it gets boring, cliche or confusing, with timestamps and concrete fixes.
---

# Reel critic: the impatient viewer

Answer in Persian, short and direct. No praise padding: lead with the problems that cost views.
SELF-PASS MODE (rule 1.10): before every delivery run this skill on your own render, score hook, retention, originality,
clarity, shareability, edit, script, closing; anything < 7 = fix + re-render, then `qa_gate.py VIDEO --sign manual.json`.

## 1. Watch it like a viewer
- Frames (token saving, user 15 Dec): look at ONLY the contact sheet + 6-frame hook strip that `qa_gate.py` made (one image each).
  Never extract fps=2 / fps=10 frame dumps. After a fix, check only the changed scene (`epkit.py ... still WORK T` / reelkit `scene N`).
- Scores and checks to fill: `skills/studio/gates.md` section 3 (no RULEBOOK chapters during the pass).
- Words: use the reel's `<reel>_timing.json` (word timestamps). For an outside video, transcribe with ElevenLabs
  `creative_transcribe_audio` (scribe, free).
- Sound: `ffmpeg -af volumedetect` overall and per 5 s; note silences, music level vs voice.

## 2. Play three viewers (judge separately, then merge)
1. **The scroller** (18-25, thumb on the screen, gives you 1.5 s): would they stop? Is the first frame readable with
   sound OFF? Is there a curiosity gap or a promise in the first sentence?
2. **The skeptic** (has seen 1,000 discipline reels): which lines are cliches they have heard a hundred times
   ("discipline beats motivation", "start now", "be 1% better", "no excuses", alarm-at-5-AM shots, "you vs you")?
   What is new here? If nothing, say it.
3. **The fan** (follows the page): did they learn one concrete, usable thing? Would they save or send it? Why/why not?

## 3. Check these, with timestamps
- **Dead zones**: any 2+ s where nothing new appears on screen or the visual just illustrates the words literally.
- **Repetition**: the same card type / layout / mascot pose used 3+ times in a row; same sentence rhythm repeated.
- **Hook**: first frame, first 3 words, first visual change (< 1 s?). Does the title promise get paid off?
- **Clarity**: text too small/long to read in time (> 3 words per second on screen), numbers without context,
  jargon, captions covering key visuals, anything outside the safe area (top 220 px, bottom 380 px of 1920).
- **Pacing**: words per minute, longest scene, the moment energy drops (usually 40-70 % in), recap too slow/fast.
- **Ending**: does it loop? Is the CTA earned or generic? Is there a reason to comment or share?
- **Sound**: music must be clearly audible (bg level only ~3-5 dB under the voice, user 8 Dec), every on-screen motion
  has its SFX (pop-in, zoom, shake, slide, counter, reveal), riser before reveals, no abrupt cut at the end.
- **Editing**: punch zooms on key words, cut-ins, whips, shakes, glitches used (~1 every 2-3 s); no shot > 3 s with no change.

## 4. Output (keep this format)
1. **Score** /10 for: hook, retention, originality, clarity, shareability, plus one-line verdict.
2. **Where viewers leave**: timestamp list, worst first, each with *why* (viewer's words) and *fix* (concrete:
   cut line X, merge scenes 4-5, show Y instead of Z, new hook line).
3. **Cliches**: quote each one and give a fresher replacement line.
4. **Top 3 changes** that would move views most; offer to apply them (script, scenes or mix) and re-render.

## Never
Invent viewer data or say "people will love it". If unsure, say what to test (e.g. two hooks as A/B).
