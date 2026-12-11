#!/bin/bash
# Uso: bash montaje.sh "Titulo del archivo final"   (en la carpeta con parte*.mp4, narracion.wav, musica.wav)
set -e
OUT="$1"
ls parte*.mp4 | sort -V | sed 's/^/file /' > lista.txt
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i lista.txt -c copy video_mudo.mp4
ffmpeg -nostdin -y -loglevel error -i video_mudo.mp4 -i narracion.wav -i musica.wav -filter_complex \
 "[1:a]aresample=48000,apad[v];[2:a]aresample=48000,volume=0.11[m];[v][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT.mp4"
ffprobe -v error -show_entries format=duration -of default=nw=1 "$OUT.mp4"
