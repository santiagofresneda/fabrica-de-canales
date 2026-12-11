#!/bin/bash
# Revisa que el entorno de Claude tenga acceso a todo lo que la fábrica necesita.
# Uso: bash revisar_red.sh
ok=0
chk() {
  code=$(curl -sS -o /dev/null -m 20 -w "%{http_code}" -A "CanalExplicadorBot/1.0" "$2" 2>/dev/null)
  if [ "$code" = "000" ] || [ -z "$code" ]; then echo "❌ $1  ($3)"; ok=1; else echo "✅ $1"; fi
}
chk "Paquetes Python (pypi)"   "https://pypi.org/simple/"            "Configuración > Capacidades: activar acceso a la red / paquetes"
chk "GitHub (modelos de voz)"  "https://github.com/"                 "permitir github.com y objects.githubusercontent.com"
chk "Antwork (publicar)"       "https://api.antwork.io/"             "permitir api.antwork.io"
chk "Wikimedia API (clips)"    "https://commons.wikimedia.org/"      "permitir commons.wikimedia.org"
chk "Wikimedia archivos"       "https://upload.wikimedia.org/"       "permitir upload.wikimedia.org"
command -v ffmpeg >/dev/null && echo "✅ ffmpeg" || { echo "❌ ffmpeg no instalado"; ok=1; }
python3 -c "import PIL, numpy, cv2" 2>/dev/null && echo "✅ Python: PIL, numpy, OpenCV" || { echo "❌ faltan librerías Python (pip install pillow numpy opencv-python-headless --break-system-packages)"; ok=1; }
exit $ok
