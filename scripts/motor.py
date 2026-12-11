# Motor sencillo de motion graphics con PIL: capas en caché + animación por tiempo.
import math, functools, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os as _os
W, H = (1080, 1920) if _os.environ.get("FORMATO") == "vertical" else (1920, 1080)
FPS = 24
BG1 = (14, 17, 38); BG2 = (28, 22, 58)
ORANGE = (255, 122, 26); WHITE = (245, 246, 250); GREY = (150, 156, 180)
TEAL = (46, 196, 182); RED = (239, 71, 111); GREEN = (6, 214, 160); YELLOW = (255, 209, 102)
PANEL = (34, 38, 70)
# Identidad propia de cada canal: si existe marca.json en la carpeta de trabajo, sus colores
# reemplazan los de arriba ({"fondo1":"#0E1126","fondo2":"#1C163A","acento":"#FF7A1A","panel":"#222646"}).
def _hex(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
if _os.path.exists("marca.json"):
    import json as _json
    _m = _json.load(open("marca.json", encoding="utf-8"))
    BG1 = _hex(_m.get("fondo1", "#0E1126")); BG2 = _hex(_m.get("fondo2", "#1C163A"))
    ORANGE = _hex(_m.get("acento", "#FF7A1A")); PANEL = _hex(_m.get("panel", "#222646"))

F_BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
F_REG = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

@functools.lru_cache(maxsize=64)
def font(path, size):
    return ImageFont.truetype(path, size)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back_out(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, start, dur=0.5): return clamp((t - start) / dur)

@functools.lru_cache(maxsize=1)
def background():
    img = Image.new("RGB", (W, H), BG1)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        c = tuple(int(BG1[i] * (1 - k) + BG2[i] * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # rejilla tenue
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(over)
    for x in range(0, W, 80): od.line([(x, 0), (x, H)], fill=(255, 255, 255, 9))
    for y in range(0, H, 80): od.line([(0, y), (W, y)], fill=(255, 255, 255, 9))
    img = Image.alpha_composite(img.convert("RGBA"), over)
    return img

@functools.lru_cache(maxsize=256)
def emoji_layer(ch, size):
    f = font(F_EMOJI, 109)
    img = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((10, 10), ch, font=f, embedded_color=True)
    bb = img.getbbox()
    if bb: img = img.crop(bb)
    r = size / max(img.size)
    return img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS)


from fontTools.ttLib import TTFont
@functools.lru_cache(maxsize=16)
def cmap(path):
    return set(TTFont(path, fontNumber=0).getBestCmap().keys())
F_FALL = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

def _runs(line, path):
    """Divide una línea en tramos: fuente principal, Inter de respaldo o emoji."""
    runs=[]; prim=cmap(path); fall=cmap(F_FALL)
    for ch in line:
        o=ord(ch)
        if o in (0xFE0F,0x200D): 
            if runs and runs[-1][0]=="emoji": runs[-1][1]+=ch
            continue
        kind = "main" if o in prim else ("fall" if o in fall and o < 0x2600 else "emoji")
        if runs and runs[-1][0]==kind: runs[-1][1]+=ch
        else: runs.append([kind,ch])
    return runs

def _line_width(line, f, ff, size, path):
    w=0
    for k,s in _runs(line,path):
        if k=="main": w+=f.getlength(s)
        elif k=="fall": w+=ff.getlength(s)
        else: w+=size*1.05*len([c for c in s if ord(c) not in (0xFE0F,0x200D)])
    return w

@functools.lru_cache(maxsize=2048)
def text_layer(txt, size, color=WHITE, path=F_BOLD, maxw=None, align="center", spacing=1.15):
    f = font(path, size); ff = font(F_FALL, size)
    lw = lambda s: _line_width(s, f, ff, size, path)
    lines = []
    if maxw:
        for para in txt.split("\n"):
            words = para.split(" "); cur = ""
            for w in words:
                test = (cur + " " + w).strip()
                if lw(test) <= maxw or not cur: cur = test
                else: lines.append(cur); cur = w
            lines.append(cur)
    else:
        lines = txt.split("\n")
    lh = int(size * spacing)
    widths = [int(lw(l)) for l in lines]
    w = max(widths) + 8; h = lh * len(lines) + int(size * 0.35)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        x = {"center": (w - widths[i]) // 2, "left": 0, "right": w - widths[i]}[align]
        y = i * lh
        for k,s in _runs(l,path):
            if k=="main": d.text((x,y), s, font=f, fill=color); x+=f.getlength(s)
            elif k=="fall": d.text((x,y), s, font=ff, fill=color); x+=ff.getlength(s)
            else:
                for ch in re.findall(r".[\ufe0f\u200d]*", s):
                    e=emoji_layer(ch, int(size*0.95)); img.alpha_composite(e,(int(x), int(y+size*0.18))); x+=size*1.05
    return img

@functools.lru_cache(maxsize=512)
def box_layer(w, h, color, radius=28, outline=None, ow=4, alpha=255):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=color + (alpha,),
                        outline=(outline + (255,)) if outline else None, width=ow if outline else 0)
    return img

def put(frame, layer, cx, cy, alpha=1.0, scale=1.0, anchor="center"):
    """Pega una capa centrada en (cx,cy) con opacidad y escala."""
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.01:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer = layer.copy(); layer.putalpha(a)
    if anchor == "center": x, y = int(cx - layer.width / 2), int(cy - layer.height / 2)
    elif anchor == "left": x, y = int(cx), int(cy - layer.height / 2)
    else: x, y = int(cx - layer.width), int(cy - layer.height / 2)
    frame.alpha_composite(layer, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

def pop(frame, layer, cx, cy, t, start, dur=0.45, out=None, dy=40):
    """Entrada con rebote; salida opcional con desvanecido."""
    p = prog(t, start, dur)
    if p <= 0: return
    a = ease_out(p); s = 0.6 + 0.4 * back_out(p)
    if out is not None:
        q = prog(t, out, 0.35); a *= 1 - q
    put(frame, layer, cx, cy + (1 - ease_out(p)) * dy, alpha=a, scale=s)

def slide(frame, layer, cx, cy, t, start, dur=0.5, dx=-120, out=None):
    p = prog(t, start, dur)
    if p <= 0: return
    a = ease_out(p)
    if out is not None: a *= 1 - prog(t, out, 0.35)
    put(frame, layer, cx + (1 - ease_out(p)) * dx, cy, alpha=a)

def arrow(d, x1, y1, x2, y2, color=GREY, width=8, head=24, frac=1.0):
    x2 = x1 + (x2 - x1) * frac; y2 = y1 + (y2 - y1) * frac
    if frac <= 0.02: return
    d.line([(x1, y1), (x2, y2)], fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45))
    p2 = (x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45))
    d.polygon([(x2, y2), p1, p2], fill=color)

@functools.lru_cache(maxsize=1024)
def card(txt, size=44, w=None, h=None, color=PANEL, fg=WHITE, outline=None, path=F_BOLD, emoji=None, esize=90, sub=None, subsize=30, subcolor=GREY):
    """Tarjeta con emoji opcional, texto y subtítulo."""
    t = text_layer(txt, size, fg, path, maxw=(w - 40) if w else None)
    parts = []
    if emoji: parts.append(emoji_layer(emoji, esize))
    parts.append(t)
    if sub: parts.append(text_layer(sub, subsize, subcolor, F_SEMI, maxw=(w - 40) if w else None))
    gap = 14
    ch = sum(p.height for p in parts) + gap * (len(parts) - 1)
    cw = max(p.width for p in parts)
    w = w or cw + 70; h = h or ch + 60
    img = box_layer(w, h, color, outline=outline).copy()
    y = (h - ch) // 2
    for p in parts:
        img.alpha_composite(p, ((w - p.width) // 2, y)); y += p.height + gap
    return img


# ---------- Clips reales dentro de una escena ----------
# Uso en escenas.py:   clip(fr, "clips/puerto_h.mp4", t, inicio=b[2], fin=b[4])
# Pinta el clip (ya recortado a W x H con clips.py) a pantalla completa entre inicio y fin, con oscurecido
# para que el texto encima se lea. Después dibuja encima la cifra con dato(fr, "40 %", "de lo que compras…").
_CLIPS = {}


def _clip_frames(path):
    if path not in _CLIPS:
        import cv2
        cap = cv2.VideoCapture(path)
        frames = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            frames.append(f)
        fps = cap.get(cv2.CAP_PROP_FPS) or 24
        _CLIPS[path] = (frames, fps)
    return _CLIPS[path]


def clip(fr, path, t, inicio, fin, oscuro=0.35, fundido=0.35):
    if not (inicio <= t < fin):
        return False
    import cv2
    frames, fps = _clip_frames(path)
    if not frames:
        return False
    i = min(len(frames) - 1, int((t - inicio) * fps) % len(frames))
    f = cv2.cvtColor(frames[i], cv2.COLOR_BGR2RGB)
    if f.shape[1] != W or f.shape[0] != H:
        f = cv2.resize(f, (W, H))
    img = Image.fromarray(f).convert("RGBA")
    if oscuro:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * oscuro))))
    a = min(1, (t - inicio) / fundido, (fin - t) / fundido)
    if a < 1:
        img.putalpha(int(255 * max(0, a)))
    fr.alpha_composite(img)
    return True


def dato(fr, cifra, texto="", y=None, color=None):
    """Cifra grande + texto, sobre una tarjeta semitransparente (para poner encima de un clip real)."""
    y = y if y is not None else int(H * 0.42)
    c1 = text_layer(cifra, 150 if W > H else 130, color or ORANGE, F_BOLD)
    c2 = text_layer(texto, 46, WHITE, F_SEMI, int(W * 0.8)) if texto else None
    w = max(c1.width, c2.width if c2 else 0) + 100
    h = c1.height + (c2.height + 20 if c2 else 0) + 70
    put(fr, box_layer(w, h, (10, 12, 25), radius=28, alpha=190), W // 2, y)
    put(fr, c1, W // 2, y - (c2.height // 2 + 10 if c2 else 0))
    if c2:
        put(fr, c2, W // 2, y + c1.height // 2 + 10)
