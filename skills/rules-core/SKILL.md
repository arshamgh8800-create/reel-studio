---
name: rules-core
description: Base rules for EVERY task on Voidmind_SRD (Shorts, long videos, plans, captions) - how to talk to the user, request log, delivery package, posting-text format, monetization safety, privacy, repo + git, token saving, user profile. Read first in every session.
---

# Chapter 1 - Core (applies to everything)
> Contents: 1.1 Talking to the user · 1.2 Content · 1.3 Request log · 1.4 Delivery package · 1.5 Publish times · 1.6 YouTube monetization safety · 1.7 Repo + git · 1.8 Token saving · 1.9 The user · 1.10 Quality gate before ANY delivery · 1.11 The studio pipeline
> Index of all chapters: `skills/RULEBOOK.md`


## 1.1 Talking to the user
- Persian, short, precise, no filler. Do every step yourself; if he must act, give exactly ONE action.
- Never ask him to approve a scenario (8 Dec): decide, critic-check, fix, deliver.
- NEVER START A TASK HE DID NOT ORDER (user angry, 12 Dec: video 13 was built without his order). "Yes" to a plan / list / roadmap
  is NOT an order to build. Propose -> STOP -> wait for an explicit order ("بساز", "ویدیو N رو بساز"). Saving his own decisions is fine.
- Publish order = HIS order (what he says he posts when). Don't reshuffle it; the roadmap follows him.
- YOUTUBE IS THE SOURCE OF TRUTH (user 13 Dec): "posted", dates and the plan follow ONLY what is on the YouTube channel (check: public feed https://www.youtube.com/feeds/videos.xml?channel_id=UCBiwxd1gJMdf588Mc2YOggg). Instagram dates don't count. Videos 1-4 were IG-only, so they are not in the posted list.
- READY 2 DAYS EARLY (user 13 Dec): every video is finished 2 days before its publish date, so he uploads + schedules it to auto-publish. The "ready by" column is in `skills/library/video-list.md`. At the start of each chat tell him which video is due; still build ONLY on his order.
- THE VIDEO LIST = `skills/library/video-list.md` (user 13 Dec: one note, no Excel, "don't mix things up"). It is THE list of every video (number, title, YouTube date, ready-by, status). Edit it directly on every change (made / scheduled / posted / moved) and push; read it before saying what is next. `topics/roadmap.md` is only the old idea calendar: if they differ, video-list.md wins.
- Plans / roadmaps for him = Persian (`skills/reel-studio/scripts/roadmap_fa.py`).

## 1.2 Content
- All video content in English (script, voice, on-screen text). Audience = US English: Istanbul = New York + 8 h (+7 h after 14 Mar 2027).
- Niche: discipline, focus, habit building; lust / NoFap topics allowed (non-graphic).
- NEVER put prices, balances, account numbers or money on screen (also trading stories).
- Real facts only, with the original source named (study author + year, or book). No invented studies, no fake experts.

## 1.3 Request log
_user, 8 Dec_
- Session start: read `skills/library/requests.md` + the STATUS block of `skills/library/README.md`.
- When he asks for a video ("video 11", "next video", "EP 2"...): add / update its row in `skills/library/requests.md`,
  commit + push BEFORE working; keep Status current (requested -> scenario -> voiced -> rendered -> DONE -> POSTED).

## 1.4 Delivery package
_ALWAYS, unasked, in the SAME reply as the video - user angry 10 Dec when text was missing_
video (SendUserFile) + cover + publish time + full posting text for ALL 3 platforms WRITTEN IN THE CHAT MESSAGE ITSELF
(not only as a file - user 13 Dec, video 14), also saved as `media/<kind>/<name>/metadata.md`:
- Instagram caption: hook line, 3-line story, numbered system, one-word-answer question, "Save this for...", exactly 5 hashtags. First 125 chars carry the hook. + alt text + pinned first comment.
- YouTube: title (Shorts < 70 chars + `#Shorts`; longs < 60 chars, no #Shorts), description (source named; longs: chapters with timestamps;
  ALWAYS end with exactly 5 hashtags on the last line: core 3 `#discipline #selfimprovement #habits` first on EVERY video, then 2 for the video; Shorts: one = #shorts - user 14 Dec, rule 2.6), tags, settings: People & Blogs, not made for kids, Altered or synthetic content: **Yes**.
- TikTok caption (Personal account; Creator Rewards not available in Turkey -> reach + funnel only).
- Longs extra (user 13 Dec): playlist "66 Days" (in order), end screen -> next / latest episode, chapters in the description.
- Text checks before delivering: `skills/rules-script/SKILL.md` (humanizer steps).

## 1.5 Publish times
_Istanbul_
Shorts 03:00 (= 7 PM New York). Longs Sun 18:00 (= 10 AM NY) + Thu 22:00 (= 2 PM NY).
- Why (research 13 Dec): Sunday = best day for long videos in Buffer (1.8M videos, best slot Sun 10 AM) and vidIQ (40M US uploads);
  2-4 PM ET = vidIQ's default US window, Wed-Fri afternoons strongest (SocialPilot). Sun + Thu keeps episodes even (3-4 days each).
  YouTube: publish time barely affects long-term results -> after ~4 weeks check Studio "When your viewers are on YouTube" and post 1-2 h before the peak.
- WEEKLY GRID (user 13 Dec): Mon EPISODE CUT · Tue BRAIN LAB · Wed VERSUS · Thu LONG · Fri EPISODE CUT · Sat MINDSET RACE · Sun LONG
  (5 Shorts + 2 longs; Shorts ~70 % of uploads instead of ~80 %). The dated list: `skills/library/video-list.md`.

## 1.6 YouTube monetization safety
_YPP "inauthentic content", research 9 Dec_
AI voice / animation / faceless are allowed. Demonetized = generic, repetitive, templated, mass-produced.
So: every video = NEW story + new visual idea; never the same format twice in a row (he posts ~2 videos a day);
no re-skinned scripts; no reused clips of other creators; only our own synthesized music or licensed tracks;
never copy a competitor's script (take only topic + format + angle, see rules-script source pipeline).

## 1.7 Repo + git
- Map of the repo: `CLAUDE.md`. Content library (memory): `skills/library/` - its SKILL.md says where every kind of thing is stored.
  Finished files: `media/shorts/<name>/`, `media/longs/<name>/`. Engine: `skills/reel-studio/scripts/`.
- EVERY scenario (in progress or done) lives in `skills/library/scenarios/` forever: Shorts = `shorts/<name>.md`, longs = `longs/<name>/` (scenario.md, script.md, shots.md); index + status in `skills/library/scenarios/README.md`. `media/` holds only rendered files + `metadata.md`.
- Where does a new thing go? -> the filing table in `skills/library/SKILL.md`.
- After any finished video / changed decision / engine change: update `skills/library/README.md` (+ `skills/library/requests.md`),
  commit (short message) and push to `main` without asking. Never commit raw footage.

## 1.8 Token saving
_user asked_
- ONE chat per video / task, also ONE new chat per 66-day episode (user 15 Dec); memory = `skills/library/longs/66-days/story-bible.md`.
- Longs / episodes = one YAML (`episodes/<name>.yaml`, `epkit.py`) + covers YAML (`thumbs/<name>.yaml`); never copy a Python file.
- Critic passes: only `skills/studio/gates.md` (the gate's section) + the ONE sheet the gate made.
- Read only the skill(s) the task needs + the STATUS block; use `grep` / `sed -n`, never whole big files.
- Check stills with ONE small contact sheet; re-render only fixed scenes. Never repeat a paid generation.
- Short answers: result + one line of what changed + the posting text.

## 1.9 The user
- Persian speaker in Eskisehir, Turkey; faceless creator; also a forex trader.
- PC note (12 Dec): his main PC browser shows YouTube's "can't create account (previous account problems)" page because a problem Google
  account sits in its cookies; YouTube works in his OTHER browser - use that one. Never create new channels / accounts (circumvention risk). Edits a bit himself (CapCut, DaVinci Resolve Studio on a Windows PC "arsham", user folder C:\Users\arsha).
- Channels: Instagram @voidmind_srd, YouTube Voidmind_SRD, TikTok @voidmind_srd. Profile picture `skills/reel-studio/assets/profile.png`.
- Wants the fastest route to the goal; frustrated by manual steps.
- Connected tools: ElevenLabs (voice, transcription), vidIQ (outliers, trends, watch videos), Google Drive (folder `66days`), Figma, HyperFrames, PostFast (needs paid plan).
- ElevenLabs: STARTER since 12 Dec (30,290 credits / month). New grid needs ~60k / month (longs ~50k + 3 original Shorts a week ~7k;
  episode cuts reuse the long's voice) -> CREATOR plan (100k) before EP1, or longs ~5 min.
- Tool verdicts already checked: `skills/reel-studio/references/external-tools.md` (never re-vet what is listed).

## 1.10 Quality gate before ANY delivery
_user 14 Dec: "I should never have to tell you check the hook / body / closing again" - blocked by a hook_
No video (Short, long, episode, re-cut) reaches the user before this gate says PASS for the EXACT file sent:
0. ORDER OF THE 4 GATES (Shorts AND longs, all hook-enforced): SCRIPT + HOOK (2.2, before voice) -> VIDEO (this rule)
   -> THUMBNAIL / COVER (5.7) -> TITLES + DESCRIPTION + TAGS + CAPTIONS (2.6). The video gate needs the script and
   metadata PASS; no gate is skipped for "small" videos.
1. AUTO: `python3 skills/reel-studio/scripts/qa_gate.py VIDEO --kind short|long --words words.json --script script.md --meta metadata.md`
   checks resolution, length, black first frame, dead zones (still > 2.5 s Shorts / > 4 s longs), loudness, silent gaps,
   end-screen hold (longs), caption tokens, banned topics + cliches (2.1), money (1.2), open loop in the hook,
   hookscore, posting text for all 3 platforms + chapters (1.4). Makes a timestamped contact sheet + hook frames.
2. CRITIC: run `/reel-critic` as a cold viewer on that sheet + hook frames + sound, AND answer the yes/no lines in
   `skills/studio/gates.md` section 3 (hook, body, re-hooks, open loops paid off, closing, edit, parts-library ids, one new technique);
   open a RULEBOOK section only for a line that fails (grep its number). Every score (hook, retention,
   originality, clarity, shareability, edit, script, closing) >= 7 - else FIX and re-render, never deliver "as is".
3. SIGN: `qa_gate.py VIDEO --sign manual.json` -> PASS report in `skills/library/qa/`. Re-encode = new sha = run again.
`.claude/hooks/qa_guard.py` (PreToolUse on SendUserFile) refuses any video without a PASS report.
In the delivery reply add one line: "QA: PASS (hook x/10, retention x/10 ...) + what I fixed".

## 1.11 The studio pipeline (5 engines, in order)
_user 14 Dec: "one engine for the script, one for edit + voice + sound, one for my raw footage, one for title / description / tags; switched on in order, raw material in, strong output out by our rules, export after the video steps"_
Every video (Short, long, episode, re-cut) runs through `/studio` = `skills/reel-studio/scripts/studio.py`:
1 SCRIPT (gate 2.2) -> 2 FOOTAGE (6.3) -> 3 VOICE + BUILD (1.10) -> 4 PACKAGE: cover (5.7) + metadata (2.6) -> 5 EXPORT (1.4).
A stage refuses to start until every gate before it is PASS; a change upstream makes the reports downstream STALE.
Manifest per video: `skills/library/projects/<name>.json`. Details + commands: `skills/studio/SKILL.md`.
