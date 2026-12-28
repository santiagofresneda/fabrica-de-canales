# Estudio 3D: un Short completo con la mascota en ~10 min de render
Probado con siete Shorts (22-dic: uvas, bola, diciembre, helado; 24-dic: dedos, rosca, pasos). Es la forma preferida de hacer TODOS los Shorts.
**Preparar:** copia la carpeta `mascota3d` a la del video; en `mascota3d/`: `npm init -y && npm i three@0.188.0 esbuild`. Trabaja dentro de `estudio/`. Variable `REPO` = carpeta de este repositorio.
1. **Guion y voz** (`voces.py`): 12–14 frases cortas, una por plano, 34–60 s. `python3 voces.py` → `<video>.wav` y `<video>.json` (tiempos de cada frase y volumen para los labios).
2. **Subtítulos** (`textos.py`): los mismos bloques, `|` separa y `*` da color. Cifras en números.
3. **Fondos** (`fondos/*.jpg`): imágenes verticales 864x1536 SIN personas ni texto, con piso vacío delante. Hay 10 listos. Fondo nuevo: añade su horizonte en `HOR` de `estudio.js` (fracción desde arriba).
4. **Escena** (`<video>.js`): copia un ejemplo. Un plano por frase: `(h,p,t)=>{...}` con h = segundos del plano y p = 0–1. Todo arranca oculto; solo aparece lo que enciendes: `X.fondo(nombre,luz)` (luz: dia, noche, interior, frio), `m.act({...},sombrero)` (copa, paja, marino, corona, laurel, policia, sensores), `m.toma(objeto,mano)`, `X.pon(objeto,x,y,z,escala,rx,ry,rz)`, `X.cam([ojo],[mira],{sac})`, `X.habla(t)`, `X.confeti`, `X.fuegos`, `X.cae` (nieve/ceniza), `X.nube`, `X.vapor`. Más actores: `X.actor('azul'|'verde'|'mostaza'|'morada')`.
5. **Revisar:** `npx esbuild <video>.js --bundle --minify --outfile=<video>.b.js` y `python3 corto.py <video> hoja` → hoja con dos momentos por frase. Corregir hasta que quede bien.
6. **Render, sonido y montaje:** `./render_todo.sh <video>` (en segundo plano), `python3 sonido_corto.py <video>` (añadir su bloque de efectos), `./montar.sh <video> "Nombre final"`. Mirar `rev_<video>.jpg`.
7. **Miniatura:** `python3 corto.py <video> foto <segundo>` y `python3 miniatura.py …` (instrucciones en el archivo). El usuario la sube a mano en YouTube Studio.
## Aprendido
- El cuadro es angosto: a distancia 7 se ven ~2,1 unidades de ancho. Mascota en x −0,5 y objeto en +0,5, tamaño ≤1,2; nunca tapar la cara. Tres personajes: distancia 8 o más.
- Nada importante por debajo del 70 % de la altura: ahí van los subtítulos.
- Cejas: enojo negativo = bravo, positivo = triste o asustado.
- Nieve, ceniza y fuegos necesitan partículas grandes (0,3–0,4) para verse en el celular.
- El objeto que miente, sufre o se enoja debe tener ojos: el calendario con nariz de mentiroso y el cerebro con gafas son los mejores planos.
- Reutilizar personaje y utilería, NO planos ni guiones: cada Short con otra historia, otros lugares y otro ritmo.

## Utilería extra (`extras.js`, 24-dic-2026)
`import {extras} from './extras.js'` y dentro de `montar`: `const E=extras(X)`. Trae manos gigantes con cara, articulación por dentro, haba, pan, rosca, muñequito, cuenta que se desenrolla, olla de tamales, mesa, cuchillo, sofá, podómetro con piernas, signo 万 que camina, barras, panel con números, medalla, brócoli, lupa y destello. Gorros nuevos: mama, abuela, cientifica, canas, bigote, dormir, chef, herodes, capucha. `E.cara(grupo,x,y,z,escala)` le pone ojos y boca a cualquier objeto. Fondos nuevos: cocina, consultorio, castillo, comedor, sala, tokio, relojeria, teatro.
- Rótulos 3D: con luz de día salen lavados; usar `X.texto(s,color,alto,{roughness:.55,clearcoat:0,envMapIntensity:.25,emissive:color,emissiveIntensity:.3})`.
- Todo número en pantalla debe ser cierto también a mitad de la animación (un contador de 50 años pasa por la cifra real a los 10 y a los 30).
- La mano izquierda del personaje es `md` (a la derecha de la pantalla).
- Bucle: que la última frase deje la pose y el lugar del primer fotograma.

## Largo horizontal y biblioteca de escenas (28-dic-2026)
Un largo de 3:40 hecho ENTERO con la mascota 3D real (sin motor3d.py), más 3 Shorts sacados de las mismas escenas.
- **Biblioteca** (`escenas.js`): cada escena es una función con nombre `(h,p,t,L)` que se adapta sola a vertical u horizontal (`v`). Un video es una lista de nombres: ver `noche.js` (Short) y `largo.js` (50 escenas). Se escribe una vez y sirve para el largo y sus Shorts.
- **Horizontal:** todo video cuyo nombre empiece por `largo` sale a 1920x1080, con fondos de `fondosh/` (1536x864) y su horizonte en `hor:{…}`. Los subtítulos van más abajo (88 % del alto): nada importante por debajo del 80 %; sube los objetos pequeños a un pedestal (`ped`).
- **Utilería** (`calend.js`): cama, vela que se apaga, reloj-villano con patas, flor, pastel, cruz, bandera, pergamino, pedestal. Gorros: papa, velo, sacer, medico, peluca. `dorm()` acuesta al personaje.
- **Sonido por escena** (`fxesc.py`): efectos por nombre de escena y fracción de la frase; el largo cambia de música cada ~30 s.
- **Guiones** en `guiones.py`; los subtítulos del largo se cortan solos (función `largo` de `textos.py`, con las cifras en `NUM`).
- Revisa siempre la hoja con dos momentos por frase: los fallos típicos son un rótulo tapado por el sombrero, una mano delante de la cara y un letrero claro sobre cielo claro.
- Render: ~12 s por segundo de video con 2 procesos (Short de 45 s ≈ 9 min; largo de 3:40 ≈ 45 min, en 16 trozos).
