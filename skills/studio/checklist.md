# Pre-delivery checklist (lessons from EP0, 12-14 Dec)

Every mistake EP0 had, as one yes/no line. Go through it before `qa_gate.py --sign` on EVERY video (long and Short).
A "no" means fix it first. Rule numbers point to the full rule. New mistake from the user -> add one line here + the rule.

## Script + voice
- [ ] Script gate PASS before any voice credit (2.2): hook <= 12 words (long) / <= 10 (Short), open loop in the first 15 %, re-hooks on time.
- [ ] No filler lines a viewer waits through ("Here's the thing.", "Let me explain.", "So basically"). EP0 had to cut one by hand.
- [ ] Every number in the voice has a source in `## Real facts`. Only his real life, nothing invented.
- [ ] Voice pauses tight: none over 0.4 s mid-video (`retime.py`); long pace about 160 wpm after tightening (2.3).

## Picture + pace
- [ ] No empty or placeholder frame anywhere: every "glass window" shows a REAL clip, never a "YOUR CLIP" tile (5.6). EP0 0:07 was empty.
- [ ] Something new on screen at least every 3-4 s (a cut, a pop-in, a punch-in, a caption change); no static wait (5.6).
- [ ] Captions <= 38 characters per phrase, never cut off at the edge; text inside the safe area.
- [ ] Real clips: crop shows the subject (no ceiling / floor), graded, no face / ear / neck tattoo (6.3 footage engine PASS).
- [ ] No prices, balances or money on screen. No other creators' clips or thumbnails, except a short TV glimpse with credit.
- [ ] End screen = empty page + channel logo in the centre only, 15 s hold, no boxes (he adds cards in YouTube Studio) (5.6).

## Sound (3.4 / 3.5)
- [ ] Three tracks: voice, music (ducked), SFX on its own track (NOT ducked, else they vanish). EP0 had no audible SFX.
- [ ] Music loud enough: music-only stretches 0-2 dB under the voice RMS (longs BGVOL about 3.2). EP0 music was too quiet.
- [ ] A transition sound (whoosh) on every cut, a pop on every pop-in, impact on punch-ins, riser before big beats, chime on the logo.
- [ ] Loudness -14 LUFS, true peak <= -1.5 dB, no silence gaps, no clicks at cuts.

## Package (1.4, 2.6, 5.7)
- [ ] Thumbnails through `thumb_gate.py`: >= 6 candidates -> 3 finalists (long), text readable at phone size, <= 4 words.
- [ ] Titles / description / tags through `meta_gate.py`: chapters match the FINAL timeline (re-run `meta_engine.py` after any retime), sources + credits (e.g. Khashayar Talks link) in the description.
- [ ] Meta PASS and script PASS are for the exact final files (sha); a change after signing = re-sign.
- [ ] Repo copy < 100 MB; raw footage never committed.
- [ ] Delivery in ONE reply: video, cover(s), publish time, full posting text in the chat; remind: Drive files back to Restricted.
