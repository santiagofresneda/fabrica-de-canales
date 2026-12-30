#!/bin/bash
# Studio 2.0 · deja listo un entorno nuevo (unos 3 min). Todo gratis y sin cuentas.  bash mascota3d/estudio2/preparar.sh
set -e; cd "$(dirname "$0")/.."; RZ=$PWD
[ -d node_modules/three ] || npm install --no-audit --no-fund --silent three@0.188 esbuild @pmndrs/assets @dimforge/rapier3d-compat
python3 -c "import kokoro_onnx,sherpa_onnx,soundfile,cv2,scipy,playwright" 2>/dev/null || pip install -q --break-system-packages kokoro-onnx sherpa-onnx soundfile opencv-python-headless scipy playwright
cd estudio2; b=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $f ] || [ -s /home/claude/$f ] || [ -s /home/claude/tts/$f ] || curl -sSL -o $f $b/$f; done
if [ ! -s asr/encoder.onnx ]; then mkdir -p asr; curl -sSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-streaming-zipformer-es-kroko-2025-08-06.tar.bz2 | tar xj -C asr --strip-components=1; fi
[ -x /usr/bin/google-chrome ] || { python3 -m playwright install chromium; echo "Aviso: sin Google Chrome; corto2.py usa /usr/bin/google-chrome"; }
echo "Studio 2.0 listo en $RZ/estudio2"
