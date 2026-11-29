# 07 — Trampas: lo que más costó, y la regla que nació de cada una

| lo que pasó | regla |
|---|---|
| Declarar el paquete "casi listo" y que el jugador encontrara medio juego en inglés (una región entera quedó fuera del plan por una línea de código) | Auditar el **paquete instalado**: categorías que suman el total; código de error mientras haya una línea con texto que sale en el original |
| La voz del protagonista "cambiaba" entre líneas | Un personaje puede tener dos etiquetas en el juego; perfil calculado una vez; nunca caer en "referencia directa" en un personaje que tiene perfil |
| Perfil sacado del inglés del actor: acento inglés en casi todo (en nuestros doblajes al portugués) | Perfil **en el idioma de destino**, generado y elegido por medida |
| Perfil en portugués o en inglés reutilizado para hablar español: Whisper oyó portugués hasta con p 0,79 | Perfil hecho en **español**, con la voz del actor original y sin etiqueta de acento |
| Perfiles que pasaron en la frase de prueba se deslizaron hacia el acento de España en el 25–58 % de las líneas reales | Reevaluar los candidatos en **4 líneas reales** del personaje antes de fijar el perfil |
| Una palabra en inglés en medio del español ("fuga") | Referencia corta en relación con el texto; detector por "gemelo limpio" (la misma línea con una referencia solo en español) |
| Línea corta en una ventana larga: el modelo inventó palabras para llenar el tiempo | Tope de duración según el largo del texto; duración natural cuando la toma sale vacía |
| La dirección libre de emoción ("furious, shouting") cambió la voz por la de otra persona | Vocabulario cerrado, aprobado de oído; el modelo de lenguaje solo elige de la lista |
| Líneas tranquilas salieron llorando porque *hablaban* de dolor | Elegir la **manera de hablar**, no el tema; darle al modelo el nivel medido en el actor |
| Voces femeninas en personajes masculinos (y al revés) | Filtro de género en el perfil y en cada toma |
| Conversión de voz después del TTS para que "se pareciera más" | Prohibida: estropeó el texto y el acento en 1 de cada 3 líneas |
| `hash()` de Python como semilla: la reanudación generaba otro audio | Semilla por `zlib.crc32` de la clave |
| Dos generadores en la misma tarjeta: la computadora se reinició sin pantalla azul | Un trabajo de GPU a la vez; procesos separados de la terminal y revisados antes de relanzar |
| Proceso en segundo plano matado por límite de tiempo, dejando otro huérfano escribiendo en el mismo registro | Cola separada de la terminal, reanudable, con registro por línea |
| TTS normalizado a 0 dBFS ahogó el resto de la escena | Nivel igual al RMS de la línea original |
| Texto sin subtítulo quedó en el idioma equivocado y el pod habló portugués con voz española | Revisar los textos antes de cualquier generación pagada |
| Paréntesis en el texto: el modelo leyó la frase de la referencia en lugar de la línea | Quitar los paréntesis |
| Estimar el defecto con una muestra falló por 2,7× | Censo completo (es barato en una GPU) |
| Una medida "probó" que la voz estaba bien y el oído decía que no | El oído decide; prueba la resolución de la medida antes de discrepar |
| Pod olvidado encendido / pod que desapareció sin que nadie lo viera | STOP automático + revisión humana cada 15 min + sincronización cada 3 min |
| Una actualización del juego desde la tienda deshizo el mod (o cambió los archivos de lugar) | Instalador que revisa la versión; rehacer el mapeo por el contenido de los archivos originales |
| Lip-sync generado por IA que reemplazaba la animación entera rompió la cara en el juego | Solo cambiar curvas dentro de la animación original, con su amplitud |
| Juez que trata "no se pudo medir" como "reprobado" (30 de 38 líneas buenas reprobadas) | Un filtro que no aplica no cuenta como reprobación |
