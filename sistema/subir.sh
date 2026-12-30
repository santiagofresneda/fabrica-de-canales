#!/bin/bash
# subir.sh <clave> "<archivo.mp4>"  → deja el video en una dirección pública gratis (rama «entregas» de este repositorio) y muestra url, bytes y sha256.
# La rama guarda solo los 12 videos más recientes, en un único commit, para no engordar el repositorio.
set -e; K=$1; F=$(realpath "$2"); [ $(stat -c %s "$F") -lt 99000000 ] || { echo "Pesa más de 99 MB: recomprime"; exit 1; }
cd "$(dirname "$0")/.."; U=$(git remote get-url origin); T=$(mktemp -d)
git clone -q --depth 1 --branch entregas "$U" "$T" 2>/dev/null || { git init -q "$T"; git -C "$T" remote add origin "$U"; }
cp "$F" "$T/$K.mp4"; touch "$T/$K.mp4"; cd "$T"; [ -f orden.txt ] || : > orden.txt; { echo "$K"; grep -vx "$K" orden.txt || true; } | head -12 > o.n; mv o.n orden.txt
for v in *.mp4; do grep -qx "${v%.mp4}" orden.txt || rm -f "$v"; done
git config user.name "$(git -C "$OLDPWD" log -1 --format=%an)"; git config user.email "$(git -C "$OLDPWD" log -1 --format=%ae)"
git checkout -q --orphan nueva; git add -A; git commit -qm "Videos listos para publicar"; git push -qf origin nueva:entregas; C=$(git rev-parse HEAD); cd /; rm -rf "$T"
R=$(echo "$U" | sed -E 's#.*github.com[:/]##;s#\.git$##;s#^.*/git/##'); echo "url=https://raw.githubusercontent.com/$R/entregas/$K.mp4"; echo "bytes=$(stat -c %s "$F")"; echo "sha256=$(sha256sum "$F" | cut -d' ' -f1)"
