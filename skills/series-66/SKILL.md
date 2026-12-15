---
name: series-66
description: Use for the user's 66-day long-video series on YouTube (his real 90-min-a-day challenge, EP0-EP19) - writing an episode scenario from his daily log, the shot list he must film, building the episode (animation + his clips in glass windows + study/book cards) and keeping the story chain.
---

# 66-day series (long videos) - episode workflow

PIPELINE: every long / episode runs through `/studio` (`skills/reel-studio/scripts/studio.py`, rule 1.11): script -> footage -> voice + build -> package -> export, each engine gated.

Memory (read BEFORE writing anything): `skills/library/longs/66-days/story-bible.md` (facts, open loops, episode log) +
`skills/library/longs/66-days/plan.md` (20-episode schedule, themes, experiments, filming system, episode look).
NEW CHAT PER EPISODE (user 15 Dec, token saving; replaces the 11 Dec one-ongoing-chat rule): the chain lives in the story bible + plan,
not in the chat. Start each episode chat by reading only the story bible's last episode row + open loops.
Rules used: `skills/rules-core`, `rules-script`, `rules-voice`, `rules-captions`, `rules-animation`, `rules-footage`, `skills/longform-studio` (long-video engine).

## Each episode (production day = the day before upload)
RULE (user 13 Dec): topic = the BIGGEST REAL PROBLEM in his log for those days -> fix -> ONE new piece of MY SYSTEM
(`story-bible.md` table + growing card). Plan's theme table = reserve only. End on the next real problem.
1. He says "EP n done" (or sends his log). Read his Drive sheet / folder `66days` for those days (Drive connector).
2. Write the scenario in `skills/library/scenarios/longs/ep<n>/`: `scenario.md` (beats with time, voice line, visual, edit, loops),
   `script.md` (final voice text + Persian check under each block + source cards), `shots.md` (extra shots: on-screen s / film s / total, grouped by place).
   Only TRUE events from his log; each lesson carries ONE study or ONE verified book line; keep the episode theme + experiment.
3. Send him: the Persian summary + `shots.md` list (3-5 extra shots, ~10 min of filming).
4. Voice (Declan Sage, `[calm, reflective, conversational]`, speed 1.0, parts at chapter boundaries; credit alarm first).
5. Build 16:9 (2560x1440 final) = write `skills/reel-studio/episodes/ep<n>.yaml` for `epkit.py` (guide `references/epkit.md`,
   example `episodes/ep0.yaml`: Dee animation, glass windows, `DAY n / 66` meter, karaoke captions, source cards, calm score).
   Covers = `thumbs/ep<n>.yaml` for `thumbkit.py`. Never a new Python file per episode.
6. ONE contact sheet check (`epkit.py ... stills`) -> deliver with the full posting package (`skills/rules-core`) -> 4 Short cuts plan.
7. Append the episode row to the story bible (days, challenges, numbers, sources, loops opened / closed); mark it DONE in
   `skills/library/scenarios/README.md`; update `skills/library/requests.md` + `skills/library/README.md`; commit + push.

## Status
- EP0 (upload Sun 13 Dec 18:00): script + 19-shot list done (`skills/library/scenarios/longs/ep0/`), final `media/longs/ep0/ep0.mp4`. BEFORE every episode: `skills/studio/checklist.md`.
  He films the shots 11-12 Dec. Full voice (~6.2k credits) needs a paid ElevenLabs plan.
