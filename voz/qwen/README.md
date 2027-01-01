# Voz propia del canal con Qwen3-TTS (EN PRUEBA hasta que Santiago la apruebe)
1. Diseño: Qwen3-TTS-12Hz-1.7B-VoiceDesign + descripción «a» de casting2.py, semilla 11 → `identidad.wav` (voz sintética, no imita a nadie).
2. Narración: Qwen3-TTS-12Hz-1.7B-Base usa `identidad.wav` + `identidad.txt` como referencia permanente. Guion entero en una toma, con `fonetica()` (seseo).
3. Varias semillas → elige.py / personaje.py escogen → maestro −14 LUFS.
Licencia: código y pesos Apache 2.0 (ambos modelos). Requiere huggingface.co y *.hf.co permitidos, ~4,5 GB de descarga, 8 GB de RAM, CPU con AMX: ≈5,3 s de cálculo por segundo de voz.
Muestras: F=F_2 (temp .95) · G=G_2 (temp .75, top_p .9) · H=H_3 (temp 1.05) · I=I_4 (valores por defecto: temp .9, top_k 50).
Lecciones: el modelo Base no acepta instrucciones; la actuación sale de la referencia, la puntuación y la temperatura. Mezclar el timbre de una referencia con la actuación de otra rompe la identidad (0,55). VoxCPM2 no cabe en 8 GB. No correr dos modelos a la vez.
