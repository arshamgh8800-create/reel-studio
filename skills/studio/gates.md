# Gate checklists (critic pass, all 5 gates) - token saving, user 15 Dec

During a critic pass read ONLY the section of the gate you are signing. Do NOT open the rules-* files or the RULEBOOK.
Each line = one key of that gate's manual.json + the one question to answer. A score is 0-10; a check is true/false.
Only when a line fails and you need the detail: `grep -n "^## N.M" skills/rules-*/SKILL.md` and read that one section.
Look at images in this order and nothing more: the ONE contact sheet the gate made + the hook strip (video) / feed mock (cover).

## 1 SCRIPT  `script_gate.py`  (rule 2.2, every score >= 8, before any voice credit)
- hook_stops_the_thumb: would a stranger stop in the first 1.5 s? (long hook <= 12 words, Short <= 10)
- open_loop_strength: is there a question they need answered, opened in the first 15 %?
- retention_every_beat: does every beat give a reason to stay for the next one?
- clarity_one_idea: one idea, said so a 15-year-old gets it?
- originality_our_angle: anything they have not heard 100 times? (no cliche from 2.1)
- value_mechanism_plus_tool: is there a real mechanism (study / book) AND one tool he uses?
- ending: does it close the loop and end on the next real problem / a question?
- honesty_only_real: only his real life, nothing dramatised?
- checks: sound_off_works_hook_on_screen · payoff_closes_the_hook_loop · every_fact_checked_with_source ·
  only_his_real_life_nothing_dramatised · no_filler_beat_left · new_technique_tried_or_named · one_comment_ask_only · parts_library_used

## 2 FOOTAGE  `footage_engine.py`  (rule 6.3, every score >= 8)
- colour_and_mood: graded to the scene (night = no red cast, lifted mids; day = punchy)?
- clarity_quality: sharp, clean, no heavy noise?
- story_value_of_each_clip: does each clip prove what the line says?
- trim_best_seconds: only the best 3-12 s, crop shows the subject (no ceiling / floor)?
- checks: faceless_profile_ear_neck_tattoo_checked_by_eye · no_other_people_faces · no_private_info_on_screens ·
  no_prices_balances_money · raw_not_in_repo

## 3 VIDEO  `qa_gate.py`  (rule 1.10, every score >= 7; then `skills/studio/checklist.md`)
- hook: first frame readable with sound off, first visual change < 1 s?
- retention: something new every 3-4 s, no dead zone (> 2.5 s Short / > 4 s long)?
- originality: one shot / idea they have not seen in this niche?
- clarity: captions <= 38 chars, readable in time, inside the safe area?
- shareability: one line or moment worth sending to a friend?
- edit: punch-ins, cuts, SFX on every motion, no shot > 3 s without change?
- script: the voice matches the PASS script, pace tight (pauses <= 0.4 s)?
- closing: strong last line + question + logo end screen (longs 15 s hold)?
- checks: faceless_no_face_ear_neck_tattoo · no_money_on_screen · facts_real_with_named_source · only_his_real_life_nothing_invented ·
  open_loop_in_hook_paid_off_later · re_hook_every_6_8s_(shorts)_or_each_chapter_(longs) · parts_library_ids_used ·
  captions_readable_no_overlap_no_cut_words · sound_voice_clear_music_audible_sfx · cover_thumbnail_ready ·
  delivery_text_all_3_platforms_humanized · no_other_creators_clips_or_thumbs · new_technique_tried_or_named

## 4 COVER  `thumb_gate.py`  (rule 5.7, every score >= 8; look at the feed mock only)
- clarity_in_1s_at_mobile_size: understood in 1 s at phone size? (<= 4 words)
- curiosity_gap: makes you ask a question the video answers?
- emotion: one clear feeling (shock, doubt, relief)?
- feed_pop_dark_and_light: stands out in both YouTube modes?
- title_synergy_not_repeat: adds to the title, never repeats it?
- truthful_shown_in_video: everything on it is in the video?
- series_brand: looks like the 66-day series?
- different_from_niche: not the same as the top videos in the niche?
- checks: faceless_no_face_ear_neck_tattoo · payoff_not_revealed · no_money · readable_at_168px · timestamp_corner_clear ·
  finalists_test_different_ideas · looked_at_feed_mock

## 5 METADATA  `meta_gate.py`  (rule 2.6, every score >= 8)
- title: curiosity_gap · clarity_in_1s · truthful_video_delivers_it · search_or_browse_fit · adds_to_thumbnail
- description: first_2_lines_hook · value_and_honesty · reads_human (5 hashtags: core 3 + 2)
- tags: relevance
- captions: ig_hook_first_line · tiktok_hook
- checks: every_title_promise_is_in_the_video · no_misleading_metadata · sources_named · creator_credited_if_used ·
  altered_content_yes_if_ai · one_bias_from_marketing_psychology_used · humanizer_pass_done · titles_are_big_swings_not_word_swaps
