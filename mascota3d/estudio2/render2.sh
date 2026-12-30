#!/bin/bash
# render2.sh <video> "<nombre final>" [perfil]  → render en trozos con 2 procesos (se puede interrumpir y retomar), sonido y montaje
set -e; cd "$(dirname "$0")"; V=$1; F=$2; P=${3:-produccion}; N=8; T0=$(date +%s)
[ -s "$V.wav" ] && [ "$V.json" -nt "$V.sb.json" ] || [ -n "$AUDIO" ] || python3 voz2.py "$V"
[ -f "$V.sello" ] && [ "$(cat $V.sello)" = "$(cat $V.js $V.json $V.sb.json *.js 2>/dev/null | grep -v '^$' | md5sum)$P" ] || rm -f ${V}_0?.mp4 ${V}_0?.info.json
python3 - "$V" <<'X'
import sys;sys.argv=['x',sys.argv[1],'nada'];import corto2;corto2.compila()
X
rm -f $V.err; cat $V.js $V.json $V.sb.json *.js 2>/dev/null | grep -v '^$' | md5sum > $V.sello.t; echo "$(cat $V.sello.t)$P" > $V.sello; rm $V.sello.t
hilo(){ for((k=$1;k<N;k+=2)); do for i in 1 2 3; do python3 corto2.py $V v $k $N --perfil $P >> $V.log 2>&1 || true; [ -f ${V}_0$k.mp4 ] && break; done; done; }
hilo 0 & hilo 1 & wait
ls ${V}_0?.mp4 | sed "s/^/file '/;s/$/'/" > l_$V.txt; [ $(wc -l < l_$V.txt) = $N ] || { echo "faltan trozos; revisa $V.log"; exit 1; }
AU=${AUDIO:-}; [ -n "$AU" ] || { python3 sonido2.py $V; AU=mezcla_$V.wav; }
if [ -n "$AUDIO" ]; then AF=(-c:a copy); else AF=(-af "loudnorm=I=-14.5:TP=-1.5:LRA=9" -ar 48000 -c:a aac -b:a 192k); fi
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i l_$V.txt -i "$AU" -map 0:v -map 1:a -c:v copy "${AF[@]}" -shortest -movflags +faststart "$F.mp4"
echo "$(( $(date +%s)-T0 ))" > $V.seg; echo "LISTO $F.mp4 en $(cat $V.seg) s"
