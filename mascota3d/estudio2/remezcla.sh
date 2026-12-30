#!/bin/bash
# remezcla.sh <video> "<nombre>"  → rehace solo el sonido sobre el MP4 ya renderizado (arreglos de efectos, música o volumen)
set -e; cd "$(dirname "$0")"; python3 sonido2.py "$1"; ffmpeg -nostdin -y -loglevel error -i "$2.mp4" -i mezcla_$1.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14.5:TP=-1.5:LRA=9" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$2.n.mp4"; mv "$2.n.mp4" "$2.mp4"
