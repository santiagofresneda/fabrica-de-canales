import json, math, functools
from PIL import Image, ImageDraw
import os, sys
from motor import *

SEGS = json.load(open("tiempos.json"))
BEATS, ENDS = {}, {}
for s in SEGS:
    if s.get("marker"): ENDS[s["section"]] = (s["start"], s["end"])
    else: BEATS.setdefault(s["section"], []).append(s["start"])
ORDER = ["hook", "quien", "p1", "p2", "p3", "p4", "p5", "colombia", "cierre"]
TOTAL = ENDS["cierre"][1] + 1.2

def section_at(t):
    for i, sid in enumerate(ORDER):
        nxt = ENDS[ORDER[i + 1]][0] if i + 1 < len(ORDER) else 1e9
        if t < nxt: return sid
    return ORDER[-1]

# ---------- utilidades de escena ----------
def T(txt, size=64, color=WHITE, path=F_BOLD, maxw=1500): return text_layer(txt, size, color, path, maxw)
def pill(txt, color=ORANGE, fg=(20, 20, 30), size=40):
    t = text_layer(txt, size, fg, F_BOLD)
    return _pill(txt, color, fg, size)
@functools.lru_cache(maxsize=256)
def _pill(txt, color, fg, size):
    t = text_layer(txt, size, fg, F_BOLD)
    img = box_layer(t.width + 70, t.height + 30, color, radius=(t.height + 30) // 2).copy()
    img.alpha_composite(t, (35, 15)); return img
def source(fr, txt, t, start, out=None):
    a = ease_out(prog(t, start, 0.6))
    if out is not None: a *= 1 - prog(t, out, 0.3)
    put(fr, text_layer("Fuente: " + txt, 24, GREY, F_REG), 1880, 845, alpha=a, anchor="right")

def header(fr, t, b, num, title, emoji):
    """Tarjeta de entrada de cada pieza y etiqueta fija arriba a la izquierda."""
    b0, b1 = b[0], b[1]
    if t < b1 + 0.2:
        out = b1 - 0.3
        pop(fr, emoji_layer(emoji, 150), 960, 300, t, b0, out=out)
        pop(fr, T(f"PIEZA {num} DE 5", 48, ORANGE), 960, 450, t, b0 + 0.15, out=out)
        pop(fr, T(title, 100), 960, 560, t, b0 + 0.3, out=out)
        # cinco cuadros
        for i in range(5):
            col = ORANGE if i < num else PANEL
            pop(fr, box_layer(70, 70, col, radius=14), 960 + (i - 2) * 95, 720, t, b0 + 0.4 + i * 0.06, out=out)
    a = ease_out(prog(t, b1, 0.5))
    if a > 0:
        put(fr, _pill(f"PIEZA {num}/5 · {title}", ORANGE, (20, 20, 30), 30), 60, 80, alpha=a, anchor="left")

def wheel_layer(angle, size=360):
    return _wheel(size).rotate(angle, resample=Image.BILINEAR)
@functools.lru_cache(maxsize=4)
def _wheel(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cols = [ORANGE, TEAL, RED, YELLOW, GREEN, (120, 110, 255), ORANGE, TEAL]
    for i in range(8):
        d.pieslice([4, 4, size - 4, size - 4], i * 45, (i + 1) * 45, fill=cols[i], outline=WHITE, width=4)
    d.ellipse([size / 2 - 30, size / 2 - 30, size / 2 + 30, size / 2 + 30], fill=WHITE)
    return img

# ---------- escenas ----------
def hook(fr, d, t, b):
    o = b[3] - 0.2
    items = [("🎧", "US$3", "Audífonos"), ("👟", "US$5", "Tenis"), ("🍳", "< un almuerzo", "Set de cocina")]
    for i, (e, p, n) in enumerate(items):
        pop(fr, card(p, 60, 400, 400, emoji=e, esize=130, sub=n, subsize=38, fg=ORANGE), 520 + i * 440, 470, t, b[i], out=o)
    o2 = b[5] - 0.2
    pop(fr, T("¿Esto es legal?", 120), 960, 380, t, b[3], out=o2)
    pop(fr, _pill("¿Es falso?", RED, WHITE, 52), 640, 620, t, b[4], out=o2)
    pop(fr, _pill("¿Alguien pierde plata?", YELLOW, (20, 20, 30), 52), 1260, 620, t, b[4] + 0.5, out=o2)
    pop(fr, T("Un poco de las dos…", 96, ORANGE), 960, 480, t, b[5], out=b[6] - 0.2)
    pop(fr, T("5 PIEZAS", 140, WHITE), 960, 300, t, b[6])
    for i in range(5):
        pop(fr, card(str(i + 1), 64, 130, 130, color=ORANGE, fg=(20, 20, 30)), 960 + (i - 2) * 170, 520, t, b[6] + 0.3 + i * 0.15)
    pop(fr, T("🇺🇸  →  🇨🇴", 10), 0, 0, t, 1e9)  # placeholder
    pop(fr, emoji_layer("🇺🇸", 110), 820, 720, t, b[6] + 3.5)
    pop(fr, T("→", 90, GREY), 960, 712, t, b[6] + 3.8)
    pop(fr, emoji_layer("🇨🇴", 110), 1100, 720, t, b[6] + 4.2)

def quien(fr, d, t, b):
    pop(fr, _pill("No es una startup salida de la nada", PANEL, WHITE, 42), 960, 170, t, b[0], out=b[2] - 0.3)
    o = b[2] - 0.3
    pop(fr, card("PDD Holdings", 58, 560, 150, color=ORANGE, fg=(20, 20, 30)), 960, 340, t, b[1], out=o)
    if t > b[1] + 0.6 and t < o + 0.35:
        a = 1 - prog(t, o, 0.35)
        fr2 = d
        arrow(d, 860, 420, 640, 540, GREY, 8, 26, ease_out(prog(t, b[1] + 0.6, 0.5)))
        arrow(d, 1060, 420, 1280, 540, GREY, 8, 26, ease_out(prog(t, b[1] + 0.6, 0.5)))
    pop(fr, card("Pinduoduo", 52, 460, 260, emoji="🇨🇳", esize=90, sub="App gigante en China"), 600, 690, t, b[1] + 1.0, out=o)
    pop(fr, card("Temu", 52, 460, 260, emoji="🌎", esize=90, sub="Para el resto del mundo"), 1320, 690, t, b[1] + 1.6, out=o)
    # línea de tiempo
    o2 = b[4] - 0.3
    if b[2] <= t < o2 + 0.35:
        fx = ease_in_out(prog(t, b[2], 1.0))
        d.line([(300, 560), (300 + 1320 * fx, 560)], fill=GREY, width=8)
    nodes = [(420, b[2] + 0.3, "🇺🇸", "Sep. 2022", "EE. UU. · #1 en descargas"),
             (960, b[3], "🇪🇺", "Después", "Europa"),
             (1500, b[3] + 1.6, "🌎", "Luego", "México · Chile · Colombia")]
    for x, st, e, top, sub in nodes:
        pop(fr, emoji_layer(e, 100), x, 440, t, st, out=o2)
        pop(fr, box_layer(36, 36, ORANGE, radius=18), x, 560, t, st, out=o2)
        pop(fr, T(top, 44, ORANGE), x, 650, t, st + 0.15, out=o2)
        pop(fr, T(sub, 32, WHITE, F_SEMI, 420), x, 720, t, st + 0.3, out=o2)
    pop(fr, T("No están improvisando", 100), 960, 400, t, b[4])
    pop(fr, T("Exportan una fórmula que ya funcionó en el mercado más competitivo del mundo", 44, GREY, F_SEMI, 1300), 960, 580, t, b[5])

def p1(fr, d, t, b):
    header(fr, t, b, 1, "Sin intermediarios", "✂️")
    o = b[2] - 0.3
    pop(fr, card("Carcasa de celular", 56, 620, 420, emoji="📱", esize=150, sub="Costo en fábrica: US$2", subsize=44, subcolor=ORANGE), 960, 480, t, b[1], out=o)
    chain = [("🏭", "Fábrica", "US$2"), ("🚚", "Distribuidor", "US$3"), ("🏬", "Mayorista", "US$4,50"),
             ("🏪", "Tienda", "US$6,75"), ("🙋", "Tú", "US$12–15")]
    o2 = b[5] - 0.3
    xs = [240, 600, 960, 1320, 1680]
    for i, (e, n, p) in enumerate(chain):
        st = b[2] + i * 1.9
        last = i == 4
        pop(fr, card(n, 40, 300, 300, emoji=e, esize=110, sub=p, subsize=46, subcolor=RED if last else ORANGE,
                     outline=RED if last else None), xs[i], 470, t, st if not last else st, out=o2)
        if i > 0 and b[2] + i * 1.9 - 0.5 < t < o2 + 0.3:
            arrow(d, xs[i - 1] + 155, 470, xs[i] - 160, 470, GREY, 6, 18, ease_out(prog(t, st - 0.5, 0.4)))
            pop(fr, T("+50%", 34, YELLOW), (xs[i - 1] + xs[i]) / 2, 420, t, b[3] + 0.2 * i, out=o2)
    pop(fr, _pill("Cada intermediario suma su ganancia", PANEL, WHITE, 40), 960, 720, t, b[3], out=o2)
    pop(fr, T("US$2  →  US$12–15", 70, RED), 960, 210, t, b[4], out=o2)
    o3 = b[7] - 0.3
    pop(fr, card("Fábrica", 52, 420, 320, emoji="🏭", esize=130), 520, 460, t, b[5], out=o3)
    pop(fr, card("Tu celular", 52, 420, 320, emoji="📱", esize=130), 1400, 460, t, b[5] + 0.4, out=o3)
    if b[5] + 0.6 < t < o3 + 0.3:
        arrow(d, 760, 460, 1160, 460, ORANGE, 12, 34, ease_out(prog(t, b[5] + 0.6, 0.5)))
        pop(fr, T("Temu", 44, ORANGE), 960, 400, t, b[5] + 0.9, out=o3)
    pop(fr, _pill("⚠ Ejemplo ilustrativo, no son precios reales de Temu", YELLOW, (20, 20, 30), 36), 960, 720, t, b[6], out=o3)
    o4 = b[9] - 0.3
    pop(fr, T("Explica buena parte del precio…", 70), 960, 380, t, b[7], out=o4)
    pop(fr, T("…pero no todo", 100, ORANGE), 960, 540, t, b[8], out=o4)
    for i, n in enumerate(["Amazon", "AliExpress", "Mercado Libre"]):
        pop(fr, card(n, 50, 440, 180), 480 + i * 480, 460, t, b[9] + i * 0.6, out=b[10] - 0.2)
    pop(fr, T("También conectan vendedores y compradores…", 44, GREY, F_SEMI), 960, 650, t, b[9] + 2, out=b[10] - 0.2)
    pop(fr, T("La diferencia: la pieza 2 →", 90, ORANGE), 960, 470, t, b[10])

def p2(fr, d, t, b):
    header(fr, t, b, 2, "Temu pone el precio", "🏷️")
    o = b[4] - 0.3
    pop(fr, _pill("Modelo «totalmente administrado»", TEAL, (10, 20, 30), 44), 960, 200, t, b[1], out=o)
    pop(fr, card("Fábrica", 46, 340, 280, emoji="🏭", esize=110), 300, 520, t, b[2], out=o)
    pop(fr, card("Bodega de Temu", 46, 380, 280, emoji="📦", esize=110), 820, 520, t, b[2] + 1.2, out=o)
    if b[2] + 0.8 < t < o + 0.3: arrow(d, 480, 520, 620, 520, GREY, 8, 24, ease_out(prog(t, b[2] + 0.8, 0.4)))
    pop(fr, T("Temu decide:", 50, ORANGE), 1430, 330, t, b[3] - 1.2, out=o)
    for i, x in enumerate(["Precio final", "Envío", "Publicidad", "Servicio al cliente"]):
        slide(fr, _pill("✔ " + x, PANEL, WHITE, 42), 1430, 420 + i * 95, t, b[3] + i * 0.7, dx=120, out=o)
    o2 = b[7] - 0.3
    prices = [2.00, 1.95, 1.92, 1.90, 1.88, 1.85, 1.83, 1.80, 1.78, 1.75]
    for i, p in enumerate(prices):
        x = 210 + i * 167
        dim = 1.0
        if t > b[6] and i in (0, 1, 3, 6): dim = 0.25
        st = b[4] + i * 0.18
        if t >= st:
            put(fr, emoji_layer("🏭", 90), x, 440, alpha=dim * ease_out(prog(t, st, 0.4)) * (1 - prog(t, o2, 0.3)))
            put(fr, T(f"US${p:.2f}".replace(".", ","), 32, YELLOW if i == 9 else WHITE, F_SEMI), x, 530,
                alpha=dim * ease_out(prog(t, st + 0.2, 0.4)) * (1 - prog(t, o2, 0.3)))
    pop(fr, T("10 fábricas · misma carcasa", 52, GREY, F_SEMI), 960, 290, t, b[4], out=o2)
    pop(fr, _pill("«Igualen o mejoren el precio más bajo»", ORANGE, (20, 20, 30), 44), 960, 660, t, b[5], out=o2)
    pop(fr, _pill("👁 El que no baja: menos visibilidad", RED, WHITE, 40), 960, 760, t, b[6], out=o2)
    o3 = b[8] - 0.3
    pop(fr, T("SUBASTA AL REVÉS", 120, ORANGE), 960, 360, t, b[7], out=o3)
    if b[7] <= t < o3 + 0.3:
        v = 2.0 - 0.4 * ease_in_out(prog(t, b[7] + 0.5, 3.0))
        put(fr, T(f"US${v:.2f}".replace(".", ","), 110, WHITE), 960, 560, alpha=1 - prog(t, o3, 0.3))
        put(fr, emoji_layer("📉", 110), 1300, 560, alpha=1 - prog(t, o3, 0.3))
    o4 = b[10] - 0.3
    pop(fr, T("Para la fábrica", 56, TEAL), 560, 280, t, b[8], out=o4)
    for i, x in enumerate(["Sin saber de marketing", "Sin logística internacional", "Sin atender clientes en otro idioma"]):
        slide(fr, _pill("✔ " + x, PANEL, WHITE, 36), 560, 390 + i * 95, t, b[8] + 0.8 + i * 1.3, out=o4)
    pop(fr, T("El costo: su margen", 56, RED), 1400, 280, t, b[9], out=o4)
    if b[9] <= t < o4 + 0.3:
        wv = 520 - 420 * ease_in_out(prog(t, b[9] + 0.4, 2.0))
        a = 1 - prog(t, o4, 0.3)
        put(fr, box_layer(520, 90, PANEL, radius=20), 1400, 480, alpha=a)
        put(fr, box_layer(max(20, int(wv)), 90, RED, radius=20), 1140 + wv / 2, 480, alpha=a)
        put(fr, T("margen", 36, WHITE, F_SEMI), 1400, 580, alpha=a)
    pop(fr, _pill("Desde 2024: también modelos donde el vendedor controla más", TEAL, (10, 20, 30), 40), 960, 330, t, b[10])
    pop(fr, emoji_layer("🗜️", 150), 960, 540, t, b[11])
    pop(fr, T("Exprimir cada centavo", 80, ORANGE), 960, 700, t, b[11] + 0.4)

def p3(fr, d, t, b):
    header(fr, t, b, 3, "Perder plata a propósito", "💸")
    o = b[3] - 0.3
    pop(fr, T("En muchos pedidos, Temu ha perdido plata", 66, WHITE, F_BOLD, 1400), 960, 400, t, b[1], out=o)
    if b[2] <= t:
        s = 1 + 0.04 * math.sin((t - b[2]) * 6)
        p = prog(t, b[2], 0.4)
        put(fr, _pill("A PROPÓSITO", RED, WHITE, 80), 960, 600, alpha=ease_out(p) * (1 - prog(t, o, 0.3)), scale=s * (0.6 + 0.4 * back_out(p)))
    o2 = b[6] - 0.3
    pop(fr, T("Pérdida estimada por pedido (EE. UU.)", 50, GREY, F_SEMI), 960, 200, t, b[3], out=o2)
    base = 760
    for i, (lab, val, st, col) in enumerate([("WIRED", 30, b[3] + 1.0, RED), ("Goldman Sachs", 7, b[4], ORANGE)]):
        if t >= st and t < o2 + 0.3:
            a = 1 - prog(t, o2, 0.3)
            h = int(14 * val * ease_out(prog(t, st, 0.8)))
            x = 760 + i * 400
            put(fr, box_layer(220, max(2, h), col, radius=16), x, base - h / 2, alpha=a)
            put(fr, T(f"~US${val}", 60, WHITE), x, base - h - 50, alpha=a * ease_out(prog(t, st + 0.5, 0.4)))
            put(fr, T(lab, 38, WHITE, F_SEMI), x, base + 40, alpha=a)
    pop(fr, _pill("Temu lo niega", YELLOW, (20, 20, 30), 44), 1500, 400, t, b[5], out=o2)
    source(fr, "WIRED; Goldman Sachs vía The Robin Report", t, b[3] + 1, out=o2)
    o3 = b[8] - 0.3
    pop(fr, T("Gastaron fortunas para conseguir clientes", 70, WHITE, F_BOLD, 1400), 960, 480, t, b[6], out=b[7] - 0.3)
    pop(fr, emoji_layer("🏟️", 170), 520, 470, t, b[7], out=o3)
    for i, (txt, col) in enumerate([("Super Bowl 2024: 6 comerciales", WHITE), ("~US$7 millones por cada 30 s", ORANGE), ("+ millones en cupones", YELLOW)]):
        slide(fr, T(txt, 54, col), 1180, 330 + i * 130, t, b[7] + 1.2 + i * 2.6, dx=120, out=o3)
    source(fr, "AdExchanger", t, b[7] + 1, out=o3)
    o4 = 1e9
    pop(fr, T("¿Por qué?", 110, ORANGE), 960, 260, t, b[8], out=b[9] - 0.2)
    for i in range(30):
        st = b[9] + i * 0.05
        col = RED if i == 0 else PANEL
        if t > b[10]:
            turn = b[10] + 0.12 * i
            if t > turn and i > 0: col = GREEN
        x = 330 + (i % 10) * 140; y = 330 + (i // 10) * 140
        if t >= st:
            put(fr, box_layer(110, 110, col, radius=55), x, y, alpha=ease_out(prog(t, st, 0.3)))
            put(fr, T(str(i + 1), 40, WHITE), x, y - 4, alpha=ease_out(prog(t, st, 0.3)))
    pop(fr, _pill("Meta interna: ~30 compras al año por hogar", ORANGE, (20, 20, 30), 42), 960, 760, t, b[11])
    source(fr, "fuente anónima citada por WIRED", t, b[11])
    pop(fr, T("Pedido 1 = el costo de conseguirte", 44, GREY, F_SEMI), 960, 180, t, b[12])

def p4(fr, d, t, b):
    header(fr, t, b, 4, "Comprar como un juego", "🎮")
    o = b[3] - 0.3
    pop(fr, T("~30 compras al año", 80, ORANGE), 960, 340, t, b[1], out=o)
    pop(fr, T("No confía solo en los precios…", 54, GREY, F_SEMI), 960, 460, t, b[1] + 1, out=o)
    pop(fr, emoji_layer("🧠", 150), 960, 600, t, b[2], out=o)
    pop(fr, T("Confía en tu cerebro", 56), 960, 730, t, b[2] + 0.3, out=o)
    o2 = b[5] - 0.3
    if b[3] <= t < o2 + 0.3:
        a = ease_out(prog(t, b[3], 0.4)) * (1 - prog(t, o2, 0.3))
        put(fr, box_layer(440, 760, (20, 22, 40), radius=60, outline=GREY, ow=6), 960, 470, alpha=a)
        ang = -((t - b[3]) ** 1.0) * 220 * max(0.15, 1 - prog(t, b[3], 6))
        put(fr, wheel_layer(ang, 340), 960, 430, alpha=a)
        put(fr, T("▼", 50, WHITE), 960, 245, alpha=a)
        put(fr, _pill("GIRA Y GANA", ORANGE, (20, 20, 30), 40), 960, 720, alpha=a)
    side = [("🐟", "Pececito virtual", b[4] + 0.5, 330), ("⏱️", None, b[4] + 3, 520), ("📊", "Progreso", b[4] + 6, 710)]
    for e, lab, st, y in side:
        if lab:
            pop(fr, card(lab, 38, 420, 150, emoji=e, esize=60), 1480 if e != "🐟" else 440, y, t, st, out=o2)
    if b[4] + 3 <= t < o2 + 0.3:
        left = max(0, 179 - int((t - b[4] - 3)))
        a = ease_out(prog(t, b[4] + 3, 0.4)) * (1 - prog(t, o2, 0.3))
        put(fr, card(f"⏱ 0{left // 60}:{left % 60:02d}", 52, 420, 150, color=RED), 440, 560, alpha=a)
    if b[4] + 6 <= t < o2 + 0.3:
        a = ease_out(prog(t, b[4] + 6, 0.4)) * (1 - prog(t, o2, 0.3))
        put(fr, box_layer(420, 50, PANEL, radius=25), 1480, 820, alpha=a)
        put(fr, box_layer(378, 50, GREEN, radius=25), 1480 - 21, 820, alpha=a)
        put(fr, T("90%", 34, (20, 20, 30)), 1480, 818, alpha=a)
    pop(fr, card("Ofertas «solo por hoy»", 38, 420, 150, emoji="🔥", esize=60), 1480, 440, t, b[4] + 4.5, out=o2)
    o3 = b[8] - 0.3
    pop(fr, emoji_layer("🎁", 140), 960, 260, t, b[5], out=o3)
    pop(fr, T("Regalos por invitar amigos", 64), 960, 390, t, b[5] + 0.3, out=o3)
    if b[6] <= t < o3 + 0.3:
        n = min(24, int((t - b[6]) * 4) + 1)
        a = 1 - prog(t, o3, 0.3)
        for i in range(n):
            x = 300 + (i % 8) * 190; y = 520 + (i // 8) * 90
            put(fr, _pill("💬 link", TEAL if i % 3 else GREEN, (10, 20, 30), 30), x, y, alpha=a)
    pop(fr, _pill("Grupos de familia en Colombia", PANEL, WHITE, 38), 960, 820, t, b[6] + 1, out=b[7] - 0.2)
    pop(fr, _pill("Cliente nuevo sin pagar publicidad en redes ni buscadores", ORANGE, (20, 20, 30), 38), 960, 820, t, b[7], out=o3)
    pop(fr, card("Casino", 52, 460, 340, emoji="🎰", esize=150), 600, 470, t, b[8])
    pop(fr, T("=", 120, GREY), 960, 470, t, b[8] + 0.8)
    if b[8] + 1.2 <= t:
        a = ease_out(prog(t, b[8] + 1.2, 0.4))
        put(fr, box_layer(460, 340, PANEL, radius=28), 1320, 470, alpha=a)
        put(fr, wheel_layer(-(t - b[8]) * 90, 200), 1320, 430, alpha=a)
        put(fr, T("App de compras", 46), 1320, 590, alpha=a)
    pop(fr, _pill("🛒 Compras que no tenías planeadas", RED, WHITE, 42), 960, 760, t, b[9])

def p5(fr, d, t, b):
    header(fr, t, b, 5, "El hueco en la aduana", "🛃")
    o = b[4] - 0.3
    pop(fr, T("No es Temu: son las leyes de los países", 60, WHITE, F_BOLD, 1400), 960, 260, t, b[1], out=b[2] - 0.2)
    pop(fr, emoji_layer("🇺🇸", 130), 960, 300, t, b[2], out=o)
    pop(fr, T("Paquetes de menos de US$800", 64), 960, 450, t, b[2] + 0.5, out=o)
    pop(fr, T("= sin aranceles", 70, GREEN), 960, 550, t, b[2] + 1.5, out=o)
    pop(fr, _pill("Exención «de minimis»", ORANGE, (20, 20, 30), 46), 960, 690, t, b[3], out=o)
    o2 = b[6] - 0.3
    pop(fr, card("Contenedor grande", 46, 480, 380, emoji="🚢", esize=150, sub="PAGA impuestos", subsize=44, subcolor=RED), 520, 480, t, b[4], out=o2)
    if b[4] + 1.5 <= t < o2 + 0.3:
        n = min(40, int((t - b[4] - 1.5) * 8) + 1)
        a = 1 - prog(t, o2, 0.3)
        for i in range(n):
            x = 1080 + (i % 8) * 85; y = 330 + (i // 8) * 80
            put(fr, emoji_layer("📦", 64), x, y, alpha=a)
        put(fr, T("Millones de paquetitos = US$0", 44, GREEN), 1380, 770, alpha=a)
    o3 = b[9] - 0.3
    pop(fr, T("2025: el hueco se cierra para China", 66), 960, 300, t, b[6], out=o3)
    if b[7] <= t < o3 + 0.3:
        p = prog(t, b[7], 0.35)
        s = 1.8 - 0.8 * ease_out(p)
        put(fr, _pill("2 DE MAYO DE 2025", RED, WHITE, 90), 960, 520, alpha=ease_out(p) * (1 - prog(t, o3, 0.3)), scale=s)
    pop(fr, T("¿Resultado?", 80, ORANGE), 960, 220, t, b[8])
    for i, x in enumerate(["📈 Subió precios", "✋ Frenó envíos directos China → EE. UU.", "🏬 Inventario en bodegas locales"]):
        slide(fr, _pill(x, PANEL, WHITE, 44), 960, 380 + i * 120, t, b[9] + i * 1.8, out=b[10] - 0.3)
    source(fr, "CNBC; Caixin", t, b[9], out=b[10] - 0.3)
    for i in range(5):
        broken = i == 4
        pop(fr, card(str(i + 1), 64, 150, 150, color=RED if broken else ORANGE, fg=WHITE if broken else (20, 20, 30)), 960 + (i - 2) * 190, 480, t, b[10] + i * 0.12)
    if t > b[10] + 1.5:
        a = ease_out(prog(t, b[10] + 1.5, 0.3))
        put(fr, T("✕", 160, WHITE), 960 + 2 * 190, 470, alpha=a)
        put(fr, T("Una pieza se rompió", 60, RED), 960, 680, alpha=a)

def colombia(fr, d, t, b):
    o = b[3] - 0.3
    pop(fr, emoji_layer("🇨🇴", 160), 960, 280, t, b[0], out=b[2] - 0.2)
    pop(fr, T("¿Y en Colombia?", 110), 960, 480, t, b[0] + 0.2, out=b[2] - 0.2)
    pop(fr, card("Compras de hasta US$200", 60, 1100, 340, emoji="📮", esize=120, sub="Tráfico postal o envío urgente → sin IVA", subsize=42, subcolor=GREEN), 960, 470, t, b[2], out=o)
    o2 = b[4] - 0.3
    if b[3] <= t < o2 + 0.3:
        a = ease_out(prog(t, b[3], 0.4)) * (1 - prog(t, o2, 0.3))
        v = int(500 * ease_out(prog(t, b[3] + 0.3, 2.5)))
        put(fr, T(f"+{v}%", 140, ORANGE), 560, 420, alpha=a)
        put(fr, T("valor de paquetes de bajo valor\n2023 → 2026", 38, GREY, F_SEMI), 560, 560, alpha=a)
        a2 = ease_out(prog(t, b[3] + 5, 0.4)) * (1 - prog(t, o2, 0.3))
        n = int(700000 * ease_out(prog(t, b[3] + 5.2, 2.5)))
        put(fr, T(f"{n:,}+".replace(",", "."), 120, TEAL), 1380, 420, alpha=a2)
        put(fr, T("paquetes al mes desde China", 38, GREY, F_SEMI), 1380, 540, alpha=a2)
    source(fr, "La República vía El País; Portafolio (CourierBox)", t, b[3], out=o2)
    o3 = b[7] - 0.3
    steps = [("US$200", "Tope de años", WHITE, b[4]), ("US$50", "Decreto de emergencia", RED, b[4] + 2.5),
             ("✕ Corte", "Lo tumbó · abril 2026", YELLOW, b[4] + 6), ("US$200", "Vuelve el tope", GREEN, b[4] + 8.5),
             ("¿US$0?", "Ley de Rescate (propuesta)", ORANGE, b[5] + 1.5)]
    for i, (big, small, col, st) in enumerate(steps):
        x = 240 + i * 360
        pop(fr, card(big, 54, 310, 220, sub=small, subsize=28, fg=col), x, 430, t, st, out=o3)
        if i > 0 and st - 0.4 < t < o3 + 0.3:
            arrow(d, x - 360 + 160, 430, x - 160, 430, GREY, 6, 18, ease_out(prog(t, st - 0.4, 0.3)))
    pop(fr, _pill("Si se aprueba: hasta +19% más caro (IVA)", RED, WHITE, 46), 960, 680, t, b[6], out=o3)
    source(fr, "Tributi; El País; Portafolio — verificar antes de publicar", t, b[4], out=o3)
    pop(fr, card("Comprador", 50, 520, 360, emoji="🛒", esize=130, sub="Acceso a productos baratos", subsize=36, subcolor=GREEN), 560, 470, t, b[7])
    pop(fr, T("⚖️", 10), 0, 0, t, 1e9)
    pop(fr, emoji_layer("⚖️", 130), 960, 470, t, b[7] + 0.5)
    pop(fr, card("Comercio local", 50, 520, 360, emoji="🏪", esize=130, sub="Paga IVA: compite en desventaja", subsize=36, subcolor=RED,
                 outline=RED), 1360, 470, t, b[8])

def cierre(fr, d, t, b):
    o = b[2] - 0.3
    pop(fr, T("¿Cómo vende Temu tan barato?", 76, ORANGE), 960, 200, t, b[0], out=o)
    items = ["✂️ Sacar intermediarios", "🏷️ Apretar a los proveedores", "💸 Perder plata para ganarte",
             "🎮 Convertir la compra en juego", "🛃 Aprovechar la aduana"]
    for i, x in enumerate(items):
        slide(fr, _pill(f"{i + 1}. {x[2:]}", PANEL, WHITE, 44), 960, 330 + i * 105, t, b[1] + 0.6 + i * 1.6, out=o)
    o2 = b[4] - 0.3
    pop(fr, T("No es magia.", 90), 960, 380, t, b[2], out=o2)
    pop(fr, T("Tampoco necesariamente una estafa.", 56, GREY, F_SEMI), 960, 500, t, b[2] + 1.6, out=o2)
    pop(fr, _pill("🔁 Un modelo agresivo, hecho para que vuelvas", ORANGE, (20, 20, 30), 46), 960, 660, t, b[3], out=o2)
    o3 = b[5] - 0.3
    if b[4] <= t < o3 + 0.3:
        a = ease_out(prog(t, b[4], 0.4)) * (1 - prog(t, o3, 0.3))
        spin = 900 * ease_out(prog(t, b[4], 3.0))
        put(fr, wheel_layer(-spin, 380), 960, 460, alpha=a)
        put(fr, T("▼", 56, WHITE), 960, 250, alpha=a)
        put(fr, T("¿Quién gana?", 70, ORANGE), 960, 740, alpha=a * ease_out(prog(t, b[4] + 2.5, 0.4)))
    pop(fr, _pill("SUSCRÍBETE  🔔", RED, WHITE, 70), 960, 330, t, b[5])
    pop(fr, T("Cada semana: cómo funciona el dinero detrás de las empresas que usas", 44, GREY, F_SEMI, 1300), 960, 480, t, b[5] + 1)
    pop(fr, card("¿Qué empresa explicamos después?", 46, 900, 200, emoji="💬", esize=70), 960, 680, t, b[6])

SCENES = {"hook": hook, "quien": quien, "p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5, "colombia": colombia, "cierre": cierre}

# ---------- subtítulos ----------
def build_captions():
    caps = []
    for s in SEGS:
        if s.get("marker"): continue
        words = s["text"].split(); chunks = []; cur = []
        for w in words:
            cur.append(w)
            if len(" ".join(cur)) > 62: chunks.append(" ".join(cur)); cur = []
        if cur:
            if chunks and len(" ".join(cur)) < 18: chunks[-1] += " " + " ".join(cur)
            else: chunks.append(" ".join(cur))
        total = sum(len(c) for c in chunks); st = s["start"]; dur = s["end"] - s["start"]
        for c in chunks:
            e = st + dur * len(c) / total
            caps.append((st, e, c)); st = e
    return caps
CAPS = build_captions()

def draw_caption(fr, t):
    for st, e, c in CAPS:
        if st <= t < e + 0.15:
            lay = text_layer(c, 42, WHITE, F_SEMI, 1500)
            bg = box_layer(lay.width + 60, lay.height + 26, (0, 0, 0), radius=18, alpha=170)
            put(fr, bg, 960, 968); put(fr, lay, 960, 968)
            return

def render_frame(t):
    fr = background().copy()
    d = ImageDraw.Draw(fr)
    sid = section_at(t)
    SCENES[sid](fr, d, t, BEATS[sid])
    draw_caption(fr, t)
    d.rectangle([0, H - 8, int(W * t / TOTAL), H], fill=ORANGE)
    return fr.convert("RGB")
