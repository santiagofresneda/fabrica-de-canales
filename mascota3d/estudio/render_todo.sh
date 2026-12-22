#!/bin/bash
# render_todo.sh <video>: dos procesos en paralelo por trozos
V=$1; N=8; cd "$(dirname "$0")"; rm -f ${V}_0*.mp4
hilo(){ for((k=$1;k<N;k+=2));do for i in 1 2 3;do python3 corto.py $V v $k $N 2>>$V.log && [ -f ${V}_0$k.mp4 ] && break;done;done; }
hilo 0 & hilo 1 & wait; echo LISTO $V $(date +%T) >> render.log
