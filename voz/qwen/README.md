# Voz propia del canal con Qwen3-TTS (EN PRUEBA hasta que Santiago la apruebe)
1. Diseño: Qwen3-TTS-12Hz-1.7B-VoiceDesign + descripción «a» de casting2.py, semilla 11 → `identidad.wav` (voz sintética, no imita a nadie).
2. Narración: Qwen3-TTS-12Hz-1.7B-Base usa `identidad.wav` + `identidad.txt` como referencia permanente. Guion entero en una toma, con `fonetica()` (seseo).
3. Varias semillas → elige.py / personaje.py escogen → maestro −14 LUFS.
Licencia: código y pesos Apache 2.0 (ambos modelos). Requiere huggingface.co y *.hf.co permitidos, ~4,5 GB de descarga, 8 GB de RAM, CPU con AMX: ≈5,3 s de cálculo por segundo de voz.
Muestras: F=F_2 (temp .95) · G=G_2 (temp .75, top_p .9) · H=H_3 (temp 1.05) · I=I_4 (valores por defecto: temp .9, top_k 50).
Lecciones: el modelo Base no acepta instrucciones; la actuación sale de la referencia, la puntuación y la temperatura. Mezclar el timbre de una referencia con la actuación de otra rompe la identidad (0,55). VoxCPM2 no cabe en 8 GB. No correr dos modelos a la vez.

## Ronda J–M (1-ene-2027): dirección actoral con identidad F
- Base elegida por Santiago: F (misma identidad `id.pt`). Parecido de J–M con F: 0,92–0,97.
- `Qwen3-TTS-12Hz-1.7B-CustomVoice` (Apache 2.0) acepta, por su función interna, identidad + instrucción a la vez (actua.py). No es una función pública: fijar qwen-tts 0.1.1.
- Con la identidad fija la instrucción influye POCO; manda la selección entre candidatos por perfil (ritmo, tono, rango) → dirige.py.
- K y M: por bloques OYENDO lo anterior, decodificado de una sola vez (sin costuras). J y L: toma única; su firma se une en silencio.
- Solo VoiceDesign con instrucción pierde la voz; VoiceDesign con referencia sale mudo.
- No controlables: duración de fonemas, pitch numérico, energía numérica, etiquetas de respiración o risa.
- Firma MARCADA (pedido suyo): «¡Ahhhhh, por esoooo!» ~2 s. Candidatas: f2_descubrimiento_12, f2_sarcasmo_10, f2_complice_02.
- pausas.py ajusta solo silencios con marcas {segundos}; la voz no se toca.
- Memoria: un proceso por toma larga y MALLOC_ARENA_MAX=2; si no, se ahoga en 8 GB.
