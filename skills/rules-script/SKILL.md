---
name: rules-script
description: Rules for every TEXT of a Voidmind_SRD video - topic source pipeline, scenario design, hook, length and words-per-minute, facts and sources, formats, endings, voiceover wording, captions / titles / descriptions and the humanizer pass. Use when writing or checking any script or posting text.
---

# Chapter 2 - Script & text
> Contents: 2.1 Topic source pipeline · 2.2 Scenario · 2.3 Length & pace of the text · 2.4 Writing the lines · 2.5 Endings · 2.6 Posting text (strict metadata gate)
> Index of all chapters: `skills/RULEBOOK.md`


## 2.1 Topic source pipeline
_user rule, 9 Dec_
trending video (`skills/trend-scout`, vidIQ outliers) -> take ONLY topic + format + the angle that made it work ->
facts from the ORIGINAL source (study / book / data it points to) -> NEW script in our voice
(`skills/instagram-agent/voice.md`) with THE CAST and our own story -> scenario -> build.
Never their script, lines, story or visuals (= "reused content"). Log inspiration videos + fact source in the scenario file.
- REAL WEEK FIRST (user 13 Dec): the idea starts from HIS real friction this week (66-Day Log sheet / what he tells me),
  then the study + the tool. No generic "10 tips" lists (YouTube Jul 2026 "generic or repetitive content" = whole channel loses YPP).
- OUR OWN CREATIVITY, REAL, NO CLICHES (user 13 Dec, Shorts AND longs): topic + script come from his real life, his real
  data (views, dates, clips, what he typed / said) and our own angles - NOT from YouTube's repeated topics. Trend data
  (above) is only a demand check, never the source. Ban list: "10 habits", "wake up at 5", "weak men / strong men",
  "dopamine detox", "1% better", "nobody is coming to save you", anime / gym-montage motivation. Every claim = his real
  fact or a named study; nothing invented, nothing dramatised.
Originality check before voicing: `python3 skills/reel-studio/scripts/originality.py scenario.md refs/*.txt` must PASS.

## 2.2 Scenario
_never skip, 8 Dec_
- Design with `skills/scenario-architect/SKILL.md`: hook -> body -> open loop -> re-hook -> ... -> payoff;
  cut filler, cliches, boring beats; hook score (best of several); critic pass on the text; never ask for approval.
- VIDEO PARTS LIBRARY `references/parts/` (user 13 Dec): one file per part - 01 hook, 02 setup, 03 open loop, 04 body,
  05 re-hook, 06 twist, 07 payoff + value, 08 ending (index + filing rules in `parts/README.md`). Build every scenario
  from these templates (hook: 3 options from 3 families -> `hookscore.py`); write the ids used under the beat table;
  anything good we see elsewhere or invent -> the INBOX of the matching part file (template only, our own words).
- RE-HOOK AT SECOND 5 (Shorts, user 13 Dec; data 12 Dec: biggest drop at 6-9 s): a screen change + a new question by 5 s,
  then a re-hook every 6-8 s (templates `references/parts/05-rehook.md`).
- Final table = one beat = one scene (Shorts 2-5 s; longs 3-8 s) with its line, visual, edit FX + SFX.
- Formats: pick first from `references/formats.md` (race, versus, fable, list, quote, experiment, explainer, SILENT STORY).
  Weekly grid (user 13 Dec, dates in rule 1.5): BRAIN LAB, VERSUS, MINDSET RACE + 2 EPISODE CUTS. Topics = a POOL in
  `skills/library/video-list.md`, picked by his real week (2.1), not strict list order. LU FILES / RULES / FABLE / EXPERIMENT topics
  -> `skills/library/ideas.md` as angles.
- EPISODE CUT (new format, user 13 Dec): 60-70 s Short from the strongest moment of that week's long (its voice + clips, ~0 credits),
  own hook in the first 2 s (re-cut, not a trimmed intro), DAY n/66 meter, pinned comment = link to the full episode.
- LONGS: cold open (0-15 s) = the strongest moment of the episode, not chronology; target first-30-s retention >= 65 %.
- Value: `references/value-strategy.md`. Every video = 1 real mechanism (named study) + 1 tool to use today.

- STRICT SCRIPT + HOOK GATE (user 14 Dec, Shorts AND longs) - BEFORE any voice credit; the hook blocks ElevenLabs speech
  for text that is not in a PASS script (`estimate_only` is allowed):
  `python3 skills/reel-studio/scripts/script_gate.py --kind short|long --voice <reels/name.yaml | script.md> --scenario scenario.md [--refs refs/*.txt]`
  Hard FAILs - HOOK: first sentence <= 10 words (Shorts) / <= 12 (longs); no greeting / preamble; hookscore >= 70 (Shorts) /
  >= 60 (longs, first 2 lines); scenario "## Hooks" with >= 3 options from 3 families (3 different T.. ids), one "<- PICKED".
  LOOPS: an open loop in the first 15 %; Shorts: re-hook / new question by second 5 (+2 s grace), then never > 8 s without
  one; longs: never > 45 s without a loop / question, every chapter should open with one (R8); the ending must call back
  the hook (big loop closed). LENGTH: Shorts 120-150 words (~45-55 s), longs 500-1,100; sentences <= 16 words (Shorts) /
  20 (longs). CONTENT: banned list + cliches + humanizer + money = FAIL; >= 1 named study / book with year; a "tool:" line;
  every number in the voice backed in "## Real facts" or a card; a "parts:" line with template ids; originality.py PASS
  when references were used. ENDING: no "follow for part / like and subscribe"; max 1 comment ask; last line = one-word-
  answer question or a short strong line; Shorts tail <= 1 s.
  Then CRITIC (cold viewer, sound on + off; every score >= 8: hook, loop, retention every beat, clarity, originality,
  value = mechanism + tool, ending, honesty) -> `--sign manual.json` -> PASS in `skills/library/qa/script/`.
  The video gate (`qa_gate.py --script`) FAILS without it.

## 2.3 Length & pace of the text
- Shorts: final mp4 45-55 s (~50 s) = ~130-145 words (`beats.py --target 50 --wpm 162`) (user 13 Dec; was >= 65 s).
  Why: % viewed + rewatch drive the Shorts feed; our 59 s Short held 67.9% with a drop at 6-9 s. Cut beats, never add filler.
  EPISODE CUT stays 60-70 s. Never pad with silence.
- Long videos: ~150 wpm voice, then TIGHTEN (user 14 Dec: "a bit faster, no empty scene that makes the viewer wait, get the point
  across fast"): `retime.py` cuts every mid-video pause to <= 0.4 s and plays the body at 1.08x (logo hold untouched) -> ~160-165 wpm
  heard. Only ONE pause > 0.4 s per chapter, right before the key line. No filler lines ("Here's the thing", "Let me explain").
  6-8 min = ~850-1,000 words.
- SILENT STORY Shorts: no narrator; on-screen lines 1-6 words, held 0.35 s per word + 0.6 s (min 1.2 s);
  story gate is harder: hook paradox, >= 2 twists, 1 real study as the mechanism, 1 tool. If not that strong -> narrated format.
- SILENT STORY CLARITY CHECKLIST (user 15 Dec, lessons of #16 in `library/archive/videos/short16/lessons.md`):
  a stranger who never saw the channel must get it with NO prior knowledge. (1) frame 1 = the goal in big plain words;
  (2) show the dream once, make it real at the end; (3) ONE counter/number that returns 3 times; (4) time label on every scene;
  (5) villain heard + black cloud red text, hero heard (2-3 lines) + white cloud; (6) every emotion on screen is heard;
  (7) the ending SHOWS the result (no symbolic-only end) + 2 short end cards that flip the villain's word;
  (8) only moments everyone has lived; (9) only verified quotes. Read the lessons file before writing the next silent story.

## 2.4 Writing the lines
- Second-person story or his real first-person story (66-day series). Short spoken sentences.
- Numbers as words in the voice prompt where the TTS needs it; captions turn them into digits.
- Voice prompt starts `[confident, conversational]` (Shorts) / `[calm, reflective, conversational]` (66-day longs); `[faster]` before a list of steps.
- Source cards ([CARD STUDY: author, year - finding] / [CARD BOOK: title, author - exact verified quote]) are shown, never read aloud.
- Real life of the user (66-day series): only what he wrote / said; never invented or dramatised.
- HARD DAYS + MISSES ARE CONTENT (user 13 Dec): a missed / almost-quit day is published honestly (hook T18), never hidden.

## 2.5 Endings
- Real channel card only (`ui.channel_card()`), MAX ~1 s (user 13 Dec; data: retention 58 -> 14 % on the old 2 s silent tail). NEVER "follow for part N".
- End on a strong story line or a one-word-answer question (YES/NO, Mo/Dee/Ob).
- SUBSCRIBE REASON = THE SERIES (user 13 Dec; 0 subs from 1,190 Short views): longs say "watch me finish 66 days";
  every Short's pinned comment = "DAY n/66" + link to the current episode. Never "follow for more".
- Comment ask = ONE per video from `references/comment-playbook.md`.

## 2.6 Posting text
_format in `skills/rules-core/SKILL.md` -> Delivery package_
- Titles / hooks / thumbnails: use one bias from `skills/marketing-psychology/SKILL.md` via `grep -A4 '### <Bias>'`.
- Checks, in order: `python3 skills/instagram-agent/ig-human/humanize.py` -> HUMANIZER-LITE list below ->
  `ig-caption/caption.py` (first 125 chars = hook; fix every FAIL). Full `/humanizer` only for long-video descriptions.
- HUMANIZER-LITE (fix on sight): not-X-but-Y used only for weight; one-line closer repeating the point; row of fragments;
  "the real question / at its core"; "let's dive in / here's the thing"; forced triads; em dashes; delve, crucial,
  pivotal, testament, landscape, robust, showcase, underscore; chatbot leftovers; fake first-person claims.
  Spoken punch lines that correct a real belief may stay ("Not willpower. Distance.").
- STRICT METADATA GATE (user 14 Dec: "hellish gates for description, titles, tags"; Shorts too: >= 5 title candidates -> 1 final
  <= 70 chars with #Shorts, description >= 40 words + #shorts, 5-12 tags, no chapters) - nothing is posted without PASS:
  1. TITLES: write >= 8 candidates (Shorts >= 5) in `skills/library/scenarios/<kind>/<name>/titles.md` ("- " lines).
     Longs ship 3 finals for Test & compare ("A: / B: / C:" under `### Titles`; title A pairs with thumbnail A; winner =
     watch time; never edit a title mid-test, it stops the test). Hard rules: longs <= 60 chars (Shorts <= 70 + #Shorts),
     >= 20 chars, <= 12 words; a number or a concrete word from the video in the first 40 chars; no "!", ALL-CAPS words,
     emoji, pipes, hashtags (longs); no clickbait / banned / AI-tell words; no money; EVERY promise word must be said in
     the script (YouTube's misleading-metadata enforcement: a title the video doesn't deliver = strike risk); must not
     repeat its thumbnail's words; the 3 finals must be big swings (<= 40 % shared words), not word swaps.
  2. DESCRIPTION: <= 5000 chars; longs >= 200 words, Shorts >= 40; first 150 chars = hook + a title word, no link /
     hashtag there; chapters (longs): 0:00 first, >= 3, each >= 10 s, ascending; every on-screen source named; creator
     credited with link; no shortened links; no keyword stuffing; humanizer clean; a one-word-answer question at the end;
     EXACTLY 5 hashtags together on the LAST line (user 14 Dec): first the 3 CORE ones on every video, in this order
     `#discipline #selfimprovement #habits` (longs) / SHORTS (user 15 Dec): `#shorts #selfimprovement #discipline`, then 2 for this video; settings line "Altered or synthetic: Yes".
  3. TAGS: 8-15 (Shorts 5-12), <= 500 chars counted the YouTube way (multi-word tag +2 quotes); tag 1 = main keyword of
     title A; every tag must be about THIS video (its words appear in script / title / description) - misleading tags
     are spam; no duplicates, no "#", no banned / clickbait tags.
  4. CAPTIONS: IG = `caption.py` READY, first line <= 125 chars, exactly 5 hashtags, "Save this for...", alt text,
     humanizer clean; TikTok = 3-4 hashtags (5+ = hashtag wall), a question, humanizer clean.
  Run: `python3 skills/reel-studio/scripts/meta_gate.py metadata.md --kind long|short --script script.md --titles titles.md
  --thumbs skills/library/qa/thumbs/<video>_thumbs.json --dur SECONDS` -> critic pass (cold viewer + YouTube policy
  reviewer; every score >= 8; name the bias used) -> `--sign manual.json` -> PASS in `skills/library/qa/meta/`.
  vidIQ: when >= 15 credits, `vidiq_score_title` each final (5 credits each), put the scores in manual.json; any < 60 =
  replace it with the next-best candidate. The video gate (`qa_gate.py --meta`) FAILS without this PASS for the exact
  metadata.md, so the send hook blocks the video too.
