// Laboratorio de voz: sintetiza con Deepgram Aura-2 en español (Workers AI, cuota gratis diaria).
// Los pedidos se insertan a mano en la tabla voz_pedidos; el reloj los atiende y deja el audio en voz_audio.
// Va aparte del motor del canal: si falla, la publicación no se entera.
const MODELO = "@cf/deepgram/aura-2-es";
const TOPE_DIARIO = 3650;   // caracteres: 2.727 neuronas por 1.000 → ≈9.950 de las 10.000 gratis
const TROZO = 300000;
const VOCES = ["aquila", "javier", "sirio", "nestor", "alvaro", "celeste", "carina", "diana", "selena", "estrella"];

function b64(buf) {
  const u = new Uint8Array(buf);
  if (u.toBase64) return u.toBase64();
  let s = "";
  for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
  return btoa(s);
}

export async function voces(env) {
  let p;
  try {
    p = await env.DB.prepare("SELECT id,voz,texto,velocidad FROM voz_pedidos WHERE estado='pendiente' ORDER BY id LIMIT 12").all();
  } catch { return; }            // sin tabla no hay laboratorio
  for (const f of p.results || []) {
    try {
      if (!VOCES.includes(f.voz)) throw new Error("voz desconocida");
      const hoy = await env.DB.prepare("SELECT COALESCE(SUM(length(texto)),0) n FROM voz_pedidos WHERE estado IN ('listo','en curso') AND substr(hecho,1,10)=date('now')").first();
      if (hoy.n + f.texto.length > TOPE_DIARIO) return;   // sigue mañana
      const r = await env.DB.prepare("UPDATE voz_pedidos SET estado='en curso',hecho=datetime('now') WHERE id=? AND estado='pendiente'").bind(f.id).run();
      if (!r.meta.changes) continue;
      const o = { text: f.texto, speaker: f.voz, encoding: "linear16", container: "wav", sample_rate: 24000 };
      if (f.velocidad) o.speed = Math.min(Math.max(Number(f.velocidad), 0.9), 1.5);   // rango recomendado en español
      const a = await env.AI.run(MODELO, o, { returnRawResponse: true });
      if (!a.ok) throw new Error(a.status + " " + (await a.text()).slice(0, 300));
      const s = b64(await a.arrayBuffer());
      const q = [];
      for (let i = 0, n = 0; i < s.length; i += TROZO, n++)
        q.push(env.DB.prepare("INSERT OR REPLACE INTO voz_audio(pedido,n,datos) VALUES(?,?,?)").bind(f.id, n, s.slice(i, i + TROZO)));
      q.push(env.DB.prepare("UPDATE voz_pedidos SET estado='listo',nota=? WHERE id=?").bind((a.headers.get("content-type") || "") + " " + s.length, f.id));
      await env.DB.batch(q);
    } catch (e) {
      await env.DB.prepare("UPDATE voz_pedidos SET estado='error',nota=? WHERE id=?").bind(String(e.message).slice(0, 400), f.id).run();
    }
  }
}
