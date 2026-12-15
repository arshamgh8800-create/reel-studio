---
name: library
description: The project's memory and filing system (Voidmind_SRD). Use at the START of every new chat and whenever something must be saved or found - status, request log, ideas, topics, scenarios of every video, the 66-day story, posting texts, old history. Says exactly where each kind of thing lives so nothing gets lost between chats.
---

# Library = the memory of the project (read this first in every new chat)

## New chat in 3 steps (nothing else needed)
1. `sed -n '/## STATUS/,/## Where/p' skills/library/README.md` -> where we are.
2. `tail -15 skills/library/requests.md` -> what he asked last.
3. Open ONLY the skill of today's task (table in `CLAUDE.md`). 66-day series: also `longs/66-days/story-bible.md`.

## Filing table - every kind of thing has ONE place
| thing | place (inside `skills/library/` unless a full path is given) |
|---|---|
| current status (what is done / next / pending posts / credits) | `README.md` -> STATUS |
| every request he makes (video or not), numbered videos | `requests.md` |
| idea not made yet (Short or long) | `ideas.md` |
| THE VIDEO LIST: every video, number, YouTube date, ready-by, status (the ONE list, edit directly) | `video-list.md` |
| topic plans, dated roadmap, trend research | `topics/` (`topic-plan.md`, `roadmap.md`, `trends-YYYY-MM.md`) |
| list of Shorts made + details | `shorts/made.md` |
| 66-day series: plan / story bible (facts, loops, episode log) | `longs/66-days/plan.md`, `longs/66-days/story-bible.md` |
| SCENARIO of a Short (in progress or done) | `scenarios/shorts/<name>.md` |
| SCENARIO of a long / episode: beats, final voice script, shots to film | `scenarios/longs/<name>/scenario.md`, `script.md`, `shots.md` |
| index of all scenarios + their status | `scenarios/README.md` |
| scenario template | `scenarios/TEMPLATE.md` |
| reelkit spec of a Short | `skills/reel-studio/reels/<name>.yaml` |
| pipeline manifest of a video (paths, clips, build / cover commands) | `projects/<name>.json` (`/studio`) |
| gate reports (script, footage, video, cover, metadata) | `qa/` (`qa/<video>.json`, `qa/{script,footage,thumbs,meta}/`) |
| finished video files (mp4, cover, voice, words json) + posting text | `media/shorts/<name>/`, `media/longs/<name>/` (`metadata.md`) |
| roadmap pages (HTML) | `media/plans/roadmap/` |
| a hook / setup / loop / body beat / re-hook / twist / payoff / ending idea (ours or seen elsewhere) | INBOX of the matching file in `skills/rules-script/references/parts/` (index `parts/README.md`) |
| a RULE (how to make things) | the ONE matching numbered section in `skills/rules-*` (index + change log: `skills/RULEBOOK.md`) |
| a long / episode as a video spec (scenes, clips, cards) + its cover candidates | `skills/reel-studio/episodes/<name>.yaml`, `skills/reel-studio/thumbs/<name>.yaml` |
| engine code, assets, fonts, cast sheets | `skills/reel-studio/scripts/`, `skills/reel-studio/assets/` |
| old memory files (full history) | `archive/` (read only when something is missing) |
| his feedback on a finished video, split by area (edit, motion, sound, voice, captions, script, footage, publish) | `archive/videos/<name>/feedback/0n-<area>.md` (index `archive/videos/README.md`) - NEVER read unless he asks |
| his raw footage | Google Drive `66days` (never in the repo) |
| anything about the website (plans, decisions, offers, pages, tech) | `skills/website-studio/` (its own filing table) |

Names: `<name>` = short lowercase id (`wolf10`, `vs9`, `ep0`, `ep1`...), the same in scenarios, reels and media.

## Save rule (end of every task, without being asked)
Update STATUS in `README.md` + the request row + the file of the thing you made -> commit + push to `main`
(and the working branch). Before the chat gets long, make sure the decisions of this chat are already in these files.
