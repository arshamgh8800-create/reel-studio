# RULEBOOK - Voidmind_SRD (the book of rules)
User 13 Dec: the rules are ONE book with chapters and numbered sections. Every rule lives in exactly ONE section.
Cite rules by number ("rule 2.5"). New rule from the user -> the matching section (or a new numbered section at the
end of the matching chapter) + a line in the change log below. Never the same rule in two places.

## Chapters and sections

### Chapter 1 - Core (applies to everything)  (`skills/rules-core/SKILL.md`, `/rules-core`)
- 1.1 Talking to the user
- 1.2 Content
- 1.3 Request log
- 1.4 Delivery package
- 1.5 Publish times
- 1.6 YouTube monetization safety
- 1.7 Repo + git
- 1.8 Token saving
- 1.9 The user
- 1.10 Quality gate before ANY delivery (qa_gate.py + critic + sign; hook-enforced)
- 1.11 The studio pipeline: 5 engines in order (script, footage, voice + build, package, export) - `/studio`

### Chapter 2 - Script & text  (`skills/rules-script/SKILL.md`, `/rules-script`)
- 2.1 Topic source pipeline
- 2.2 Scenario
- 2.3 Length & pace of the text
- 2.4 Writing the lines
- 2.5 Endings
- 2.6 Posting text

### Chapter 3 - Voice & sound  (`skills/rules-voice/SKILL.md`, `/rules-voice`)
- 3.1 Narrator
- 3.2 Voice file + word timings
- 3.3 Pace
- 3.4 Mix
- 3.5 SFX
- 3.6 Music

### Chapter 4 - Captions  (`skills/rules-captions/SKILL.md`, `/rules-captions`)
- 4.1 Default = KARAOKE
- 4.2 SILENT STORY text
- 4.3 Persian text
- 4.4 Labels and cards

### Chapter 5 - Animation, look & editing  (`skills/rules-animation/SKILL.md`, `/rules-animation`)
- 5.1 Look
- 5.2 The cast = 4 fixed characters, TWO looks only
- 5.3 Places
- 5.4 Clarity of the problem object
- 5.5 Editing - Shorts
- 5.6 Editing - long videos
- 5.7 Cover / thumbnail
- 5.8 Check before delivering

### Chapter 6 - Real footage  (`skills/rules-footage/SKILL.md`, `/rules-footage`)
- 6.1 How he films
- 6.2 Files
- 6.3 How his clips are edited in
- 6.4 Real clips in SHORTS too
- 6.5 Stock footage / AI clips
- 6.6 DaVinci Resolve

## Appendices (reference files, read only the one needed)
- A1 Video parts library (hook, setup, open loop, body, re-hook, twist, payoff, ending): `skills/rules-script/references/parts/` (index `parts/README.md`)
- A2 Formats: `skills/rules-script/references/formats.md`
- A3 Value strategy (5 checks): `skills/rules-script/references/value-strategy.md`
- A4 Comment playbook: `skills/rules-script/references/comment-playbook.md`
- A5 Cast sheet / brand style: `skills/rules-animation/references/cast.md`, `brand-style.md`, `style-ui-explainer.md`
- A6 Niche analysis + benchmarks (targets per metric): `skills/library/topics/niche-analysis-2026-12.md`

## Which chapters for which task
| task | read |
|---|---|
| any task | Ch 1 |
| write a scenario / script / posting text | Ch 2 + A1 + A3 |
| make a Short (full build) | Ch 1, 2, 3, 4, 5 (+ 6 if a real clip) -> workflow `/reel-studio` |
| make a long / 66-day episode | Ch 1, 2, 3, 4, 5, 6 -> workflow `/series-66` or `/longform-studio` |
| filming list for him / check his clips | Ch 6 |
| voice only / mix | Ch 3 |
| captions only | Ch 4 |
| cover / thumbnail / look | Ch 5 |

## Change log (newest first)
| date | rule | change |
|---|---|---|
| 15 Dec | 2.6 | YT description: always 5 hashtags = #shorts #selfimprovement #discipline + 2 per video |
| 15 Dec | 2.3 | Silent story clarity checklist (9 points) from all #16 mistakes; lessons file archive/videos/short16 |
| 15 Dec | 3.1 | Silent story: Dee heard too (voice Lip, white cloud); clarity rules from ref deep pass |
| 15 Dec | 3.1 + 5.1 | Glow: no cap; its lines voiced (Grav) + black cloud red text; laughs/sighs on screen are heard |
| 15 Dec | 5.1 + 3.5 + 3.6 | STORY LOOK engine glow.py (paper, hand lines, the Glow = smoky dark Dee), real foley SFX + ElevenLabs Music with a timed arc (EP0 synth loop rejected) |
| 15 Dec | 3.1 | No-narrator TEST on Shorts #16, #18, #19 (cuts keep voice); longs keep narrator with ~30% fewer words + wordless stretches; verdict by data |
| 13 Dec | series-66 | Promise = build a SYSTEM in 66 days: 90 min core + one piece per real problem; episode topic = biggest real problem; theme table = reserve; EP0 CH6 end changed |
| 13 Dec | 1.4 | Posting text for IG + YouTube + TikTok written in the chat reply itself, not only in metadata.md |
| 13 Dec | 2.3 | Shorts 45-55 s (~50 s, ~135 words) instead of >= 65 s |
| 13 Dec | 2.1 | Own creativity + his real life for topics and scripts (Shorts + longs); trends only a demand check; cliche ban list |
| 13 Dec | 1.5 | New weekly grid (5 Shorts + 2 longs); longs Sun 18:00 + Thu 22:00 kept, with the data why |
| 13 Dec | 1.4 | Longs: playlist, end screen, chapters |
| 13 Dec | 1.9 | Voice budget: Creator plan before EP1 |
| 13 Dec | 2.2 | Grid = BRAIN LAB / VERSUS / RACE + EPISODE CUT; topics = pool by his week; cold open = strongest moment |
| 13 Dec | 5.7 | A/B test 2-3 thumbnails / titles per long |
| 13 Dec | 2.1 | Real week first: ideas from his real friction, then study + tool; no generic lists |
| 13 Dec | 2.2 | Re-hook at second 5 (Shorts) |
| 13 Dec | 2.4 | Hard days + misses are published honestly |
| 13 Dec | 2.5 | End card max ~1 s; subscribe reason = the series (DAY n/66 + episode link in pinned comment) |
| 13 Dec | 5.5 | Series identity on every Short: DAY n/66 meter |
| 13 Dec | 2.2 + A1 | Video parts library (8 part files) |
| 14 Dec | 6.3 | Clip grades NIGHT / DAY presets (strong clean + colour fix); faceless re-check after grading |
| 14 Dec | 5.6 | Long-video critic rules: no still > 4 s, real clips in hook, big source cards, no black first frame, 15 s end-screen hold |
| 14 Dec | 3.4 | Longs: BGVOL 1.8 + pop SFX on every pop-in |
| 14 Dec | 1.10 | Quality gate: qa_gate.py auto checks + reel-critic self-pass (all >= 7) + sign; hook blocks sending a video without PASS |
| 14 Dec | 5.7 | Strict thumbnail gate: >= 6 candidates, thumb_gate.py hard checks + feed mock, critic scores >= 8, sign; hook blocks non-PASS thumbnails |
| 14 Dec | 2.6 | Strict metadata gate: meta_gate.py (titles >= 8 candidates -> 3 finals, description, tags, captions) + critic >= 8 + sign; video gate requires it |
| 14 Dec | 2.2 | Strict script + hook gate (Shorts + longs): script_gate.py + critic >= 8 + sign; hook blocks ElevenLabs speech without PASS |
| 14 Dec | 1.10 / 5.7 / 2.6 | All 4 gates also for Shorts (9:16 cover in IG 3:4 crop, 1 finalist; >= 5 titles -> 1); order script -> video -> cover -> metadata |
| 14 Dec | 1.11 | Studio pipeline: studio.py + footage_engine.py + meta_engine.py; 5 engines in order, each blocked until the gate before is PASS |
| 14 Dec | 6.3 | Footage engine + gate: footage_engine.py (face / length / blur / exposure checks, raw-vs-graded sheet, critic >= 8, sign) |
| 14 Dec | 3.4 / 3.5 | SFX on their own un-ducked track; every edit: music + transition sound on every cut + SFX on every pop-in + impact / riser / logo chime |
| 14 Dec | 5.6 | End screen = empty page + channel logo centred only; a video we talk about = his real footage of it, never a placeholder tile |
| 14 Dec | 3.4 | Longs music BGVOL 1.8 -> 3.2 (+5 dB), user: "background music too quiet" |
| 14 Dec | 2.3 / 5.6 | Pace: pauses <= 0.4 s + 1.08x via retime.py; shots 2-4 s, something new every 3-4 s; checklist of EP0 mistakes = skills/studio/checklist.md |
| 14 Dec | - | Cleanup: old per-reel scripts, pixel engine, sample media, old skill copies removed (git history keeps them) |
| 14 Dec | 2.6 | YouTube description: exactly 5 hashtags = core 3 (#discipline #selfimprovement #habits, every video, first) + 2 per video; meta_gate enforces |
| 15 Dec | 1.8 / 1.10 / 5.7 / 6.3 | Token saving: longs = episodes/<name>.yaml + epkit.py, covers = thumbs/<name>.yaml + thumbkit.py (never copy a Python file); critic = ONE gate sheet + hook strip, yes/no lines in skills/studio/gates.md; new chat per 66-day episode |
