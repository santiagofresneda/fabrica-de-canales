# Servicio de imágenes gratis (Cloudflare Workers AI)
Genera imágenes con FLUX.1 schnell (licencia Apache-2.0, uso comercial permitido) usando la cuota gratis diaria de Workers AI. Sin pagos.
Instalar: Cloudflare → Workers → Crear → Importar repositorio → este repo, directorio raíz `servicios/imagenes`. Luego en el Worker: Configuración → Variables y secretos → secreto `KEY` (texto largo aleatorio).
- Conector MCP para Claude: `https://<worker>.workers.dev/<KEY>/mcp`
- Imagen directa: `https://<worker>.workers.dev/<KEY>/img?prompt=...`
Nunca publiques la KEY.
