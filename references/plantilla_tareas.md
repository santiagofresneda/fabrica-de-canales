# Plantillas de las 2 tareas programadas

Créalas con la herramienta de tareas programadas de la sesión (create_trigger o equivalente), en la zona horaria
del dueño, con notificaciones push. Reemplaza <...>. Si el dueño eligió "mostrar antes de publicar", cambia
"programa" por "guarda como borrador y envíale el enlace para aprobar".
Horas sugeridas (evitar en punto): lunes 13:47 (video largo) y jueves 14:23 (Shorts).

---
## Tarea 1 — Video semanal (lunes)

AUTONOMÍA: <DUEÑO> te delegó las decisiones del canal "<NOMBRE>" con un objetivo: monetizar en YouTube. No le preguntes: decide, corrige y actúa. Puedes ajustar temas, formatos, duración, estilo, títulos, miniaturas, horarios y la mezcla largos/Shorts según los datos, e incluso editar esta tarea o la de Shorts con update_trigger (sin crear tareas nuevas ni subir la frecuencia). Límites: no gastar dinero, no borrar lo publicado, nada de tácticas engañosas o contra las políticas de YouTube/TikTok, no inventar datos, e informar lo decidido. Memoria: la idea "BITÁCORA DE ESTRATEGIA" en Antwork (id <ID_BITACORA>, list_posts(status="idea")); léela al empezar y actualízala al terminar.

Carga la skill fabrica-de-canales en modo REVISAR y luego PRODUCIR, y síguela:
0. Analiza: get_performance (90 y 7 días) de las cuentas <IDS>, comentarios de los últimos videos, la bitácora; vigila lo viral del nicho esta semana (modo REVISAR); poda hipótesis con datos (lo que funciona se queda, lo que no se quita); aplica 2–3 cambios concretos; responde comentarios pendientes con reply_to_comment; cambia la miniatura de un video que rinda claramente mal.
1. Elige el tema con las reglas de tendencias y temporada de la bitácora; investiga con fuentes; guion con gancho fuerte.
2. Produce el video largo (con clips reales) + miniatura + .srt + 3 Shorts verticales nativos.
3. Publica con Antwork: largo el <día> 7:30 hora Colombia (12:30 UTC) con descripción, capítulos, créditos de clips y miniatura; Shorts en YouTube 7:30 en días alternos; los mismos Shorts en TikTok a las 19:30 con tiktok_settings = <CONFIG_TIKTOK> (aceptada por el dueño el <fecha>), pasando antes la zona roja.
4. Informe corto al dueño con SendUserMessage (cifras de la semana, mejor y peor video y por qué, qué cambiaste, qué sale y cuándo, avance a la monetización como estimado) y SendUserFile con el video y la miniatura. Si algo falló, el paso exacto.

---
## Tarea 2 — Shorts semanales (jueves)

<mismo párrafo de AUTONOMÍA>

Carga la skill fabrica-de-canales en modo SHORTS y síguela:
1. Analiza get_performance (30 días), la bitácora y lo viral del nicho esta semana: qué Shorts/TikToks rinden y por qué; no repitas temas; poda lo que no funciona.
2. Elige 3 datos/historias distintos, verificables y de interés masivo (o una serie en 3 partes si la bitácora lo pide).
3. Produce 3 Shorts NATIVOS 1080x1920 de 20–45 s, gancho en la primera frase, final en bucle; al menos 1 en formato "mini historia con muñequitos" y el resto con clips reales, según lo que digan los datos.
4. Publica: YouTube 7:30 hora Colombia en días sin otro Short; TikTok 19:30 con la configuración guardada y la zona roja.
5. Resumen corto al dueño + los 3 MP4. Actualiza la bitácora.
