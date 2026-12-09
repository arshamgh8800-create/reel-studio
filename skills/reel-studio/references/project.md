# Project memory (as of 2026-12-09, after video 7)

## START HERE (state at end of session, 9 Dec 2026)
- **9 Dec summary of the rules now in force** (details in `SKILL.md` FIXED RULES):
  1. Log every video request in `requests.md` first (commit + push), mark DONE at the end.
  2. Source pipeline: trending video -> only topic/format/angle -> facts from the ORIGINAL source (named) -> new script
     in our voice + THE CAST -> scenario-architect (hook score, critic on text) -> build -> critic on video.
  3. Build with REELKIT (`reels/<name>.yaml`); never a new per-reel Python script.
  4. Length >= 65 s (plan 68-75 s, ~170 words); voice pace x1.08 (reelkit `speed`), whole video scaled.
  5. Sound: music BGVOL 0.6, SFX +6 dB, SFX on every motion; edit FX (punch zoom, whip, shake, glitch...) every 2-3 s.
  6. Monetization safety: user posts ~2 videos/DAY -> never the same format twice in a row, new story + visual every
     time, real named sources only, no fake experts, no reused clips.
  7. Always deliver mp4 + cover + IG caption + alt text + YT title/description/tags/settings, without being asked.
  8. Never ask the user to approve a scenario; never re-run a paid voice; never switch the narrator voice.
- Platforms: Instagram @voidmind_srd, YouTube Voidmind_SRD, TikTok (new, 9 Dec; Personal account; Creator Rewards not
  available in Turkey -> reach + funnel only).
- **FIRST read `references/requests.md`** = numbered log of every video the user asked for ("video N" = row N).
  Log a new request there (commit + push) BEFORE starting work. **Next = video 8** (see that file).
- **8 Dec: user will put his OWN footage + SFX library on his PC** (folder `reel-assets` with `footage/` and `sfx/`).
  Way in: Claude desktop app > Settings > Claude Code > Remote Control (share that folder), then `list_computer_folders`
  / `request_computer_folder`. First time: build a catalog `references/assets.md` (file, length, what it shows / sounds
  like, tags) ONCE, so later videos pick from the catalog without re-scanning (saves tokens). Trim / crop to 9:16 /
  re-encode on his PC with ffmpeg if needed; copy only the clips used into the work folder; never commit raw media.
- **8 Dec: REELKIT** - every new reel is ONE YAML file (`reels/<name>.yaml`) rendered by `scripts/reelkit.py`
  (15 blocks, auto SFX on every motion, auto edit FX, fake-timing preview before paying for voice, ~40 s render).
  Guide `references/reelkit.md`, demo `reels/_demo.yaml`. Old per-reel scripts stay only as archive.
- Long YouTube videos: skill `skills/longform-studio/SKILL.md`. 8 Dec: 16:9 SAMPLE made (`media/long1/`, 39.6 s,
  script `scripts/long1.py`, engine `scripts/lui.py`, thumbnail `scripts/thumb_long1.py`). Waiting for the user's
  approval of the look; then the full 8-10 min Monk Mode video. Stock footage needs videos.pexels.com in the
  environment (user declined adding it on 8 Dec -> sample is cards + mascot only; ask before proposing again).
- **8 Dec: the user has his OWN stock footage on his PC hard drive** -> use it for the long videos (from the next one).
  Way in: a folder served from his PC via Claude desktop app (Settings > Claude Code > Remote Control), then
  `list_computer_folders` / `request_computer_folder`; fallback: he uploads the clips to Google Drive (connector on).
- Done: reel 1 Winter Arc (pixel), reel 2 Locked In (pixel), reel 3 Motivation vs Discipline vs Obsession,
  reel 4 7 Days in Monk Mode (both UI-explainer style, with cover + metadata). Templates: `scripts/reel4.py`
  (UI explainer), `scripts/race1.py` (cast / race).
- **8 Dec: installed the Instagram agent pack** (`skills/instagram-agent/`, 13 `/ig-*` skills; voice.md filled).
  Hook score + beat timing now part of scenario-architect; captions go through ig-human + ig-caption.
  User posted 2 reels by 8 Dec.
- **8 Dec: MINDSET RACE EP 1 "The Treasure" DONE** (`media/race1/`, `scripts/race1.py` + `race1_timing.json`, cover
  `thumb_race1.py`, scenario `media/race1/scenario.md`), 58 s, 13 scenes, first reel with THE CAST. = video 5.
- **8 Dec: every video is designed first with `scenario-architect`** (attention-psychology loop chain: hook ->
  body -> open loop -> ... -> payoff; filler, cliches, boring beats cut) critic-checked on text and on the rendered video; never ask the user to approve (8 Dec).
- **8 Dec: THE CAST + format library.** 4 fixed characters Mo/Dee/Ob/Lu (`scripts/cast.py`, `references/cast.md`,
  preview `assets/cast_sheet.png`), used in half of every reel's scenes. Viral formats sorted in `references/formats.md`
  (race = new series "MINDSET RACE"). Lust / NoFap topics are wanted (user, 8 Dec) - never filter them out.
- Finished files are in `media/` (final mp4, narrator mp3, cover). The style reference reel is described in
  `references/style-ui-explainer.md` (the video itself is not stored here).
- Cloud environment "reel-studio" (personal) allows elevenlabsusercontent.com, so voice files download with curl.
- Plugins enabled for this repo (`.claude/settings.json`): Ponytail, EGM. On the account: watch-video
  (ZSky / Social Media Skills / claude-code-setup were offered; check with ListPlugins).
- **Always send the IG + YT posting text together with every finished reel, without being asked** (rule from 7 Dec).
- Metadata pattern the user approved (reel 3): IG caption = hook line, 3-line story, numbered system,
  one-word-answer question, "Save this for...", 5 hashtags; alt text; YT title "<A> vs <B> - <question> #Shorts",
  description, tags, People & Blogs, not for kids, Altered content: Yes.

## User
- **9 Dec: user opened a TikTok account** (keep it Personal = creator account; don't switch to Business: Business loses the
  trending sound library + Creator Rewards). Post the same reels there. Creator Rewards is NOT available in Turkey (9 Dec check: only US, UK, DE, FR, JP, KR, BR, MX) -> TikTok = reach + funnel to YouTube/IG; never fake the region (VPN = ban risk).
- **Channel:** Instagram `@voidmind_srd`, YouTube `Voidmind_SRD`. Profile picture (white "VM" on black, same on both):
  `assets/profile.png`. Every end card uses the REAL channel via `ui.channel_card()` - never a made-up profile.
- Persian speaker in Eskisehir, Turkey; edits video himself (basic-intermediate), works on phone and a Windows PC
  (device name "arsham", user folder C:\Users\arsha).
- Wants precise answers, no filler, in Persian. Gets frustrated by manual steps: do as much as possible yourself,
  and when a step truly needs him, say exactly one action.
- Page niche: discipline, order, habit building. Instagram + YouTube Shorts. English content.

## Style decisions he made
- **Sound levels APPROVED (8 Dec, "عالی بود"):** music `BGVOL=0.6` in `mix.sh`, SFX `sfx_gain=2.0` (+6 dB) in
  `ui.build_audio`, light ducking. Keep these as the default for every video; sample = `media/race1/race1_v2_louder.mp4`.
- **7 Dec: switched the whole look to the "UI explainer" style** (from a reference reel he uploaded):
  see `references/style-ui-explainer.md`. Engine `scripts/ui.py`; template `scripts/reel3.py`. The pixel hero stays
  as a small mascot. Older pixel-engine notes below still apply to captions-numbers and voice.
- Pixel-art animated story reels (he chose to continue "the pixel videos").
- Many short scenes (~2-3 s), fast pace, so eyes don't get tired.
- Tell the topic as an exciting second-person story; end with a very fast recap, then "Follow for part 2".
- Narrator is FIXED for every reel: ElevenLabs **Declan Sage** (`kqVT88a5QfII1HNAEPTJ`, model `eleven_v4`,
  prompt starts `[serious, low]`). Used in reels 1 and 2. Never change it unless the user asks.
- Background music/SFX quieter than the voice.
- **No "Follow for part N" endings** (he finds it weak). End on a strong, story-based line or a one-word-answer
  question that drives comments; the channel card stays on screen silently.
- Smaller pixels (fine renderer), numbers as digits in captions, one sentence at a time in captions, motion on captions.

## Made so far
- **Video 7 = "Your 2027 Resolution Is Already Dead"** (9 Dec, topic 6, VERSUS format): Mo 3 resolutions vs Dee 1 line
  (after coffee walk 10 min); Jan 9 snooze -> pass/fail trap -> Mo quits; Oscarsson 2020 do 59% vs stop 47%; June Dee
  -8 kg with no weight goal; system = after what / do what / smallest version. Hook score 83. `reels/resolution.yaml`,
  22 scenes, 75.4 s (x1.08), voice 934 credits. Critic fix: hook got Mo cheering -> drops on "dead".
- **Video 6 = MINDSET RACE EP 2 "The Fall"** (9 Dec, topic 5 The Comeback in race format): 365-day race, all 4 fall;
  Lu scrolls, Mo restarts "Monday / January / next year", Ob 18 h/day burns out day 70, Dee sick 2 weeks, takes 1 step
  the day he can stand, only finisher. Value: missing 1 day barely slows a habit (UCL study), the restart date kills it.
  Hook score 100. First reel built with REELKIT (`reels/race2.yaml`, 18 scenes, 61.6 s after the x1.08 pace fix, 118 auto SFX). Voice 701 credits.
  Critic fixes: empty first second in 3 scenes, push-in on Dee at the payoff, end buttons coloured (Monday red).
- **MINDSET RACE EP 1 "The Treasure"** (8 Dec): race format, Mo/Dee/Ob/Lu dig for gold 100 m down; Lu stuck in a
  scroll hole, Ob burns out 3 m short, Dee wins on day 100 with "never a zero day". Critic fixes: hook opens close and
  snaps back to reveal the gold; Dee scene became a close-up (3 wide shots in a row before).
1. "Reel 5 Discipline Rules" (Persian text, no voice) - early test.
2. "Pixel Reel 1 Percent Rule" (no voice).
3. "Pixel Reel Habit Building" (17 scenes, no voice).
4. "Pixel Story The 66 Day Mission" (story format, no voice; brief for an illustrated version in Story Reel Brief.md).
5. **"Winter Arc Reel v2"** - topic 1, with ElevenLabs voice (Declan Sage), fine pixels. Final. Publish 8 Dec.
6. **"Locked In: Your Next 6 Months"** - topic 2, `scripts/lockedin.py` + `lockedin_timing.json`, 66 s, 18 scenes,
   HUD shows MONTH x/6 + 3-digit streak. Ends "Follow for part three". Made 7 Dec. Publish 11 Dec.
7. **"Motivation vs Discipline vs Obsession"** - topic 3, FIRST reel in the NEW "UI explainer" style
   (`scripts/ui.py` engine + `scripts/reel3.py` + `reel3_timing.json`), 60 s, 16 scenes. Made 7 Dec. Publish 15 Dec.
   Ending changed to "Be honest. Are you Mo, Dee, or Ob?" (last line re-voiced and spliced at 54.88 s).
8. **"7 Days in Monk Mode"** - topic 4, UI-explainer style, `scripts/reel4.py` + `reel4_timing.json` + cover `thumb4.py`,
   66.6 s, 16 scenes: phone locked in a box, DAY n/7 badge per day (screen time 7h, 50 reaches, boredom clock,
   noise meter -> own thoughts, 60 pages, week of work by noon, "focus wasn't broken, it was stolen", walk with no
   music, box opens: 142 notifications cleared in 4 min, 0 important, "never the reward, it was the leak"),
   3 rules (phone in another room / 1 hour deep work first / messages twice a day). Ends "Be honest. Could you last
   7 days? Yes or no?" with YES/NO buttons + channel card (~2 s silent). Voice prompt `[confident, conversational]`,
   one take, 896 credits. Made 7 Dec. Publish 18 Dec. Files in `media/reel4/`.

## 10-topic plan (in order)
| # | Title | Story angle | Publish |
|---|---|---|---|
| 1 | The Winter Arc: 24 Days Left | everyone waits for January, you start now | 8 Dec - DONE |
| 2 | Locked In: Your Next 6 Months | month-by-month, HUD changes, a different you | 11 Dec - DONE |
| 3 | Motivation vs Discipline vs Obsession | 3 people (Mo/Dee/Ob) start Jan 1; UI cards | 15 Dec - DONE |
| 4 | 7 Days in Monk Mode | phone away, day by day: itch, silence, focus | 18 Dec - DONE |
| 5 | The Comeback | you fell off for weeks, you come back | 22 Dec - DONE (as MINDSET RACE EP 2) |
| 6 | Don't Make Resolutions. Build a System. | resolution guy vs tiny-system guy through January | 29 Dec - DONE (video 7) |
| 7 | 365 Days. 365 Chances. | one button / one X per day, the year fills up | 1 Jan |
| 8 | Quitter's Day: Why You'll Quit on January 8 | Jan 1 gym packed, second Friday empty, you stay | 5 Jan |
| 9 | What Happens If You Do 20 Push-Ups Every Day | week 1, month 1, month 6 progress | 12 Jan |
| 10 | Do You Need Motivation to Brush Your Teeth? | habits on autopilot | 19 Jan |
Evidence used: Winter Arc / Great Lock-In trends; vidIQ outliers (Nov-Dec 2026): "Locked in" reel ~730x median,
animated "Discipline vs Obsession" ~1000x, "The ComeBack" ~1M views, "20 push-ups every day" animated explainer,
"do you need motivation to brush your teeth" ~676K. Quitter's Day = second Friday of January (Strava data).

## Metadata templates (Winter Arc example)
Instagram: hook line + rules list + "Comment 'ARC' if..." + "Save this..." + exactly 5 hashtags
(#winterarc #discipline #selfimprovement #habits #lockedin). Cover = title frame. Add alt text. Post 18:00-20:00 Istanbul.
YouTube Shorts: title < 70 chars + #Shorts; description with hook, rules, "Follow for part 2", 3 hashtags; tags list;
Category People & Blogs; not made for kids; **Altered or synthetic content: Yes** (AI voice).

## Workflow notes (cloud Claude Code session)
- A personal cloud environment "reel-studio" allows elevenlabsusercontent.com, so the voice MP3 downloads directly with curl
  (no manual upload needed). Word timestamps: `creative_transcribe_audio` (scribe, 0 credits) with connect_from = the speech
  node on the same flow; drop the `[tag]` words, then build `<reel>_timing.json` (starts = first word - 0.12 s).
- Word timings: `words_download_url` of the transcript can be curled directly; merge spoken numbers
  ("A hundred forty-two" -> one token "142") before building the timing JSON. `ui.NUM` now also maps
  twelve/twenty/thirty/forty/fifty/sixty/hundred to digits.
- Render: copy scripts to the scratchpad, `seq 0 17 | xargs -P4 -I{} python3 <reel>.py scene {}`, `python3 <reel>.py audio`,
  concat, `mix.sh`. Takes about 1 minute.

## Tools/accounts connected to Claude
ElevenLabs (voice, transcription), vidIQ (outliers, watch videos, trends), Google Drive, Figma, HyperFrames,
PostFast (Instagram scheduling - needs a paid plan / re-auth; 7-day free trial existed). The user's PC has CapCut,
DaVinci Resolve, Audacity installers, and many stock clips in Downloads.
