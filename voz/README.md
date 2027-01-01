# Voz del canal
- `perfiles.json`: voces configurables. `activo` = voz de producción (hoy `anterior`; solo la cambia la elección de Santiago) y `respaldo` = a cuál se pasa si el motor falla.
- `narrador.py`: genera bloques completos, varias tomas, control de calidad (palabras, identidad, silencios, saturación, ritmo) y repite solo lo dañado. `direccion.py`: emociones y pausas. `normaliza.py` + `pronunciacion.json`: números, siglas, marcas y seseo latino. `oido.py`: transcripción y huella de voz. `maestro.py`: acabado. `identidad.py`: guarda la huella de un perfil.
- Prueba: `python3 voz/narrador.py texto.txt salida.wav --perfil canal`.

## Lecciones (31-dic-2026)
- Santiago oyó la primera tanda «cortada y muy falsa». Causas medidas: ritmo +24 %, recortes internos para meter pausas (inicios mordidos a −6 y −13 dB) y emociones cambiadas a mitad de bloque. Reglas: nunca cortar dentro de un bloque, ritmo ≈1.05, una sola intención por bloque.
- Los jueces automáticos miden limpieza, no humanidad (la voz de siempre saca lo mismo): la voz la aprueba una persona oyéndola.
- Kokoro con idioma `es` y Supertonic pronuncian la zeta de España: usar `es-419` o `fonetica()`.
- Licencias: Supertonic 3 (OpenRAIL-M) permite uso comercial, pero exige avisar que el audio es generado por máquina: poner «Voz generada con IA» en la descripción. XTTS v2 y Fish Audio S2 no permiten uso comercial gratis. Edge TTS: sin permiso claro de Microsoft. Piper Ald: entrenada a partir de datos no comerciales; solo comparación.
