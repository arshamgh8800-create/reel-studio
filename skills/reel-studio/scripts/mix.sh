#!/bin/bash
# BGVOL env = music level (default 0.6 since 8 Dec; was 0.28 = too quiet, user). Longs use 1.8 (rule 3.4).
# usage: mix.sh <video_no_audio.mp4> <voice.mp3> <music.wav> <out.mp4> <total_seconds> [sfx.wav]
# sfx.wav (user 14 Dec: "the whole video has no SFX"): its OWN track, NOT ducked under the voice, level SFXVOL (default 1.0).
# Music is ducked under the voice (sidechain); SFX + transition sounds always stay audible.
set -e
V="$1"; VO="$2"; BG="$3"; OUT="$4"; T="$5"; FX="$6"
ffmpeg -y -loglevel error -i "$VO" -ac 1 -ar 44100 vo.wav
DUCK="[0:a]volume=2.0,apad=whole_dur=$T[v];[v]asplit=2[v1][vsc];[1:a]volume=${BGVOL:-0.6}[bg];[bg][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=250[duck]"
if [ -n "$FX" ] && [ -f "$FX" ]; then
  ffmpeg -y -loglevel error -i vo.wav -i "$BG" -i "$FX" -filter_complex \
    "$DUCK;[2:a]volume=${SFXVOL:-1.0}[fx];[v1][duck][fx]amix=inputs=3:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
    -map "[a]" -t "$T" mix.wav
else
  ffmpeg -y -loglevel error -i vo.wav -i "$BG" -filter_complex \
    "$DUCK;[v1][duck]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
    -map "[a]" -t "$T" mix.wav
fi
ffmpeg -y -loglevel error -i "$V" -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ac 2 -movflags +faststart "$OUT"
