---
name: longform-studio
description: Use for the user's long YouTube videos (16:9, 2K, 6-12 min) on Voidmind_SRD - structure, engine, rendering, thumbnail and posting text for long videos. The current long series is the 66-day series (skills/series-66).
---

# Longform Studio: long YouTube videos (16:9, 2560x1440, 6-12 min)

PIPELINE: every long / episode runs through `/studio` (`skills/reel-studio/scripts/studio.py`, rule 1.11): script -> footage -> voice + build -> package -> export, each engine gated.

Rules: `skills/rules-core` (always), `rules-script`, `rules-voice`, `rules-captions`, `rules-animation` (CALM long style), `rules-footage`.
The running long series = the 66-day series -> `skills/series-66/SKILL.md` (episode workflow) + `skills/library/longs/66-days/`.
Other long ideas (old L1-L14, Monk Mode scenario ready) are in `skills/library/ideas.md`.

## Long-video rules (only here)
- **Resolution:** render 2560x1440, 30 fps (YouTube gives 2K uploads the better VP9 codec); samples may be 1920x1080. Footage >= 1080p.
- **Engine:** `skills/reel-studio/scripts/epkit.py` + one YAML per video in `skills/reel-studio/episodes/<name>.yaml` (guide
  `references/epkit.md`; ui.py + cast5.py, 1920x1080 frames -> 2560x1440 lanczos, 4 chunks in parallel, score + SFX + mix).
  Never copy a Python file per video; `retime.py` tightens the pace (rule 2.3). Covers: `thumbkit.py` + `thumbs/<name>.yaml`.
- **Structure:** hook + promise in the first 10 s, intro under 30 s, chapters of 1-3 min, each opens with a chapter change
  (background switch / chapter card); every chapter has its own loop chain inside the big loop; re-hook every 45-60 s;
  mini-recap + reason to keep watching before each new chapter; ending = strong line + question + channel card.
- **Pace:** calm style (see rules-animation): one visual per 4-8 s, slow motion only; alternate footage window -> card / chart -> cast moment.
- **Voice:** `speed: 1.0`, ~130-140 wpm, in parts at chapter boundaries (rules-voice). Cost check: ~890 credits per minute.
- **Before delivering:** contact sheet at ~1 frame / 4 s (ONE image), fix layout bugs; `reel-critic` only if the user asks.
- **Thumbnail:** 1280x720 from a 2560x1440 render, 3-4 big words, a cast character or one object, no payoff.
- **Posting text:** YouTube title (< 60 chars, no #Shorts), description (hook, chapters with timestamps, system, question,
  sources + footage credits, 3 hashtags), tags, settings (rules-core); plus an Instagram teaser caption for a cut Short.
- **Short cuts:** 4 per long (1 shock fact, 2 cast story, 3 'you' moment, 4 the system; never the big payoff), posted 16:00 / 21:00, linked with "Related video".
- **Optional tools:** Remotion plugin; vidIQ `youtube_video_idea`, `keyword_research`, `score_title`, `generate_video_chapters`, `score_thumbnail`.

## Samples made
- `media/longs/long1/` Monk Mode 16:9 sample (39.6 s; build script removed 14 Dec, in git history), full scenario `scenario_full.md` (now an idea).
- `media/longs/ep0/ep0.mp4` EP0 final (built with `scripts/ep0_full.py`, now also `episodes/ep0.yaml`). Lessons: `skills/studio/checklist.md`.
