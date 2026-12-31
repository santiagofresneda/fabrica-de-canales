# Narración del canal: bloques completos, dirección emocional, control de calidad y tiempos por frase (y por palabra) para animar.
# Uso: python3 narracion.py guion.json   -> narracion.wav + tiempos.json + voz_informe.json en la carpeta actual
#
# guion.json:
# {"voz": "canal", "ritmo": 1.0,
#  "secciones": [{"id": "hook", "parrafos": ["[INCRÉDULO] ¿Este señor está vistiendo sus uvas? [PAUSA BREVE] [DIVERTIDO] Sí… una por una.",
#                                             {"voz": "ef_dora", "texto": "Otra voz (personaje)..."}]}],
#  "pronunciacion": [["Siffre", "sifr"]]}
#
# "voz": un perfil de voz/perfiles.json (canal, canal_grave, canal_joven, kokoro_plus, anterior). Sin "voz", o con "em_alex" (proyectos
#        viejos), usa el perfil activo. Una voz o mezcla de Kokoro ("ef_dora", "em_alex*0.65+am_onyx*0.35") sirve para personajes.
# Etiquetas de interpretación (nunca se pronuncian): [CURIOSIDAD] [INTRIGA] [SORPRESA] [INCRÉDULO] [SUSPENSO] [DIVERTIDO] [IRONÍA] [ASOMBRO]
#        [EXPLICACIÓN] [REVELACIÓN] [COMPLICIDAD] y [PAUSA BREVE] [PAUSA] [PAUSA LARGA]. Sin etiqueta, la emoción se decide sola.
# Números, fechas, %, unidades, siglas y marcas se leen solos (voz/normaliza.py y voz/pronunciacion.json).
import sys, os, json
AQ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQ), "voz"))
_g = json.load(open(sys.argv[1], encoding="utf-8"))
_a = json.load(open(os.path.join(sys.path[0], "perfiles.json"), encoding="utf-8"))
if (_g["voz"] if _g.get("voz") in _a["perfiles"] else _a["activo"]) == "anterior":   # la voz en uso hasta que el dueño elija otra
    import runpy
    if _g.get("voz") == "anterior":
        _g["voz"] = "em_alex"
        json.dump(_g, open("guion_anterior.json", "w"), ensure_ascii=False)
        sys.argv[1] = "guion_anterior.json"
    runpy.run_path(os.path.join(sys.path[0], "narracion_anterior.py"), run_name="__main__")
    raise SystemExit
import motor  # noqa: E402
motor.paquetes(("numpy", "numpy"), ("soundfile", "soundfile"), ("scipy", "scipy"))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import narrador as N  # noqa: E402
import maestro  # noqa: E402

g = json.load(open(sys.argv[1], encoding="utf-8"))
vz = g.get("voz")
vz = None if vz in (None, "em_alex") else vz
perfil = vz if vz in N.PF["perfiles"] else None
base = vz if vz and not perfil else None            # proyecto viejo con otra voz de Kokoro en todo el video
ritmo = g.get("ritmo", 1.0)                         # >1 = pausas más largas
extra = {a: b for a, b in g.get("pronunciacion", [])}
F, marcas = [], []
for i, sec in enumerate(g["secciones"]):
    for j, p in enumerate(sec["parrafos"]):
        texto, v = (p["texto"], p.get("voz", base)) if isinstance(p, dict) else (p, base)
        for k, f in enumerate(N.dirige(texto, p.get("emo") if isinstance(p, dict) else None)):
            f["sec"] = sec["id"]
            f["voz"] = v or perfil or N.perfil()[0]
            if v and v not in ("em_alex", *N.PF["perfiles"]):
                f["personaje"] = {"voces": v, "vel": g.get("velocidad", 1.05)}
            if k == 0 and F and f["antes"] is None:
                f["antes"] = (0.95 if j == 0 else 0.5) * ritmo
            F.append(f)
r = N.narra(F, perfil, ritmo, extra)
sr, T0 = r["sr"], 0.4
x = maestro.voz(r["x"], sr, -16)
full = np.concatenate([np.zeros(int(T0 * sr), "float32"), x, np.zeros(int(0.95 * sr), "float32")])
full = full / np.max(np.abs(full)) * 0.89
segs, ini = [], None
for i, f in enumerate(r["frases"]):
    ini = f["ini"] + T0 if ini is None else ini
    segs.append({"section": f["sec"], "text": f["texto"], "voz": f["voz"], "emo": f["emo"], "start": round(f["ini"] + T0, 3), "end": round(f["fin"] + T0, 3),
                 "palabras": [[w, round(a + T0, 3), round(b + T0, 3)] for w, a, b in f["palabras"]]})
    if i + 1 == len(r["frases"]) or r["frases"][i + 1]["sec"] != f["sec"]:
        segs.append({"section": f["sec"], "marker": "end", "start": round(ini, 3), "end": round(f["fin"] + T0 + 0.35, 3)})
        ini = None
sf.write("narracion.wav", full, sr)
json.dump(segs, open("tiempos.json", "w"), ensure_ascii=False, indent=1)
json.dump(r["informe"], open("voz_informe.json", "w"), ensure_ascii=False, indent=1)
inf = r["informe"]
print("duracion", round(len(full) / sr, 1), "s · perfil", inf["perfil"], "· error", inf["error_total"], "· voz aprobada" if inf["aprobado"] else "· REVISAR voz_informe.json")
for s in segs:
    if s.get("marker"):
        print(s["section"], s["start"], s["end"])
if inf["error_total"] > 0.22:
    raise SystemExit("La voz no pasó el control: cambia la frase o agrega la palabra a voz/pronunciacion.json")
