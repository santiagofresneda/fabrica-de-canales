# Fábrica de canales

Skill para Claude que crea y opera gratis un canal de YouTube (y TikTok) sin cara, con el objetivo de monetizar.
Claude investiga, escribe, narra con voz IA, anima en código, mezcla clips reales con licencia libre, hace miniaturas
y Shorts, publica con Antwork y ajusta la estrategia con los datos cada semana.

## Cómo se usa
1. En Claude escribe: «Instala la skill de github.com/santiagofresneda/fabrica-de-canales siguiendo su INSTALAR.md».
   Claude te devuelve el archivo `fabrica-de-canales.skill` con la opción de guardarlo como skill.
   (También sirve subir a mano el archivo `.skill` que te compartan.)
2. Necesitas Claude Pro o superior, ejecución de código con acceso a internet (gestores de paquetes y GitHub) y una
   cuenta gratis de Antwork conectada a Claude, con tu YouTube (y TikTok si quieres).
3. En un chat nuevo escribe «quiero crear mi canal».

## Actualizaciones automáticas
La skill instalada es un arranque: cada vez que se usa descarga la última versión de este repositorio
(`INSTRUCCIONES.md`, `scripts/`, `references/`). Si GitHub no está disponible, usa la copia que trae.
No hace falta reinstalar nada cuando hay mejoras.

## Contenido
- `INSTRUCCIONES.md`: el flujo completo (modos CREAR, PRODUCIR, SHORTS, REVISAR).
- `scripts/`: motor de animación, muñequitos, voz (Kokoro), clips libres, miniaturas, marca, música, render.
- `references/`: puesta en marcha, plantillas de bitácora y tareas, políticas, crecimiento, ejemplos.
- `VERSION`: fecha de la última actualización.
