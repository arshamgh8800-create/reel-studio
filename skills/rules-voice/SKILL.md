---
name: rules-voice
description: Voiceover and sound rules for Voidmind_SRD videos - the fixed ElevenLabs narrator, credit alarm, how to get the voice file and word timings, pace, music, SFX and the mix levels. Use before any voice generation, audio mix or sound design.
---

# Chapter 3 - Voice & sound
> Contents: 3.1 Narrator · 3.2 Voice file + word timings · 3.3 Pace · 3.4 Mix · 3.5 SFX · 3.6 Music
> Index of all chapters: `skills/RULEBOOK.md`


## 3.1 Narrator
_all formats except SILENT STORY - FIXED_
- ElevenLabs `creative_generate_speech`, voice **Declan Sage `kqVT88a5QfII1HNAEPTJ`**, model `eleven_v4`, `generations_count: 1`.
- NEVER switch, test or suggest another voice (brand recognition; decided 9 Dec, also after any plan upgrade).
- NEVER re-run a generation to retry (it charges again). Use one flow per video so nodes connect.
- Cost: ~1.07 credits per character, ~890 per minute (reel ~1,150; 7-min long ~6,200).
- **Credit alarm (user, 10 Dec):** before every voice call run `account_get_usage`; if what is left will not cover the job,
  STOP and tell him in ONE line: "credits are out, refresh the ElevenLabs account" (+ left / needed). Estimate first with `estimate_only: true` for long texts.
- Long videos: voice in parts split at chapter boundaries (never mid-chapter), same prompt start; loudness-match (ffmpeg loudnorm) and join with a 0.4 s gap.
- **NO-NARRATOR TEST (user 15 Dec):** the next 3 non-cut Shorts = #16 RACE EP3, #18 BRAIN LAB, #19 VERSUS are made WITHOUT narrator
  (mystery style: picture + short on-screen text + music/SFX carry the story; viewer must watch closely). EPISODE CUTS keep the long's voice.
  Compare with voiced #12-14 in YT Studio: avg % viewed, stayed-to-watch %, rewatch (views/viewers). Verdict after #19 has 48 h of data ->
  he decides. Longs keep the narrator, ~30% fewer words + wordless stretches (picture + music only).
- **CHARACTER VOICES in silent stories (user 15 Dec):** "no narrator" = no voice-over, but the Glow (the tempter) IS heard:
  each of its lines plays as voice (ElevenLabs v4, voice **Grav `6qtlupOXBYtv2nYY2VgL`**, `[whispering]` tags, all lines in ONE take,
  cut by word timings) AND shows as text in a BLACK SMOKE CLOUD with RED words, tail pointing at the Glow (5.1). Any laugh, worry,
  sigh or growl a face shows on screen is also HEARD. DEE IS HEARD TOO (user 15 Dec): few lines (agree -> refuse -> flip its word),
  voice **Lip `DGqQmo441r9TwJq0migX`** (eleven_v4), shown in a WHITE cloud with ink words. Any at that moment (sound sits on the picture). Music ducks to 50% under its voice.

## 3.2 Voice file + word timings
- curl the `content_url` (environment allows elevenlabsusercontent.com) into `media/<kind>/<name>/`.
- Timings: the speech result often carries `words` already (use those); `creative_transcribe_audio` (scribe) is NOT free (~300 credits / 55 s, 15 Dec) with
  `connect_from` = the speech node on the same flow, then curl `words_download_url`.
- Drop `[tag]` words; merge spoken numbers into one token ("a hundred forty-two" -> "142"). Scene start = first word - 0.12 s.

## 3.3 Pace
- Shorts: narration x1.08 (reelkit `speed: 1.08`, ffmpeg atempo, pitch kept, all times scaled). No new paid voice needed.
- Long videos: `speed: 1.0`.

## 3.4 Mix
_approved 8 Dec, "عالی بود"_
- `skills/reel-studio/scripts/mix.sh`: voice +6 dB, music+SFX `BGVOL` 0.6 (default), light sidechain ducking (ratio 2.5), limiter.
- Longs with the calm synth score: `BGVOL` 3.2 (user 14 Dec: 1.8 still too quiet; 0.9 before = empty). Target: music-only
  stretches about 0-2 dB under the voice RMS, ducked under speech.
- Music must be clearly heard but never cover a word. SFX +6 dB on top (`ui.build_audio(sfx_gain=2.0)`).
- THREE TRACKS (user 14 Dec, "the whole video has no SFX"): voice + music (ducked under the voice) + SFX on its OWN track
  (`mix.sh` 6th arg `sfx.wav`, `SFXVOL`), never ducked - otherwise the voice pushes every SFX down to nothing.
  `ui.build_audio(fx_out=...)` (Shorts) / the episode engine's `sfx_track()` (longs) write it. Check: transitions ~-10 dB
  under the voice RMS, impacts about voice level.
- Check loudness of the final file (~-17 LUFS / mean around -20 dB, peak below -1 dB).

## 3.5 SFX
- Shorts: SFX on EVERY motion (pop-in, slide, zoom, shake, counter, reveal); `ui.build_audio` kinds: pop click ding
  thud tick whoosh whip snap impact riser glitch swipe type cash heartbeat; soft swish on every cut (automatic).
  Riser ~1 s before a reveal, impact on the reveal, glitch on temptation / phone, cash/ding on a win.
- NEVER FORGET (user 14 Dec), Shorts AND longs - every edit has all four, checked in the video gate ("sound" check):
  1. background music for the whole video (except a planned silence before the realisation);
  2. a TRANSITION sound (whoosh / swish / whip) on EVERY scene cut;
  3. short SFX on every pop-in / text / pill / card (pop, click, tick, ding) and on real actions (type, door, steps);
  4. impact on the key moment of each chapter + riser ~1 s before reveals; a soft chime when the channel logo appears.
- Long videos add diegetic / ambient SFX (clock, rain, steps, door, room tone) where it fits; silence (music drops) right before the realisation.
- STORY LOOK / silent stories (15 Dec): real recorded-style foley only on real events, NOT a pop on every motion (EP0 feedback: repetitive SFX) (pen, eraser, page flip, paper rip, door, timer, phone buzz),
  made with ElevenLabs Sound Effects v3 (1-17 credits each), stored in `media/<kind>/<name>/audio/`; night shots get a quiet room tone.

## 3.6 Music
- Only our own synthesized music (`ui.build_audio`, `score_acts`) or properly licensed tracks.
- Shorts: beat-based score. SILENT STORY: 4 acts (drone stuck -> solo piano at rock bottom -> beat on the new DAY 1 -> warm swell at the payoff -> silence on the end card).
- Long videos: slow ambient piano / pad that swells warm at the resolution.
- PC-only options (need his PC + GPU via Remote Control): ACE-Step music.
- EP0 synth loop was rejected (15 Dec). New default: ElevenLabs Music v2.5 instrumental, prompt written as a timed arc that matches the
  scenario (quiet -> silence at the low point -> beat on the turn -> calm end), 2 takes (~390 credits each), pick by loudness arc; cut visuals to the music.

- FILM SCORE IN CUES (user 15 Dec, #16): one cue per emotion of the story (e.g. tempt -> sad -> silence -> BOOM on the hero's 'No' ->
  build -> peak -> resolve), each a short ElevenLabs Music call (`instrumental: true`), placed with adelay + fades = exact sync.
  One long prompt with timings drifts (#16 test: peak came 5 s late). Cost ~7.5 credits / second.
