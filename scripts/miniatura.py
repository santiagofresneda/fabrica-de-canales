# Miniatura llamativa 1280x720 (se dibuja a 1920x1080 y se reduce).
# Uso: python3 miniatura.py config.json "Miniatura - Tema.jpg"
# config.json:
# {"fondo": "#FF7A14",            color saturado y brillante (no oscuro plano)
#  "rayos": true,                 rayos de luz desde el centro
#  "imagen": "clips/foto.png",    opcional: foto/fotograma de un clip libre como fondo (en vez de color)
#  "emoji": "📦",                  objeto central (o "objeto": "ruta/png transparente")
#  "izq": {"texto": "$20", "tachado": true},     etiqueta a la izquierda (opcional)
#  "der": {"texto": "$2", "color": "#28C76F"},    etiqueta a la derecha (opcional)
#  "flecha": true,                flecha blanca de izq a der
#  "marca": "x" | "check" | null, X roja o ✓ verde junto al objeto
#  "texto": "¿CÓMO ES POSIBLE?",  2–4 palabras ENORMES que abran curiosidad (no repetir el título)
#  "color_texto": "#FFD628"}
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
from motor import emoji_layer, put, F_BOLD  # noqa: E402

W, H = 1920, 1080


def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


cfg = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]
base = hx(cfg.get("fondo", "#FF7A14"))
img = Image.new("RGBA", (W, H), base + (255,))
if cfg.get("imagen"):
    f = Image.open(cfg["imagen"]).convert("RGBA")
    s = max(W / f.width, H / f.height)
    f = f.resize((int(f.width * s), int(f.height * s)))
    img.alpha_composite(f.crop(((f.width - W) // 2, (f.height - H) // 2, (f.width + W) // 2, (f.height + H) // 2)))
if cfg.get("rayos", not cfg.get("imagen")):
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    lighter = tuple(min(255, v + 50) for v in base)
    for i in range(24):
        a0, a1 = math.radians(i * 15), math.radians(i * 15 + 7)
        d.polygon([(960, 380), (960 + 2400 * math.cos(a0), 380 + 2400 * math.sin(a0)),
                   (960 + 2400 * math.cos(a1), 380 + 2400 * math.sin(a1))], fill=lighter + (110,))
    img.alpha_composite(b)
v = Image.new("L", (W, H), 0)
dv = ImageDraw.Draw(v)
for i in range(60):
    dv.rectangle([i * 8, i * 5, W - i * 8, H - i * 5], fill=int(170 * (1 - i / 60)))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh.putalpha(v.filter(ImageFilter.GaussianBlur(40)))
img.alpha_composite(sh)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse([660, 80, 1260, 680], fill=(255, 245, 200, 200))
img.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
if cfg.get("objeto"):
    o = Image.open(cfg["objeto"]).convert("RGBA")
    o.thumbnail((520, 520))
    put(img, o, 960, 370)
elif cfg.get("emoji"):
    put(img, emoji_layer(cfg["emoji"], 250).resize((420, 420), Image.LANCZOS), 960, 370)
d = ImageDraw.Draw(img)


def etiqueta(x, txt, bg, fg, rot, tachado=False):
    f = ImageFont.truetype(F_BOLD, 100)
    t = Image.new("RGBA", (520, 200), (0, 0, 0, 0))
    dt = ImageDraw.Draw(t)
    dt.rounded_rectangle([10, 10, 510, 190], radius=40, fill=bg, outline=(20, 20, 20), width=8)
    dt.text((260, 100), txt, font=f, fill=fg, anchor="mm")
    if tachado:
        dt.line([(60, 150), (460, 50)], fill=(230, 30, 40), width=22)
    put(img, t.rotate(rot, expand=True, resample=Image.BICUBIC), x, 330)


if cfg.get("izq"):
    z = cfg["izq"]
    etiqueta(430, z["texto"], hx(z.get("color", "#FFFFFF")), (40, 40, 40) if not z.get("color") else (255, 255, 255), 8, z.get("tachado"))
if cfg.get("der"):
    z = cfg["der"]
    etiqueta(1490, z["texto"], hx(z.get("color", "#28C76F")), (255, 255, 255), -8, z.get("tachado"))
if cfg.get("flecha"):
    d.line([(640, 620), (1280, 620)], fill=(255, 255, 255), width=28)
    d.polygon([(1280, 580), (1350, 620), (1280, 660)], fill=(255, 255, 255))
if cfg.get("marca") == "x":
    d.line([(1200, 140), (1320, 260)], fill=(235, 40, 50), width=30)
    d.line([(1200, 260), (1320, 140)], fill=(235, 40, 50), width=30)
elif cfg.get("marca") == "check":
    d.ellipse([1190, 120, 1330, 260], fill=(40, 200, 110), outline=(255, 255, 255), width=8)
    d.line([(1225, 192), (1250, 220), (1295, 160)], fill=(255, 255, 255), width=18, joint="curve")
txt = cfg.get("texto", "¿POR QUÉ?")
size = 200
f = ImageFont.truetype(F_BOLD, size)
while d.textlength(txt, font=f) > W - 120 and size > 110:
    size -= 10
    f = ImageFont.truetype(F_BOLD, size)
tw = d.textlength(txt, font=f)
tx, ty = (W - tw) / 2, H - size - 130
s2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(s2).text((tx + 10, ty + 14), txt, font=f, fill=(0, 0, 0, 200), stroke_width=22, stroke_fill=(0, 0, 0, 200))
img.alpha_composite(s2.filter(ImageFilter.GaussianBlur(8)))
ImageDraw.Draw(img).text((tx, ty), txt, font=f, fill=hx(cfg.get("color_texto", "#FFD628")), stroke_width=16, stroke_fill=(10, 10, 20))
img = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
img.save(out, quality=93)
img.resize((320, 180), Image.LANCZOS).save(os.path.splitext(out)[0] + " (prueba celular).png")
print(out)
