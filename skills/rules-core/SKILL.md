---
name: rules-core
description: Base rules for EVERY task on Voidmind_SRD (Shorts, long videos, plans, captions) - how to talk to the user, request log, delivery package, publish times, monetization safety, repo + git, token saving, user profile, quality gate, studio pipeline. Read first in every session.
---

# Chapter 1 - Core (everything)   · index + change log: `skills/RULEBOOK.md`

## 1.1 Talking to the user
- Persian, short, precise. Do every step yourself; if he must act, give ONE clear action.
- Scripts: HE gives the final approval (rule 2.2). Everything else: decide, critic-check, fix, deliver.
- NEVER start a task he did not order. "Yes" to a plan is not an order; wait for "بساز" / "ویدیو N رو بساز". Saving his decisions is fine.
- Publish order = his. YouTube is the source of truth for "posted" and dates (feed: https://www.youtube.com/feeds/videos.xml?channel_id=UCBiwxd1gJMdf588Mc2YOggg).
- Every video is READY 2 days before its publish date. THE list = `skills/library/video-list.md` (edit it on every change; it beats `topics/roadmap.md`). Tell him at chat start which video is due.
- Plans / roadmaps for him = Persian (`scripts/roadmap_fa.py`).

## 1.2 Content
- All video text + voice in English, audience US (Istanbul = New York + 8 h; +7 h after 14 Mar 2027).
- Niche: discipline, focus, habits; lust / NoFap allowed (non-graphic).
- NEVER money on screen (prices, balances, accounts, trading P/L).
- Real facts only, source named (author + year / book). Nothing invented.

## 1.3 Request log
- Session start: STATUS in `skills/library/README.md` + `tail skills/library/requests.md`.
- Every video request -> its row in `requests.md`, commit + push BEFORE working; keep status current (requested -> scenario -> voiced -> rendered -> DONE -> POSTED).

## 1.4 Delivery package (always, unasked, in the SAME reply as the video)
Video + cover + publish time + posting text for Instagram, YouTube and TikTok WRITTEN IN THE CHAT, also saved as `media/<kind>/<name>/metadata.md`:
- IG: hook line (first 125 chars), 3-line story, numbered system, one-word-answer question, "Save this for...", 5 hashtags, alt text, pinned comment.
- YouTube: title, description, tags (format + hashtags = rule 2.6); settings People & Blogs, not for kids, Altered or synthetic: Yes.
  Longs also: playlist "66 Days", end screen -> next / latest episode, chapters.
- TikTok (Personal account, no Creator Rewards in Turkey): reach + funnel caption.

## 1.5 Publish times (Istanbul)
Shorts 03:00 (= 7 PM NY). Longs Sun 18:00 + Thu 22:00. After ~4 weeks re-check Studio "When your viewers are on YouTube".
Weekly grid: Mon EPISODE CUT · Tue BRAIN LAB · Wed VERSUS · Thu LONG · Fri EPISODE CUT · Sat MINDSET RACE · Sun LONG.

## 1.6 YouTube monetization safety
AI voice / animation / faceless are fine; generic, repetitive, templated = demonetized. Every video = new story + new visual idea,
never the same format twice in a row, no reused clips of others, only own / licensed music, never a competitor's script.

## 1.7 Repo + git
- Map: `CLAUDE.md`. Where anything goes: filing table in `skills/library/SKILL.md`. Scenarios live forever in `skills/library/scenarios/`; `media/` = rendered files + `metadata.md` only.
- After a finished video / decision / engine change: update STATUS + `requests.md`, commit + push to `main` without asking. Never commit raw footage.

## 1.8 Token saving
- ONE chat per video / task, one per 66-day episode (memory = `library/longs/66-days/story-bible.md`).
- ONE CHAT PER STAGE (user 17 Dec): script | voice + build + video QA | package (covers + metadata) | export, each in a NEW chat.
  End of a stage: write a 5-line HANDOFF at the top of `projects/<name>.json` `"handoff"` (done, files, gate state, NEXT, open issues)
  + commit/push; tell him "new chat: /studio <name>". A new chat runs only `studio.py status <name>` (prints gates + HANDOFF) + STATUS.
  Inside a stage: give all fixes in ONE batch before re-render; `/compact` when the chat gets long.
- Fixed overhead (measured 17 Dec): unused claude.ai plugins / connectors add ~40-50k tokens to EVERY message. Keep on only
  ElevenLabs + vidIQ (+ Drive when footage is needed); off: education-agent-skills, Vercel, Runway, Postfast, HyperFrames, Remotion.
- Longs = `episodes/<name>.yaml` (epkit), covers = `thumbs/<name>.yaml` (thumbkit); never copy a Python file.
- Read only the needed skill + STATUS; `grep` / `sed -n`, not whole files. Critic = `skills/studio/gates.md` + the ONE gate sheet.
- One small contact sheet; re-render only fixed scenes; never repeat a paid generation. Short answers.

## 1.9 The user
- Persian speaker in Eskisehir, Turkey; faceless creator; forex trader. Wants the fastest route; hates manual steps.
- Channels: IG / TikTok @voidmind_srd, YouTube Voidmind_SRD; profile pic `skills/reel-studio/assets/profile.png` = round copy of his logo `media/channel/logo.png` (new logo 16 Dec; old logos deleted, never use them).
- Edits a little himself (CapCut, DaVinci Resolve Studio, Windows PC "arsham"). On his PC use the OTHER browser for YouTube (main one has a bad Google account cookie). Never create new accounts / channels.
- Tools: ElevenLabs (Starter 30,290 cr / month; the grid needs ~60k -> Creator plan), vidIQ, Google Drive `66days`, Figma, HyperFrames, PostFast (paid).
  Tool verdicts already checked: `skills/reel-studio/references/external-tools.md`.

## 1.10 Quality gate before ANY delivery (hook-enforced)
Gate order for Shorts AND longs: SCRIPT 2.2 (before voice) -> VIDEO (this) -> COVER 5.7 -> METADATA 2.6. No skipping for "small" videos.
1. `python3 skills/reel-studio/scripts/qa_gate.py VIDEO --kind short|long --words words.json --script script.md --meta metadata.md` (auto checks + contact sheet + hook frames).
2. Critic: `/reel-critic` cold viewer on that sheet + sound + the yes/no lines in `skills/studio/gates.md`; every score >= 7, else fix + re-render.
3. `qa_gate.py VIDEO --sign manual.json` -> PASS in `skills/library/qa/`. New encode = run again.
`.claude/hooks/qa_guard.py` blocks sending a video without PASS. Reply line: "QA: PASS (hook x/10, ...) + what I fixed".

## 1.11 Studio pipeline (`/studio`, `scripts/studio.py`)
1 SCRIPT (2.2) -> 2 FOOTAGE (6.3) -> 3 VOICE + BUILD (1.10) -> 4 PACKAGE: cover (5.7) + metadata (2.6) -> 5 EXPORT (1.4).
Each stage waits for PASS before it; an upstream change makes later reports STALE. Manifest `skills/library/projects/<name>.json`.
STORYBOARD (user 16 Dec): for a long, after the script and BEFORE any voice credit, send him one still per beat with its line
(boards of 4, line + Persian note; `episodes/ep1_v4_board.py` + parts `scripts/kit_v4.py`). His notes go in, then --approve.
