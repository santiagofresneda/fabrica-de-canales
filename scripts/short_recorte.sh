#!/bin/bash
# Uso: bash short.sh video_final.mp4 fondo_vertical.png inicio_seg duracion_seg "Short 1.mp4"
# fondo_vertical.png = 1080x1920 con el título arriba (hecho con text_layer de motor.py)
ffmpeg -nostdin -y -loglevel error -loop 1 -i "$2" -ss "$3" -t "$4" -i "$1" -filter_complex \
 "[1:v]scale=1080:-2[v];[0:v][v]overlay=0:(H-h)/2+60:shortest=1,format=yuv420p[o]" \
 -map "[o]" -map 1:a -r 24 -c:v libx264 -preset veryfast -crf 21 -c:a aac -b:a 160k -t "$4" "$5"
