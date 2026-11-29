# 02 — La cadena completa, en orden

```
1 extraer audio y texto del juego ─► 2 manifiesto (quién dice qué, cuánto tiempo) ─► 3 perfiles de voz en español
   ─► 4 dirección (emoción, prisa, pausas) ─► 5 generar tomas ─► 6 juzgar y elegir ─► 7 montar en el tiempo del actor
   ─► 8 empaquetar sin el audio original ─► 9 probar en una copia ─► 10 instalar con respaldo ─► 11 auditar lo instalado
```

## 1. Extraer

- Descubre el motor de audio: **Wwise** (`.pck`, `.bnk`, `.wem`), **FMOD** (`.bank`), Unreal **IoStore**
  (`.utoc/.ucas`, a veces cifrado con clave AES), o archivos sueltos (`.ogg`, `.wav`). Busca primero en internet
  las herramientas de la comunidad para ese juego: casi siempre alguien ya abrió el formato.
- Extrae la voz del idioma que el juego va a reproducir y los **subtítulos** (texto por clave de línea) en inglés
  y en español. Si el juego trae español de España y español latinoamericano como idiomas separados, usa el texto
  latinoamericano.
- Guarda una copia intacta de los archivos originales **antes** de cualquier cosa.

## 2. Manifiesto

Una fila por línea de diálogo: clave, personaje, archivo de audio, duración, texto original, texto en español,
escena/capítulo.
- **Quién habla** sale de los datos del juego (nombre del evento, tabla de diálogo), no de "parece la misma voz".
  Revisa por muestreo: el mismo personaje a veces tiene dos etiquetas (p. ej., "Player" en las escenas y su nombre
  en el resto), y eso le da dos voces distintas al mismo personaje.
- **Ventana** de cada línea: dónde empieza y termina de hablar el actor dentro del archivo (el silencio en las
  puntas no cuenta). Si el juego tiene doblaje oficial con lip-sync en otra lengua romance (por ejemplo, español de
  España, francés o italiano), usar su tiempo puede coincidir mejor con la boca.
- Línea que es solo gruñido, grito sin palabras, respiración o risa: márcala para **quedarse con el sonido
  original**.

## 3. Perfiles de voz en español (uno por personaje)

El perfil es la grabación corta que el modelo imita. La lección más cara: **un perfil sacado del inglés del actor
trae acento inglés**, y **reutilizar un perfil en portugués o en inglés para hablar español fue rechazado** (Whisper
oyó portugués con p de hasta 0,79). Lo que funciona:
- una frase **en español** dicha con la voz del **actor original** (un fragmento del actor como referencia),
  **sin ninguna etiqueta de acento** en el pedido, elegida por medición: texto correcto, acento latinoamericano
  (CommonAccent p(España) ≤ 0,20 y Whisper p(es) ≥ 0,90), la más parecida al actor, distinta de los otros
  personajes;
- **volver a evaluar los candidatos en 4 líneas REALES del personaje** antes de fijar el perfil: perfiles que
  pasaron en la frase de prueba se deslizaron hacia el acento de España en el 25–58% de las líneas reales;
- un perfil **fuerte** de la misma voz para las líneas gritadas/fuertes (la referencia calmada "traba" la fuerza
  de la voz).

Referencia de calibración del juez de acento: español de España forzado ≈ 0,58; México ≈ 0,08. En líneas de
≤ 8 sílabas, los jueces de acento y de idioma no cuentan (inconcluso).

El perfil se calcula **una vez** y se guarda. Detalles por camino: [`03`](03-local-omnivoice.md) (OmniVoice) y
[`04`](04-drama3.md) (Drama 3). Para español recomendamos Drama 3 (caminos B y C), que es el que usamos en
doblajes al español latinoamericano; con OmniVoice, el ajuste fino pt-BR solo habla portugués y el modelo base no
lo probamos en español (piloto primero).

## 4. Dirección

- **Emoción**: un modelo de lenguaje pequeño lee la escena (líneas antes y después, quién habla) y elige **una
  palabra de un vocabulario cerrado** aprobado de oído (miedo, ira, tristeza, susurro…). La dirección libre
  ("[furious, screaming]") arruina la voz.
- **Tiempo**: la matriz de aceleración ([`06-calidad.md`](06-calidad.md) §5) predice la duración y pone el comando
  de prisa donde hace falta.
- **Pausas** donde el actor hace pausas entre frases.

## 5. Generar

- Varias **tomas** por línea (semillas distintas); de 3 a 6 es lo normal. Mejor aún, **adaptativo**: genera una a
  la vez hasta que pase los jueces, con un tope (6 a 10); la línea fácil sale con una, y la tarjeta se dedica a las
  difíciles.
- Los modelos de voz entonan bien el **final** de cada pedido: con Drama 3, generar **frase por frase** y pegar con
  las pausas del actor mejoró la entonación y las preguntas.
- Trabajo en lotes **reanudables**: una toma ya generada no se rehace; cada lote escribe una línea de "FIN" en el
  registro.
- **Identidad de cada toma**: una semilla estable (`zlib.crc32`) no basta. Registra junto a la toma lo que la
  produjo: id de la línea, versión del texto, hash del perfil, modelo y versión, parámetros, versión del método y
  número de toma. Si cambia uno de ellos (perfil nuevo, texto corregido), rehaz **solo** las tomas afectadas, no el
  juego entero.

## 6. Juzgar y elegir

Cada toma pasa por los jueces de [`06-calidad.md`](06-calidad.md): texto, acento e idioma, género/tono, misma
persona, tiempo. Usa el paquete [`../../juizes/`](../../juizes/) con `--lingua es` (CommonAccent + detección de
idioma de Whisper; números por extenso con `num2words`, `lang="es"`). Entre las que pasan, se queda la más parecida
al actor en esa línea (identidad, tono, fuerza). Ninguna pasa → más tomas; todavía nada → la línea se queda en el
original (mejor que la voz de otro personaje).

## 7. Montar

- La línea entra en el **instante** en que empieza el actor.
- Más larga que la ventana: acelera hasta **1,2×** sin cambiar el tono (`ffmpeg -af atempo=…`). Puede pasarse
  hasta ~0,25 s del final si el archivo original todavía tiene silencio ahí.
- **Nivel**: igual al RMS de la línea original (un TTS normalizado a 0 dBFS tapa el resto de la escena).
- Codifica en el formato del juego (Wwise: `WwiseConsole` convierte `.wav` en `.wem`; conserva los marcadores de
  lip-sync del original cuando el formato los tenga).

## 8. Empaquetar (mod público)

- El paquete lleva **solo las líneas generadas**, indexadas por el id del archivo original que cada una reemplaza.
- Un **instalador** corre en la computadora del jugador: verifica la versión del juego, hace respaldo y arma los
  archivos del juego a partir de los archivos **del jugador** + las líneas nuevas. Sin redistribuir nada del juego.
- Si el juego acepta un idioma nuevo (lista de idiomas editable), prefiere un idioma propio para el doblaje en vez
  de reemplazar el inglés: el jugador lo elige en el menú y el original queda intacto.

## 9. Probar en una copia

Copia solo las carpetas que toca el instalador a una carpeta de prueba e instala ahí, en dos escenarios: juego
limpio, y juego con la versión anterior del mod. Compara, archivo por archivo, con un paquete de referencia armado
directamente con las herramientas. Cero diferencias → puede ir al juego.

## 10. Instalar

Juego cerrado, respaldo hecho, desinstalador listo. Después de actualizar el juego desde la tienda, puede que haya
que reinstalar el mod (la tienda restaura los archivos originales).

## 11. Auditar lo instalado

Abre el paquete instalado y cuenta: líneas con texto que salen dobladas, en el original, mudas; acento por personaje
(y líneas que salieron en otro idioma); voz con el género cambiado; líneas fuera de tiempo. Separa "en el original
**a propósito**" (gruñido, grito, risa) de "en el original **por falla**" (ninguna toma pasó): lo primero es una
decisión, lo segundo es un pendiente. Las categorías tienen que **sumar el total**. Es aquí donde se descubre el
"olvidé una región entera del juego", no en el oído del jugador.
