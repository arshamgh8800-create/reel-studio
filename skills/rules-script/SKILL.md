---
name: rules-script
description: Rules for every TEXT of a Voidmind_SRD video - topic source, scenario, hook, length and pace, facts, formats, endings, voiceover wording, titles / descriptions / tags / captions and the humanizer pass, with the script and metadata gates. Use when writing or checking any script or posting text.
---

# Chapter 2 - Script & text   · index: `skills/RULEBOOK.md`

## 2.1 Topic source
- Start from HIS real week (66-day sheet / what he tells me) -> a named study (mechanism) -> one tool. Trends (`/trend-scout`, vidIQ) = demand check only.
- From a trending video take ONLY topic + format + angle; facts from the ORIGINAL source; new script in our voice (`skills/instagram-agent/voice.md`) with our cast + story. Log refs + sources in the scenario.
- Banned (cliche) list: "10 habits", "wake up at 5", weak / strong men, "dopamine detox", "1% better", "nobody is coming to save you", anime / gym-montage motivation, generic tip lists.
- With references: `python3 skills/reel-studio/scripts/originality.py scenario.md refs/*.txt` must PASS before voice.

## 2.2 Scenario + SCRIPT GATE
- Design with `/scenario-architect`: hook -> body -> open loop -> re-hook -> ... -> payoff. One beat = one scene (Shorts 2-5 s, longs 3-8 s) with line, visual, FX + SFX.
- Parts library `references/parts/` (01 hook ... 08 ending): build from its templates, hook = 3 options from 3 families -> `hookscore.py`; write a "parts:" line with ids; good finds -> that file's INBOX.
- Shorts: screen change + new question by second 5, then a re-hook every 6-8 s. Longs: cold open (0-15 s) = strongest moment; target 30-s retention >= 65 %.
- Formats: `references/formats.md`. Grid formats BRAIN LAB / VERSUS / MINDSET RACE / EPISODE CUT (60-70 s from the week's long, own hook in 2 s, DAY n/66 meter, pinned comment = episode link). Topics = pool in `video-list.md`, picked by his week.
- Value (`references/value-strategy.md`): every video = 1 real mechanism (named study) + 1 tool for today.
- GATE before any voice credit (hook blocks ElevenLabs speech otherwise; `estimate_only` allowed):
  `python3 skills/reel-studio/scripts/script_gate.py --kind short|long --voice <reels/name.yaml | script.md> --scenario scenario.md [--refs refs/*.txt]`
  Key limits: first sentence <= 10 words (Shorts) / 12 (longs), no greeting; hookscore >= 70 / 60; "## Hooks" >= 3 options, one "<- PICKED";
  open loop in first 15 %; Shorts never > 8 s without a re-hook, longs never > 45 s without a loop; ending calls back the hook;
  Shorts 120-150 words, longs 500-1,100; sentences <= 16 / 20 words; >= 1 named study with year; a "tool:" line; every number backed in "## Real facts";
  no "follow for part / like and subscribe", max 1 comment ask. Then critic (every score >= 8) -> `--sign manual.json` -> PASS in `qa/script/`.
- FINAL APPROVAL = THE USER (user 16 Dec): nothing happens before the script is ready. After the gate PASS, send him the full script
  IN THE CHAT: the WHOLE script, every line, each English line followed by its Persian translation (meaning-based where no exact
  equivalent); source cards too; NO summary instead of the script. Also saved as `script_review.md` next to `script.md`. Then WAIT. Only his explicit OK -> `script_gate.py ... --approve "his words"`.
  Voice, build and every later stage stay blocked until then (hook + qa_gate check `user_approved`); any script change = gate + his OK again.
- 66-DAY SERIES FORMAT (user 16 Dec, final): NO NARRATOR. Only DEE and the SHADOW speak (user 16 Dec, later: the series = his fight with the monster inside; 17 Dec: the shadow = the LAZINESS monster in him = his ENEMY. Dee is the fighter:
  he falls for it sometimes, mostly he argues back and fights for his goals. Only the shadow says "we" (it fakes being on his side); Dee always says "I", never "we"); Dee also acts with his face in silent beats.
  Facts / numbers / studies are things in the scene (a book page card, his notebook, the timer, the DAY/FOCUS counters).
  FEW WORDS (user 16 Dec, EP1 v2 refused "they talk too much"): they speak ONLY where the viewer needs it to understand; pictures (100 % animation, rule 5.6b) tell the rest.
  The SHADOW tempts / stops him in 1-2 short sentences max ("Leave it for tomorrow. Rest today."). His own log sentence is WRITTEN on screen, not said.
  Script lines = `DEE:` / `SHADOW:` + [stage directions] (no `[REAL clip]`, rule 5.6b); gate `script_gate.py --kind dialogue` (1-min) / `--kind silent_long` (full episode, 120-400 spoken words).

## 2.3 Length & pace
- Shorts: 45-55 s final (~130-145 words, `beats.py --target 50 --wpm 162`). Cut beats, never pad. Episode cut 60-70 s.
- Longs: ~150 wpm voice, then `retime.py` (pauses <= 0.4 s, body 1.08x) -> ~160-165 wpm heard; one longer pause per chapter, before the key line; no filler lines. 6-8 min = ~850-1,000 words.
- SILENT STORY: lines 1-6 words, held 0.35 s/word + 0.6 s (min 1.2 s); needs a paradox hook, >= 2 twists, 1 study, 1 tool, else use a narrated format.
  Clarity checklist (read `library/archive/videos/short16/lessons.md` first): (1) frame 1 = the goal in plain words; (2) show the dream once, make it real at the end;
  (3) one counter that returns 3 times; (4) time label on every scene; (5) villain heard + black cloud / hero heard 2-3 lines + white cloud;
  (6) every emotion on screen is heard; (7) ending SHOWS the result + 2 end cards flipping the villain's word; (8) only moments everyone lived; (9) only verified quotes.

## 2.4 Writing the lines
- Second-person story, or his real first-person story (66-day series: only what he wrote / said, never dramatised). Short spoken sentences.
- Hard days and misses are published honestly.
- Voice prompt starts `[confident, conversational]` (Shorts) / `[calm, reflective, conversational]` (longs); `[faster]` before a list. Numbers as words for TTS.
- Source cards ([CARD STUDY: author, year - finding] / [CARD BOOK: ...]) are shown, never read.

## 2.5 Endings
- Channel card max ~1 s (`ui.channel_card()`); end on a strong line or a one-word-answer question. Never "follow for part N / for more".
- Subscribe reason = the series: longs say "watch me finish 66 days"; Short pinned comment = "DAY n/66" + current episode link.
- ONE comment ask per video (`references/comment-playbook.md`).

## 2.6 Posting text + METADATA GATE
- One bias from `/marketing-psychology` for titles / hooks / covers (`grep -A4 '### <Bias>'`).
- Text checks: `skills/instagram-agent/ig-human/humanize.py` -> humanizer-lite (no em dashes, no delve / crucial / pivotal / testament / landscape / robust / showcase / underscore, no "let's dive in / here's the thing / at its core", no forced triads, no fragment rows, no chatbot leftovers) -> `ig-caption/caption.py`. Full `/humanizer` only for long descriptions.
- Titles: >= 8 candidates (Shorts >= 5) in `scenarios/<kind>/<name>/titles.md`; longs ship 3 finals A/B/C for Test & compare (A pairs with thumb A; never edit mid-test).
  Longs <= 60 chars, Shorts <= 70 + #Shorts; a number / concrete word in the first 40 chars; no "!", caps words, emoji, pipes; every promise is said in the video; no repeat of the thumbnail words; finals = big swings.
- Description: longs >= 200 words, Shorts >= 40; first 150 chars = hook, no link / hashtag; longs: chapters from 0:00, >= 3, >= 10 s each; sources + creators credited; one-word-answer question at the end;
  LAST line = exactly 5 hashtags: longs `#discipline #selfimprovement #habits` + 2; Shorts `#shorts #selfimprovement #discipline` + 2.
- Tags: 8-15 (Shorts 5-12), <= 500 chars, tag 1 = main keyword of title A, only about THIS video.
- Captions: IG = caption.py READY, 5 hashtags, alt text; TikTok = 3-4 hashtags + a question.
- Gate: `python3 skills/reel-studio/scripts/meta_gate.py metadata.md --kind long|short --script script.md --titles titles.md --thumbs qa/thumbs/<video>_thumbs.json --dur SECONDS`
  -> critic (cold viewer + policy reviewer, >= 8) -> `--sign manual.json` -> PASS in `qa/meta/`. vidIQ (when >= 15 credits): `vidiq_score_title` each final, < 60 -> replace.
  The video gate fails without this PASS.
