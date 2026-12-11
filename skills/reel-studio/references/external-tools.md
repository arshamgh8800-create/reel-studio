# Outside skills and tools: already checked (do not re-vet)

## External skills: checked 9 Dec 2026 (the "10 skills" carousel by @thesanskaarsingh)
Installed (vetted: MIT, Markdown only, no network; folders in `skills/`, slash commands via `.claude/skills/`):
- **humanizer** (blader/humanizer) - removes STRUCTURAL AI tells (not-X-but-Y, one-line closers, triads, fake-deep
  sayings). Use on every caption / YT description / script AFTER `ig-human` (word level). Spoken punch lines that
  correct a real belief may stay.
- **marketing-psychology** (coreyhaines31/marketingskills) - 70+ biases and mental models. Use for titles, thumbnails,
  hooks (loss aversion, curiosity gap, framing, peak-end, goal-gradient) and as the BRAIN LAB topic bank (Zeigarnik,
  sunk cost, hyperbolic discounting, IKEA effect...). Never fake scarcity / urgency / social proof.
Not installed (reason):
- copywriting - landing / pricing page copy for products; we sell nothing yet (re-check when a product launches).
- social - B2B / brand organic posting; hooks and calendar are covered better by the instagram-agent pack + roadmap.
- content-strategy - B2B SEO + buyer-stage keywords; our plan = trend-scout + roadmap.
- remotion - already installed as a plugin; our engine (PIL reelkit) is faster for our look.
- canvas-design (art posters), theme-factory (slide / doc themes), frontend-design (web UI) - not our output.
- skill-creator - already installed.

## External tools: checked 9 Dec 2026 ("60 video tools" carousel by @shwetacreates, #16-60, + "9 things to study")
Facts: this cloud box has NO GPU and youtube.com is blocked (yt-dlp fails); transcripts come from vidIQ (5 credits).
Use:
- **PySceneDetect** (`pip install scenedetect opencv-python-headless`, BSD) - split the user's stock footage into
  shots when building `references/assets.md` (one row per shot, not per file). Tested: installs and imports here.
- **ACE-Step** (Apache-2.0, open music model) - later, on the user's PC if it has a GPU: own music beds per series
  (brand-style signature 5), no licence risk. NOT MusicGen (weights non-commercial).
- **Real-ESRGAN / RIFE** - only on the user's PC with a GPU, only if a footage clip is < 1440p or needs slow-mo.
- **rembg** (MIT, CPU ok) - cut-outs for thumbnails if we ever use a photo.
Skip (reason):
- TTS / voice clones (Kokoro, Coqui, Bark, CosyVoice, Fish Speech) - fixed narrator Declan Sage (never switch).
- Lip sync / AI faces / local video models (LatentSync, LivePortrait, Wan 2.2, FramePack, ComfyUI, Comfy Pilot) -
  need a GPU, and AI faces are banned in skills/rules-animation/references/brand-style.md.
- Whisper / WhisperX / whisper.cpp / YouTube transcript MCPs - ElevenLabs scribe (free) gives our word timings;
  vidIQ gives transcripts. Keep WhisperX as a fallback only.
- Editors (ffmpeg-skill, auto-editor, editly, MoviePy, Revideo, Motion Canvas, OpenMontage, FrameJam,
  HyperFrames) - reelkit already does this in our look; TTS has no silences to cut.
- App MCPs (DaVinci, After Effects, Premiere, VectCut/CapCut, OBS, Blender, Manim, TouchDesigner, Nakkas) - we
  render in code, not in desktop apps. VectCut (CapCut drafts) only if the user wants to hand-edit in CapCut.
"9 things to study" (storytelling, hook psychology, editing rhythm, pattern interrupts, curiosity gaps, emotional
triggers, open loops, captions): all already enforced by scenario-architect + hookscore + reelkit FX + ig-caption.
Lesson from both carousels: comment-KEYWORD -> auto-DM (2,680 / 17.8K comments). Plan: a free "Dee's 3 rules"
checklist sent by DM for a keyword (needs the user to set up ManyChat, free tier) - offer it with L1.
