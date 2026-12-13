---
name: rules-captions
description: On-screen caption / subtitle rules for Voidmind_SRD videos (karaoke style, position, size, numbers, silent-story text, Persian text). Use whenever captions or on-screen lines are rendered or changed.
---

# Chapter 4 - Captions
> Contents: 4.1 Default = KARAOKE · 4.2 SILENT STORY text · 4.3 Persian text · 4.4 Labels and cards
> Index of all chapters: `skills/RULEBOOK.md`


## 4.1 Default = KARAOKE
_user 10 Dec: "from now on like this", ref instagram.com/reel/DfnkYAoBJgR - Shorts AND longs_
- `ui.CAPTION_MODE = "karaoke"` (`ui.karaoke()`): a short phrase of 2-6 words (1-2 lines) sits STILL; clean Inter SemiBold,
  sentence case, no box, no outline, soft shadow only.
- All words ~40% opacity; the word being spoken snaps to 100% white + bold. Text never moves (calm rule).
- One phrase / sentence at a time. No full stops. Numbers as digits ("forty eight" -> 48; "zero" stays a word).
- Position: Shorts top area (~y 300 of 1920). Long videos: same look, size ~44-58 px at 1080p / scaled x1.33 at 1440p,
  placed where it never covers the glass footage window or the meter (top or bottom band, keep it consistent per video).
- Everything inside the safe area (Shorts: keep clear of the right-side buttons and the bottom 300 px).
- Older modes kept for special cases: `sentence` (whole sentence fades in), `grow` (word-by-word with key word in the blue box).

## 4.2 SILENT STORY text
- Same look via `ui.lit_words`: the line sits still near the subject, words start dim and light up one by one at reading
  pace (0.18-0.3 s/word). Hold: 0.35 s per word + 0.6 s, min 1.2 s.
- The enemy / Lu lines: glowing RED with the old glow style. `plain: true` on a text item = old style.

## 4.3 Persian text
_versions for friends, never for posting_
- Vazirmatn font in `skills/reel-studio/assets/fonts`, RTL via `ui.font_for` / `ui.RTL`; spec `tr` map in reelkit.

## 4.4 Labels and cards
_not captions, but text on screen_
- Pills / cards: Inter; key word in italic serif inside the blue selection box (UI-explainer look).
- Source cards: cream card, blue label STUDY / BOOK, author + year, one short finding.
- Must be readable in 0.5 s at phone size.
