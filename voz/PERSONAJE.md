# El narrador de «Ah, por eso» (voz elegida por Santiago el 1-ene-2027: M, con la firma 3)
**Quién es:** el amigo inteligente, curioso y un poco sarcástico que acaba de descubrir algo y no aguanta las ganas de contártelo. Unos 30 años, latino, grave, cálido. No lee: reacciona.
Perfil `personaje` en `perfiles.json` → `actor.py`. Identidad fija: `qwen/id.pt`. Firma fija: `firma.wav` (la misma grabación en todos los videos; no se regenera).

## Cada historia se actúa distinto (obligatorio)
El director, que ya leyó la historia, escribe la partitura en el storyboard. El análisis automático es solo un respaldo.
1. En la raíz, `"historia"`: absurdo · misterio · reto · ironia · asombro · ternura · asco · fracaso. ¿Qué siente él por ESTA historia?
2. En cada plano con voz, `"emo_voz"`: explicacion curiosidad intriga suspenso sorpresa incredulidad asombro humor ironia revelacion complicidad ternura asco miedo reto instruccion frustracion orgullo nostalgia.
3. En los planos clave, `"actua"`: una frase en inglés con el SUBTEXTO, no con el adjetivo. Bien: «Deadpan, barely holding the laugh», «sticking up for the poor finger». Mal: «happy».
4. Pregúntate en cada frase: ¿qué piensa él que no está diciendo? ¿Se lo esperaba? ¿De quién se está riendo? Si dos frases seguidas tienen la misma respuesta, una sobra.
5. La curva cambia según la historia: misterio empieza bajito; fracaso se seca con cada intento; reto provoca y luego se burla; ternura defiende a alguien. No repetir la curva del video anterior.
`voz2.py` no graba si la partitura es plana (menos de 5 emociones, 4 seguidas iguales, una sola > 40 %, sin revelación o sin humor).

## Cómo se escribe para él
- Primero la reacción, luego el dato. Frases de tamaños muy distintos; una idea por frase; preguntas que se contesta él mismo.
- Opina sobre lo absurdo; nunca inventa datos ni vivencias propias.
- Máximo 75 palabras (esta voz habla con pausas: 75 palabras ≈ 30 s).
- Cierra con «Ah, por eso.» como frase propia al final, o con «… dile: Ah, por eso.». Nunca a mitad de oración («Ah, por eso existe» la rompe). Sin el efecto `ahporeso` encima.
- No escribir risas, «mmm» ni puntos suspensivos de adorno. Prohibido «descubre», «sabías que», «en este video».

## Lecciones del motor (Qwen3-TTS CustomVoice)
- La instrucción influye poco con la identidad fija: la actuación sale de elegir entre tomas (`tomas`: 3, hasta 7 si falla) por ritmo, tono y rango. Bloques muy cortos sueltos pierden parecido: el contexto lo arregla.
- Tarda 10–20 min por Short en 2 núcleos. Si se corta, volver a correr `voz2.py`: retoma lo hecho. No correr a la vez que un render.
- Necesita huggingface.co, *.huggingface.co y *.hf.co. Si no hay red o falla, entra sola la voz anterior: en ese caso NO publicar el video; déjalo en reserva y anótalo en `errores`.
- Licencia: Apache 2.0 (código y pesos). En la descripción de cada video: «Voz generada con IA».

# Historia: pruebas con otros motores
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
