#!/bin/bash
# montar.sh <video> "<nombre final>"
cd "$(dirname "$0")"; V=$1; ls ${V}_0?.mp4 | sed "s/^/file '/;s/$/'/" > l_$V.txt; [ $(wc -l < l_$V.txt) = 8 ] || { echo faltan; exit 1; }
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i l_$V.txt -i mezcla_$V.wav -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$2.mp4"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$2.mp4"
ffmpeg -nostdin -i "$2.mp4" -af volumedetect -vn -f null - 2>&1 | grep -E "mean|max"
ffmpeg -nostdin -y -loglevel error -i "$2.mp4" -vf "fps=1/1.55,scale=216:-1,tile=9x3" -frames:v 1 rev_$V.jpg
