# Subtítulos .srt desde CAPS de escenas.py (ejecutar en la carpeta del video).
# Uso: python3 srt.py "Subtitulos - Tema.srt"
import sys, os
sys.path.insert(0, os.getcwd())
from escenas import CAPS  # noqa: E402


def ts(s):
    h, m = int(s // 3600), int(s % 3600 // 60)
    return f"{h:02d}:{m:02d}:{int(s % 60):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


with open(sys.argv[1], "w", encoding="utf-8") as f:
    for i, (a, b, c) in enumerate(CAPS):
        f.write(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{c}\n\n")
print(sys.argv[1], len(CAPS), "líneas")
