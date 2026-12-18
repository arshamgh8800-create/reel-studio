# Video request log (memory of what the user asked for)

READ THIS at the start of every session, together with the STATUS block of `skills/library/README.md`.
Rule (user, 8 Dec): the moment the user asks for a video ("make video 6", "the next video", "make EP 2",
"a long video about X"...), add a row here FIRST, commit + push to `main`, then start work.
Update the Status column at every step (requested -> scenario -> voiced -> rendered -> DONE -> POSTED).
"Video N" = the N-th row of the numbered list below (the user's own count). "Next video" = the row marked NEXT,
or if none, the next free topic in the 10-topic plan of `skills/library/README.md` (or the next MINDSET RACE episode, alternating).

## Numbered videos (the user's count)
| # | Date asked | What the user asked (short) | Production | Status | Files |
|---|---|---|---|---|---|
| 1 | 6 Dec | Winter Arc reel with voice | topic 1 "The Winter Arc: 24 Days Left" (pixel) | DONE, POSTED | `media/` winter arc |
| 2 | 7 Dec | next reel | topic 2 "Locked In: Your Next 6 Months" (pixel) | DONE, POSTED | `scripts/lockedin.py` |
| 3 | 7 Dec | reel in the reference "UI explainer" style | topic 3 "Motivation vs Discipline vs Obsession" | DONE, POSTED | `media/shorts/reel3/` |
| 4 | 7 Dec | next reel | topic 4 "7 Days in Monk Mode" | DONE, POSTED | `media/shorts/reel4/` |
| 5 | 8 Dec | trend formats + 4 characters + scenario design, then a video | MINDSET RACE EP 1 "The Treasure" (cast, race) | DONE, POSTED | `media/shorts/race1/` (v2 louder music + more SFX: `race1_v2_louder.mp4`) |
| 6 | 9 Dec | "ویدیو ۶ رو بساز" (make video 6) | MINDSET RACE EP 2 "The Fall" (topic 5 The Comeback in race format), first REELKIT reel, 61.6 s (x1.08 pace) | DONE, POSTED | `media/shorts/race2/`, `reels/race2.yaml` |

Posted so far (user, 10 Dec): videos 1-8 ALL POSTED. When the user says one was posted, mark it POSTED.

| 7 | 9 Dec | "ویدیو 7 رو بساز" (user posts ~2 videos a day) | topic 6 as "Your 2027 Resolution Is Already Dead" (versus format), 75.4 s | DONE, POSTED | `media/shorts/resolution/`, `reels/resolution.yaml` |

| 8 | 10 Dec | "بریم سراغ ویدیو بعدی" (next video) | BRAIN LAB "The 4 types who never finish" (psychology explainer: Ego/Mo/Ob/Lu, 3 real studies), 83.1 s | DONE, POSTED 10 Dec | `media/shorts/brain8/`, `reels/brain8.yaml` |

| 9 | 10 Dec | "ویدیو ۹ امشب منتشر کنم یا فردا؟" (user: videos 1-8 all POSTED) | VERSUS "Day 8 vs Day 48" (Perfectionist topic dropped: too close to video 8 Ob), Lally 2010 UCL study, 72.9 s, publish 11 Dec 03:00 Istanbul (= 7 PM NY) | DONE | `media/shorts/vs9/`, `reels/vs9.yaml` |

| 10 | 10 Dec | "بدون گوینده میتونه جالب باشه. اما داستان باید خیلی قوی باشه" + "همه چیو توی اسکیل ثبت کن، بعد ویدیو رو بساز دقیق" | FIRST SILENT-STORY Short "Two wolves (the version nobody tells)": move the bowl (Ward et al. 2017 Brain Drain), 87.1 s, only Lu whispers (176 credits), publish 12 Dec 03:00 Istanbul | DONE | `media/shorts/wolf10/`, `reels/wolf10.yaml` |
| 10-FA | 10 Dec | "نسخه فارسی اینو برام بساز میخام به دوستم نشون بدم" | Persian on-screen text version of video 10 (for a friend, not for posting); no enemy voice, 0 credits; engine now renders Persian RTL (Vazirmatn font in assets/fonts, spec `tr` map) | DONE | `media/shorts/wolf10/wolf10_fa.mp4` |
| 11 | 12 Dec | "میخام ویدیو 11 ریلز رو برام بسازی" | EXPERIMENT (Sun slot 13 Dec) "Dee stared at a wall 30 min a day for 7 days": Wilson et al. 2014 Science (shock over thinking) + Mann & Cadman 2014 (boredom -> more ideas); ask = comment DAY 1; 76.6 s, voice 1,133 credits; new reusable `wall` block; publish 13 Dec 03:00 Istanbul | DONE | `media/shorts/wall11/`, `reels/wall11.yaml` |
| CAST-2 | 10 Dec | "استایل پیکسلی کاراکترها رو عوض کنیم یا پیکسل‌ها کمتر بشه که واضح‌تر دیده بشه؛ حرکات صورت مشخص نیست و حس منتقل نمیشه" (also: Persian translation felt vague, English is clearer) | New smooth 2D cast (same 4 characters, colors, outfits), big heads + readable emotions; same API as cast.py; now the DEFAULT (`cast.STYLE='smooth'`), old pixel kept | DONE (waiting for user's verdict) | `scripts/cast2.py` |
| 9+10 v2 | 10 Dec | "لکه‌های قهوه‌ای روی صورت رو بردار. ویدیو ۹ هم منتشر نکردم. ۹ و ۱۰ رو دوباره با ویرایش و اصلاح بده؛ دیسکریپشن و عنوان و کپشن فراموش نشه" | Re-render videos 9 + 10 with cast v2 (no cheek blush), mood poses, smooth wolves; same voice (0 credits); covers redone | DONE | `media/shorts/vs9/`, `media/shorts/wolf10/` |
| SCENES | 10 Dec | "چرا از صحنه‌های مختلف استفاده نمیشه؟ اتاق، آشپزخانه، محل کار، میز مطالعه، خیابون، پارک، دریا، جنگل، شب/روز/صبح، تنها/شلوغ، خانواده سر میز غذا... ۵۰ حالت؛ اگه لازم بود صحنه‌ی جدید بساز. ۴ شخصیت با اسم‌هاشون ثابت بمونن" | Backdrop library `scripts/scenes.py` (places x time of day x crowd) + extras (non-cast people) + `place` block; rule: every video uses >= 3 different places; cast Mo/Dee/Ob/Lu fixed forever | DONE | `scripts/scenes.py`, `place` block, `cast.EXTRAS`, `assets/places_sheet.png` |
| 11 | - | (not asked yet) | NEXT: roadmap 13 Dec | NEXT | - |

## Long YouTube videos
| # | Date asked | What the user asked | Production | Status | Files |
|---|---|---|---|---|---|
| L1 | 8 Dec | long 16:9 video, sample first | Monk Mode sample (39.6 s) | SAMPLE DONE, waits for the full 8-10 min video (use the user's own stock footage) | `media/longs/long1/` |
| L1 full | 9 Dec | "اولین ویدیوی بلند: موضوع + متن ~10 دقیقه + چند عکس از استایل" | "What 7 Days of Monk Mode Does to Your Brain" (Mo does it, day by day, ~10 min) | SCENARIO DONE + 6 style frames (next: voice ~9,000 cr + user footage) | `skills/library/scenarios/longs/long1/scenario_full.md`, `media/longs/long1/style/` |

## Other requests (newest last; older rows: `_archive/`, only on his command)
| # | date | request | done | status | files |
|---|---|---|---|---|---|
| 72 | 17 Dec | remake startone with the rig + beats to compare | `episodes/startone_rig_e.py` (shots 0-25 s rig, cards + sofa kept), original audio re-used via `scripts/render_rig.py` (0 credits); body gate PASS, QA PASS (critic signed) | SENT | `media/shorts/startone/startone_rig.mp4` |
| 73 | 17 Dec | "characters were supposed to move their lips" | old Dee on the sofa (legacy drawing) now lip-syncs "It was just one." from the wav (viseme on the aged head mood); the shadow has no mouth (eyes pulse / legacy grin) | SENT | `media/shorts/startone/startone_rig.mp4` |
| 74 | 17 Dec | picks the new version of startone | `startone_rig.mp4` is the one to post (old `startone.mp4` kept as backup) | DONE | `media/shorts/startone/startone_rig.mp4` |
| 75 | 17 Dec | the monster gets NO arms from now on: only head + body, it just tempts and sometimes talks | rule 5.2 + kit_v4 / rig.Shadow draw no arms, touch() ignored, beats.tempt without touch; rig.md updated; demo checked | DONE | `skills/rules-animation/SKILL.md` 5.2 |
| 76 | 17 Dec | (drawing) monster = smoke ghost: round head + tail, red eyes, toothy grin, a bit smaller (character size), floating, usually comes out from behind the boy's head, no arms | `kit_v4.smoke_ghost` + new `rig.Shadow` (peek, grin lip sync, laugh), rule 5.2, rig.md, demo `ghost_demo_e.py` body gate PASS, stills sent | SENT (stills) | `skills/reel-studio/episodes/ghost_demo_e.py` |
| 74 | 17 Dec | build EP1 with the moves library; only the original render, no re-encode | EP1 v5: `episodes/ep1_v5_e.py` (rig + beats, bright day rooms, 74 shots), voices Grav + Lip one take each (220 cr), covers C = logo shadow NOT TODAY., new titles; P23 card push; all gates PASS | SENT | `media/longs/ep1/` |
| 75 | 17 Dec | SFX bad: change the pen sound, use varied sounds, < 2 min or tell me if it needs a render | 9 new code-made SFX in the library, EP1 SFX list redone, audio remix + mux (video copied, ~1 min), QA re-signed | SENT | `skills/reel-studio/assets/sound/sfx/` |
| 76 | 17 Dec | too slow/boring: shots max 5 s, faster writing, cut the hand at 22 s, footsteps, softer pen, clock ticks; fast, no render if possible | v6 re-cut of the v5 frames (no drawing): 2:39, 30 pieces trimmed/sped up, sound rebuilt (step, clock, pen v2); rules 5.6b + 3.5; gates re-signed | SENT | `episodes/ep1_v6_recut.py` |
| 77 | 17 Dec | remake the Short with the new monster: out from behind the boy's head, up like smoke, above him looking down, never hidden | `Shadow.rise_over` + `look_at`, gate `shadow_hidden`, sofa shadow swapped for the ghost; body gate + QA PASS | SENT | `media/shorts/startone/startone_rig.mp4` |
| 78 | 17 Dec | the smoking Short does not tell the story well: same look, storyboard it, fix, animate, then save the method | 12-panel storyboard, 2 fix rounds, v4 animated with the same audio; rule 5.10 (he approved) | DONE | `media/shorts/startone/startone_v4.mp4` |
| 79 | 17 Dec | smoking part 2 (his real story), board approved, "build" | `smoke2_e.py`, 58 s | DELIVERED | `media/shorts/smoke2/` |
| 80 | 17 Dec | Sam = second character; parts sheet of Dee and of Sam, save both on GitHub | `assets/characters/` (dee_parts, sam_parts, sam_walk.jsx); rule 5.2 | DONE | `skills/reel-studio/assets/characters/` |
| 81 | 17 Dec | Add Sam to the rig engine | `scripts/sam.py`, `rig.PROFILES`, `cast.CAST`; demo gate PASS | DONE | `skills/reel-studio/scripts/` |
| 82 | 17 Dec | Library of common moves for Sam + Dee (run, falls, jump, emotions, sit, door, light...) | `scripts/acts.py`, `stage.py`, `acts_catalog.py`; body gate 0 FAIL | DONE, approved by user 18 Dec | `skills/reel-studio/scripts/` |
| 83 | 17 Dec | Dee 3/4 + side head (like Sam) so look_back / walk / run read | `scripts/dee_head.py`, `cast.CAST[dee].turn`, `cast5.draw_head`, `rig.py` walking side head; body gate 0 FAIL | DONE, approved by user 18 Dec | `skills/reel-studio/scripts/` |
