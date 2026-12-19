// Servicio de imágenes gratis (Cloudflare Workers AI, modelo FLUX.1 schnell).
// Rutas (todas exigen la clave secreta KEY al inicio del camino):
//   POST /<KEY>/mcp            -> servidor MCP con la herramienta generate_image
//   GET  /<KEY>/img?prompt=... -> devuelve la imagen JPG directamente
const MODELO = "@cf/black-forest-labs/flux-1-schnell";

async function generar(env, prompt, steps) {
  const s = Math.min(Math.max(parseInt(steps || 6, 10) || 6, 1), 8);
  const out = await env.AI.run(MODELO, { prompt, steps: s });
  return out.image; // base64 JPEG
}

const TOOL = {
  name: "generate_image",
  description: "Genera una imagen (1024x1024 JPG) con FLUX.1 schnell a partir de un prompt en inglés.",
  inputSchema: {
    type: "object",
    properties: {
      prompt: { type: "string", description: "Descripción de la imagen, en inglés." },
      steps: { type: "integer", description: "Pasos de difusión 1–8 (más = mejor detalle). Por defecto 6." }
    },
    required: ["prompt"]
  }
};

async function rpc(msg, env) {
  const { id, method, params } = msg;
  if (id === undefined) return null; // notificación
  const ok = (result) => ({ jsonrpc: "2.0", id, result });
  const err = (code, message) => ({ jsonrpc: "2.0", id, error: { code, message } });
  switch (method) {
    case "initialize":
      return ok({
        protocolVersion: (params && params.protocolVersion) || "2025-06-18",
        capabilities: { tools: {} },
        serverInfo: { name: "imagenes-ah-por-eso", version: "1.0.0" }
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
        const b64 = await generar(env, a.prompt, a.steps);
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
  async fetch(req, env) {
    const url = new URL(req.url);
    if (!env.KEY || !url.pathname.startsWith("/" + env.KEY + "/")) {
      return new Response("No encontrado", { status: 404 });
    }
    const ruta = url.pathname.slice(env.KEY.length + 1);

    if (ruta === "/img" && req.method === "GET") {
      const prompt = url.searchParams.get("prompt");
      if (!prompt) return new Response("Falta prompt", { status: 400 });
      const b64 = await generar(env, prompt, url.searchParams.get("steps"));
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
