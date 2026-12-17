# reel-studio (Voidmind_SRD: Instagram / YouTube / TikTok, discipline + habit niche, faceless animation)

Reply to the user in Persian, short and precise. All video text and voice in English.
ARCHIVE `_archive/` (user 17 Dec, to save tokens): NEVER read, search or load anything in it unless HE asks (by name, or "بایگانی").
Search with `grep -r ... skills/`, not the repo root. To bring a skill back: `git mv` it to `skills/` and restore its link in `.claude/skills/`.
RULES = ONE BOOK: `skills/RULEBOOK.md` (chapters 1-6, numbered sections, which chapter for which task, change log).
EVERY VIDEO RUNS THROUGH `/studio` (rule 1.11): script -> footage -> voice + build -> package -> export, each engine gated.
SCRIPT + HOOK: strict gate rule 2.2 (`script_gate.py`, Shorts + longs) BEFORE any voice credit; hook blocks ElevenLabs without PASS.
BEFORE DELIVERING ANY VIDEO: quality gate rule 1.10 (`skills/reel-studio/scripts/qa_gate.py` -> critic -> sign); a hook blocks sending without PASS.
THUMBNAILS: strict gate rule 5.7 (`thumb_gate.py`, >= 6 candidates -> 3 finalists for a long, critic >= 8, sign); hook-enforced.
TITLES / DESCRIPTION / TAGS / CAPTIONS: strict gate rule 2.6 (`meta_gate.py` -> critic >= 8 -> sign); the video gate requires it.
Session start (new chat): read `skills/library/SKILL.md` (3 steps + filing table: where every kind of thing is stored), then ONLY the skill(s) the task needs.

## Repo map
| folder | what is in it |
|---|---|
| `skills/library/` | MEMORY: status, request log, ideas, topic plans, 66-day plan + story bible, EVERY scenario (`scenarios/`), history (`archive/`) |
| `media/shorts/<name>/`, `media/longs/<name>/`, `media/plans/` | finished videos: mp4, cover, voice, posting text (`metadata.md`) |
| `skills/rules-*` | HOW we make it (rules, one skill per topic) |
| `skills/reel-studio/` | Shorts workflow + the engine (`scripts/`, `reels/`, `assets/`) |
| `skills/longform-studio/`, `skills/series-66/` | long videos / the 66-day series workflow |

## Skills (slash commands via `.claude/skills/`)
| need | skill |
|---|---|
| project memory + where to store anything (new chat starts here) | `/library` |
| base rules for everything (talk, request log, delivery package, monetization, repo, tokens, user profile) | `/rules-core` - read every session |
| script, scenario, hooks, length, sources, endings, captions/titles text, humanizer | `/rules-script` |
| narrator voice, credits, timings, music, SFX, mix | `/rules-voice` |
| on-screen captions / subtitles | `/rules-captions` |
| look, cast, scenes, editing, cover | `/rules-animation` |
| make ANY video: the 5-engine pipeline + its gates (start here) | `/studio` |
| make a Short | `/reel-studio` |
| HIS OWN story -> long video (breakdown, hook, loops, parts, build) | `/story-to-long` |
| make a long video | `/longform-studio` |
| 66-day series episode (scenario chat, shots, build) | `/series-66` |
| scenario design (attention psychology) | `/scenario-architect` |
| honest critique of a render | `/reel-critic` |
| trending topics | `/trend-scout` |
| copy a style from a link | `/reel-style-cloner` |
| Instagram pack (`/ig-reel`, `/ig-caption`, `/ig-human`), upstream MIT | `skills/instagram-agent/` (copy `voice.md` to `~/.claude/instagram/voice.md` at session start; our rules win) |
| AI-tell cleanup (upstream MIT) | `/humanizer` |

## Keep the repo up to date (user asked - do not wait to be told)
After any finished video, changed decision or engine change: update `skills/library/README.md` STATUS, `skills/library/requests.md`
and the rule skill that changed; commit (short message) + push to `main`. New rule from the user -> put it in the ONE
matching numbered section of a `skills/rules-*` file (not in several places) + one row in the RULEBOOK change log.
