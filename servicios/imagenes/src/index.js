// Servicio de imágenes gratis (Cloudflare Workers AI, modelos alojados por Cloudflare → cuota gratis diaria).
//  - "rapido":      FLUX.1 schnell (Apache-2.0), 1024x1024, solo texto.
//  - "consistente": FLUX.2 [klein] 4B (Apache-2.0), tamaño libre (vertical), hasta 4 imágenes de referencia
//                   para mantener el MISMO personaje entre escenas.
// Las referencias son rutas dentro del repo público fabrica-de-canales (p. ej. "servicios/imagenes/referencias/policia.jpg"),
// máx. 512x512 cada una.
// Rutas (todas exigen la clave secreta KEY al inicio del camino):
//   POST /<KEY>/mcp            -> servidor MCP con la herramienta generate_image
//   GET  /<KEY>/img?prompt=... -> devuelve la imagen JPG directamente (mismos parámetros)
import { reloj, rutas } from "./canal.js";
import { voces } from "./voces.js";
const RAPIDO = "@cf/black-forest-labs/flux-1-schnell";
const CONSISTENTE = "@cf/black-forest-labs/flux-2-klein-4b";
const REPO_RAW = "https://raw.githubusercontent.com/santiagofresneda/fabrica-de-canales/main/";

function lado(v, def) {
  const n = parseInt(v || def, 10) || def;
  return Math.min(Math.max(Math.round(n / 16) * 16, 256), 1536);
}

async function generar(env, a) {
  let refs = a.referencias || [];
  if (typeof refs === "string") {
    try { refs = JSON.parse(refs); } catch { refs = refs.split(","); }
  }
  refs = (Array.isArray(refs) ? refs : [refs]).map((x) => String(x).trim()).filter(Boolean).slice(0, 4);
  const modelo = a.modelo === "consistente" || refs.length ? "consistente" : "rapido";
  if (modelo === "rapido") {
    const s = Math.min(Math.max(parseInt(a.steps || 6, 10) || 6, 1), 8);
    const p = { prompt: a.prompt, steps: s };
    if (a.seed !== undefined) p.seed = parseInt(a.seed, 10);
    return (await env.AI.run(RAPIDO, p)).image;
  }
  const form = new FormData();
  form.append("prompt", a.prompt);
  form.append("width", String(lado(a.ancho, 768)));
  form.append("height", String(lado(a.alto, 1344)));
  if (a.seed !== undefined) form.append("seed", String(parseInt(a.seed, 10)));
  for (let i = 0; i < refs.length; i++) {
    const ruta = String(refs[i]).replace(/^\/+/, "");
    if (ruta.includes("..")) throw new Error("Ruta de referencia inválida");
    const r = await fetch(REPO_RAW + ruta);
    if (!r.ok) throw new Error("No encontré la referencia " + ruta);
    form.append("input_image_" + i, await r.blob());
  }
  const resp = new Response(form);
  const out = await env.AI.run(CONSISTENTE, {
    multipart: { body: resp.body, contentType: resp.headers.get("content-type") }
  });
  return out.image;
}

const TOOL = {
  name: "generate_image",
  description: "Genera una imagen JPG. modelo 'rapido' (FLUX.1 schnell, 1024x1024) o 'consistente' (FLUX.2 klein 4B, tamaño libre, acepta hasta 4 imágenes de referencia del repo fabrica-de-canales para repetir el mismo personaje). Prompt en inglés.",
  inputSchema: {
    type: "object",
    properties: {
      prompt: { type: "string", description: "Descripción de la imagen, en inglés. Con referencias, nómbralas: 'the character from image 1'." },
      modelo: { type: "string", enum: ["rapido", "consistente"], description: "Por defecto 'rapido'; si hay referencias se usa 'consistente'." },
      referencias: { type: "array", items: { type: "string" }, description: "Rutas en el repo (máx. 4, ≤512x512), p. ej. servicios/imagenes/referencias/policia.jpg" },
      ancho: { type: "integer", description: "Solo 'consistente'. Por defecto 768." },
      alto: { type: "integer", description: "Solo 'consistente'. Por defecto 1344 (vertical)." },
      seed: { type: "integer", description: "Semilla para repetir un resultado." },
      steps: { type: "integer", description: "Solo 'rapido': pasos 1–8 (por defecto 6)." }
    },
    required: ["prompt"]
  }
};

async function rpc(msg, env) {
  const { id, method, params } = msg;
  if (id === undefined) return null;
  const ok = (result) => ({ jsonrpc: "2.0", id, result });
  const err = (code, message) => ({ jsonrpc: "2.0", id, error: { code, message } });
  switch (method) {
    case "initialize":
      return ok({
        protocolVersion: (params && params.protocolVersion) || "2025-06-18",
        capabilities: { tools: {} },
        serverInfo: { name: "imagenes-ah-por-eso", version: "2.0.0" }
      });
    case "ping":
      return ok({});
    case "tools/list":
      return ok({ tools: [TOOL] });
    case "tools/call": {
      if (!params || params.name !== "generate_image") return err(-32602, "Herramienta desconocida");
      const a = params.arguments || {};
      if (!a.prompt) return ok({ isError: true, content: [{ type: "text", text: "Falta el prompt" }] });
      try {
        const b64 = await generar(env, a);
        return ok({ content: [{ type: "image", data: b64, mimeType: "image/jpeg" }] });
      } catch (e) {
        return ok({ isError: true, content: [{ type: "text", text: "Error generando: " + e.message }] });
      }
    }
    default:
      return err(-32601, "Método no soportado");
  }
}

export default {
  async scheduled(ev, env, ctx) { ctx.waitUntil(reloj(env)); ctx.waitUntil(voces(env).catch(() => {})); },
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/ah" || url.pathname.startsWith("/ah/")) return rutas(req, env, url);
    if (!env.KEY || !url.pathname.startsWith("/" + env.KEY + "/")) {
      return new Response("No encontrado", { status: 404 });
    }
    const ruta = url.pathname.slice(env.KEY.length + 1);

    if (ruta === "/img" && req.method === "GET") {
      const q = Object.fromEntries(url.searchParams);
      if (!q.prompt) return new Response("Falta prompt", { status: 400 });
      if (q.referencias) q.referencias = q.referencias.split(",");
      const b64 = await generar(env, q);
      const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
      return new Response(bytes, { headers: { "content-type": "image/jpeg" } });
    }

    if (ruta === "/mcp") {
      if (req.method !== "POST") return new Response("Método no permitido", { status: 405, headers: { allow: "POST" } });
      let body;
      try { body = await req.json(); } catch { return new Response("JSON inválido", { status: 400 }); }
      const lista = Array.isArray(body) ? body : [body];
      const resp = (await Promise.all(lista.map((m) => rpc(m, env)))).filter(Boolean);
      if (resp.length === 0) return new Response(null, { status: 202 });
      return Response.json(Array.isArray(body) ? resp : resp[0]);
    }

    return new Response("No encontrado", { status: 404 });
  }
};
