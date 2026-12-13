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

## Other requests (non-video) - newest last
- 8 Dec: trend-scout skill + top-20 list; keep lust/NoFap topics; format library; 4 fixed characters (v2 look);
  scenario-architect (attention loops, critic on text + video, never ask the user); Instagram agent pack. All DONE.
- 8 Dec: this request log (so every new chat remembers what was asked). DONE.
- 8 Dec: music louder (was inaudible), SFX on every motion, edit techniques (zoom, cut, shake, whip, glitch...). DONE in
  engine + rules (`ui.py`, `mix.sh`, SKILL.md, reel-critic, scenario-architect); video 5 re-mixed as a sample.
- 8 Dec: REELKIT (one YAML per reel, block library, auto SFX + edit FX) to cut tokens. DONE, demo rendered.
- 9 Dec: own editing style (hard to copy, incl. footage in long videos) + how to be sure a script is not copied + a 59-day tree roadmap (Shorts/Reels/long) of made + planned videos. DONE -> `skills/rules-animation/references/brand-style.md`, `scripts/originality.py`, `skills/library/topics/roadmap.md`, `media/plans/roadmap/roadmap.html`.
- 9 Dec: 2-3 long videos a week? -> 2/week (Sun + Thu), 4 Short cuts after each with order + times, US-audience publish times in Istanbul time. DONE (roadmap regenerated).
- 9 Dec: roadmap in Persian (the user does not read English well) -> `media/plans/roadmap/roadmap_fa.html`. DONE.
- 9 Dec: "what is the Humanizer skill (blader/humanizer), install it if useful" -> vetted (MIT, Markdown only), installed as `skills/humanizer/` + `/humanizer`; L1 IG teaser rewritten with it. DONE.
- 9 Dec: check the other 9 skills of the carousel -> installed marketing-psychology; verdicts saved in reel-studio SKILL.md (External skills). DONE.
- 9 Dec: check "60 video tools" + "9 things to study" carousels -> verdicts in reel-studio SKILL.md (External tools). Use PySceneDetect (footage catalog); others skipped or GPU/PC-only. DONE.
- 9 Dec: install the useful tools + save everything so a new chat runs on autopilot; DaVinci worth connecting? ->
  installed scenedetect + rembg (+ `setup.sh`, `footage_catalog.py`, `cutout.py`), AUTOPILOT block at the top of
  reel-studio SKILL.md; environment setup script declined by the user (setup.sh runs per session instead);
  DaVinci: no MCP now, DaVinci-ready package instead (longform-studio SKILL.md). DONE.
- 9 Dec: token saving + DaVinci is Studio + check IG reel DfEpwT9SRHe -> SKILL.md slimmed (external verdicts moved to references/external-tools.md, HUMANIZER-LITE, grep-only reads, one chat per task); DaVinci Studio path saved in longform SKILL; reel = rapid-fire list format, saved in skills/rules-script/references/formats.md. DONE.
- 9 Dec: research how viral videos force comments (all formats) -> techniques list. DONE -> `skills/rules-script/references/comment-playbook.md`.
- 9 Dec: keyword-for-every-IG-reel? -> decision: yes on 4 of 7 series, video stays complete, keyword = the tool. DONE (skills/rules-script/references/comment-playbook.md).
- 10 Dec: "video 8 today on all platforms, 15 Dec is too late" -> roadmap: video 8 = 10 Dec 21:00, video 3 moved to 15 Dec (swap; series never twice in a row). DONE.
- 10 Dec: "poll on the IG reel?" -> no; poll in a Story the next day instead (skills/rules-script/references/comment-playbook.md). DONE.
- 10 Dec: warn when ElevenLabs credits run out; L1 credits? voice L1 in 3-4 parts -> credit alarm rule (reel-studio SKILL.md), L1 = ~7,400 credits in 3 parts (longform SKILL.md). DONE.
- 10 Dec: research "how to make the channel high-value (1 great video > 5 weak), what content + edit keeps attention to the end and solves a real problem" (ref: Khashayar Talks "do hard things": build what others have not built) -> DONE: `skills/rules-script/references/value-strategy.md` + VALUE GATE in scenario-architect.
- 10 Dec: how to film real life for the channel? 3 goals at once? -> plan: ONE public habit (90 min deep work, phone away), shot list + storage in `skills/library/longs/66-days/plan.md`. User CONFIRMED (90 min deep work). Drive folder `66days` + 66-day log sheet created; D01 = 11 Dec.
- 10 Dec: captions that change fast (word-by-word) pull the eye away from the content -> calmer edit + caption style; ref youtu.be/80Xk-RqnDJA (Day One Films, 2:33 animation). DONE step 1: captions = whole sentence + fade (ui.py). User: that calm study = for LONG videos. Shorts reference = youtube.com/shorts/TLBR9uUSXXc (no narrator, text + enemy voice + day counter + 4-act music). Analysed in skills/rules-animation/references/brand-style.md; proposed a "silent story" Short format.
- 10 Dec: "زیرنویسا رو مثل این ویدیو بساز ازین پس" ref instagram.com/reel/DfnkYAoBJgR -> analyse caption style, DONE: `ui.CAPTION_MODE = 'karaoke'` (ui.karaoke), rules in both SKILL.md.
- 10 Dec: "ویدیو 10 رو دوباره بده" (after the new caption style) -> wolf10 v3: story text in the karaoke look (ui.lit_words). DONE.
- 10 Dec: video 10: Dee barely moves, unclear what distracts him, phone design vague -> phone redrawn (camera bump, angled), buzz + glance + thought bubble in the first scenes, typing bob, gaze suffix. wolf10 v4. DONE.
- 10 Dec: "شبیه این یکی بساز، برای امتحان بذارم تو پیجم" ref instagram.com/reel/Ddlv9JOsEKf -> BLOCKED: vidIQ credits 9 (<10), instagram.com blocked by the network. User sent the mp4 -> analysed (20 s silent bedroom skit, clock on screen, snooze joke). Built TEST SKIT `reels/onemore.yaml` (Mo, 'just one video' 11 PM -> 6:01 AM loop), new blocks `bed` + `phonefeed`, place `bed`, moods sleep/zombie, sfx alarm/rustle, act playful. DONE.
- 11 Dec: TEST SKIT v1 rejected ("خیلی چرت بود"). Wanted: at night he sets several alarms 5 min apart; in the morning each one rings and he gets up / slaps it off; funnier. -> onemore v2 = alarm skit (23.1 s): 5 alarms set at 11:30 PM, each slapped off faster/lazier, last under the pillow, wakes rested at 9:47, flies out of bed. New: alarmset block, slaps/stuff/stretch/gone/zzz in bed, alarm_m sfx. DONE (waiting for the user's verdict).
- 11 Dec: skit v2 rejected too ("دستاش چرا دراز میشه، خیلی لوس، کاراکتر جذاب نیست") -> 5 styles drawn (`scripts/styles.py`, `assets/style_options.png`). User picked C FLAT + mullet hair (دم کفتری); drew cast3.py (18 poses, 12 faces) -> user did NOT like it. New direction (2 ref screenshots: flat vector 'character constructor' kits, slim jointed bodies): KEEP the current cast heads (cast2, cute) + slim LINE bodies with jointed limbs. DONE: cast4.py + assets/line_cast.png sent; waiting for approval. Rule: arms NEVER stretch (real arm poses only).
- 11 Dec: cast4 (line bodies) rejected: "همون کاراکترای پیکسلی خیلی بهتر بود... فقط کیفیتش رو بالاتر ببر تا اجزای صورت و حرکاتش کامل و درست بیفته" -> DONE: pixel cast is the default again (`cast.STYLE=pixel`) with HD faces (`cast.HD`: face on a 2x grid, 12 moods + gaze, smooth resample). Sheet `assets/pixel_hd.png`. Next: redo 5-alarms skit with real arm poses (no stretching).
- 11 Dec: "با a line بساز. بدنش بیضی باشه، دستاش انگشت داشته باشه" -> DONE: `scripts/cast5.py` (A LINE: round outlined head, oval torso in cast colours, stick limbs with elbow/knee FK, 4-finger + thumb hands: relax/open/point/fist, 13 moods + gaze, 20 poses), sheet `assets/line_a_cast.png`. APPROVED ("اینا عالین، همینا بمونه"). Hands v4: same shape as the user ref (open palm, slim fingers) but REAL skin-colour hands, no gloves / cuffs; rubber-hose curved arms. Next: rebuild 5-alarms skit with cast5.
- 11 Dec: "خودت وصلش کن. توی اسکیل فقط دو گروه کاراکتر. تمام حالت‌ها توی یک عکس بزرگ" -> DONE: cast5 wired (cast.STYLE='line' default, LINE_MAP, body/mood poses, bed head, wolf vector); only 2 groups kept (line + pixel), cast2/3/4/styles deleted; `assets/cast_all_states.png` (2750x5680). Next: rebuild 5-alarms skit.
- 11 Dec: "دو گروه کاراکتر رو تست کنیم + 50 صحنه‌ی آماده عمودی و افقی (یا موقع ساخت)" -> DONE: `--cast pixel` / yaml `cast:` in reelkit (A/B builds, tested on wolf10 stills); `scenes.FIFTY` + `assets/scenes_50.png` (50 vertical, on the fly). Horizontal: with the first long video. A/B plan = IG Trial Reels, 48 h, 3 reels.
- 11 Dec: asked again for the 66-day idea (own real footage in long videos) + how to do it -> explained; long-video plan "Week N of 66" (10 eps, landscape filming) saved in `skills/library/longs/66-days/plan.md`.
- 11 Dec: LONG EP0 "Day 0 of 66" = his true origin story (Khashayar Talks video "Let's not be monkeys" youtu.be/QsKrl3Sc7eY -> decision: 2-month test, 90 min/day content). Scenario written `skills/library/scenarios/longs/ep0/scenario.md` (41 beats, ~8.5 min) + 7-shot footage list. BLOCKED on voice credits (~7.6k needed, ~2.1k left). IN PROGRESS.
- 11 Dec: Khashayar title = "چگونه میمون نباشیم!" (How not to be a monkey!). Day 1 = Sun 13 Dec = EP0 upload day. 2 longs/week, 3-4 days each -> 20-episode plan + filming system saved in `skills/library/longs/66-days/plan.md`.
- 11 Dec: episode look confirmed: animation (Dee does his actions) + his real clip inside a frosted glass window + a STUDY/BOOK card per lesson + his real challenges. Mockup `assets/ep_mock_glass.png`; rule saved in `skills/library/longs/66-days/plan.md`.
- 11 Dec: user: scenario writing for the 66-day series continues in THIS same chat (chain). Story bible `skills/library/longs/66-days/story-bible.md` created as the memory.
- 11 Dec: EP0 "how I decided to change my life" -> tidy + turn into the final video script (edited, sources, Persian notes) `skills/library/scenarios/longs/ep0/script.md`; list the shots to film again; make a 1-min animated sample with no footage. Sample = `scripts/ep0_sample.py` (1920x1080, A LINE Dee, glass placeholders, DAY 0/66 meter, karaoke captions, voice `media/longs/ep0/sample_voice.mp3` 50 s). DONE (full EP0 voice still needs the Creator plan).
- 11 Dec: "اسکیل رو مرتب کن، دسته‌بندی کن (سناریوهای بعدی، شورت‌ها، موضوعات، ایده‌ها، قوانین تدوین/متن/صدا/زیرنویس/انیمیشن...)، چند اسکیل جدا بساز" -> repo reorganized: `skills/library/` library (README status, requests, ideas, topics, shorts, longs/66-days, next, archive), `media/shorts|longs|plans`, rule skills `rules-core/script/voice/captions/animation/footage` + `series-66`; reel-studio + longform slimmed to workflows; old files kept in `skills/library/archive/`. DONE.
- 12 Dec: "همه چیو توی اسکیل ثبت کن، حتی سناریوها؛ برای همه چی جای مشخص بذار که با عوض کردن چت چیزی بهم نریزه" -> `content/` moved into the skill `skills/library/` (SKILL.md = new-chat 3 steps + filing table); ALL scenarios (done + in progress) in `skills/library/scenarios/` (index README + TEMPLATE); media keeps only rendered files + posting text. DONE.
- 12 Dec: "تمام اطلاعات وبسایت آینده‌ام روی یک اسکیل مجزا، خیلی منظم و سخت‌گیرانه، روی گیت‌هاب؛ از اسکیل یوتیوب هم اطلاعات بخونه" -> new skill `skills/website-studio/` (SKILL.md rules + filing table + sources-of-truth links; references plan/decisions/offers/pages/tech/competitors; copy/), `/website-studio`. Includes the Ember & Shadow review (C01). DONE.
- 12 Dec: comment on video 11 (@oolly234 "how to stop overthinking?") -> wrote the reply (wall = the cure, 10-min brain-dump, "Want a full video on this?"); idea "How to stop overthinking" added to `ideas.md` (Short ideas). DONE.
- 12 Dec: "از تیکه فیلم‌های واقعی خودم توی ریلزها هم استفاده کنم تا متمایز بشه" -> rule saved in `skills/rules-footage` ("Real clips in SHORTS too": hybrid, 1-2 clips, proof pattern, reuse 66-day footage, A/B via Trial Reels; first = overthinking Short). DONE.
- 12 Dec: user gave a source (3 frameworks: inversion, constraint, no decisions when emotional) for the overthinking Short; wants simpler, practical, 1 example each + 1 of his clips each -> content draft + 3-clip list `skills/library/scenarios/shorts/overthink.md`. IN PROGRESS.
- 12 Dec: VIDEO 12 = "How to stop overthinking" (overthink) as a normal Short, with at least 1 of his real clips (EP0_11 hover on Publish, EP0_16 timer start). Replaces the roadmap slot (MINDSET RACE EP 3 moves later). Status: DONE, SCHEDULED on Instagram Mon 14 Dec 03:00 Istanbul (`media/shorts/overthink/`).
- 12 Dec: roadmap check -> video 13 = roadmap slot Tue 15 Dec BRAIN LAB "Why your brain quits on day 3"; RACE EP 3 -> Mon 21 (EP 4+ one week later); duplicate Fable (Two wolves) removed; longs = the 66-day episodes only, each with the closest old L-topic as angle (rule in `longs/66-days/plan.md`). Roadmap regenerated (md + html + fa). DONE.
| 13 | 12 Dec | (NOT ordered - he only asked about the list; rule added to rules-core) | BRAIN LAB "Why your brain quits on day 3" (Tue 15 Dec slot), Schultz 1997 + Lally 2010, real clip EP0_16b (timer running) | DONE | `media/shorts/day3/`, `reels/day3.yaml` |
- 12 Dec: user: (1) real clips in reels only gradually / where needed, not every reel; (2) NEVER start work without his order (video 13 was not ordered); (3) publish order: video 13 Sun 13 Dec 03:00, video 12 Mon 14 Dec 03:00, Tue 15 Dec = next on the list. Rules in rules-core + rules-footage; roadmap now follows the list order from 15 Dec. DONE.
| 13 Dec | check the YouTube channel, fix the posted list by real dates | 1-4 IG only; 5-11 on YT with real times (9 = 11 Dec 01:46, 10 = 11 Dec 18:27, 11 = 13 Dec 04:00); 13 not public on YT yet | DONE | `shorts/made.md` Posted log, roadmap |
| 13 Dec | full sorted list of all videos + rule: ready 2 days before publish | FULL LIST in roadmap.md (numbered 1-…, ready-by column); rule in rules-core; video 8 checked OK by him | DONE | `topics/roadmap.md` |
| 13 Dec | YouTube is the only rule | posted list = YouTube only (5-11); plan shifted 1 day: 14 Dec = 12, 15 Dec = 13, 16 Dec = 14 VERSUS | DONE | rules-core, roadmap.py |
| 13 Dec | the video list as an Excel file on GitHub, editable | `media/plans/video-list.xlsx` (Shorts + Long videos + Read me), generator `roadmap_xlsx.py` keeps his Notes | DONE | media/plans |
| 13 Dec | no Excel: save the English list as one note I can edit in GitHub | `skills/library/video-list.md` = THE list; Excel + roadmap_xlsx.py removed; rule in rules-core + library filing table | DONE | video-list.md |
