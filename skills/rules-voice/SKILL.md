---
name: rules-voice
description: Voiceover and sound rules for Voidmind_SRD videos - the fixed ElevenLabs narrator and character voices, credit alarm, voice file + word timings, pace, mix levels, SFX and music. Use before any voice generation, audio mix or sound design.
---

# Chapter 3 - Voice & sound   · index: `skills/RULEBOOK.md`

## 3.1 Voices
- Narrator (fixed forever, never test / suggest another): ElevenLabs `creative_generate_speech`, **Declan Sage `kqVT88a5QfII1HNAEPTJ`**, `eleven_v4`, `generations_count: 1`. One flow per video.
- Never re-run a generation to retry. Cost ~1.07 cr / char (~890 / min; Short ~1,150, 7-min long ~6,200).
- CREDIT ALARM: `account_get_usage` before every voice call; if it won't cover the job, STOP: "credits are out, refresh the ElevenLabs account" (+ left / needed). Long text: `estimate_only` first.
- Longs: voice in parts split at chapters, same prompt start, loudnorm, join with 0.4 s gap. Longs keep the narrator with ~30 % fewer words + wordless stretches.
- NO-NARRATOR TEST: Shorts #16, #18, #19 without narrator (episode cuts keep the long's voice). Compare with #12-14 (avg % viewed, stayed-to-watch, rewatch) 48 h after #19 -> he decides.
- THE SHADOW'S VOICE IS FIXED FOREVER (user 17 Dec): **Grav `6qtlupOXBYtv2nYY2VgL`**, `eleven_v4`, soft, calm, warm, deceiving (it comforts and says "we", never shouts / growls / sounds evil).
  Same voice, same tag `[softly]` at the start, no other emotion tags, in EVERY video and every scene: ALL shadow lines of a video in ONE take, cut by word timings
  (never one generation per line: that is what made it sound different from clip to clip). Never test / suggest another shadow voice.
- Silent-story character voices (`eleven_v4`): the Glow / shadow = Grav (above), black smoke cloud + red words;
  Dee = **Lip `DGqQmo441r9TwJq0migX`**, few lines (agree -> refuse -> flip its word), white cloud + ink words. Any laugh / sigh / growl shown is heard. Music ducks to 50 % under them.

## 3.2 Voice file + word timings
- curl `content_url` into `media/<kind>/<name>/`. Use the `words` in the speech result; scribe (`creative_transcribe_audio`) costs ~300 cr / 55 s.
- Drop `[tag]` words; merge spoken numbers into one token ("a hundred forty-two" -> "142"). Scene start = first word - 0.12 s.

## 3.3 Pace
Shorts narration x1.08 (reelkit `speed: 1.08`). Longs `speed: 1.0` then `retime.py` (rule 2.3).

## 3.4 Mix (`scripts/mix.sh`)
- THREE tracks: voice (+6 dB), music (ducked, ratio 2.5), SFX on its OWN un-ducked track (6th arg `sfx.wav`, `SFXVOL`); limiter.
- `BGVOL` 0.6 Shorts; 3.2 for longs with a calm score (music-only stretches 0-2 dB under voice RMS). Music always heard, never covers a word.
- SFX: transitions ~-10 dB under voice, impacts ~voice level. Final ~-17 LUFS, peak < -1 dB.

## 3.5 SFX
- (user 17 Dec, EP1: "SFX are bad, change the pen sound, use varied sounds") Library now has code-made `pen` (soft felt-tip strokes, NEVER the old `scratch`), `paper`, `whoosh_soft`, `whoosh_low`, `click`, `heartbeat`, `snap`, `riser`, `vibrate`. Also `step` (footsteps on EVERY walk, ~1.8 / s for Dee), `clock` (tick-tock on every clock / running timer on screen); `pen` = soft ballpoint, gain ~0.14. Never the same SFX twice in a row; vary whoosh soft/low. A sound-only fix = remix audio (`style_e.py EP WORK audio`) + mux with `-c:v copy`: no re-render (~1 min).
Every edit has all four (checked in the video gate): (1) music for the whole video (except a planned silence before the realisation);
(2) a transition sound on EVERY cut; (3) short SFX on every pop-in / text / card and real actions; (4) impact on each chapter's key moment + riser ~1 s before reveals + soft chime on the logo.
- (user 17 Dec, smoke2: "SFX are silly") one SFX of its own for EVERY action, real recordings first (`sfx/v_*.mp3`, vidIQ sound library, free search; the s3 host must be allowed in settings).
- Shorts: `ui.build_audio` kinds pop click ding thud tick whoosh whip snap impact riser glitch swipe type cash heartbeat; glitch on temptation, ding / cash on a win.
- Longs: add ambient (clock, rain, steps, door, room tone).
- STYLE E: real foley only on real events (pen, page, door, timer, phone buzz), not a pop on every motion; night = quiet room tone.
- SOUND LIBRARY (user 16 Dec): `skills/reel-studio/assets/sound/` (`sfx/`, `music/`, catalogue `index.md`). Search it FIRST; make a sound only when nothing fits
  (ElevenLabs SFX 8 cr each, music 225 cr per 30 s cue), then save it there + one row in `index.md` so every later video reuses it. Never in a video folder.
  SFX files: peak -1 dB + trailing silence cut; level per video in the episode's `SFX_GAIN` (SFX under the voice, a boom max ~3 dB over).
  DRIVE COPY (user 16 Dec): every new sound also goes to Google Drive `66days/Voidmind sound library/` (sfx/, music/, index.md) - same name.

## 3.6 Music
- Only our own / licensed music. Default: ElevenLabs Music `instrumental: true` (~7.5 cr / s).
- FILM SCORE IN CUES: one short cue per emotion (tempt -> sad -> silence -> BOOM on the hero's "No" -> build -> peak -> resolve), placed with adelay + fades. One long timed prompt drifts; don't.
- Longs: slow ambient piano / pad, warm swell at the resolution; silence before the realisation. The old EP0 synth loop is rejected.
- PC-only (GPU via Remote Control): ACE-Step.
