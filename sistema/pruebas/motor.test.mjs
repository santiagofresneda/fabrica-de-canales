// node --experimental-sqlite sistema/pruebas/motor.test.mjs  → prueba el motor sin tocar YouTube (Google y RSS simulados)
import { DatabaseSync } from "node:sqlite"; import fs from "node:fs"; import assert from "node:assert";
import { reloj, rutas, cifrar, descifrar, leerFeed, toca, enSegundos } from "../../servicios/imagenes/src/canal.js";
globalThis.FixedLengthStream = class extends TransformStream { constructor() { super(); } };
const d1 = (db) => { const st = (sql, a = []) => ({ bind: (...x) => st(sql, x), first: async () => prep(sql, a).get() ?? null, all: async () => ({ results: prep(sql, a).all() }), run: async () => prep(sql, a).run(), _r: () => prep(sql, a).run() });
  const prep = (sql, a) => { const n = [...sql.matchAll(/\?(\d+)/g)].map((m) => +m[1]); const s = db.prepare(sql.replace(/\?\d+/g, "?").replaceAll("'now'", "'" + new Date().toISOString().slice(0, 19) + "'")); const v = (n.length ? n.map((i) => a[i - 1]) : a).map((x) => (x === undefined ? null : typeof x === "boolean" ? +x : x)); return { get: () => s.get(...v), all: () => s.all(...v), run: () => s.run(...v) }; };
  return { prepare: (s) => st(s), batch: async (l) => l.map((x) => x._r()) }; };
const db = new DatabaseSync(":memory:"), res = new DatabaseSync(":memory:"); db.exec(fs.readFileSync(new URL("../esquema.sql", import.meta.url), "utf8"));
const env = { KEY: "prueba", DB: d1(db), RESPALDO: d1(res) };
const uno = (q) => db.prepare(q).get(); const RD = Date; let ahora = RD.parse("2027-01-02T12:31:00Z");
globalThis.Date = class extends RD { constructor(...a) { a.length ? super(...a) : super(ahora); } static now() { return ahora; } };
let minis = 0, fallaMini = false, procMini = "processing"; let subidas = 0, falla = false, publicos = [], priv = "public", proc = "processed";
const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: h });
globalThis.fetch = async (u, o = {}) => { u = String(u);
  if (u.includes("oauth2.googleapis.com/token")) return J({ access_token: "tk", refresh_token: "rf", scope: "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly" });
  if (u.includes("channels?part=id")) return J({ items: [{ id: "UCeiTt9C6FVkccoKLZ-3gfdg" }] });
  if (u.includes("channels?part=statistics")) return J({ items: [{ statistics: { subscriberCount: "19", viewCount: "12455", videoCount: "24" } }] });
  if (u.includes("playlistItems")) return J({ items: publicos.map((p) => ({ snippet: { title: p.t, description: p.d, resourceId: { videoId: p.id } } })) });
  if (u.includes("part=processingDetails")) return J({ items: [{ processingDetails: { processingStatus: procMini } }] });
  if (u.endsWith("/mini.jpg")) return new Response(new Uint8Array(50));
  if (u.includes("thumbnails/set")) { minis++; return fallaMini ? J({ error: 1 }, 403) : J({ items: [{ ok: 1 }] }); }
  if (u.endsWith(".mp4")) return new Response(new Uint8Array(1000), { headers: { "content-length": "1000" } });
  if (u.includes("uploadType=resumable")) return falla ? J({ e: 1 }, 500) : new Response("", { headers: { location: "https://subida/x" } }) && Object.assign(new Response(""), {}) && new Response("", { status: 200, headers: { location: "https://subida/x" } });
  if (u === "https://subida/x") { const n = (await new Response(o.body).arrayBuffer()).byteLength; assert.equal(n, 1000); subidas++; publicos.push({ id: "NUEVO" + subidas, t: "T", d: "ref:c" + subidas }); return J({ id: "NUEVO" + subidas }); }
  if (u.includes("videos?part=status")) return J({ items: [{ status: { privacyStatus: priv, uploadStatus: proc }, snippet: { publishedAt: "2027-01-02T12:31:05Z", title: "Titulo" } }] });
  if (u.includes("videos?part=snippet,statistics")) return J({ items: [{ id: "NUEVO1", snippet: { publishedAt: "2027-01-02T12:31:05Z" }, statistics: { viewCount: "50", likeCount: "3", commentCount: "1" } }] });
  if (u.includes("elapsedVideoTimeRatio")) return J({ rows: [[0.01, 1.2], [0.1, 0.8], [0.5, 0.6], [1, 0.4]] });
  if (u.includes("insightTrafficSourceType")) return J({ rows: [["SHORTS", 40]] }); if (u.includes("dimensions=country")) return J({ rows: [["MX", 20]] });
  if (u.includes("youtubeanalytics")) return J({ rows: [[50, 30, 20, 71.5, 3, 1, 2, 1, 0, 16]] });
  if (u.includes("feeds/videos.xml")) return new Response(fs.readFileSync(new URL("./feed.xml", import.meta.url), "utf8"));
  if (u.includes("indice.json")) return J({ "v-x": "h1", "c1": "h2", "../malo": "z" }); if (u.includes("/v-x.json")) return J({ titulo: "X", guion: "a", humor: true, ganchos: ["1"] }); if (u.includes("/c1.json")) return J({ youtube_id: "OTRO", tema: "t" });
  throw new Error("fetch inesperado " + u); };
// cifrado
assert.equal(await descifrar(env, await cifrar(env, "secreto")), "secreto");
// sin Google: mide por RSS y NO publica
db.exec("INSERT INTO videos(clave) VALUES('c1'),('c2'); INSERT INTO cola(clave,titulo,url_mp4,bytes,programado_utc,via,estado) VALUES('c1','T1','https://m/1.mp4',1000,'2027-01-02T12:30:00Z','youtube_api','aprobado'),('c2','T2','https://m/2.mp4',1000,'2027-01-02T12:30:00Z','buffer_aviso','aprobado')");
ahora = RD.parse("2027-01-02T12:01:00Z"); await reloj(env); assert.equal(uno("SELECT count(*) n FROM mediciones").n, 2); assert.equal(subidas, 0);
// conexión: código inválido, código válido, estado falso
const pon = (k, v) => db.prepare("INSERT OR REPLACE INTO config(clave,valor) VALUES(?,?)").run(k, v);
const H = async (t) => btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)))));
pon("codigo_huella", await H("abc")); pon("codigo_vence", "2027-02-01T00:00:00Z");
const pide = (p, o) => { const r = new Request("https://w" + p, o); return rutas(r, env, new URL(r.url)); };
assert.match(await (await pide("/ah/conectar?c=mal")).text(), /vencido/); assert.match(await (await pide("/ah/conectar?c=abc")).text(), /ID de cliente/);
const r = await pide("/ah/conectar", { method: "POST", body: new URLSearchParams({ c: "abc", id: "1.apps.googleusercontent.com", secreto: "s" }) }); assert.equal(r.status, 303);
const est = new URL(r.headers.get("location")).searchParams.get("state");
assert.match(await (await pide("/ah/google?state=falso&code=1")).text(), /No se pudo/);
assert.match(await (await pide("/ah/google?state=" + est + "&code=1")).text(), /Listo/);
assert.match(await (await pide("/ah/conectar?c=abc")).text(), /vencido/); assert.ok(!JSON.stringify(db.prepare("SELECT * FROM config").all()).includes('"rf"'));
// falla de subida: reintenta, máximo 3, y nunca toca lo de Buffer
falla = true; ahora = RD.parse("2027-01-02T12:46:00Z"); for (let i = 0; i < 5; i++) await reloj(env); assert.deepEqual([uno("SELECT estado e,intentos i FROM cola WHERE clave='c1'").e, uno("SELECT intentos i FROM cola WHERE clave='c1'").i], ["error", 3]);
// éxito + verificación pública + no duplica
falla = false; db.exec("UPDATE cola SET estado='aprobado',intentos=0 WHERE clave='c1'"); await reloj(env); assert.equal(uno("SELECT estado e FROM cola WHERE clave='c1'").e, "verificando", JSON.stringify(uno("SELECT * FROM cola WHERE clave='c1'"))); await reloj(env); assert.equal(uno("SELECT estado e FROM cola WHERE clave='c1'").e, "publicado"); assert.equal(uno("SELECT youtube_id y FROM videos WHERE clave='c1'").y, "NUEVO1"); assert.equal(subidas, 1);
// tope de 1 en 20 h
db.exec("UPDATE cola SET via='youtube_api' WHERE clave='c2'"); await reloj(env); assert.equal(subidas, 1);
// subida interrumpida que sí llegó: la reconoce por la marca y no la repite
ahora = RD.parse("2027-01-04T12:46:00Z"); publicos.push({ id: "YA2", t: "otro", d: "x\nref:c2" }); db.exec("UPDATE cola SET estado='subiendo',intentos=1,bloqueo_utc='2027-01-04T12:00:00Z' WHERE clave='c2'"); await reloj(env); assert.equal(uno("SELECT youtube_id y FROM cola WHERE clave='c2'").y, "YA2"); assert.equal(subidas, 1);
// privado bloqueado → error visible tras 1 h
priv = "private"; ahora += 2 * 36e5; await reloj(env); assert.equal(uno("SELECT estado e FROM cola WHERE clave='c2'").e, "error");
// métricas API + analítica + respaldo
db.exec("UPDATE videos SET duracion_s=30 WHERE clave='c1'"); ahora = RD.parse("2027-01-06T12:01:00Z"); await reloj(env); ahora = RD.parse("2027-01-06T12:16:00Z"); await reloj(env); ahora = RD.parse("2027-01-06T12:31:00Z"); await reloj(env);
const a = uno("SELECT * FROM mediciones WHERE fuente='YouTube Analytics API'"); assert.equal(a.pct_medio, 71.5); assert.equal(a.r3, 0.8); assert.equal(a.se_quedo, null); assert.ok(res.prepare("SELECT count(*) n FROM copias").get().n >= 10);
ahora = RD.parse("2027-01-06T12:46:00Z"); await reloj(env); assert.equal(uno("SELECT titulo t FROM videos WHERE clave='v-x'").t, "X"); assert.equal(uno("SELECT youtube_id y FROM videos WHERE clave='c1'").y, "NUEVO1");
assert.throws(() => db.exec("UPDATE mediciones SET vistas=1")); assert.ok(toca(5, 7) && !toca(100, 7) && toca(100, 6) && !toca(500, 6) && toca(500, 12)); assert.equal(enSegundos([], 30).r3, null); assert.equal(leerFeed("<feed></feed>").length, 0);
// miniatura: espera el procesamiento, reintenta máximo 4 y no se repite
db.exec("UPDATE cola SET miniatura_url='https://m/mini.jpg' WHERE clave='c1'"); assert.equal(uno("SELECT estado e FROM cola WHERE clave='c1'").e, "publicado");
await reloj(env); assert.equal(minis, 0); procMini = "succeeded"; fallaMini = true; for (let i = 0; i < 6; i++) await reloj(env); assert.equal(minis, 4);
fallaMini = false; db.exec("UPDATE cola SET miniatura_intentos=0"); await reloj(env); await reloj(env); assert.equal(minis, 5); assert.ok(uno("SELECT miniatura_utc u FROM cola WHERE clave='c1'").u);
console.log("OK: motor de publicación, verificación, métricas y respaldo");
