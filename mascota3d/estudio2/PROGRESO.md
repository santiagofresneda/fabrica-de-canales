# Ah, por eso · Estado real al 30-dic-2026

## 1. Sistema autónomo
| Pieza | Estado | Evidencia |
|---|---|---|
| Base de datos permanente (estrategia, videos, mediciones, oportunidades, hipótesis, cola, errores) | IMPLEMENTADO Y VERIFICADO | 31 videos, 53 mediciones, 9 hipótesis, 0 errores |
| Motor en la nube cada 15 min, sin tu computador | IMPLEMENTADO Y VERIFICADO | señal de vida 11:30; mide cada hora |
| Vistas y me gusta de los videos recientes | IMPLEMENTADO Y VERIFICADO | fuente oficial de YouTube, sin claves |
| Retención, suscriptores por video y países, automáticos | BLOQUEADO POR DEPENDENCIA EXTERNA | necesita tu autorización de Google; mientras tanto, Supermetrics |
| Publicación automática en YouTube (subir, evitar duplicados, reintentar, comprobar) | BLOQUEADO POR DEPENDENCIA EXTERNA | código desplegado y probado con un Google simulado; falta la autorización y el primer envío real |
| Publicación por aviso en el celular (Buffer) | IMPLEMENTADO Y VERIFICADO | 7 Shorts programados, del 31-dic al 6-ene |
| Puntaje sobre 100 y banco de temas | IMPLEMENTADO Y VERIFICADO | 16 temas puntuados, 13 disponibles; pruebas pasan |
| Aprendizaje semanal con medianas y mínimos por grupo | IMPLEMENTADO PENDIENTE DE VERIFICACIÓN | pruebas con datos simulados pasan; primera corrida real, domingo 3-ene |
| Crítico independiente del guion | IMPLEMENTADO Y VERIFICADO | dos rondas; cambió los tres guiones |
| Control de calidad del MP4 terminado | IMPLEMENTADO Y VERIFICADO | detectó 6 de 6 defectos de prueba y rechazó dos videos míos |
| Respaldo semanal | IMPLEMENTADO Y VERIFICADO | copia del 30-dic en una segunda base |
| Tareas programadas unificadas | IMPLEMENTADO Y VERIFICADO (diaria) · PENDIENTE DE VERIFICACIÓN (producción y semanal) | la diaria corrió sola a las 9:41 con las reglas nuevas |
| Monetización con requisitos vigentes | IMPLEMENTADO PENDIENTE DE VERIFICACIÓN | se revisa cada domingo |

**Tareas:** operación diaria 9:41 · producción lunes, jueves y sábado 13:47 (próxima: jueves 31) · aprendizaje e informe domingo 15:17. La antigua de los jueves quedó apagada, no borrada.

**Cambio frente a lo que pediste:** el motor corre en Cloudflare y no en GitHub Actions. Es gratis, ya es tuyo, revisa cada 15 minutos y no se apaga: GitHub desactiva los horarios de un repositorio público tras 60 días sin actividad. Si el primer envío real falla en Cloudflare, lo paso a GitHub Actions.

## 2. Studio 2.0 → 2.1
| Pieza | Estado |
|---|---|
| Personaje nuevo: ojos, párpados, cejas, boca por sonidos, bufanda con inercia, 17 emociones, unas 40 acciones | IMPLEMENTADA Y VERIFICADA |
| Escenarios: los 15 pedidos más heladería, estudio, boca e interior del cuerpo | IMPLEMENTADA Y VERIFICADA |
| Luces, materiales, desenfoque de cámara, efectos, subtítulos por palabra | IMPLEMENTADA Y VERIFICADA |
| Sonido en 5 capas y firma propia del canal | IMPLEMENTADA Y VERIFICADA |
| Storyboard obligatorio como fuente del render | IMPLEMENTADA Y VERIFICADA |
| Mano anatómica con falanges, uñas, huesos y tendones | IMPLEMENTADA Y VERIFICADA |
| Pulmones con vía respiratoria y ojo en corte | IMPLEMENTADA Y VERIFICADA |
| Perfiles preview y producción | IMPLEMENTADA Y VERIFICADA |
| Perfil cinematográfico | IMPLEMENTADA PENDIENTE DE PRUEBAS en un video completo |
| Voz con emoción real | IMPLEMENTADA (1-ene-2027): partitura por historia, voz Qwen3-TTS |
| Física con Rapier | PARCIALMENTE IMPLEMENTADA: instalada; se usan resortes propios porque el render va por trozos |
| Blender para videos completos | BLOQUEADA POR LIMITACIÓN TÉCNICA: más de 80 s por fotograma sin tarjeta gráfica |

## 3. Tu evaluación, punto por punto
| Pedido | Qué quedó |
|---|---|
| 1 y 2. Manos y articulaciones | Malla continua; cada dedo gira en sus falanges y conserva la longitud |
| 3. Perspectivas | «El dedo» usa vista propia, lateral, frontal y tres cuartos |
| 4. Anatomía | Huesos, tendones y las bandas que los unen, en transparencia y movimiento |
| 5. Composición repetida | Máximo 2,7 s (antes 9,6 s); más de 5 s se rechaza |
| 6. Humor | El personaje ayuda, celebra y tira del dedo con una cuerda |
| 7. Escenario | Sala amueblada y escritorio con objetos |
| 8. Tiempo del reto | 4,8 s con cuenta 3-2-1 |
| 9. Resolución | Maestros de 1080 × 1920 reales; Buffer los recibió igual y YouTube ofrece 1080 × 1920 en un Short ya publicado. El chat reduce la copia que ves |
| 10. Helado B como referencia | El control compara cada video con él |

**Lo que aún no iguala a Helado B:** en detalle y contraste medidos, «El dedo» llega al 76 % y 75 %, y «Puedes hacerme desaparecer» al 75 % y 82 %. Avisa por debajo del 80 % y bloquea por debajo del 60 %. «El hueco de la tapa» llega al 88 % y 106 %.

## 4. Prueba del helado
| Versión | Duración | Render | Por segundo de video |
|---|---|---|---|
| Original (motor anterior) | 38,8 s | unos 8 min (estimado) | unos 12 s |
| A: audio original idéntico | 38,8 s | 28 min | 43 s |
| B: dirección renovada | 24,6 s | 15 min | 37 s |

Los tiempos de A y B incluyen otras tareas corriendo a la vez. 60 fps tarda 1,9 veces más que 30 (211 s contra 109 s en el mismo tramo): se queda en 30.
Límites: sin tarjeta gráfica, la voz no actúa de verdad y los fondos desenfocados se calculan a media resolución antes del desenfoque (personajes y objetos van a resolución completa).

## 5. Calendario
31-dic pasos · 1-ene miedo · 2-ene **dedo** · 3-ene rosca · 4-ene **tapa** · 5-ene regreso · 6-ene **desaparecer**. En negrita, los del Studio nuevo. Costo: $0.
