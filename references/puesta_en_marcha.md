# Puesta en marcha de un canal nuevo (una sola vez, ~1 hora con el dueño)

Hazlo en orden. Cada paso que solo puede hacer el dueño va marcado 👤; dale instrucciones exactas para celular
y espera su "listo" antes del siguiente. Todo lo demás lo haces tú.

## 1. Entrevista corta (máx. 6 preguntas, en una sola tanda con AskUserQuestion si está disponible)
1. ¿De qué quieres que sea el canal? (Si no sabe: ofrece 3 nichos de `crecimiento.md` § Nichos y explica en 1 línea cada uno.)
2. ¿Para qué público? País/región e idioma (por defecto: español neutro para todo el continente, con foco México + latinos en EE. UU., que pagan más por vista).
3. ¿Tono? (curioso y ágil / serio tipo documental / humor ligero)
4. ¿Voz? Ofrece escuchar muestras (genera un MP3 con em_alex, ef_dora y una mezcla, misma frase).
5. ¿Cuánto control quieres? (a) yo decido todo y te informo, (b) te muestro cada video antes de publicar.
6. ¿Ya tienes canal de YouTube y TikTok o los creamos?

## 2. Identidad propia (anti "canal clonado")
YouTube desmonetiza canales que parecen hechos en serie. Cada canal debe tener **su** nombre, colores, símbolo,
voz principal, estructura de video y tipo de temas. Nunca copies la paleta o el nombre de otro canal hecho con esta skill.
- Propón 5 nombres cortos (2–3 palabras), fáciles de decir y buscar. Verifica con búsqueda web que no exista un canal
  grande con ese nombre. 👤 El dueño prueba el @usuario en YouTube; si no está libre, pasa al siguiente.
- Escribe `marca.json` (nombre, resaltado, lema, etiqueta, símbolo, colores con buen contraste) y corre
  `python3 scripts/marca.py marca.json` → "Icono del canal.png" y "Banner del canal.jpg". Míralos y envíalos.
- Textos del canal: descripción (3–4 líneas con palabras que la gente busca + frecuencia de publicación), 10–15
  palabras clave, país, enlace. 👤 El dueño los pega en YouTube Studio > Personalización.

## 3. Cuentas y verificaciones 👤
- YouTube: crear canal (si no existe) en youtube.com/create_channel; **verificar teléfono** en youtube.com/verify
  (sin esto no hay miniaturas personalizadas ni videos de más de 15 min).
- TikTok (recomendado para alcance; en muchos países no paga, sirve de embudo): crear cuenta con el mismo nombre,
  foto = ícono, bio con "Videos completos en YouTube: <nombre> 👇". NO hacer "registro de empresa verificada" (pide
  documentos legales; no hace falta).
- Facebook (opcional, paga por Reels en varios países por invitación): página (no perfil) con el mismo nombre.

## 4. Red de Claude 👤
En claude.ai (navegador) > Configuración > Capacidades > acceso a la red > Sitios permitidos, agregar:
`api.antwork.io`, `commons.wikimedia.org`, `upload.wikimedia.org` (pypi y GitHub suelen venir permitidos).
Luego corre `bash scripts/revisar_red.sh` y confirma todo ✅. Un cambio de red puede no aplicar al chat abierto:
las tareas programadas corren en sesiones nuevas y sí lo toman.
Opcional: claves gratis de Pexels (pexels.com/api) o Pixabay (pixabay.com/api/docs) como variables
`PEXELS_API_KEY` / `PIXABAY_API_KEY` dan más y mejores clips; sin ellas se usa Wikimedia Commons.

## 5. Publicación automática (gratis: Antwork Free + Buffer Free)
Plan gratis recomendado (no pagar): **Antwork Free** (2 cuentas, 10 publicaciones/mes, sin analíticas) solo para los
videos LARGOS de YouTube (unos 4–5 al mes), y **Buffer Free** (3 canales, 10 programados por canal a la vez, hasta
2 Shorts/día en YouTube; solo Shorts, no videos largos) para los Shorts de YouTube y TikTok. Si el dueño ya paga
Antwork Pro, todo puede ir por Antwork. Anota en la bitácora qué va por cada herramienta y los ids.
- Buffer: conector Buffer en Claude (si no está, sugiérelo); 👤 el dueño conecta su YouTube y su TikTok en buffer.com.
  `get_account` → organizationId; `list_channels` → ids. Publicar: `upload_client_file` o `upload_asset` (MP4) →
  `create_post` con channelId, assets y `dueAt` con hora fija (no la cola). Métricas: `get_aggregated_post_metrics`.
  Buffer Free añade #PoweredByBuffer al texto y no pone miniatura propia en Shorts.
  Si la red de Claude no llega al servidor de subidas de Buffer: sube el MP4 a cualquier URL pública que sí funcione
  (por ejemplo la biblioteca de Antwork con add_media(upload) + curl PUT, que devuelve una URL pública) y pásala a
  `upload_asset(url)`: Buffer la descarga desde sus servidores. Si queda en "processing", revisa con `list_assets`.
  Nunca subas videos largos por Buffer: no los admite.
- Con Antwork Free no hay analíticas de los largos: pídele al dueño un pantallazo mensual de YouTube Studio.
- Conector Antwork en Claude (si no está: búscalo en el registro de conectores y sugiérelo).
- `get_connection_urls` → 👤 el dueño abre el enlace de YouTube (elige el canal correcto) y el de TikTok.
- `list_social_accounts` para guardar los ids de cada cuenta.
- TikTok exige que el dueño elija la configuración de cada video: pregúntale UNA vez (quién lo ve, comentarios,
  dúo, stitch, etiqueta de IA = sí recomendado, contenido comercial = no) y que acepte la Confirmación de uso de
  música; pide permiso explícito para reutilizar esa configuración en todos los videos futuros. Guárdala en la bitácora.

## 6. Bitácora de estrategia
Crea en Antwork una idea (create_post con idea=true) a partir de `plantilla_bitacora.md`, llenando nombre, ids,
audiencia, horarios, voces, colores, nicho y reglas. Es la memoria entre ejecuciones (≤ 5.000 caracteres; resume
lo viejo cuando se llene). Las tareas la leen al empezar y la actualizan al terminar.

## 7. Primer video + tareas programadas
- Produce el primer video largo y sus 3 Shorts (modo PRODUCIR) y publícalos/prográmalos.
- Crea las 2 tareas programadas con `plantilla_tareas.md` (lunes: largo + 3 Shorts; jueves: 3 Shorts nativos).
  Horario YouTube 7:30 a. m. hora local de Colombia/México (justo tras reiniciarse el cupo diario de Antwork en
  YouTube, medianoche del Pacífico); TikTok por la noche.
- Dile al dueño: qué sale cuándo, que puede cancelar o editar en Antwork, y que el primer informe llega el lunes.

## 8. Checklist final (díselo en 5 líneas)
Canal verificado · ícono y banner puestos · descripción y palabras clave · Antwork conectado (YT/TikTok) · red OK ·
bitácora creada · 2 tareas activas · primer video programado.

## Preparar la cuenta antes del primer video ("trust score")
- Una cuenta de Google propia para cada canal (si cae un canal, no arrastra los demás). Mejor si la cuenta tiene meses de antigüedad; nunca comprar cuentas viejas.
- Verificar el teléfono (youtube.com/verify). Las funciones avanzadas (con documento o video de la cara) ayudan pero son opcionales.
- 3–5 días usando YouTube como persona normal (ver, dar like, suscribirse) antes de subir; sin enlaces externos.
- Primer video de prueba de 2–3 min: si en Analytics tiene <100 impresiones, la cuenta está "fría" (calentar más días); 100–300 normal; >300 buena.
- Al empezar, NO programar 10 videos de golpe en YouTube: máximo 1 por día, programando con poca anticipación. Nunca comprar suscriptores ni vistas.
