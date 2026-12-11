# Instalar la Fábrica de canales (instrucciones para Claude)

La persona te pidió instalar esta skill. Hazlo así, sin pasos extra:

1. Clona el repositorio en una carpeta nueva:
   `git clone -q --depth 1 https://github.com/santiagofresneda/fabrica-de-canales /tmp/fabrica-instalar`
2. Arma el paquete: `bash /tmp/fabrica-instalar/instalar/empaquetar.sh "$PWD/fabrica-de-canales.skill"`
3. Envíale a la persona el archivo `fabrica-de-canales.skill` con SendUserFile. En tu respuesta dile, en una o dos
   líneas, que puede guardarlo como skill desde la tarjeta del archivo (si su cuenta lo permite) o descargarlo y
   subirlo en Configuración → Capacidades → Skills. No digas que ya quedó guardada: guardar lo confirma ella.
4. Dile cómo empezar: abrir un chat nuevo y escribir «quiero crear mi canal».

Si el paso 1 falla por red: dile que en Configuración → Capacidades active la ejecución de código y permita el acceso
a GitHub, y que lo pida de nuevo en un chat nuevo.
