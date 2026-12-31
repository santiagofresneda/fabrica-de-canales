// Motor del canal «Ah, por eso»: publicación por la API oficial de YouTube, verificación, métricas y respaldo.
// Corre por cron en Cloudflare (gratis). Todo el estado vive en D1 («ah-por-eso»). Las credenciales de Google se
// guardan CIFRADAS con una clave derivada del secreto KEY del Worker: ni el repo ni la base las muestran en claro.
const CANAL = "UCeiTt9C6FVkccoKLZ-3gfdg";
const PERMISOS = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly", "https://www.googleapis.com/auth/yt-analytics.readonly"].join(" ");
const MAX_INTENTOS = 3;
const iso = (d = new Date()) => d.toISOString().slice(0, 19) + "Z";
const b64 = (b) => btoa(String.fromCharCode(...new Uint8Array(b)));
const de64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const enc = new TextEncoder();

async function huella(t) { return b64(await crypto.subtle.digest("SHA-256", enc.encode(t))); }
async function llave(env) {
  if (!env.KEY) throw new Error("Falta el secreto KEY");
  const base = await crypto.subtle.digest("SHA-256", enc.encode("ah-por-eso/google/" + env.KEY));
  return crypto.subtle.importKey("raw", base, "AES-GCM", false, ["encrypt", "decrypt"]);
}
export async function cifrar(env, t) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  return b64(iv) + "." + b64(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await llave(env), enc.encode(t)));
}
export async function descifrar(env, s) {
  const [iv, c] = s.split(".");
  return new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: de64(iv) }, await llave(env), de64(c)));
}
const leer = async (env, k) => (await env.DB.prepare("SELECT valor FROM config WHERE clave=?").bind(k).first())?.valor ?? null;
const poner = (env, k, v) => env.DB.prepare("INSERT INTO config(clave,valor) VALUES(?1,?2) ON CONFLICT(clave) DO UPDATE SET valor=?2, actualizado=datetime('now')").bind(k, v).run();
async function anotar(env, origen, e) {
  const d = String(e?.message || e).slice(0, 600);
  const ya = await env.DB.prepare("SELECT 1 FROM errores WHERE origen=? AND detalle=? AND resuelto IS NULL AND fecha>datetime('now','-1 day')").bind(origen, d).first();
  if (!ya) await env.DB.prepare("INSERT INTO errores(origen,detalle) VALUES(?,?)").bind(origen, d).run();
}

// ---------- Google ----------
async function token(env) {
  const [id, sec, ref] = await Promise.all(["g_id", "g_secreto", "g_refresh"].map((k) => leer(env, k)));
  if (!id || !sec || !ref) return null;
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: new URLSearchParams({ client_id: await descifrar(env, id), client_secret: await descifrar(env, sec), refresh_token: await descifrar(env, ref), grant_type: "refresh_token" }) });
  const j = await r.json();
  if (!j.access_token) { await poner(env, "google_estado", "requiere_reconexion"); throw new Error("Google no renovó el permiso: " + (j.error || r.status)); }
  if ((await leer(env, "google_estado")) !== "conectado") await poner(env, "google_estado", "conectado");
  // Google solo envía este dato cuando el permiso vence (app en modo «Prueba»: 7 días).
  const vence = j.refresh_token_expires_in ? iso(new Date(Date.now() + j.refresh_token_expires_in * 1000)) : "sin vencimiento informado";
  if (((await leer(env, "google_permiso_vence")) || "").slice(0, 13) !== vence.slice(0, 13)) await poner(env, "google_permiso_vence", vence);
  return j.access_token;
}
async function api(tk, url) {
  const r = await fetch(url, { headers: { authorization: "Bearer " + tk } });
  const j = await r.json();
  if (!r.ok) throw new Error("YouTube " + r.status + ": " + (j.error?.message || "").slice(0, 300));
  return j;
}

// Duplicados: se busca la marca del video (última línea de la descripción) o el mismo título entre las últimas subidas.
async function yaSubido(tk, v) {
  const lista = await api(tk, "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=25&playlistId=UU" + CANAL.slice(2));
  const h = (lista.items || []).find((i) => i.snippet.description.includes("ref:" + v.clave) || i.snippet.title.trim() === v.titulo.trim());
  return h ? h.snippet.resourceId.videoId : null;
}
async function subir(env, tk, v) {
  const origen = await fetch(v.url_mp4);
  if (!origen.ok || !origen.body) throw new Error("No pude leer el MP4: " + origen.status);
  const largo = parseInt(origen.headers.get("content-length") || v.bytes || 0, 10);
  if (!largo) throw new Error("El MP4 no informa su tamaño");
  if (v.bytes && largo !== v.bytes) throw new Error(`El MP4 pesa ${largo} y se aprobó con ${v.bytes}`);
  const meta = { snippet: { title: v.titulo.slice(0, 100), description: v.descripcion + "\n\nref:" + v.clave, tags: v.etiquetas ? JSON.parse(v.etiquetas) : undefined, categoryId: "27", defaultLanguage: "es", defaultAudioLanguage: "es" }, status: { privacyStatus: "public", selfDeclaredMadeForKids: false, embeddable: true }, paidProductPlacementDetails: { hasPaidProductPlacement: false } };
  const ini = await fetch("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status,paidProductPlacementDetails", { method: "POST", headers: { authorization: "Bearer " + tk, "content-type": "application/json; charset=UTF-8", "x-upload-content-length": String(largo), "x-upload-content-type": "video/mp4" }, body: JSON.stringify(meta) });
  if (!ini.ok) throw new Error("Inicio de subida " + ini.status + ": " + (await ini.text()).slice(0, 300));
  const paso = new FixedLengthStream(largo);
  const envio = origen.body.pipeTo(paso.writable);
  const fin = await fetch(ini.headers.get("location"), { method: "PUT", headers: { "content-type": "video/mp4" }, body: paso.readable });
  await envio;
  const j = await fin.json();
  if (!fin.ok || !j.id) throw new Error("Subida " + fin.status + ": " + JSON.stringify(j).slice(0, 300));
  return j.id;
}
// Miniatura propia (también en Shorts desde el 3-nov-2026): solo cuando YouTube terminó de procesar; hasta 4 intentos.
export async function miniaturas(env, tk) {
  if (!tk) return;
  const vs = (await env.DB.prepare("SELECT clave,youtube_id,miniatura_url,miniatura_intentos FROM cola WHERE estado='publicado' AND youtube_id IS NOT NULL AND miniatura_url IS NOT NULL AND miniatura_utc IS NULL AND miniatura_intentos<4 LIMIT 3").all()).results;
  for (const v of vs) {
    try {
      const p = (await api(tk, "https://www.googleapis.com/youtube/v3/videos?part=processingDetails&id=" + v.youtube_id)).items?.[0]?.processingDetails?.processingStatus;
      if (p === "processing") continue;
      await env.DB.prepare("UPDATE cola SET miniatura_intentos=miniatura_intentos+1 WHERE clave=?").bind(v.clave).run();
      const m = await fetch(v.miniatura_url);
      if (!m.ok) throw new Error("no pude leer la imagen: " + m.status);
      const r = await fetch("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId=" + v.youtube_id, { method: "POST", headers: { authorization: "Bearer " + tk, "content-type": "image/jpeg" }, body: await m.arrayBuffer() });
      const t = await r.text();
      if (!r.ok) throw new Error(r.status + " " + t.slice(0, 300));
      await env.DB.prepare("UPDATE cola SET miniatura_utc=?, miniatura_respuesta=? WHERE clave=?").bind(iso(), t.slice(0, 1500), v.clave).run();
    } catch (e) { await anotar(env, "miniatura", v.clave + ": " + e.message); }
  }
}
export async function publicar(env, tk) {
  if (!tk) return;
  // Subidas colgadas (>30 min): vuelven a la cola; yaSubido evita duplicarlas.
  await env.DB.prepare("UPDATE cola SET estado=CASE WHEN intentos>=? THEN 'error' ELSE 'aprobado' END, error=COALESCE(error,'subida interrumpida'), actualizado=datetime('now') WHERE estado='subiendo' AND bloqueo_utc<?").bind(MAX_INTENTOS, iso(new Date(Date.now() - 18e5))).run();
  const ver = (await env.DB.prepare("SELECT * FROM cola WHERE estado='verificando' LIMIT 5").all()).results;
  for (const v of ver) {
    const it = (await api(tk, "https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id=" + v.youtube_id)).items?.[0];
    if (it?.status.privacyStatus === "public" && it.status.uploadStatus === "processed") {
      await env.DB.batch([
        env.DB.prepare("UPDATE cola SET estado='publicado', publicado_utc=?, verificado_utc=?, error=NULL, actualizado=datetime('now') WHERE clave=?").bind(it.snippet.publishedAt, iso(), v.clave),
        env.DB.prepare("UPDATE videos SET youtube_id=?, url=?, publicado_utc=?, titulo=? WHERE clave=?").bind(v.youtube_id, "https://www.youtube.com/shorts/" + v.youtube_id, it.snippet.publishedAt, it.snippet.title, v.clave)]);
      await poner(env, "api_publica_verificada", iso());
    } else if (!it || ["failed", "rejected", "deleted"].includes(it.status.uploadStatus) || it.status.privacyStatus !== "public") {
      if (Date.now() - Date.parse(v.bloqueo_utc) > 36e5) {
        await env.DB.prepare("UPDATE cola SET estado='error', error=?, actualizado=datetime('now') WHERE clave=?").bind("No quedó público: " + (it ? it.status.uploadStatus + "/" + it.status.privacyStatus : "no existe"), v.clave).run();
        await anotar(env, "publicador", v.clave + " no quedó público");
      }
    }
  }
  const reciente = await env.DB.prepare("SELECT 1 FROM cola WHERE via='youtube_api' AND estado IN('publicado','verificando','subiendo') AND COALESCE(publicado_utc,bloqueo_utc)>?").bind(iso(new Date(Date.now() - 20 * 36e5))).first();
  if (reciente) return;
  const v = await env.DB.prepare("UPDATE cola SET estado='subiendo', bloqueo_utc=?1, intentos=intentos+1, actualizado=datetime('now') WHERE clave=(SELECT clave FROM cola WHERE via='youtube_api' AND estado='aprobado' AND intentos<?2 AND url_mp4 IS NOT NULL AND programado_utc<=?1 ORDER BY programado_utc LIMIT 1) AND estado='aprobado' RETURNING *").bind(iso(), MAX_INTENTOS).first();
  if (!v) return;
  try {
    const id = (await yaSubido(tk, v)) || (await subir(env, tk, v));
    await env.DB.prepare("UPDATE cola SET estado='verificando', youtube_id=?, error=NULL, actualizado=datetime('now') WHERE clave=?").bind(id, v.clave).run();
  } catch (e) {
    await env.DB.prepare("UPDATE cola SET estado=CASE WHEN intentos>=? THEN 'error' ELSE 'aprobado' END, error=?, actualizado=datetime('now') WHERE clave=?").bind(MAX_INTENTOS, String(e.message).slice(0, 500), v.clave).run();
    await anotar(env, "publicador", v.clave + ": " + e.message);
  }
}

// ---------- Métricas ----------
export function leerFeed(xml) {
  return xml.split("<entry>").slice(1).map((e) => {
    const g = (r) => (e.match(r) || [])[1];
    return { id: g(/<yt:videoId>([^<]+)/), publicado: g(/<published>([^<]+)/), titulo: g(/<title>([^<]*)/), vistas: +g(/<media:statistics views="(\d+)"/), likes: g(/<media:starRating count="(\d+)"/) ? +g(/<media:starRating count="(\d+)"/) : null };
  }).filter((x) => x.id && Number.isFinite(x.vistas));
}
// Frecuencia: cada hora hasta 72 h; cada 6 h hasta 14 días; luego diaria.
export const toca = (horas, hora) => horas <= 73 || (horas <= 14 * 24 + 6 ? hora % 6 === 0 : hora === 12);
async function medir(env, tk) {
  const ahora = new Date(), hora = ahora.getUTCHours();
  let filas, fuente;
  if (tk) {
    fuente = "YouTube Data API";
    const ids = (await env.DB.prepare("SELECT youtube_id FROM videos WHERE youtube_id IS NOT NULL ORDER BY publicado_utc DESC LIMIT 100").all()).results.map((x) => x.youtube_id);
    filas = [];
    for (let i = 0; i < ids.length; i += 50) for (const it of (await api(tk, "https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id=" + ids.slice(i, i + 50).join(","))).items || [])
      filas.push({ id: it.id, publicado: it.snippet.publishedAt, vistas: +it.statistics.viewCount, likes: it.statistics.likeCount ? +it.statistics.likeCount : null, comentarios: it.statistics.commentCount ? +it.statistics.commentCount : null });
    if (hora % 6 === 0) {
      const c = (await api(tk, "https://www.googleapis.com/youtube/v3/channels?part=statistics&id=" + CANAL)).items?.[0]?.statistics;
      if (c) await env.DB.prepare("INSERT OR IGNORE INTO canal(medido_utc,fuente,suscriptores,vistas,videos) VALUES(?,?,?,?,?)").bind(iso(ahora), fuente, +c.subscriberCount, +c.viewCount, +c.videoCount).run();
    }
  } else {
    fuente = "Canal RSS oficial de YouTube";
    const r = await fetch("https://www.youtube.com/feeds/videos.xml?channel_id=" + CANAL, { headers: { "user-agent": "AhPorEso/1.0" }, cf: { cacheTtl: 0 } });
    if (!r.ok) throw new Error("RSS " + r.status);
    filas = leerFeed(await r.text());
    if (!filas.length) throw new Error("El RSS llegó sin videos");
  }
  const ins = env.DB.prepare("INSERT OR IGNORE INTO mediciones(youtube_id,medido_utc,horas,fuente,vistas,likes,comentarios) VALUES(?,?,?,?,?,?,?)");
  const lote = filas.map((f) => ({ ...f, h: (ahora - Date.parse(f.publicado)) / 36e5 })).filter((f) => toca(f.h, hora)).map((f) => ins.bind(f.id, iso(ahora), Math.round(f.h * 100) / 100, fuente, f.vistas, f.likes, f.comentarios ?? null));
  if (lote.length) await env.DB.batch(lote);
  await poner(env, "ultima_medicion", iso(ahora) + " · " + fuente + " · " + lote.length + " videos");
}
export function enSegundos(curva, dur) { // curva: [[proporción, retención]]
  const en = (s) => { if (!dur || s > dur || !curva.length) return null; const x = s / dur; return curva.reduce((a, b) => (Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a))[1]; };
  return { r3: en(3), r5: en(5), r10: en(10), r15: en(15), final: curva.length ? curva[curva.length - 1][1] : null };
}
async function analitica(env, tk) {
  const hoy = iso().slice(0, 10), base = "https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&endDate=" + hoy;
  const vs = (await env.DB.prepare("SELECT v.youtube_id,v.publicado_utc,v.duracion_s FROM videos v WHERE v.youtube_id IS NOT NULL AND julianday('now')-julianday(v.publicado_utc) BETWEEN 2.5 AND 45 AND NOT EXISTS(SELECT 1 FROM mediciones m WHERE m.youtube_id=v.youtube_id AND m.fuente='YouTube Analytics API' AND julianday('now')-julianday(m.medido_utc)<CASE WHEN julianday('now')-julianday(v.publicado_utc)<8 THEN 0.9 ELSE 6.5 END) LIMIT 8").all()).results;
  for (const v of vs) {
    const d0 = v.publicado_utc.slice(0, 10), f = "&startDate=" + d0 + "&filters=video==" + v.youtube_id;
    const m = await api(tk, base + f + "&metrics=views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost,estimatedMinutesWatched");
    const x = m.rows?.[0]; if (!x) continue;
    const extra = async (q) => { try { return (await api(tk, base + f + q)).rows || []; } catch { return []; } };
    const [cur, tra, pai] = [await extra("&dimensions=elapsedVideoTimeRatio&metrics=audienceWatchRatio"), await extra("&dimensions=insightTrafficSourceType&metrics=views&sort=-views"), await extra("&dimensions=country&metrics=views&sort=-views&maxResults=15")];
    const s = enSegundos(cur, v.duracion_s), n = iso();
    await env.DB.prepare("INSERT OR IGNORE INTO mediciones(youtube_id,medido_utc,horas,fuente,desde,hasta,vistas,interesadas,duracion_media,pct_medio,likes,comentarios,compartidos,subs_ganados,subs_perdidos,minutos,r3,r5,r10,r15,final,trafico,paises,curva) VALUES(?,?,?,'YouTube Analytics API',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)")
      .bind(v.youtube_id, n, (Date.now() - Date.parse(v.publicado_utc)) / 36e5, d0, hoy, ...x, s.r3, s.r5, s.r10, s.r15, s.final, JSON.stringify(tra), JSON.stringify(pai), JSON.stringify(cur)).run();
  }
}
// Fichas de video (guion, storyboard, fuentes, variables del experimento): las tareas las suben al repo y aquí entran a la base.
const RAW = "https://raw.githubusercontent.com/santiagofresneda/fabrica-de-canales/main/sistema/videos/";
const CAMPOS = ["youtube_id", "url", "publicado_utc", "titulo", "descripcion", "categoria", "tema", "tipo_contenido", "tipo", "guion", "primera_frase", "tipo_gancho", "primer_fotograma", "duracion_s", "palabras", "escenas", "formato_visual", "voz", "musica", "tipo_cierre", "humor", "participacion", "llamada_accion", "serie", "puntuacion_previa", "nota_critico", "hipotesis_id", "grupo", "motor_version", "fuentes", "ganchos", "calidad", "notas"];
export async function importar(env) {
  const r = await fetch(RAW + "indice.json", { cf: { cacheTtl: 60 } });
  if (!r.ok) throw new Error("indice.json " + r.status);
  const ind = await r.json(), ya = JSON.parse((await leer(env, "fichas_cargadas")) || "{}");
  const faltan = Object.entries(ind).filter(([k, h]) => /^[\w-]{1,80}$/.test(k) && ya[k] !== h).slice(0, 12);
  for (const [k, h] of faltan) {
    const f = await (await fetch(RAW + k + ".json?h=" + h)).json();
    const c = CAMPOS.filter((x) => f[x] !== undefined && f[x] !== null), v = c.map((x) => (typeof f[x] === "object" ? JSON.stringify(f[x]) : typeof f[x] === "boolean" ? +f[x] : f[x]));
    // COALESCE: una ficha nunca borra lo que ya registró el publicador (id, fecha pública, enlace).
    const fijo = new Set(["youtube_id", "url", "publicado_utc"]);
    await env.DB.prepare(`INSERT INTO videos(clave${c.map((x) => "," + x).join("")}) VALUES(?${",?".repeat(c.length)}) ON CONFLICT(clave) DO UPDATE SET clave=excluded.clave${c.map((x) => fijo.has(x) ? `,${x}=COALESCE(videos.${x},excluded.${x})` : `,${x}=excluded.${x}`).join("")}`).bind(k, ...v).run();
    ya[k] = h;
  }
  if (faltan.length) await poner(env, "fichas_cargadas", JSON.stringify(ya));
}
async function respaldar(env) {
  const hoy = iso().slice(0, 10);
  if ((await leer(env, "ultimo_respaldo")) >= iso(new Date(Date.now() - 6.9 * 864e5)).slice(0, 10)) return;
  await env.RESPALDO.prepare("CREATE TABLE IF NOT EXISTS copias(fecha TEXT, tabla TEXT, parte INTEGER, filas INTEGER, datos TEXT, PRIMARY KEY(fecha,tabla,parte))").run();
  for (const t of ["estrategia", "videos", "mediciones", "canal", "oportunidades", "hipotesis", "historial_hipotesis", "cola", "ejecuciones", "errores"]) {
    for (let p = 0; p < 4; p++) {
      const desde = t === "mediciones" ? " WHERE medido_utc>datetime('now','-9 days')" : "";
      const r = (await env.DB.prepare(`SELECT * FROM ${t}${desde} LIMIT 400 OFFSET ${p * 400}`).all()).results;
      if (r.length || !p) await env.RESPALDO.prepare("INSERT OR REPLACE INTO copias VALUES(?,?,?,?,?)").bind(hoy, t, p, r.length, JSON.stringify(r)).run();
      if (r.length < 400) break;
    }
  }
  await poner(env, "ultimo_respaldo", hoy);
}

export async function reloj(env) {
  const m = new Date();
  await poner(env, "latido", iso(m));
  let tk = null;
  try { tk = await token(env); } catch (e) { await anotar(env, "google", e); }
  try { await publicar(env, tk); } catch (e) { await anotar(env, "publicador", e); }
  try { await miniaturas(env, tk); } catch (e) { await anotar(env, "miniatura", e); }
  const cuarto = Math.floor(m.getUTCMinutes() / 15);
  if (cuarto === 0) { try { await medir(env, tk); } catch (e) { await anotar(env, "metricas", e); } }
  if (cuarto === 1 && tk) { try { await analitica(env, tk); } catch (e) { await anotar(env, "analitica", e); } }
  if (cuarto === 3) { try { await importar(env); } catch (e) { await anotar(env, "fichas", e); } }
  if (cuarto === 2) { try { await respaldar(env); } catch (e) { await anotar(env, "respaldo", e); } }
}

// ---------- Conexión con Google (una sola vez, con código de un solo uso) ----------
const pagina = (t, c) => new Response(`<!doctype html><html lang="es"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${t}</title><style>body{font:17px/1.5 system-ui;max-width:32rem;margin:2rem auto;padding:0 1rem;color:#1b1b1b;background:#fff}label{display:block;margin:1rem 0 .3rem;font-weight:600}input{width:100%;box-sizing:border-box;padding:.8rem;font-size:16px;border:1px solid #777;border-radius:8px}button{margin-top:1.4rem;width:100%;padding:1rem;font-size:17px;border:0;border-radius:8px;background:#b3261e;color:#fff}code{word-break:break-all;background:#f1f1f1;padding:.1rem .3rem}</style><h1>${t}</h1>${c}</html>`, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "referrer-policy": "no-referrer", "x-frame-options": "DENY", "content-security-policy": "default-src 'none'; style-src 'unsafe-inline'; form-action 'self' https://accounts.google.com" } });
async function codigoValido(env, c) {
  const h = await leer(env, "codigo_huella"), v = await leer(env, "codigo_vence");
  return !!(c && h && v > iso() && (await huella(c)) === h);
}
export async function rutas(req, env, url) {
  const vuelta = url.origin + "/ah/google";
  if (url.pathname === "/ah" || url.pathname === "/ah/") return pagina("Ah, por eso Studio", `<p>Herramienta privada del canal de YouTube <a href="https://www.youtube.com/@ahporesocanal">«Ah, por eso»</a>. Publica en el canal los videos ya terminados y lee sus estadísticas para mejorar los siguientes.</p><p>La usa solo el dueño del canal: no tiene registro ni otros usuarios.</p><p><a href="/ah/privacidad">Política de privacidad</a></p>`);
  if (url.pathname === "/ah/privacidad") return pagina("Política de privacidad", `<p><b>Ah, por eso Studio</b> es una herramienta privada del canal «Ah, por eso». Vigente desde el 30 de diciembre de 2026.</p><p><b>Qué datos usa.</b> Con permiso del dueño del canal, usa los servicios de API de YouTube para subir videos, ponerles miniatura y leer las estadísticas del canal: vistas, retención, me gusta, comentarios (cantidad), suscriptores, fuentes de tráfico y países, siempre como totales.</p><p><b>Para qué.</b> Solo para publicar en el canal y decidir cómo mejorar sus videos. No se venden ni se usan para publicidad.</p><p><b>Dónde se guardan.</b> En una base de datos privada de Cloudflare. El permiso de Google se guarda cifrado. No recoge datos personales de los espectadores ni usa cookies.</p><p><b>Cómo retirar el permiso.</b> En <a href="https://myaccount.google.com/connections">los permisos de la cuenta de Google</a>. Al retirarlo, la herramienta deja de tener acceso; los datos guardados se borran si el dueño del canal lo pide.</p><p>Al usar YouTube aplican sus <a href="https://www.youtube.com/t/terms">Términos del Servicio</a> y la <a href="https://policies.google.com/privacy">Política de Privacidad de Google</a>.</p><p><b>Contacto.</b> A través del <a href="https://www.youtube.com/@ahporesocanal">canal de YouTube</a>.</p><p><a href="/ah/">Inicio</a></p>`);
  if (url.pathname === "/ah/conectar") {
    if (req.method === "GET") {
      const c = url.searchParams.get("c") || "";
      if (!(await codigoValido(env, c))) return pagina("Enlace vencido", "<p>Pídele a Claude un enlace nuevo.</p>");
      if (await leer(env, "g_secreto")) return pagina("Reconectar YouTube", `<p>Tu ID y tu secreto ya están guardados. Solo falta renovar el permiso.</p><form method="post"><input type="hidden" name="c" value="${c.replace(/[^\w-]/g, "")}"><input type="hidden" name="guardado" value="1"><button>Continuar con Google</button></form>`);
      return pagina("Conectar YouTube", `<p>Dirección de vuelta que debes pegar en Google (URI de redireccionamiento autorizado):</p><p><code>${vuelta}</code></p><form method="post" autocomplete="off"><input type="hidden" name="c" value="${c.replace(/[^\w-]/g, "")}"><label for="i">ID de cliente</label><input id="i" name="id" required><label for="s">Secreto de cliente</label><input id="s" name="secreto" type="password" required><button>Continuar con Google</button></form>`);
    }
    const f = await req.formData(), c = String(f.get("c") || "");
    if (!(await codigoValido(env, c))) return pagina("Enlace vencido", "<p>Pídele a Claude un enlace nuevo.</p>");
    const guardado = f.get("guardado") === "1" && (await leer(env, "g_id")) && (await leer(env, "g_secreto"));
    const id = guardado ? await descifrar(env, await leer(env, "g_id")) : String(f.get("id") || "").trim(), sec = guardado ? await descifrar(env, await leer(env, "g_secreto")) : String(f.get("secreto") || "").trim();
    if (!id.endsWith(".apps.googleusercontent.com") || !sec) return pagina("Revisa los datos", "<p>El ID debe terminar en <code>.apps.googleusercontent.com</code>. Vuelve atrás e inténtalo.</p>");
    const est = b64(crypto.getRandomValues(new Uint8Array(24))).replace(/[+/=]/g, "x");
    await poner(env, "g_id", await cifrar(env, id)); await poner(env, "g_secreto", await cifrar(env, sec)); await poner(env, "g_estado_oauth", (await huella(est)) + "|" + iso(new Date(Date.now() + 9e5)));
    return Response.redirect("https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({ client_id: id, redirect_uri: vuelta, response_type: "code", scope: PERMISOS, access_type: "offline", prompt: "consent", state: est }), 303);
  }
  if (url.pathname === "/ah/google") {
    const [h, vence] = ((await leer(env, "g_estado_oauth")) || "|").split("|"), est = url.searchParams.get("state") || "";
    if (!h || vence < iso() || (await huella(est)) !== h) return pagina("No se pudo conectar", "<p>El intento venció. Abre otra vez el enlace de Claude.</p>");
    await poner(env, "g_estado_oauth", "");
    if (!url.searchParams.get("code")) return pagina("Sin permiso", "<p>Google no dio el permiso. Puedes intentarlo de nuevo con el mismo enlace.</p>");
    const j = await (await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: new URLSearchParams({ code: url.searchParams.get("code"), client_id: await descifrar(env, await leer(env, "g_id")), client_secret: await descifrar(env, await leer(env, "g_secreto")), redirect_uri: vuelta, grant_type: "authorization_code" }) })).json();
    if (!j.refresh_token) return pagina("No se pudo conectar", "<p>Google no entregó el permiso permanente. Revisa el ID y el secreto e inténtalo de nuevo.</p>");
    if (!PERMISOS.split(" ").every((p) => (j.scope || "").includes(p))) return pagina("Faltan permisos", "<p>Marca las tres casillas en la pantalla de Google e inténtalo de nuevo.</p>");
    const c = await api(j.access_token, "https://www.googleapis.com/youtube/v3/channels?part=id&mine=true");
    if (!(c.items || []).some((x) => x.id === CANAL)) return pagina("Canal equivocado", "<p>Elegiste otra cuenta. Vuelve al enlace y escoge el canal «Ah, por eso».</p>");
    await poner(env, "g_refresh", await cifrar(env, j.refresh_token)); await poner(env, "google_estado", "conectado"); await poner(env, "google_conectado_desde", iso()); await poner(env, "codigo_huella", "");
    return pagina("Listo", "<p>«Ah, por eso» quedó conectado. Ya puedes cerrar esta página.</p>");
  }
  return new Response("No encontrado", { status: 404 });
}
