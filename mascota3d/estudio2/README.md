# Ah, por eso Studio 2.0
Motor audiovisual del canal. Es independiente del anterior (`../estudio/`, que queda como respaldo). **Todo Short nuevo se hace aquí.**

## Usar
```
bash preparar.sh                              # una vez por entorno
python3 voz2.py clave                         # clave.sb.json → voz, tiempos reales por palabra y revisión de pronunciación
python3 corto2.py clave hoja [segundos…]      # hoja de contacto rápida: MIRARLA siempre
./render2.sh clave "Short - Nombre" [perfil]  # preview | produccion | cine; se puede cortar y retomar
python3 calidad.py clave "Short - Nombre.mp4" # control del archivo terminado
```
Render: 15–35 min por Short con 2 núcleos y sin tarjeta gráfica. Uno a la vez, en segundo plano. `AUDIO=archivo.m4a` conserva un audio ya hecho.
Ejemplos completos para copiar: `videos/` (dedo, punto, boli, helado_b, burbuja, voz). Copia los dos archivos de un ejemplo a esta carpeta y cámbialos.

`calidad.py` rechaza: tamaño distinto de 1080×1920, detalle de imagen reescalada, negros, volumen, voz tapada, blanco quemado, composición igual > 5 s, reto sin tiempo, parecido con otro video y acabado < 60 % de Helado B (`referencia_helado_b.json`).

## Storyboard (`clave.sb.json`) = lo que se renderiza
Raíz: `voces, vel, inicio, final, semilla, musica:[[plano,"curiosidad"]], ambiente:[[plano,"cocina"]], planos:[]`.
Plano: `voz` (o `dur` si no habla), `emo_voz` y `actua` (obligatorios con la voz nueva; `historia` va en la raíz: ver `../../voz/PERSONAJE.md`), `sub` (`|` corta, `*palabra` resalta, `{frio|rapido|crece|chico}`), `vel, tono, pausa, objetivo, set, setOp, luz, toma, actores, fx, sfx`.
- `toma`: `tipo` gpg pg pe pa pm pp ppp ojos, o `caja:[y0,y1]`; `fov az el x sube zoom tercio sigue bl` (bl = desenfoque); `mov` quieta dolly_in dolly_out orbita paneo tilt golpe mano tiembla holandes, con `f` y `t`. El encuadre deja libre lo que tapa la interfaz de Shorts.
- `actores`: `id, pos{x,z,ry}, esc, gorro, habla, emo:[[t,emoción,0–1]], acc:[[acción,t0,t1,{}]], mira:[[t,[x,y]]]`.

## Catálogo
- **Emociones (17)**: neutral curiosidad felicidad sorpresa miedo confusion enojo verguenza tristeza dolor asco alivio orgullo concentracion picardia descubrimiento incredulidad.
- **Acciones (~40)**: caminar caminarHacia correr saltar tropezar caerse levantarse sentarse agacharse mirarAlrededor mirarCamara senalar pensar rascarse sorprenderse asustarse reir frustrarse celebrar levantar empujar jalar morder beber dormir despertarse inspeccionar abrirPuerta herramienta descubrir cuartaPared saludar contar taparOjos taparNariz sujetarCabeza taparOidos explicar encoger sostener paralizado.
- **Escenarios (19)**: cocina heladeria sala habitacion bano laboratorio consultorio oficina calle parque supermercado restaurante salon bosque playa gimnasio estudio(setOp.color) boca cuerpo.
- **Luces**: manana mediodia atardecer noche interior laboratorio hospital misterio dramatica comica frio cuerpo descubrimiento tormenta…
- **Ciencia**: cabezaTransparente neurona ojoCorte ondas pulmones estomago.
- **Efectos**: escarcha onda estrellas vaho polvo haces confeti nieve destello velo calor vineta pulso.
- **Sonidos**: paso golpe pop fiu subida mordida masticar hielo latido zumbido chispa boing error brillo suspenso tela puerta agua cristal tic teclas risa ahporeso (retirado: la firma ahora es la voz grabada). Música: curiosidad suspenso comedia ciencia descubrimiento silencio…
- **Anatomía esculpida** (malla continua hecha con `esculpe_*.py`): `mano.js` (falanges articuladas, uñas, huesos, tendones, bandas, `apoya`, `dedo`, `cara`, `fuerza`), `respira.js` (laringe, tráquea con anillos en C, bronquios, pulmones por lóbulos, `aire`, `respira`), `ojo.js` (corte con retina, vasos, fibras y nervio óptico, `senal`).
- **Cabeza por dentro**: `oido.js` · `cabeza` (piel de vidrio, cráneo y mandíbula de `esculpe_cabeza.py`, laringe con cuerdas que vibran, conducto, tímpano y cóclea; `habla(t,{ab,aire,hueso,tapado,mira})`: onda azul por el aire, dorada por el hueso) y `celular` (`pinta(t,nivel,reproduce)`).
- **Utilería**: `mesa.js` (escritorio con taza, libros, lápices, planta y lámpara: `coloca`); `burbujas.js` (`hoja`: plástico de burbujas que se deforma con cualquier función y se revienta burbuja por burbuja; `computador` de los años 60 sin marca; `rodillos` de calor).
Cada pieza nueva se agrega aquí y en el archivo que le toca, para reutilizarla.

## Trampas conocidas
Un ayudante pequeño sobre la mesa se descuadra con facilidad: con `az` negativo lo cercano se corre a la derecha; ajusta x en la hoja. Para ver una mano de frente gira la mano (`ry=PI`), no la cámara: el cuarto no tiene pared detrás.
Superficies horizontales grandes se queman: baja todas las luces (ver `baja()` en dedo.js) o usa colores más oscuros. `X.torno` lleva el perfil de arriba hacia abajo por fuera; al revés sale volteado. No edites los archivos del motor mientras hay un render en marcha. Mientras hay un render en marcha, prepara el siguiente video en una copia (`cp -r estudio2 ../estudio2w`, enlaces a los modelos) y trae los archivos al terminar. Las burbujas transparentes sin tinte no se leen: usa `color` azul y `op` ≥ 1 en primer plano. Una mano vista desde atrás esconde el índice: cámara con `az` ≈ −0,5. Un personaje ocupa ~0,9 de ancho: dos necesitan x = ±0,5.

## Perfiles y medidas (2 núcleos, sin GPU)
preview 540p ~1 s/fotograma · produccion 1080p ~2 s · cine 1620p reducido a 1080p, solo para planos sueltos. 30 fps es el estándar; ver `PROGRESO.md` para la comparación con 60.
Blender 5.3 corre aquí pero tarda > 80 s por fotograma: solo sirve para imágenes fijas. Rapier está instalado; la bufanda, los rebotes y las caídas usan resortes propios porque el render se hace en trozos y cada fotograma debe poder calcularse solo.
Licencias: `LICENCIAS.md`.
