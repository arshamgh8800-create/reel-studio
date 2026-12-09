# reel-studio

Source of truth for the user's Instagram/YouTube reel project (discipline / habit-building niche; UI-explainer reels with a pixel mascot since Dec 2026).
Reply to the user in Persian (Farsi), short and precise. All reel text and voiceover in English.

- **Video request log:** `skills/reel-studio/references/requests.md` - read it first; log every video the user asks
  for ("video N" = row N) and commit + push BEFORE working; keep its Status current.
- Reels / Shorts: read `skills/reel-studio/SKILL.md` (fixed rules inside) + the START HERE block of `skills/reel-studio/references/project.md`.
- Long YouTube videos: read `skills/longform-studio/SKILL.md` (same fixed rules + long-video rules).
- Save tokens: read only what the task needs (see "Token-saving workflow" in the skills).
- Engine code: `skills/reel-studio/scripts/`. New reels = ONE YAML file `skills/reel-studio/reels/<name>.yaml` built by `reelkit.py` (guide `references/reelkit.md`); engine `ui.py` + `cast.py`.
- BEFORE making any video: design the scenario with `skills/scenario-architect/SKILL.md` (hook, open loops, re-hooks,
  payoff; cut filler / cliches / boring beats) critic-check text + rendered video yourself; never ask the user to approve.
- Viral format library + the 4 fixed characters: `skills/reel-studio/references/formats.md`, `references/cast.md` (`scripts/cast.py`).
- Trending topics in the niche (top viral list): `skills/trend-scout/SKILL.md` (last run: `skills/reel-studio/references/trends-2026-12.md`).
- Instagram agent pack (13 skills, `/ig-reel`, `/ig-viral`, `/ig-caption`, `/ig-human`, `/ig-plan`...): `skills/instagram-agent/`
  (upstream MIT, see UPSTREAM.txt). At session start copy `skills/instagram-agent/voice.md` to `~/.claude/instagram/voice.md`.
  Our fixed rules (reel-studio SKILL.md) win over the pack where they differ.
- Humanizer (structural AI tells in captions / descriptions / scripts, upstream MIT): `skills/humanizer/` (`/humanizer`), run after ig-human.
- Marketing psychology (biases for titles / hooks / thumbnails + BRAIN LAB topics, upstream MIT): `skills/marketing-psychology/`.
- Style copying from a link: `skills/reel-style-cloner/SKILL.md`.
- Honest audience-eye critique of a rendered reel: `skills/reel-critic/SKILL.md`.
- Slash commands (via `.claude/skills/` links): `/reel-studio`, `/longform-studio`, `/reel-critic`, `/reel-style-cloner`, `/trend-scout`, `/scenario-architect`.

## Keep this repo up to date (the user asked for it - do not wait to be told)
Whenever a reel is finished, a decision or preference changes, a topic is done, or the engine is improved:
update `references/project.md` ("Made so far", plan table, preferences) and/or the scripts,
then commit with a short message and push to `main`.
