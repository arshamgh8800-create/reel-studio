# Reference 3 - THE E&S ARCHIVES FORMULA (2 films, measured 16 Dec). He wants to follow this path for the 66-day series.
Films: "I'll Start Tomorrow" (youtu.be/H1pd5DV_cv4, 3:20, 747k views) + "Just 5 More Minutes!!" (youtu.be/uHRSBmStC5g, 3:35, 302k views).
Channel = only 14.1k subs -> both are huge outliers = the FORMAT wins, not the channel size. Film 1 story beats: `ill-start-tomorrow.md`.
Learn TECHNIQUES. Never copy: the scribble-fur creature with yellow eyes, the girl in the grey hoodie, the paper look, their lines or stories.
Data source: both films downloaded (yt-dlp, 1080p) -> shot cuts (ffmpeg scene > 0.22), 1 frame per shot, captions json3,
librosa (loudness, pitch of every line, harmonic/percussive, key notes), colour per shot. Numbers below are MEASURED.

## 1. Hard numbers
| | Film 1 (Tomorrow) | Film 2 (5 More Minutes) | our EP1 v3 |
|---|---|---|---|
| length | 3:20 | 3:35 | 4:28 |
| shots | 64 | 103 | 37 |
| mean / median shot | 3.1 s / 2.0 s | 2.1 s / 1.3 s | 7.2 s (re-frames every 3.5 s inside) |
| montage cuts | 0.6-0.8 s | 0.3-0.6 s | none |
| longest hold | 14 s (the end) | 12 s (study montage) | 18.8 s |
| spoken lines | 17 | 28 (3 voices) | 21 |
| voiced time | ~60 s (30 %) | ~79 s (37 %) | ~68 s (25 %) |
| words per line | 2-7 | 2-9 | 6-12 |
| villain lines | ~8 | 9 | 12 |
| loudness | -16.6 LUFS | -14.3 LUFS | -13.8 LUFS |
| voice over music | +4.7 dB | +1.1 dB | ~+3 dB |
| silence | never (music never stops) | 1 gap of 1.4 s | none |
| SFX hits / min | ~11 (pen, alarm, bell, phone) | ~2 | ~6 |
| on-screen UI | none (no HUD, no chapter cards) | none | HUD + 6 chapter cards + 2 study cards + number screens |
| quote / end cards | 2 quote cards + 1 line | 1 line ("START NOW.") | logo hold 15 s |

## 2. Story formula (both films, same skeleton; % of runtime)
0-3 %   STAKES OBJECT in frame 1, big + plain words: sticky "Lose weight. From tomorrow: ..." / sign "EXAM: 6 DAYS".
3-5 %   The TITLE LINE is said in the first 5-8 s ("Tomorrow, we'll do it properly." / "Just five mins won't hurt.").
0-10 %  The DREAM shown once, faded (her running at sunrise) -> it returns REAL at the end.
4 %     Villain appears by second 9, behind / beside the hero, touching her (hand on shoulder, pulls blanket).
5-35 %  THE LOOP: the same small failure 3-4 times, faster each time (alarm 5:00 snooze -> phone 18:05 -> 20:40 -> 23:10;
        scroll -> clock jumps -> 5:48 a.m.). Hero vows once ("Today I start. For real.") and FAILS = the vow is not the turn.
        The COUNTER object returns: START erased on the calendar / sign 6 -> 5 -> 2 -> 1 DAYS / scale 68.4.
        The PHYSICAL METAPHOR GROWS: erased STARTs fill the calendar; the scroll strip piles up until it fills the room.
35-55 % LOW POINT: a loved one's blind kindness ("She's been studying so hard... I'm so proud of her") or the mirror
        ("Look at you") -> tears close-up -> the villain is at its BIGGEST and COMFORTS her ("Shh... it's okay. We'll start tomorrow.").
        Darkest + coldest + least saturated frames of the film (film 2: brightness 72, R-B +3). Music thins out. 1 quote card = breath.
55-60 % THE TURN = ONE TINY HONEST ACTION, not a speech: crosses out the big list, writes "Today: walk to the corner" /
        hands the phone to Mum: "Can you keep this... till Monday? I haven't studied." The villain blocks the door: she goes anyway.
60-85 % PROGRESS MONTAGE: `Day n + one tiny addition` stickies / chapter checklist ticks; the mess CLEARS; the villain SHRINKS
        each step; colours warm up (R-B +47..+61, brightest frames 173-181); music key lifts.
        ONE honest SETBACK: scale stuck at 68.4 on day 16 -> villain grows back in 2 s (cookie in hand) / "You've earned it" ->
        she refuses: "No. Not today." One missed day stays on the calendar (honesty).
85-95 % THE TEST + PAYOFF: the dream comes true (the sunrise run) / exam question 1 = the chapter she studied: "I know this one."
        Callback of the opening objects with the new meaning (mirror, alarm 6:00 "Stop" not snooze, the sign).
95-100% CODA at night: the villain is a small pet on the bed; it tries its line once more ("...Five more minutes?");
        she FLIPS its own words: "Same time tomorrow." / "Not tonight. I've got us." -> black card: "Tomorrow never comes." / "START NOW."

## 3. The villain (rules)
- = the hero's own inner voice (captions mark it "her mind"). It says "WE" ("We'll start tomorrow", "We have enough time");
  at the end she takes the "we" back ("I've got us").
- Voice: deep, slow, breathy, pitched far below hers (measured ~75 Hz vs her 220-300 Hz), quiet, close to the mic.
- It never shouts or insults (except the mirror). It PERMITS and COMFORTS: "One won't hurt", "No point starting on a Thursday",
  "Sleep... it's so comfortable", "It's too late now anyway", "You've earned it". Comfort is scarier than attack.
- SIZE = the habit's strength: tall when she waits, knee-high when she acts, grows back in 2 s at a setback. Never killed: tamed.
- Body acting: long thin arms that DO things (tuck the blanket, hand on her shoulder, block the door, hug her, push the phone).
  Fur/edge "boils" every frame (alive), appears like smoke, its eyes glow in dark shots (eyes alone in the mess = horror beat).

## 4. Writing rules
- Lines 2-9 words. Only 3 kinds: villain permission / hero admission or answer / helper kindness. No line explains a lesson.
- The lesson is said by an ACTION + one helper line ("One page at a time, okay?"), never by a narrator.
- The title phrase repeats 3-4 times (opening, loop, low, coda flipped).
- Hero lines arc: agrees ("Okay... just one") -> admits ("I did it again") -> vows and fails -> asks for help / acts -> refuses
  ("No. Not today.") -> answers the villain with its own words.
- Dramatic irony beat: someone praises her for what she has NOT done.

## 5. Picture rules
- Flat side-view stage, LOCKED camera (no handheld), a few slow push-ins. Grammar: wide room -> object insert -> face close-up
  -> POV hand insert -> back to wide. One action per shot.
- POV HAND is the second narrator: writes / erases / circles / ticks / presses Snooze or Stop / puts the phone in the drawer.
- Time is told by OBJECTS in the world: phone clock, wall clock jumping, sign countdown, calendar months, `Day n` sticky. No HUD.
- Big simple faces in close-ups for every emotion (brows, mouth, tear streams, sweat drop). Long holds only on emotion peaks.
- COLOUR SCRIPT: loop = blue/lavender night + cold phone light against a warm lamp; low point = blue-grey, dark, desaturated;
  progress = peach / cream / golden; payoff = brightest. (Measured: film 2 brightness 95 -> 72 at the low -> 173 on exam day.)
- Physical metaphor for the bad habit that grows in the room and clears with progress (scroll strip, erased STARTs).
- Texture: paper grain + vignette on every frame; thick wobbly ink outlines; soft pastel fills.
- Subtitles: small, thin, sentence case, bottom centre, ONLY the spoken lines (every voice, villain included). World text handwritten.

## 6. Sound rules
- ONE continuous soft tonal score (piano / pad, little or no drums: percussive energy 4-10 dB under harmonic), ~100-118 bpm feel.
  Film 1 stays in D major the whole way (bittersweet); film 2 starts in a dark minor colour and moves to A minor / C major
  after the turn, ends in B-flat major = THE KEY LIFTS AT THE TURN.
- Music never stops; it DIPS to near nothing at the low point (film 2: -36 / -38 dB RMS) and swells on the payoff.
- Mix: music-forward, voice only +1..+5 dB over it; whispered lines; foley on objects (pen scratch, alarm, bell, phone buzz,
  drawer); no whooshes on every cut.

## 7. Packaging (from film 2's page; film 1 the same pattern)
- TITLE = the villain's line in first person, relatable: "I'll Start Tomorrow", "Just 5 More Minutes!!".
- THUMBNAIL = a 2-word command / topic, NOT the title: "JUST START", "DOOM SCROLLING" (thick rounded font, white + 1 accent,
  dark stroke) + the physical struggle (villain pulls her back by the hoodie while she circles the date; her buried in scroll strips,
  phone glow, villain eyes in the corner). The thumbnail art is more polished than the film.
- DESCRIPTION: 3 short story lines ("Just five more minutes. That's what she said at 7 p.m. Then the sun came up.") + 1 logline
  + the slogan + chapters NAMED BY STORY BEATS ("Just one / I did it again / The days go by / Two days left / You can start now /
  Not today / Exam day", 7 chapters ~30 s each) + ONE honest question ("What time did you put your phone down last night? Be honest.")
  + the channel promise ("Every film here is about the gap between knowing what to do and doing it.") + 6 hashtags.

## 8. Gap list - our EP1 v3 against the formula (16 Dec)
1. Cuts: 7.2 s mean (37 shots) vs 2-3 s -> needs ~90-110 real shots (wide / face close-up / POV hand / object insert), montages at 0.5 s.
2. Our shadow ATTACKS ("Why bother?", "Why not quit now?") -> must COMFORT and say "we"; fewer lines (12 -> 6-8).
3. Dee's lines EXPLAIN lessons ("Missing once doesn't break a habit...") -> replace with admissions / one action / one answer.
4. HUD, 6 chapter cards, 2 study cards, number screens = UI the films never use -> time + numbers move INTO the world
   (tally paper, phone clock, a `Day n` sticky, the timer). Study = one quote-style card at the low point at most.
5. No physical metaphor of the habit that grows and clears; no counter object that returns 3 times; no dream shown at the start.
6. No setback inside the progress; no low point with a loved one / mirror; no coda flip of the villain's line.
7. Shadow has no arms and no size arc (it should shrink as he acts, grow back at a setback).
8. No subtitles for spoken lines (our "no captions" format) -> the films DO subtitle every spoken line (small, global, muted viewers).
9. Music: 3 looped cues -> one continuous score that lifts its key at the turn; voice whispered, mix music-forward.
10. Packaging: title should be the shadow's line; thumbnail a 2-word command; chapters named by story beats.
Keep (our edge, they don't have it): his REAL clips (= proof, use them as the payoff / setback inserts, not as long windows),
the 66-day real chain, the honest numbers.
