# Ejemplo completo de Short "mini historia con muñequitos" (12 s): el primer semáforo del mundo (Londres, 1868)
# explotó semanas después. Copia este archivo a la carpeta de trabajo como short.py, cambia el semáforo y los
# planos por los de tu historia, y usa tiempos.json de narracion.py (lista [inicio, fin, frase]).
# Ejecutar desde la carpeta de trabajo con:  PYTHONPATH=$CARPETA/scripts python3 short.py prueba   (hoja de fotogramas)
#                                            PYTHONPATH=$CARPETA/scripts python3 short.py          (video.mp4 sin audio)
# Luego mezcla voz + musica.wav (volumen 0.12) + efectos con ffmpeg (ver SKILL.md, modo SHORTS).
# Los hechos del guion se verifican con fuentes antes de publicar, como en cualquier video.
import json, math, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from personajes import *

TIEMPOS = json.load(open("tiempos.json"))  # 4 frases: contexto, desarrollo, suspenso, remate
CAPS = trozos_subtitulos(TIEMPOS, {"mil ochocientos sesenta y ocho": "1868"})
DUR = TIEMPOS[-1][1] + 1.0
BG = fondo_calle()
# Personaje propio del canal: policía con gorra azul y bigote café
POLI = dict(ropa=(31, 58, 107), accesorio="gorra", bigote=(110, 70, 40))

_sem = {}
def semaforo(brazos=0, luz="roja", llama=0.0):  # objeto de la historia, dibujado igual que los personajes
    key = (int(brazos) // 3 * 3, luz, round(llama, 1))
    if key in _sem: return _sem[key]
    im = Image.new("RGBA", (700, 2400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([300, 560, 400, 2340], fill=(52, 84, 70), outline=OUT, width=L)
    d.rounded_rectangle([230, 2240, 470, 2380], 20, fill=(52, 84, 70), outline=OUT, width=L)
    for yy in (900, 1400, 1900): d.rectangle([285, yy, 415, yy + 40], fill=(214, 170, 70), outline=OUT, width=10)
    for sg in (-1, 1):
        a = math.radians(brazos) * sg; pts = []
        for dx, dy in [(0, -32), (260, -32), (260, 32), (0, 32)]:
            dx *= sg; pts.append((350 + dx * math.cos(a) - dy * math.sin(a), 620 + dx * math.sin(a) + dy * math.cos(a)))
        d.polygon(pts, fill=(200, 40, 40), outline=OUT, width=L)
    d.polygon([(210, 170), (490, 170), (450, 80), (250, 80)], fill=(40, 46, 52), outline=OUT, width=L)
    d.rounded_rectangle([220, 170, 480, 520], 30, fill=(40, 46, 52), outline=OUT, width=L)
    col = (230, 50, 50) if luz == "roja" else (60, 200, 90)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([180, 180, 520, 520], fill=col + (150,))
    im = Image.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)), im); d = ImageDraw.Draw(im)
    d.ellipse([260, 220, 440, 400], fill=col, outline=OUT, width=L)
    if llama > 0:
        fh = 70 * llama
        d.polygon([(322, 470), (350, 440 - fh), (378, 470)], fill=(255, 150, 40))
        d.polygon([(336, 466), (350, 440 - fh * .55), (364, 466)], fill=(255, 235, 120))
    d.line([(400, 1700), (520, 1540)], fill=OUT, width=40); d.line([(400, 1700), (520, 1540)], fill=(140, 140, 150), width=22)
    s = aa(im); _sem[key] = s; return s

T1, T2, T3 = TIEMPOS[1][0], TIEMPOS[2][0], TIEMPOS[3][0]
def frame(t):
    # Un plano distinto cada 1–2 s: general → detalle → primer plano → acción → detalle → suspenso → estallido → remate
    if t < 2.4:
        z = 1 + .08 * t / 2.4; fr = fondo_zoom(BG, z, W / 2, H * .55)
        pegar(fr, semaforo(), W / 2, H * .9, .62 * z); pegar(fr, personaje("normal", 15, **POLI), W / 2 + 250 * z, H * .9, .62 * z)
    elif t < 3.7:
        z = 1 + .1 * ease((t - 2.4) / 1.3); fr = fondo_zoom(BG, 1.6, W / 2, H * .4, True)
        pegar(fr, semaforo(), W / 2, H * .38 + 1030 * 1.55 * z, 1.55 * z)
    elif t < T1:
        p = (t - 3.7) / (T1 - 3.7); fr = fondo_zoom(BG, 1.5, W * .3, H * .5, True)
        pegar(fr, personaje("orgullo", 120, **POLI), W / 2, H * .92 + 4 * math.sin(p * math.pi * 3), 2 + .08 * p)
    elif t < T1 + 1.7:
        tir = ease(min(1, (t - T1) / 1.7 * 1.6)); fr = fondo_zoom(BG, 1.25, W * .5, H * .6, True)
        pegar(fr, semaforo(-35 * tir, "verde" if tir > .6 else "roja"), W * .42, H * .98, .85)
        pegar(fr, personaje("normal", 125 - 50 * tir, **POLI), W * .74, H * .98, .95)
    elif t < T2:
        p = (t - T1 - 1.7) / (T2 - T1 - 1.7); z = 2.3 + .3 * ease(p); fr = fondo_zoom(BG, 2.0, W * .5, H * .35, True)
        pegar(fr, semaforo(-35, "verde", .8 + .25 * math.sin(t * 31)), W / 2, H * .36 + 1030 * z, z)
    elif t < T3:
        p = (t - T2) / (T3 - T2); fr = fondo_zoom(BG, 1.4, W * .5, H * .5, True); dx, dy = temblor(t, 10 * p)
        pegar(fr, semaforo(-35, "verde", 1 + p * .8), W * .28 + dx, H * .8, .95, dy * .3)
        pegar(fr, personaje("susto", 20, **POLI), W * .7, H * .76 + dy * .3, 1.25)
    elif t < T3 + .45:
        fr = fondo_zoom(BG, 1.4, W * .5, H * .5, True)
        pegar(fr, personaje("susto", 20, **POLI), W * .7, H * .76, 1.25); explosion(fr, W * .28, H * .3, (t - T3) / .45)
    else:
        p = t - T3 - .45; fr = fondo_zoom(BG, 1.5, W * .5, H * .45, True)
        pegar(fr, personaje("quemado", 20, **POLI), W / 2, H * .9, 1.9); humo(fr, W / 2, H * .12, p)
    for s, e, txt in CAPS:
        if s <= t < e + .05: subtitulo(fr, txt); break
    return a_bgr(fr)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prueba":
        ts = [i * DUR / 8 + .3 for i in range(8)]
        ims = [cv2.resize(frame(t), (270, 480)) for t in ts]
        cv2.imwrite("hoja.jpg", np.vstack([np.hstack(ims[:4]), np.hstack(ims[4:])]))
    else:
        vw = cv2.VideoWriter("video.mp4", cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
        for i in range(int(DUR * FPS)): vw.write(frame(i / FPS))
        vw.release(); print("ok")
