# El narrador de «Ah, por eso» (EN PRUEBA: no usar en producción hasta que Santiago elija)
Hombre de unos 30, latino, cálido, algo grave, pícaro. Le cuenta algo increíble a un amigo; no lee, reacciona.

## Cómo se escribe para él
- Primero la reacción, luego el dato: «Espera. ¿Este señor le está poniendo ropa a las uvas?».
- Frases de tamaños muy distintos. Máximo una idea por frase. Preguntas que se contesta él mismo.
- Opina sobre lo absurdo, nunca inventa datos ni vivencias propias («a mí me pasó…» está prohibido).
- Una broma cada 15–20 s como mucho; se calla antes y después del remate. Nada de gritos ni entusiasmo fijo.
- Prohibido: «descubre», «sabías que», «en este video», «increíble pero cierto».

## Partitura (por frase, nunca se pronuncia)
emoción · intención · energía 1–5 · velocidad relativa · palabras con énfasis · pausa antes/después · transición · humor.

## Cómo se traduce a Aura-2 (no acepta etiquetas: actúa según el texto)
- EVITAR «…»: en Aura-2 genera respiros audibles (E extra: 24 respiros, ~12 de 39 s). Usar coma o punto. «. » corta = remate seco; «¡ !» solo donde de verdad sube; coma antes de la palabra clave = énfasis.
- PROHIBIDO escribir risas o «mmm»: se leen. La sonrisa sale de «¡ !» en la palabra justa.
- Mismo texto = resultado distinto cada vez: generar varios candidatos y elegir con voz/personaje.py.
- `speed` existe en Deepgram, pero por Cloudflare no cambió la duración (1,5 = igual). No hay emoción, temperatura, top-p/k, referencia ni pausas.
- Firma: «Ah, ¡por eso!» (Ah sube, «eso» cae 12 semitonos). «Ah… por eso» pierde la «Ah».
- MAYÚSCULAS aceleran y atropellan: evitarlas.
- Se pide el guion completo en una sola toma (da continuidad); si una frase falla, se repite SOLO esa con la misma voz y se une en silencio.

## Muestras del 31-dic-2026 (guion idéntico; textos exactos en partituras/muestras_2027-01-01.json)
A javier · B sirio · C javier · D aquila · E javier · E extra (con risas) javier. Sin cambio de velocidad ni tono; −16 LUFS, pico ≤ −1,5 dB.
Licencia: términos de Deepgram → permitido dentro de un producto propio; no presentar el audio como humano (avisar «voz generada con IA»); no usarlo para entrenar modelos.
