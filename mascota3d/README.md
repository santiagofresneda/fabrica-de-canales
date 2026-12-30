> **Desde 30-dic-2026 los videos nuevos se hacen con `estudio2/` (Studio 2.0).** Esta carpeta y `estudio/` quedan como respaldo que funciona.

# Mascota 3D real (three.js) — formato preferido desde 22-dic-2026
**Para un Short completo usa `estudio/README.md`** (varios fondos, sombreros, utilería, partículas, voz, subtítulos, sonido y montaje listos). Lo de abajo es la referencia del personaje.
Personaje con huesos: camina con los pies plantados, mueve brazos, dedos, párpados, cejas y boca (sincronizada con la voz), recibe luces y sombras reales y es idéntico en todos los videos. Reemplaza la «gelatina» sobre imágenes generadas.
## Uso (copiar esta carpeta a la del video)
1. `npm init -y && npm i three@0.188.0 esbuild`
2. Editar una copia de `semaforo.js` (escena de ejemplo: luces, utilería, actuación por tiempos, cámaras). `mascota.js` es el personaje: no tocar salvo mejoras para todos los videos.
3. `npx esbuild semaforo.js --bundle --outfile=semaforo.b.js`
4. Revisar: `python3 render.py hoja 0.5 1.3 2.4 ...` → hoja.jpg. Corregir hasta que quede bien.
5. Final: `python3 render.py v 0 2 & python3 render.py v 1 2 & wait`; unir partes con ffmpeg concat + audio (`sonido.py` es ejemplo de efectos sintetizados).
Usa Google Chrome del entorno con playwright (sin GPU). Medido: 12,7 s de video en ~5 min con 2 procesos (≈25 min por 60 s): lanzar en tandas de menos de 10 min.
## Postura: `m.pose({...})`
x,z,ry (posición y giro) · paso/pasoLargo/pasoAmp (caminar: paso = distancia recorrida) · mi/md [x,y,z] (manos) · dedos [izq,der] 0 abierta–1 puño · indice [izq,der] señalar · cabG [giro,cabeceo,ladeo] · mira [x,y] · parp, entre (párpados) · grande (ojos de susto) · ceja [alto,enojo] · boca {abre,ancho,risa} · incl, lado, est (estirar/aplastar) · hollin · gafas (torcidas) · cola (vuelo de la bufanda). Sombreros: colgar de `m.sombrero`.
`clave(t,[[t0,v0],[t1,v1,'b']])` interpola; 'b' llega con rebote.
## Reglas aprendidas
- Fondo: imagen vertical generada SIN personajes, con el horizonte cerca de la mitad (ajustar .452 = altura del horizonte desde abajo). La utilería que se toca o emite luz se modela en 3D.
- Un plano nuevo cada 1–3 s, anticipación antes de cada gesto y rebote al final; la luz de la utilería debe iluminar la cara.
- Señalar SIEMPRE con el índice (parámetro indice), revisar que no parezca el dedo del medio.
- Sin sangre ni heridas: hollín y gafas torcidas bastan.
