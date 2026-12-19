# Servicio de imágenes gratis (Cloudflare Workers AI)
Genera imágenes con FLUX.1 schnell (licencia Apache-2.0, uso comercial permitido) usando la cuota gratis diaria de Workers AI. Sin pagos.
Instalar: Cloudflare → Workers → Crear → Importar repositorio → este repo, directorio raíz `servicios/imagenes`. Luego en el Worker: Configuración → Variables y secretos → secreto `KEY` (texto largo aleatorio).
- Conector MCP para Claude: `https://<worker>.workers.dev/<KEY>/mcp`
- Imagen directa: `https://<worker>.workers.dev/<KEY>/img?prompt=...`
Nunca publiques la KEY.

## Uso desde Claude (probado 2026-12-19)
- Conector «Glitchgoblin_MCP» → herramienta `generate_image(prompt, steps)`. Cada imagen queda además guardada como archivo en la carpeta de resultados de herramientas (la ruta aparece en «Image source»): copiarla a la carpeta del video.
- Calidad: excelente para FONDOS vacíos (calles, cocinas, interiores) con steps=8. Para personajes no: salen sin brazos y cambian de un video a otro; los personajes se siguen dibujando con código.
- Evitar letreros en el prompt (inventa texto sin sentido): añadir «no signs, no text».
- Salida cuadrada 1024×1024: para vertical, ampliar con desenfoque o recortar el centro.
- Personajes con Flux (prueba 2026-12-19): pidiendo «two visible arms with white gloved hands» salen bien y con mucha calidad, PERO el mismo personaje cambia de cara, sombrero y uniforme entre escenas, y son fotos quietas (video de fotos con zoom = riesgo de contenido no auténtico). Decisión: Flux para MINIATURAS y el primer fotograma-gancho; el cuerpo del video va con personajes animados en código sobre fondos Flux.
- v2 (2026-12-19): modelo «consistente» = FLUX.2 [klein] 4B (alojado por Cloudflare, Apache-2.0). Con `referencias: ["servicios/imagenes/referencias/policia.jpg"]` repite el MISMO personaje en otras escenas y poses (probado: misma cara, bigote, casco y uniforme). Admite vertical (ancho 768, alto 1344). Guardar cada personaje del canal como ficha ≤512 px en `referencias/`.
- No hace video (los modelos de video de Cloudflare son de terceros y se cobran aparte).
- Animar personajes 3D (2026-12-19): generar cada pose con «consistente» sobre «solid pure green background (#00FF00), full body»; recortar con scripts/recortar_verde.py; animar en código con deformación tipo gelatina (balanceo, respiración, squash/stretch), saltitos al caminar, cambios de pose con «pop», sombra en el piso y cámara. Ejemplo completo: references/ejemplo_personaje3d_animado.py. Pendiente: boca sincronizada con la voz y parpadeo.
