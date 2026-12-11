#!/bin/bash
# Arma fabrica-de-canales.skill: SKILL.md de arranque (se actualiza solo desde GitHub) + copia local de respaldo.
set -e
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
SALIDA="${1:-$PWD/fabrica-de-canales.skill}"
TMP="$(mktemp -d)"; D="$TMP/fabrica-de-canales"; mkdir -p "$D"
cp -r "$RAIZ/INSTRUCCIONES.md" "$RAIZ/VERSION" "$RAIZ/scripts" "$RAIZ/references" "$D/"
cp "$RAIZ/instalar/SKILL.md" "$D/SKILL.md"
find "$D" -name "__pycache__" -prune -exec rm -rf {} +
(cd "$TMP" && zip -qr "$SALIDA" fabrica-de-canales)
rm -rf "$TMP"; echo "$SALIDA"
