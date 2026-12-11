# Narración gratis con Kokoro (Apache 2.0): frases con tiempos para animar al ritmo de la voz.
# Uso: python3 narracion.py guion.json   -> narracion.wav + tiempos.json en la carpeta actual
#
# guion.json:
# {"voz": "em_alex", "velocidad": 1.05,
#  "secciones": [{"id": "hook", "parrafos": ["Texto...", {"voz": "ef_dora", "texto": "Otra voz..."}]}],
#  "pronunciacion": [["2026", "dos mil veintiséis"], ["WiFi", "guaifai"]]}
#
# Voces en español: em_alex (hombre), ef_dora (mujer), em_santa (Papá Noel, solo Navidad).
# Mezcla de voces: "em_alex*0.65+am_onyx*0.35" (más grave). Úsala solo si alguien la escuchó antes.
import sys, os, re, json, subprocess
MODEL_DIR = os.path.expanduser("~/kokoro")
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


def setup():
    try:
        import kokoro_onnx, soundfile  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages",
                        "kokoro-onnx", "soundfile"], check=True)
    os.makedirs(MODEL_DIR, exist_ok=True)
    for f in ["kokoro-v1.0.onnx", "voices-v1.0.bin"]:
        p = os.path.join(MODEL_DIR, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            subprocess.run(["curl", "-sSL", "-m", "900", "-o", p, URL + f], check=True)


setup()
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from kokoro_onnx import Kokoro  # noqa: E402

g = json.load(open(sys.argv[1], encoding="utf-8"))
SAY = g.get("pronunciacion", [])
VOZ = g.get("voz", "em_alex")
VEL = g.get("velocidad", 1.05)
k = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
_cache = {}


def voice(spec):
    """'em_alex' o una mezcla 'em_alex*0.65+am_onyx*0.35'."""
    if spec in _cache:
        return _cache[spec]
    if "+" in spec or "*" in spec:
        v = None
        for part in spec.split("+"):
            name, _, w = part.strip().partition("*")
            s = k.get_voice_style(name.strip()) * float(w or 1)
            v = s if v is None else v + s
    else:
        v = spec
    _cache[spec] = v
    return v


def spoken(t):
    for a, b in SAY:
        t = t.replace(a, b)
    return t


def sentences(p):
    return [s for s in re.split(r"(?<=[.?!…])\s+(?=[¿¡A-ZÁÉÍÓÚÑ])", p) if s.strip()]


SR = 24000
audio, segs, t = [], [], 0.0


def silence(sec):
    global t
    audio.append(np.zeros(int(SR * sec), dtype=np.float32))
    t += sec


silence(0.4)
for sec in g["secciones"]:
    st = t
    for p in sec["parrafos"]:
        texto, vz = (p["texto"], p.get("voz", VOZ)) if isinstance(p, dict) else (p, VOZ)
        for s in sentences(texto):
            a, _ = k.create(spoken(s), voice=voice(vz), speed=VEL, lang="es")
            a = a.astype(np.float32)
            idx = np.where(np.abs(a) > 0.01)[0]
            if len(idx):
                a = a[max(0, idx[0] - 240):idx[-1] + 480]
            segs.append({"section": sec["id"], "text": s, "voz": vz,
                         "start": round(t, 3), "end": round(t + len(a) / SR, 3)})
            audio.append(a)
            t += len(a) / SR
            silence(0.28)
        silence(0.35)
    segs.append({"section": sec["id"], "marker": "end", "start": round(st, 3), "end": round(t, 3)})
    silence(0.6)

full = np.concatenate(audio)
full = full / np.max(np.abs(full)) * 0.89
sf.write("narracion.wav", full, SR)
json.dump(segs, open("tiempos.json", "w"), ensure_ascii=False, indent=1)
print("duracion", round(t, 1), "s")
for s in segs:
    if s.get("marker"):
        print(s["section"], s["start"], s["end"])
