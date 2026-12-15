---
name: studio
description: THE PIPELINE for every Voidmind_SRD video (Shorts + longs + 66-day episodes) - 5 engines switched on in order (script, footage, voice + build, package, export), each with a strict gate (auto checks + critic >= 8 + sign). Use whenever a video is made, re-made or re-cut, or when the user asks where a video stands.
---

# Studio pipeline - raw material in, gated output out (rule 1.11)
Command: `python3 skills/reel-studio/scripts/studio.py` (run from `skills/reel-studio/scripts/`; set `STUDIO_WORK` to the scratchpad).
One manifest per video: `skills/library/projects/<name>.json` (paths, clips, build / cover commands, publish time).

| # | engine | raw material in | output | gate (hook-enforced) | rule |
|---|---|---|---|---|---|
| 1 | SCRIPT | his facts / words, topic, parts library | scenario.md (facts, 3 hooks, tool, parts) + voice script (`reels/<name>.yaml` Shorts, `script.md` longs) | `script_gate.py` - ElevenLabs is blocked without PASS | 2.2 |
| 2 | FOOTAGE | his raw clips (Drive 66days -> WORK/raw) | trimmed, cropped, graded (NIGHT / DAY), cleaned clips + raw-vs-graded sheet | `footage_engine.py` (no face, 3-12 s, sharp, exposure) | 6.3 |
| 3 | VOICE + BUILD | PASS script, graded clips | voice (Declan Sage, 1 take) -> words -> edit, captions, music, SFX, mix (`reelkit.py` / episode engine) | `qa_gate.py` - sending a video without PASS is blocked | 1.10 |
| 4 | PACKAGE | the PASS video, script, words | covers (>= 6 long / >= 3 short -> 3 / 1) + metadata skeleton (chapters, sources, credits auto by `meta_engine.py`) + titles / description / tags / captions | `thumb_gate.py` + `meta_gate.py` - sending a non-PASS cover is blocked | 5.7, 2.6 |
| 5 | EXPORT | every gate PASS | repo copy (< 100 MB), HQ file to send, delivery package checklist | refuses while any gate is not PASS | 1.4 |

## Run it
```
studio.py new ep1 --kind long --day 1 --publish "Sun 20 Dec 18:00 Istanbul"   # manifest + scenario skeleton
studio.py status ep1          # where it stands, NEXT stage
studio.py next ep1            # runs the first stage that is not PASS (refuses to skip)
studio.py run ep1 footage     # or one stage by name
```
After each auto stage: do the critic pass the gate prints (cold viewer, every score >= 8), fix + re-run until clean,
then `--sign manual.json` on that gate. Only then the next engine starts. Never hand-edit a report.

## Rules of the pipeline
- Order is fixed: script -> footage -> voice -> build -> package -> export. A change upstream (script, clip, voice) makes
  the reports downstream STALE (sha mismatch) -> those gates run again.
- Shorts: same 5 engines, Short limits (45-55 s, re-hook by 5 s, 9:16 cover in the IG 3:4 crop, 1 cover, >= 5 titles -> 1).
- No footage in a video: set `"no_footage_reason"` in the manifest (stage = NONE), never just skip it.
- Episode / long: write `skills/reel-studio/episodes/<name>.yaml` (EPKIT, guide `references/epkit.md`), never a new Python file.
  `studio.py new NAME --kind long` already sets `"build_cmd"` (epkit render -> `{work}/<name>_hq.mp4`) and `"thumb_cmd"`.
- Cover candidates: write `skills/reel-studio/thumbs/<name>.yaml` (THUMBKIT, writes `spec.json`) -> `thumb_gate.py` on `{work}/thumbs/spec.json`.
- Critic pass on any gate: ONLY its section in `skills/studio/gates.md` (yes/no lines) + the ONE sheet the gate made; no rules-* files.
- BEFORE signing the video gate: go through `skills/studio/checklist.md` (every EP0 mistake as a yes/no line).
- Pace (rule 2.3): after the build, `retime.py in.mp4 voice.mp3 out.mp4 --max-pause 0.4 --speed 1.08` (cuts long pauses + 1.08x,
  logo hold untouched), then re-run `meta_engine.py` for the new chapter times.
- Delivery (rule 1.4) only after `export`: video + covers + publish time + full posting text IN the chat + one line
  "QA: PASS (script / footage / video / cover / metadata) + what I fixed".
- Reports: `skills/library/qa/{script,footage,thumbs,meta}/` + `skills/library/qa/<video>.json`.
