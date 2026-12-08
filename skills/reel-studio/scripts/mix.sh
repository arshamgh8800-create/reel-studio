#!/bin/bash
# BGVOL env = music+SFX level (default 0.6 since 8 Dec; was 0.28 = too quiet, user)
# usage: mix.sh <video_no_audio.mp4> <voice.mp3> <music_sfx.wav> <out.mp4> <total_seconds>
set -e
V="$1"; VO="$2"; BG="$3"; OUT="$4"; T="$5"
ffmpeg -y -loglevel error -i "$VO" -ac 1 -ar 44100 vo.wav
ffmpeg -y -loglevel error -i vo.wav -i "$BG" -filter_complex \
 "[0:a]volume=2.0,apad=whole_dur=$T[v];[v]asplit=2[v1][vsc];[1:a]volume=${BGVOL:-0.6}[bg];[bg][vsc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=250[duck];[v1][duck]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
 -map "[a]" -t "$T" mix.wav
ffmpeg -y -loglevel error -i "$V" -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ac 2 -movflags +faststart "$OUT"
