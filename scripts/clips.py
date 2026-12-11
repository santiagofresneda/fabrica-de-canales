# Clips reales gratis (B-roll) con licencia libre: Pexels / Pixabay (si hay clave) o Wikimedia Commons (sin clave).
#
# Buscar:    python3 clips.py buscar "port containers" --n 8          -> lista candidatos (y candidatos.json)
# Bajar:     python3 clips.py bajar 3 --nombre puerto                  -> descarga el candidato 3 a clips/puerto.<ext>
# Recortar:  python3 clips.py recortar clips/puerto.webm 12.5 4.2 h    -> clips/puerto_h.mp4 (h=1920x1080, v=1080x1920)
# Créditos se acumulan en creditos.txt (pégalos en la descripción del video).
#
# Reglas: solo dominio público, CC0, CC BY, CC BY-SA, o licencia Pexels/Pixabay. Se descartan títulos con
# marcas/aerolíneas/personas famosas (lista NEGRA abajo); revisa además un fotograma antes de usarlo.
import sys, os, json, time, hashlib, subprocess, urllib.request, urllib.parse, urllib.error, re

UA = {"User-Agent": "CanalExplicadorBot/1.0 (video educativo; contacto en la descripcion del canal)"}
LIBRES = ("public domain", "cc0", "cc by 2.0", "cc by 3.0", "cc by 4.0", "cc by-sa 2.0", "cc by-sa 3.0",
          "cc by-sa 4.0", "pdm", "pd-")
NEGRA = re.compile(r"airlines?|airways|coca|pepsi|nike|adidas|apple|samsung|mcdonald|starbucks|amazon|walmart|"
                   r"tesla|toyota|ford|disney|netflix|google|microsoft|ikea|shell|delta|united|american|lufthansa|"
                   r"emirates|ryanair|avianca|latam|iberia|trump|biden|obama|messi|ronaldo|taylor swift|elon musk",
                   re.I)


def get(url, binario=False, intentos=10):
    for i in range(intentos):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180)
            return r.read() if binario else json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(int(e.headers.get("retry-after") or 8) + 4)
                continue
            raise
        except urllib.error.URLError as e:
            if "403" in str(e) or "Tunnel" in str(e):
                sys.exit("RED BLOQUEADA: permite commons.wikimedia.org y upload.wikimedia.org "
                         "(o pexels.com / pixabay.com) en Configuración > Capacidades.")
            time.sleep(5)
    sys.exit("Límite de peticiones: inténtalo en unos minutos o usa animación.")


def buscar(q, n=8):
    res = []
    if os.environ.get("PEXELS_API_KEY"):
        req = urllib.request.Request("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
            {"query": q, "per_page": n}), headers={**UA, "Authorization": os.environ["PEXELS_API_KEY"]})
        for v in json.loads(urllib.request.urlopen(req, timeout=60).read())["videos"]:
            f = max((f for f in v["video_files"] if (f.get("height") or 0) <= 1080), key=lambda f: f.get("height") or 0)
            res.append({"titulo": v["url"], "url": f["link"], "licencia": "Pexels License",
                        "autor": v["user"]["name"], "pagina": v["url"], "dur": v["duration"]})
    elif os.environ.get("PIXABAY_API_KEY"):
        d = get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
            {"key": os.environ["PIXABAY_API_KEY"], "q": q, "per_page": max(3, n)}))
        for v in d["hits"]:
            res.append({"titulo": v["tags"], "url": v["videos"]["large"]["url"] or v["videos"]["medium"]["url"],
                        "licencia": "Pixabay Content License", "autor": v["user"], "pagina": v["pageURL"],
                        "dur": v["duration"]})
    else:
        d = get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
            "action": "query", "generator": "search", "gsrsearch": f"filetype:video {q}", "gsrnamespace": 6,
            "gsrlimit": n * 2, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mediatype", "format": "json"}))
        for p in (d.get("query") or {}).get("pages", {}).values():
            ii = p["imageinfo"][0]
            m = ii.get("extmetadata", {})
            lic = (m.get("LicenseShortName", {}).get("value") or "").strip()
            if not lic.lower().startswith(LIBRES) or NEGRA.search(p["title"]):
                continue
            nombre = p["title"].split(":", 1)[1].replace(" ", "_")
            h = hashlib.md5(nombre.encode()).hexdigest()
            q_ = urllib.parse.quote(nombre)
            base = f"https://upload.wikimedia.org/wikipedia/commons/transcoded/{h[0]}/{h[:2]}/{q_}/{q_}"
            autor = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "desconocido")).strip()[:80]
            res.append({"titulo": p["title"], "url": base + ".720p.vp9.webm", "url_480": base + ".480p.vp9.webm",
                        "licencia": lic, "autor": autor, "pagina": ii.get("descriptionurl", ""),
                        "dur": float(m.get("Duration", {}).get("value") or 0)})
    res = res[:n]
    json.dump(res, open("candidatos.json", "w"), ensure_ascii=False, indent=1)
    for i, r in enumerate(res):
        print(i, "|", r["titulo"][:70], "|", r["licencia"], "|", r["autor"][:30])
    if not res:
        print("Sin resultados libres: prueba otra palabra (en inglés suele dar más) o usa animación.")


def bajar(i, nombre):
    r = json.load(open("candidatos.json"))[int(i)]
    os.makedirs("clips", exist_ok=True)
    ext = ".webm" if r["url"].endswith("webm") else ".mp4"
    out = f"clips/{nombre}{ext}"
    try:
        data = get(r["url"], binario=True)
    except urllib.error.HTTPError:
        data = get(r.get("url_480") or r["url"], binario=True)
    open(out, "wb").write(data)
    with open("creditos.txt", "a", encoding="utf-8") as f:
        f.write(f"{r['titulo']} — {r['autor']} — {r['licencia']} — {r['pagina']}\n")
    print(out, len(data) // 1000, "KB")


def recortar(src, ini, dur, forma="h"):
    w, h = (1920, 1080) if forma == "h" else (1080, 1920)
    out = os.path.splitext(src)[0] + f"_{forma}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(ini), "-t", str(dur), "-i", src,
                    "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=24,format=yuv420p",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out], check=True)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "buscar":
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 8
        buscar(sys.argv[2], n)
    elif cmd == "bajar":
        bajar(sys.argv[2], sys.argv[sys.argv.index("--nombre") + 1] if "--nombre" in sys.argv else f"clip{sys.argv[2]}")
    elif cmd == "recortar":
        recortar(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else "h")
