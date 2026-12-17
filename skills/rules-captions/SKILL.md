---
name: rules-captions
description: On-screen caption / subtitle rules for Voidmind_SRD videos (karaoke style, position, size, numbers, silent-story text, Persian text, labels and cards). Use whenever captions or on-screen lines are rendered or changed.
---

# Chapter 4 - Captions   · index: `skills/RULEBOOK.md`

## 4.1 Default = KARAOKE (Shorts AND longs)
- `ui.CAPTION_MODE = "karaoke"`: a still phrase of 2-6 words (1-2 lines), Inter SemiBold, sentence case, no box / outline, soft shadow.
  Words at ~40 % opacity; the spoken word snaps to 100 % white + bold. Text never moves. No full stops. Numbers as digits.
- Position: Shorts top (~y 300 of 1920), clear of the right buttons and the bottom 300 px. Longs: 44-58 px at 1080p (x1.33 at 1440p), one band per video, never over the footage window or the meter.
- Other modes for special cases: `sentence`, `grow`.
- 66-day series AND every no-narrator story film (user 17 Dec, final): NO captions / subtitles at all, not even while a character speaks. Words on screen only as things in the scene (notebook, card, timer).
- CONTEXT LINE (user 17 Dec, from EP2 on): where the viewer may not get what Dee feels / thinks / what is happening, ONE short line top-centre
  (<= 8 words, present tense, e.g. "Day 3. The fight from last night won't stop."), hand-written font, white with soft shadow, fades in 0.3 s, 2.5-3.5 s on screen,
  never while someone speaks, never repeats what the picture already says, max ~1 per 30 s. It is NOT a subtitle (no spoken words).

## 4.2 SILENT STORY text
`ui.lit_words`: still line near the subject, words light up at 0.18-0.3 s/word; hold 0.35 s/word + 0.6 s (min 1.2 s). Enemy lines = glowing red (`plain: true` = old style).

## 4.3 Persian text (versions for friends only, never posted)
Vazirmatn (`assets/fonts`), RTL via `ui.font_for` / `ui.RTL`; reelkit `tr` map.

## 4.4 Labels and cards
Inter; key word in italic serif in the blue selection box. Source card = cream card, blue STUDY / BOOK label, author + year, one finding. Readable in 0.5 s on a phone.
