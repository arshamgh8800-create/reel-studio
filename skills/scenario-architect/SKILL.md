---
name: scenario-architect
description: Use BEFORE making any reel, Short or long video - designs the scenario (hook, body, open loops, re-hooks, payoffs, ending) on attention-psychology rules, cuts filler and cliches, and scores every beat for boredom. The video is built only after the scenario passes its own critic pass, and the rendered video is critic-checked again before delivery.
---

# Scenario architect: design the attention, then build the video

Answer in Persian, short. Scenario text (lines, on-screen words) in English.
Output = ONE scenario table + score. **Never ask the user to approve it (user, 8 Dec).** Instead run the critic on
the text yourself (step 5), fix it, then build. Voice costs credits, so the TEXT must be right before voicing.

## 0. VALUE GATE first (user, 10 Dec: "1 high-value video > 5 weak ones")
Before the hook, the idea must pass all 5 checks in `skills/rules-script/references/value-strategy.md` (PROBLEM, NEW, USE TODAY,
SHARE, SERIES). Write the 5 answers at the top of `scenario.md`. Fails one -> change the idea, do not polish it.

## 1. Core: the loop chain (the user's structure)
Templates for every part: `skills/rules-script/references/parts/` (pick there first).
`HOOK -> body -> OPEN LOOP -> body -> close old loop + OPEN NEW LOOP -> body -> ... -> BIG PAYOFF -> END`
- **Hook (0-2 s):** the first frame + first words must stop the thumb WITH SOUND OFF. Use one of: a strange visual
  (4 characters, 1 treasure), a number that hurts ("You lose 4h 12m a day"), a bold claim against common belief,
  a question the viewer cannot answer, or "a stake + a clock" ("Only 1 of them is still here on day 365").
- **Open loop:** a question / promise the viewer needs closed ("...but the one who wins is NOT who you think").
  Never open more than 2 loops at once. Close every loop you open - an unclosed loop = a cheated viewer.
- **Re-hook every 6-8 s (reels) / 45-60 s (long):** a new loop, a twist, a number jump, a reveal, a character
  quits - something CHANGES. A loop must be open at every moment until the final payoff.
- **Payoff:** the biggest loop (the one from the hook) closes LAST, 3-6 s before the end. Never reveal it on the
  cover, in the title or in the first half.
- **End:** stop right after the payoff. One strong line or a one-word-answer question (YES/NO, Mo/Dee/Ob/Lu).
  Ends loop back into the first frame when possible (rewatch = reach).

## 2. Attention rules (apply to every beat)
1. **Curiosity gap** - tell the WHAT, hold the WHY / WHO / HOW for later.
2. **Pattern interrupt every 2-3 s** - new scene, angle, background (dark <-> cream), number, pose, sound. No beat
   longer than 5 s on the same picture (reels).
3. **Stakes + conflict** - someone can lose something (time, body, years, a girl, respect). No conflict = no story.
4. **Specific beats general** - "4h 12m on TikTok" not "too much screen time"; "day 11" not "after a while".
5. **Character > concept** - show Mo / Dee / Ob / Lu DOING it, never only explain (cast in >= half the beats).
6. **Self-relevance** - the viewer sees himself: "you", his phone, his bed at 2 AM, his excuses.
7. **Surprise / reversal** - at least ONE thing the viewer did not predict (the obvious winner loses, Rich arrives
   in a car, Ob wins then collapses).
8. **Progress bar in the head** - counters, DAY n/365, step 2/3, so the viewer knows the end is worth waiting for.
9. **Peak-end** - the strongest emotion at the payoff, then end fast. Recaps only if they are < 3 s.
10. **One idea per video** - everything that does not serve the hook's promise is cut.

## 3. Cut list (remove on sight)
- **Filler:** intros ("In this video..."), greetings, restating the hook, "let me explain", slow builds, repeating
  a point in other words, a 4th example when 2 are enough, outro talk, "follow for more", "part N".
- **Cliches (the skeptic has heard them 1,000 times):** "discipline beats motivation" as a plain statement,
  "be 1% better every day", "no excuses", "start now", "you vs you", "nobody is coming to save you",
  "the grind never stops", alarm-at-5-AM + cold-shower montages, "hard choices easy life" spoken as a quote,
  stock wolves / lions / chess pieces, epic piano under a generic speech.
  A cliche may stay ONLY if the video reverses it or proves it with something new (a number, a twist, a mechanism).
- **Boring parts:** abstract explanation without a picture, lists longer than 3 items in a reel, same scene type
  3 times in a row, a beat where nothing changes, a line whose payoff is obvious.
  Each one is either **replaced** (turn it into a character action, a number, a conflict) or **deleted**.

## 4. Workflow
1. Read the topic + format (`skills/rules-script/references/formats.md`) and the cast (`skills/rules-animation/references/cast.md`).
2. Write the ONE-LINE PROMISE (what the viewer gets) and the BIG LOOP (the question the hook opens).
3. Draft the beat table (format below). Reels: 65-75 s (never under 65 s, user 9 Dec), 16-22 beats. Long: chapters of 60-120 s, each with its
   own loop chain inside the big one.
4. **Boredom pass** - score every beat 1-5 on: Hook/curiosity, Change (something new on screen), Value/emotion.
   Any beat with a total < 9 or any 1 -> rewrite or cut. Then the **cut pass** (section 3).
4b. **Tool checks (instagram-agent pack, `skills/instagram-agent/`)** - write 3 hook options and rank them with
   `python3 skills/instagram-agent/ig-reel/hookscore.py hooks.txt` (keep the best; aim >= 70, never < 50);
   time the script with `ig-reel/beats.py script.txt --target 70 --wpm 162` (reels must be >= 65 s, user 9 Dec) and fix its flags (hook > 3 s,
   beat > 4 s without a screen change, no loop back to the hook).
5. **Critic pass on the TEXT (mandatory)** - apply `skills/reel-critic/SKILL.md` section 2 (scroller, skeptic, fan)
   to the table: would I stay at 0 s, 3 s, 10 s, 20 s? anything heard before? anything predictable? Every weak
   beat is cut or replaced by a better line. Repeat until no beat scores < 9. Save as `media/<name>/scenario.md`
   with a short "critic changes" list.
6. Build it right away (`reel-studio` / `longform-studio`), LINES = beats. Do not ask the user.
7. **Critic pass on the VIDEO (mandatory)** - after render run `reel-critic` on the real video (contact sheet,
   first 3 s frame by frame, sound levels); fix every scene that is slow, unreadable, static or confusing,
   re-render only those scenes, check again. Then deliver with a 3-line note of what the critic changed.

## 4c. Silent-story Shorts (no narrator, user 10 Dec)
The "Voice line" column becomes "On-screen text" (white) / RED (enemy). Each line 1-6 words, read time 0.35 s/word
+ 0.6 s. Extra gate: hook = a paradox in <= 10 words, >= 2 unpredictable twists (one may be a fake-out), the mechanism
from 1 real study shown as a picture, a DAY counter as the progress bar, first frame = last frame changed. A story that
cannot be followed with the sound OFF fails. Weak story -> pick a narrated format.

## 5. Scenario table format
| # | t (s) | Role | Voice line (EN) | Screen (cast + UI) | Edit + SFX (zoom/cut/shake... + sound) | Loop | H/C/V |
|---|---|---|---|---|---|---|---|
| 1 | 0-2 | HOOK | "4 people. 1 treasure. Only 1 gets it." | Mo/Dee/Ob/Lu at 4 holes, gold under the ground | punch zoom on "treasure" + riser -> impact | opens L1 (who?) | 5/5/3 |
| 2 | 2-5 | body | ... | ... | ... | L1 | |
| 4 | 9-11 | RE-HOOK | "Then Lu found something better than gold." | Lu's phone lights up | ... | opens L2 | |
| ... | | PAYOFF | ... | ... | ... | closes L1 | |
| last | | END | "Be honest. Who are you?" | 4 tags light up + channel card | ... | loop back | |
Roles: HOOK, body, OPEN LOOP, RE-HOOK, TWIST, PAYOFF, VALUE (the usable lesson / system), END.
Every reel needs: 1 HOOK, >= 2 RE-HOOKs, >= 1 TWIST, 1 PAYOFF, 1 VALUE beat (the thing worth saving).
