# Muñequitos 2D y escenarios para Shorts en formato "mini historia" (1080x1920), dibujados en código y gratis.
# Uso: from personajes import *   (ver references/ejemplo_short_historia.py)
# Cada canal debe dar a sus personajes un diseño PROPIO (colores, accesorio, bigote/pelo); nunca copiar personajes
# de otros canales.
import math, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os as _os
W, H = (1920, 1080) if _os.environ.get("FORMATO") == "horizontal" else (1080, 1920)
FPS = 30
K = 2  # se dibuja al doble y se reduce con LANCZOS = bordes suaves
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
OUT = (18, 18, 24)
L = 16  # grosor de contorno (a 2x)

def aa(img):
    return img.resize((img.width // K, img.height // K), Image.LANCZOS)

def _oscuro(c, f=.7):
    return tuple(int(v * f) for v in c[:3])

# ---------------------------------------------------------------- escenarios (se dibujan una vez)
def _cielo(d, w, h, arriba=(120, 185, 240), abajo=(250, 214, 170), hasta=.62):
    for y in range(h):
        f = min(1, y / (h * hasta))
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * f) for a, b in zip(arriba, abajo)))

def _nubes(d, lista):
    for cx, cy, s in lista:
        for dx, dy, r in [(-160, 30, 120), (0, 0, 170), (170, 40, 120), (60, 60, 140)]:
            r = int(r * s); x, y = cx + int(dx * s), cy + int(dy * s)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def fondo_calle(colores=((150, 72, 52), (176, 104, 70), (120, 66, 60), (190, 140, 96), (98, 84, 92)), semilla=4):
    """Calle de ciudad con edificios y adoquines en perspectiva."""
    w, h = W * K, H * K
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    _cielo(d, w, h); _nubes(d, [(500, 520, 1.0), (1700, 380, 1.3), (1150, 760, .8)])
    hor = int(h * .62); rnd = random.Random(semilla); x = -40
    while x < w:
        bw = rnd.randint(380, 560); bh = rnd.randint(900, 1500); c = colores[rnd.randrange(len(colores))]
        d.rectangle([x, hor - bh, x + bw, hor], fill=c, outline=OUT, width=10)
        d.rectangle([x - 14, hor - bh - 40, x + bw + 14, hor - bh], fill=_oscuro(c), outline=OUT, width=10)
        for wy in range(hor - bh + 90, hor - 220, 230):
            for wx in range(x + 60, x + bw - 110, 150):
                d.rounded_rectangle([wx, wy, wx + 90, wy + 140], 14, fill=(255, 224, 140), outline=OUT, width=8)
        d.rectangle([x + bw // 2 - 70, hor - 260, x + bw // 2 + 70, hor], fill=(70, 46, 40), outline=OUT, width=8)
        x += bw
    d.rectangle([0, hor, w, hor + 110], fill=(170, 165, 160), outline=OUT, width=10)
    d.polygon([(0, hor + 110), (w, hor + 110), (w, h), (0, h)], fill=(105, 100, 104))
    vp = (w // 2, hor - 300)
    for i in range(-14, 15):
        xb = w // 2 + i * 420; y0 = hor + 110
        d.line([(vp[0] + (xb - vp[0]) * (y0 - vp[1]) / (h - vp[1]), y0), (xb, h)], fill=(80, 76, 80), width=7)
    y = hor + 140; step = 40
    while y < h:
        d.line([(0, y), (w, y)], fill=(80, 76, 80), width=6); step *= 1.22; y += int(step)
    return aa(im)

def fondo_interior(pared=(236, 220, 190), piso=(160, 110, 70), ventana=True):
    """Habitación u oficina: pared, zócalo, piso de tablas en perspectiva y ventana."""
    w, h = W * K, H * K
    im = Image.new("RGB", (w, h), pared); d = ImageDraw.Draw(im)
    hor = int(h * .64)
    for x in range(0, w, 160):
        d.line([(x, 0), (x, hor)], fill=_oscuro(pared, .95), width=30)
    if ventana:
        d.rounded_rectangle([w * .12, h * .14, w * .45, h * .42], 20, fill=(150, 205, 245), outline=OUT, width=L)
        d.line([(w * .285, h * .14), (w * .285, h * .42)], fill=OUT, width=L)
        d.line([(w * .12, h * .28), (w * .45, h * .28)], fill=OUT, width=L)
    d.rectangle([0, hor - 60, w, hor], fill=_oscuro(piso, .8), outline=OUT, width=10)
    d.rectangle([0, hor, w, h], fill=piso)
    vp = (w // 2, hor - 500)
    for i in range(-10, 11):
        xb = w // 2 + i * 380
        d.line([(vp[0] + (xb - vp[0]) * (hor - vp[1]) / (h - vp[1]), hor), (xb, h)], fill=_oscuro(piso), width=8)
    return aa(im)

def fondo_campo(cielo=((110, 180, 240), (200, 230, 250)), pasto=(110, 180, 80)):
    """Exterior abierto: cielo, montañas y pasto."""
    w, h = W * K, H * K
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    _cielo(d, w, h, cielo[0], cielo[1], .6); _nubes(d, [(400, 450, 1.1), (1600, 650, .9)])
    hor = int(h * .6)
    for i, (c, a) in enumerate([((120, 150, 190), 520), ((95, 130, 110), 380)]):
        pts = [(0, hor)] + [(x, hor - a * (.5 + .5 * math.sin(x / (300 + 120 * i) + i))) for x in range(0, w + 60, 60)] + [(w, hor)]
        d.polygon(pts, fill=c, outline=OUT)
    d.rectangle([0, hor, w, h], fill=pasto)
    for x in range(0, w, 90):
        d.line([(x, hor + 40 + (x * 37) % 900), (x + 12, hor + 10 + (x * 37) % 900)], fill=_oscuro(pasto), width=8)
    return aa(im)

_bgcache = {}
def fondo_zoom(bg, z, cx, cy, blur=False):
    """Encuadre del escenario: zoom z centrado en (cx, cy). blur=True para primeros planos (profundidad)."""
    key = (id(bg), blur)
    src = _bgcache.setdefault(key, np.array(bg.convert("RGB")))
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if blur:
        sm = cv2.GaussianBlur(cv2.resize(out, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3)
        out = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
    return Image.fromarray(out).convert("RGBA")

# ---------------------------------------------------------------- personaje
_pc = {}
def personaje(expr="normal", brazo=20, ropa=(31, 58, 107), piel=(246, 206, 170), accesorio="gorra",
              color_acc=None, bigote=None, pelo=None, insignia=(240, 190, 60)):
    """Muñequito de cuerpo entero (sprite RGBA ~450x750). Pies en el borde inferior.
    expr: normal, orgullo, susto, furia, triste, quemado.  brazo: ángulo del brazo derecho (0 abajo, 90 horizontal, 150 arriba).
    accesorio: gorra, casco, boina, copa, moño, nada.  bigote/pelo: color RGB o None."""
    key = (expr, int(brazo) // 4 * 4, ropa, piel, accesorio, color_acc, bigote, pelo, insignia)
    if key in _pc: return _pc[key]
    im = Image.new("RGBA", (900, 1500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cara = {"quemado": (70, 66, 66), "furia": (214, 60, 60)}.get(expr, piel)
    mano = piel if expr != "quemado" else cara
    pant = _oscuro(ropa, .7)
    for lx in (335, 485):
        d.rectangle([lx, 1240, lx + 80, 1400], fill=pant, outline=OUT, width=L)
        d.ellipse([lx - 30, 1370, lx + 110, 1450], fill=OUT)
    d.line([(285, 800), (215, 1080)], fill=OUT, width=96); d.line([(285, 800), (215, 1080)], fill=ropa, width=64)
    d.ellipse([170, 1040, 260, 1130], fill=mano, outline=OUT, width=L)
    d.rounded_rectangle([255, 720, 645, 1270], 120, fill=ropa, outline=OUT, width=L)
    d.rectangle([265, 1080, 635, 1130], fill=OUT)
    d.rounded_rectangle([420, 1078, 480, 1132], 8, fill=insignia, outline=OUT, width=8)
    for by in (820, 920, 1010):
        d.ellipse([435, by, 465, by + 30], fill=insignia, outline=OUT, width=6)
    a = math.radians(brazo); sx, sy = 615, 800
    ex, ey = sx + 290 * math.sin(a), sy + 290 * math.cos(a)
    d.line([(sx, sy), (ex, ey)], fill=OUT, width=96); d.line([(sx, sy), (ex, ey)], fill=ropa, width=64)
    d.ellipse([ex - 48, ey - 48, ex + 48, ey + 48], fill=mano, outline=OUT, width=L)
    if pelo and accesorio in ("nada", "moño"):
        d.ellipse([190, 240, 710, 560], fill=pelo, outline=OUT, width=L)
    d.ellipse([200, 260, 700, 760], fill=cara, outline=OUT, width=L)
    if pelo and accesorio in ("nada", "moño"):
        d.chord([210, 250, 690, 620], 190, 350, fill=pelo)
    if expr not in ("quemado", "furia"):
        d.ellipse([255, 540, 335, 600], fill=(240, 150, 150)); d.ellipse([565, 540, 645, 600], fill=(240, 150, 150))
    if expr == "orgullo":
        for ox in (360, 540): d.arc([ox - 45, 450, ox + 45, 530], 200, 340, fill=OUT, width=18)
    else:
        r, pr = {"normal": (44, 20), "susto": (62, 12), "quemado": (64, 11), "furia": (40, 18), "triste": (42, 20)}[expr]
        for ox in (360, 540):
            d.ellipse([ox - r, 490 - r, ox + r, 490 + r], fill=(255, 255, 255), outline=OUT, width=10)
            d.ellipse([ox - pr, 495 - pr, ox + pr, 495 + pr], fill=OUT)
        if expr == "furia":
            d.line([(300, 410), (410, 460)], fill=OUT, width=22); d.line([(600, 410), (490, 460)], fill=OUT, width=22)
        if expr == "triste":
            d.line([(300, 450), (410, 420)], fill=OUT, width=16); d.line([(600, 450), (490, 420)], fill=OUT, width=16)
    if bigote:
        d.rounded_rectangle([340, 570, 560, 625], 26, fill=bigote if expr != "quemado" else (30, 28, 28), outline=OUT, width=10)
    if expr == "normal": d.arc([400, 600, 500, 680], 20, 160, fill=OUT, width=14)
    elif expr == "orgullo": d.chord([380, 595, 520, 700], 0, 180, fill=(150, 40, 50), outline=OUT, width=12)
    elif expr == "susto": d.ellipse([415, 630, 485, 715], fill=(120, 30, 40), outline=OUT, width=12)
    elif expr == "furia": d.rounded_rectangle([380, 640, 520, 700], 18, fill=(255, 255, 255), outline=OUT, width=12)
    elif expr == "triste": d.arc([400, 650, 500, 720], 200, 340, fill=OUT, width=14)
    else: d.ellipse([430, 640, 470, 680], fill=(20, 20, 20), outline=(200, 200, 200), width=6)
    ca = color_acc or ropa
    if expr == "quemado":
        for hx in range(270, 640, 55): d.line([(hx, 290), (hx + (hx * 7) % 50 - 25, 170)], fill=OUT, width=14)
    elif accesorio == "gorra":
        d.chord([250, 90, 650, 520], 180, 360, fill=ca, outline=OUT, width=L)
        d.rounded_rectangle([225, 290, 675, 340], 20, fill=_oscuro(ca), outline=OUT, width=L)
        d.regular_polygon((450, 210, 48), 6, fill=insignia, outline=OUT)
    elif accesorio == "casco":
        d.chord([230, 110, 670, 560], 180, 360, fill=ca, outline=OUT, width=L)
        d.rounded_rectangle([180, 315, 720, 360], 20, fill=ca, outline=OUT, width=L)
        d.rectangle([430, 120, 470, 320], fill=_oscuro(ca, .85))
    elif accesorio == "boina":
        d.ellipse([200, 200, 640, 360], fill=ca, outline=OUT, width=L)
        d.ellipse([400, 180, 440, 220], fill=ca, outline=OUT, width=10)
    elif accesorio == "copa":  # sombrero alto de copa plana con hebilla (estilo siglo XVII)
        d.rounded_rectangle([170, 300, 730, 350], 22, fill=ca, outline=OUT, width=L)
        d.polygon([(285, 310), (615, 310), (585, 40), (315, 40)], fill=ca, outline=OUT)
        d.line([(285, 310), (315, 40)], fill=OUT, width=L); d.line([(615, 310), (585, 40)], fill=OUT, width=L)
        d.line([(315, 40), (585, 40)], fill=OUT, width=L)
        d.rectangle([298, 230, 602, 290], fill=(60, 50, 40))
        d.rounded_rectangle([405, 222, 495, 298], 10, fill=None, outline=insignia, width=14)
    elif accesorio == "moño":
        d.ellipse([370, 130, 530, 290], fill=pelo or (60, 40, 30), outline=OUT, width=L)
    if expr == "furia":  # vapor de rabia
        for vx, vy in [(170, 300), (730, 300)]:
            for k in range(3):
                r = 34 + 10 * k
                d.ellipse([vx - r + k * (-30 if vx < 450 else 30), vy - r - k * 60, vx + r + k * (-30 if vx < 450 else 30), vy + r - k * 60],
                          fill=(235, 235, 240), outline=OUT, width=8)
    s = aa(im); _pc[key] = s; return s

def pegar(fr, spr, cx, pies_y, esc=1.0, ang=0.0, espejo=False):
    """Pega un sprite con sus pies (borde inferior) en (cx, pies_y)."""
    s = spr.transpose(Image.FLIP_LEFT_RIGHT) if espejo else spr
    if esc != 1.0: s = s.resize((max(1, int(s.width * esc)), max(1, int(s.height * esc))), Image.BILINEAR)
    if ang: s = s.rotate(ang, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(s, (int(cx - s.width / 2), int(pies_y - s.height)))

# Encuadres típicos para un personaje (cara centrada en 0.38·H, lejos de los subtítulos del 70 %):
#   primer plano: pegar(fr, p, W/2, H*.92, 2.0)   plano medio: pegar(fr, p, x, H*.76, 1.25)   general: esc ≈ 0.6

# ---------------------------------------------------------------- textos y efectos
_fonts = {}
def fuente(t):
    return _fonts.setdefault(t, ImageFont.truetype(FONT, t))

_cap = {}
def subtitulo(fr, txt, y=.70, tam=96):
    """Subtítulo ENORME blanco con borde negro, 2–4 palabras, al 70 % de alto."""
    if txt not in _cap:
        f = fuente(tam); lines = []; cur = ""
        for wd in txt.split():
            t = (cur + " " + wd).strip()
            if f.getlength(t) > 900 and cur: lines.append(cur); cur = wd
            else: cur = t
        lines.append(cur)
        im = Image.new("RGBA", (W, int(tam * 1.35) * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            d.text((W // 2, 20 + int(tam * 1.35) * i + tam // 2 + 7), l, font=f, anchor="mm", fill=(255, 255, 255),
                   stroke_width=tam // 9, stroke_fill=(0, 0, 0))
        _cap[txt] = im
    fr.alpha_composite(_cap[txt], (0, int(H * y)))

def trozos_subtitulos(tiempos, reemplazos=None, n=3):
    """tiempos = [[inicio, fin, frase], ...] → [(inicio, fin, "2-4 palabras"), ...] repartidos por largo."""
    out = []
    for s, e, f in tiempos:
        for a, b in (reemplazos or {}).items(): f = f.replace(a, b)
        ws = f.split(); m = n if len(ws) > 6 else len(ws)
        g = [ws[i:i + m] for i in range(0, len(ws), m)]
        if len(g) > 1 and len(g[-1]) == 1:
            ultima = g.pop(); g[-1] += ultima  # (g[-2] += g.pop() duplicaba un trozo o fallaba con 2 trozos)
        tot = sum(len(" ".join(x)) for x in g); t = s
        for x in g:
            txt = " ".join(x); dt = (e - s) * len(txt) / tot; out.append((t, t + dt, txt)); t += dt
    return out

def explosion(fr, cx, cy, p, texto="¡BUM!", destello=True):
    """Estallido de cómic; p de 0 a 1 a lo largo de ~0.45 s."""
    d = ImageDraw.Draw(fr); r = 200 + 900 * ease(p)
    for rr, col in [(r, (255, 120, 30)), (r * .7, (255, 200, 60)), (r * .4, (255, 255, 210))]:
        pts = [(cx + (rr if i % 2 == 0 else rr * .6) * math.cos(i * math.pi / 9),
                cy + (rr if i % 2 == 0 else rr * .6) * math.sin(i * math.pi / 9)) for i in range(18)]
        d.polygon(pts, fill=col, outline=OUT, width=10)
    if destello: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - p)))))
    if texto: onomatopeya(fr, texto, W / 2, H * .55)

def onomatopeya(fr, texto, x, y, tam=230, color=(255, 214, 40)):
    ImageDraw.Draw(fr).text((x, y), texto, font=fuente(tam), anchor="mm", fill=color, stroke_width=16, stroke_fill=OUT)

def humo(fr, x, y, p, n=6):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        a = i * 1.1; rr = 70 + 40 * p + 15 * i
        xx = x + 300 * math.cos(a) + 60 * p * math.cos(a); yy = y - 150 * p - 30 * i
        d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=(150, 150, 155, 200), outline=OUT, width=8)

def temblor(t, fuerza):
    r = random.Random(int(t * 1000)); return r.uniform(-fuerza, fuerza), r.uniform(-fuerza, fuerza)

def ease(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def a_bgr(fr):
    return np.array(fr.convert("RGB"))[:, :, ::-1]
