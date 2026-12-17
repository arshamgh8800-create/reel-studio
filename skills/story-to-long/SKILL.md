---
name: story-to-long
description: Use when the user sends HIS OWN story / scenario (any language, even rough) and wants a long video (about 5 min) made from it - breakdown, hook, open loops, 5 one-minute parts, English script, storyboard per part, build, package.
---

# His story -> long video (user 17 Dec)

The story and message are HIS. Fix structure, never swap the idea; any change of plot or meaning needs his OK.
Text rules live in `rules-script`, loop psychology in `scenario-architect`, pipeline + gates in `/studio`. Do not repeat them: apply them.
No real footage (5.6b). Reply in Persian, short.

## Stop points (wait for his OK at each): A structure, B script, C storyboard of each part, D final video

1. INTAKE: save his text unchanged to `skills/library/scenarios/longs/<name>-story.md`. Ask at most 3 questions, only for what is missing.
2. STORY CARD: message (1 line), hero, what he wants, what blocks him, what changes at the end, strongest moment.
3. HOOK: 3 options from the strongest moment; recommend one.
4. LOOPS: one MAIN question (opens in the first 15 s, answered in part 5) + small loops; table: opens at / pays off at. No loop left open.
5. PARTS (~60 s each; fewer or more if the story needs it): 1 hook + world + problem · 2 first attempt · 3 worse (midpoint turn) ·
   4 lowest point + the realisation · 5 choice + payoff + ending that echoes the hook.
   Each part = beats table (time, picture, line, sound) and ends on a reason to watch the next.
6. Weak spots: say where a viewer may leave and offer the fix. -> STOP A.
7. SCRIPT: full English script, written as ONE film (rule 2.2, `script_gate.py`), Persian meaning line by line for him. -> STOP B (final approval is his).
8. Before voice: tell him the ElevenLabs credits needed vs left. Then per part: storyboard (5.10) -> STOP C -> animate.
   Part 1 gets the most work. Same characters, voices, sound library in all parts.
9. Frame 16:9 with the key action in the centre, so a 9:16 Short can be cut from a part.
10. JOIN: one music/mix pass over the whole film, watch the joins, QA gate (1.10), titles/description (2.6), 3 thumbnails (5.7). -> STOP D.
11. Add it to `video-list.md` and `requests.md`; commit + push.
