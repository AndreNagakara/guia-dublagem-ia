# 06 — Calidad: los jueces automáticos y la matriz de tiempo

Nadie escucha 30 mil líneas. Los jueces encuentran los defectos antes que el jugador; **el oído de quien dobla
decide** lo que ellos no deciden (gusto, emoción, "esta voz no es él").

**Cada juez devuelve uno de tres estados**, y todo agente debe tratar los tres de la misma manera:

| estado | cuándo | efecto |
|---|---|---|
| **aprobado** | medida válida dentro del filtro | sigue |
| **reprobado** | medida válida fuera del filtro | toma nueva (o se queda el original) |
| **inconcluso** | línea demasiado corta para el juez, confianza baja o medida no disponible | **no reprueba**; regístralo y, si el personaje acumula muchos, escucha una muestra |

Guarda en el registro el estado y el valor de cada juez por toma: es lo que permite volver a auditar después sin
generar de nuevo.

**Implementación lista**: el paquete [`juizes/`](../../juizes/) hace todo esto (texto con palabras críticas, acento,
tiempo, altura, género por la altura o por su probabilidad, misma persona con ECAPA) y devuelve los tres estados
(en la salida aparecen con sus nombres en portugués: `aprovado`, `reprovado`, `inconclusivo`). Para español:

```
python -m juizes TOMA.wav --texto "lo que debía decirse" --lingua es
```

Con `--lingua es`, el juez de acento usa CommonAccent + Whisper (§2) y el de texto escribe los números en letras en
español. Pruebas sin modelo en [`../../tests/`](../../tests/); dependencias en
[`../../requirements-juizes.txt`](../../requirements-juizes.txt). Úsalo en vez de reescribirlo.

## 1. Texto

Whisper (`large-v3-turbo` con faster-whisper; en AMD, por PyTorch) transcribe la toma; similitud con el texto pedido
≥ 0,9 (`difflib.SequenceMatcher` sobre texto normalizado; números en letras con `num2words`, `lang="es"`). Ignora los
nombres propios del juego, las risas y los tartamudeos (Whisper no los transcribe, y eso genera falsas alarmas). En
una línea de hasta ~3 sílabas, no rechaces solo por el texto (estado inconcluso).

Una similitud alta no garantiza el sentido correcto: 90 % de texto puede esconder un "no" que desapareció. Revisa
aparte las **palabras críticas** de cada línea: **negaciones** (no, nunca, ni, jamás), **números** y **nombres**. Si
una falta o cambia, la toma se rechaza aunque tenga buena nota. Registra también WER/CER si quieres comparar modelos
entre sí.

## 2. Acento (obligatorio, siempre con herramienta)

Los modelos de voz tienden al acento europeo. En nuestros doblajes al portugués, un modelo marcó acento de
Portugal en ~60 % de los candidatos a perfil; en otro juego, 16 % de las líneas publicadas salieron con ese acento y
los jugadores se quejaron. En español el riesgo es el mismo, hacia el **acento de España**: perfiles que pasaron en
la frase de prueba se deslizaron hacia él en el 25–58 % de las líneas reales.

| idioma | juez | filtro |
|---|---|---|
| **es-419** | CommonAccent es ([`Jzuluaga/accent-id-commonaccent_xlsr-es-spanish`](https://huggingface.co/Jzuluaga/accent-id-commonaccent_xlsr-es-spanish), MIT; XLSR-53 + 6 clases, la clase 0 = sur de España) → p(España) | **≤ 0,20** + detección de idioma de Whisper p(es) **≥ 0,90** |
| pt-BR (guía original) | `lgris/portuguese-accent-classifier` (wav2vec2) → p(pt-PT), promedio de ventanas de 5 s | ≤ 0,2 |

- **Por qué dos medidas**: un acento extranjero arrastra a Whisper hacia otro idioma (pt/en); p(es) bajo delata una voz
  que "no suena a español" aunque el clasificador de acento no la marque.
- Línea de hasta 8 sílabas: el juez no vale; estado **inconcluso**, no apliques el filtro.
- Calibración medida: España forzada ≈ 0,58; México ≈ 0,08; el actor sin etiqueta ≈ 0,10.
- Aplícalo a los candidatos a **perfil**, a **cada toma**, en el pod (comprobado con 5 audios de nota conocida) y al
  **paquete final**, por personaje.
- Calibra con **controles positivos**: genera a propósito una voz con acento de España; si el juez no la marca, está
  roto.
- Límite honesto: no medimos la precisión de este juez contra el oído. Hay falsas alarmas: risas y tartamudeos que
  Whisper no transcribe, nombres extranjeros mal oídos, interjecciones muy cortas. Lee la transcripción (ASR) de la
  toma marcada antes de gastar GPU en una nueva. Sirve para barrer y elegir entre tomas, no como prueba.
- Personaje que sigue con acento de España: perfil nuevo y **volver a doblar el personaje entero** (cambiar el
  perfil solo en las líneas malas hace que la voz cambie entre líneas).

## 3. Género

Perfiles elegidos solo por texto y acento ya les dieron voz femenina a decenas de personajes masculinos (y al revés),
porque ningún otro filtro mira el género. Clasificador simple: embeddings ECAPA (speechbrain voxceleb) + regresión
logística entrenada con personajes de género obvio. Filtro: P(femenino) < 0,35 para hombre, > 0,65 para mujer, en el
perfil y en cada toma. Audita por personaje (mediana), no solo por línea.

## 4. Misma persona

Un juez de similitud de voz (embeddings de locutor, p. ej. ECAPA o el codificador de locutor de un modelo TTS, con
coseno, o mejor, un LDA entrenado con los propios personajes del juego). Regla: el actor comparado consigo mismo
(~0,70 en nuestro juez). Cuidados:
- no vale en un tramo < ~0,9 s ni en un grito;
- la altura y el "parecido" se miden contra **la misma línea** del actor, no contra su promedio;
- la voz pierde parecido en cada paso (actor → perfil → líneas): mide las líneas finales, no solo el perfil.

**El perfil de voz en español**: una frase en español dicha con la **voz del actor original** (un fragmento del
actor como referencia), **sin ninguna etiqueta de acento**. Reutilizar un perfil en portugués o en inglés para hablar
español fue rechazado (Whisper oyó portugués hasta con p 0,79). Reevalúa los candidatos en **4 líneas reales** del
personaje con este juez y con el de acento: pasar en la frase de prueba no basta.

## 5. La matriz de aceleración (tiempo)

El modelo no tiene control de duración. El tiempo se controla en cuatro escalones, del más barato al más caro:

**1. Previsión antes de generar**
```
prevista = sílabas × segundos por sílaba del perfil × efecto de la emoción + pausas + ~0,5 s por puntos suspensivos en medio
factor   = prevista / ventana del actor
factor > 1,05 → agrega [speaking quickly, hurried]
```
Segundos por sílaba: mídelos con la frase del perfil (típicamente 0,15–0,28 s en nuestros doblajes al portugués; en
español, mide el tuyo con la frase del perfil).

Efecto medido de cada comando en el tiempo (× la duración sin comando), en el Drama 3 (medido en portugués;
recalíbralo con tu primera prueba, ver al final):

| comando | × | comando | × |
|---|---|---|---|
| `[cold, menacing, quiet]` | 1,32 | `[determined, firm]` | 1,04 |
| `[in pain, gritting teeth]` | 1,23 | `[exhausted, out of breath]` | 1,04 |
| `[confused, hesitant]` | 1,19 | `[angry]` | 1,04 |
| `[whispering]` | 1,15 | `[bitter, resigned]` | 1,03 |
| `[afraid, trembling]` | 1,10 | `[sad, holding back tears]`, `[sarcastic]`, `[proud, confident]`, `[calm, wise, measured]` | 1,01 |
| `[mocking, laughing]` | 1,06 | (sin comando) | 1,00 |
| `[crying]`, `[tender, warm]` | 1,05 | `[contemptuous, sneering]` | 0,98 |
| `[desperate, pleading]` | 1,04 | `[disgusted]` | 0,95 |
| | | `[surprised]` | 0,91 |

| comando de tiempo | efecto |
|---|---|
| `[speaking quickly, hurried]` | 0,84 en la línea entera; **~0,73 generando frase por frase** (0,60–0,81 según el personaje) |
| `<fast>…</fast>` | 0,88 |
| `[pause]` / `[long pause]` | +0,7 s / +1,1 s (donde el actor hace una pausa > 0,45 / > 1,2 s) |
| `[speaking slowly]` | **prohibido** (le quita la identidad a la voz) |

**2. Elección de la toma**: si la mejor no cabe, cámbiala por la más corta que pase los jueces (ventana de altura de
3,5 semitonos; con una ventana estrecha, la elección termina quedándose con la toma más larga).

**3. Montaje**: acelera hasta 1,2× (`atempo`, sin cambiar el tono), con hasta 0,25 s más allá del final del actor si
hay silencio. Regla de caber: `línea ≤ (ventana + 0,1) × 1,2`.

Las tres holguras de tiempo de la guía tienen funciones distintas:

| holgura | dónde | para qué |
|---|---|---|
| +0,28 s | duración **pedida** a OmniVoice ([`03`](03-local-omnivoice.md)) | darle aire al modelo sin dejarlo inventar palabras |
| +0,1 s | regla de **caber** | margen de medición (recorte de silencio en los extremos) |
| hasta +0,25 s | **montaje** | invadir el silencio que el archivo original todavía tiene después del actor |

**4. Acortar el texto**, solo lo que ni así cabe:
```
meta de sílabas = sílabas × (duración permitida ÷ duración prevista) × 0,92
duración permitida = (ventana + 0,1) × 1,2
```
Reescribe manteniendo el sentido; avisa a quien dobla de lo que se perdió (nombre cortado, grosería que se quitó).
El subtítulo del juego no cambia solo.

**Recalibra**: mide el efecto real de la prisa justo después de la primera prueba (frases de ≥ 6 sílabas con y sin el
comando) y usa lo medido en el resto del juego. En una corrida real, no recalibrar dejó ~18 % de las líneas fuera de
tiempo y costó dos días de arreglos; con la matriz completa, quedó ~1 % (exceso mediano de 0,08 s).
