# Ícono (800x800) y banner (2560x1440) del canal, con su propia identidad.
# Uso: python3 marca.py marca.json
# marca.json (el mismo que usa motor.py para los colores de los videos):
# {"nombre": "Ah, por eso", "resaltado": "por eso",            parte del nombre en color acento (opcional)
#  "lema": "El porqué de las cosas, explicado en minutos.",
#  "etiqueta": "NUEVO VIDEO CADA JUEVES", "extra": "+ Shorts casi todos los días",
#  "simbolo": "?",        un carácter o emoji para el ícono ("?", "!", "$", "⚡", "🌎"...)
#  "fondo1": "#0B1026", "fondo2": "#121A3A", "acento": "#FF9A3C", "texto": "#F4EFE6"}
# Banner: todo el texto queda dentro de la zona segura central 1546x423 que YouTube muestra en todos los equipos.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter  # noqa: E402
from motor import F_BOLD, F_SEMI, emoji_layer, put  # noqa: E402


def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


m = json.load(open(sys.argv[1], encoding="utf-8"))
BG, BG2, AC, TX = hx(m.get("fondo1", "#0B1026")), hx(m.get("fondo2", "#121A3A")), hx(m.get("acento", "#FF9A3C")), hx(m.get("texto", "#F4EFE6"))
sim = m.get("simbolo", "?")


def mark(size):
    """Símbolo grande en color texto con punto/halo en acento."""
    L = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    g = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([size * .2, size * .2, size * .8, size * .8], fill=AC + (90,))
    L.alpha_composite(g.filter(ImageFilter.GaussianBlur(size // 10)))
    if ord(sim[0]) > 0x2000 and not sim.isalnum():
        put(L, emoji_layer(sim, min(250, int(size * .55))).resize((int(size * .55),) * 2), size // 2, size // 2)
    else:
        f = ImageFont.truetype(F_BOLD, int(size * .62))
        ImageDraw.Draw(L).text((size / 2, size / 2), sim, font=f, fill=TX, anchor="mm")
    return L


ic = Image.new("RGBA", (800, 800), BG + (255,))
d = ImageDraw.Draw(ic)
d.ellipse([90, 90, 710, 710], outline=AC + (140,), width=4)
d.ellipse([50, 50, 750, 750], outline=TX + (30,), width=2)
put(ic, mark(560), 400, 400)
ic.convert("RGB").save("Icono del canal.png")

bn = Image.new("RGBA", (2560, 1440), BG + (255,))
d = ImageDraw.Draw(bn)
for x in range(0, 2560, 48):
    for y in range(0, 1440, 48):
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=TX + (18,))
d.arc([-300, 380, 2860, 2100], 200, 340, fill=AC + (90,), width=5)
x0, y0, sw, shh = 507, 508, 1546, 423
d.ellipse([x0 + 40, y0 + 61, x0 + 340, y0 + 361], fill=BG2, outline=AC, width=4)
put(bn, mark(260), x0 + 190, y0 + 211)
nombre, res = m.get("nombre", "Mi canal"), m.get("resaltado", "")
fT = ImageFont.truetype(F_BOLD, 130)
tx, ty = x0 + 400, y0 + 70
pre, _, post = nombre.partition(res) if res else (nombre, "", "")
d.text((tx, ty), pre, font=fT, fill=TX)
w1 = d.textlength(pre, font=fT)
if res:
    d.text((tx + w1, ty), res, font=fT, fill=AC)
    d.text((tx + w1 + d.textlength(res, font=fT), ty), post, font=fT, fill=TX)
fL = ImageFont.truetype(F_SEMI, 44)
d.text((tx, ty + 165), m.get("lema", ""), font=fL, fill=TX + (200,))
if m.get("etiqueta"):
    fE = ImageFont.truetype(F_BOLD, 28)
    ew = d.textlength(m["etiqueta"], font=fE)
    d.rounded_rectangle([tx, ty + 245, tx + ew + 52, ty + 300], radius=28, fill=AC)
    d.text((tx + 26, ty + 272), m["etiqueta"], font=fE, fill=BG, anchor="lm")
    if m.get("extra"):
        d.text((tx + ew + 80, ty + 272), m["extra"], font=ImageFont.truetype(F_SEMI, 30), fill=TX + (170,), anchor="lm")
bn.convert("RGB").save("Banner del canal.jpg", quality=93)
print("Icono del canal.png", "Banner del canal.jpg")
