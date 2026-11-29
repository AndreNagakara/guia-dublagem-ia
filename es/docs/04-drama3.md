# 04 — Caminos B y C: Fish Drama 3 (local o en el pod)

El **Drama 3** de Fish Audio acepta dirección de emoción y de ritmo entre corchetes y mantiene la voz en el registro
del perfil incluso en líneas cargadas de emoción. Fue el modelo que dio los doblajes más naturales, y es el que
usamos en nuestros doblajes de juegos al **español latinoamericano**. Revisa la licencia del modelo antes de publicar
algo.

## 1. Dónde corre

| | local (B) | pod (C) |
|---|---|---|
| programa | `speech.cpp` 0.10.0 (Windows/Linux, Vulkan; github.com/nyosegawa/speech.cpp) con el GGUF **Q4_K** (`sakasegawa/drama-3-GGUF`, ~21 GB) | **SGLang-Omni** con `fishaudio/drama-3-int4` (oficial, 4 bits) |
| memoria | 16 GB de VRAM + el resto del modelo en la RAM (32 GB de RAM o más) | 80–96 GB de VRAM |
| ritmo | ~3 s de máquina por 1 s de voz | ~90 líneas aprobadas/min en el método completo, ~210/min en el simple, en una RTX PRO 6000 ([`05-pod.md`](05-pod.md)) |

Local:
```
speech voice MODELO perfil.wav --transcript "<texto exacto del perfil>" p_personaje.voice.gguf
speech serve MODELO --port 8080 --add-voice p_personaje=p_personaje.voice.gguf
POST /v1/audio/speech  {"input": "<texto>", "voice": "p_personaje", "seed": 1, "response_format": "wav"}
```
Pod (SGLang-Omni): `POST /v1/audio/speech` con `{"input", "references": [{"audio_path", "text"}], "temperature":
1.0, "top_p": 0.9, "top_k": 30, "max_new_tokens": 2048, "response_format": "wav"}`.

**No hay control de duración**: `max_seconds` solo corta. El tiempo se controla con la matriz
([`06-calidad.md`](06-calidad.md) §5).

**Voz sin referencia**: con `"voice": "none"` y una descripción corta de la voz entre corchetes delante del texto
(`[Latin American old man, deep raspy voice, calm] ...`), el modelo inventa una voz; la semilla elige cuál. Útil
para un personaje sin un actor en quien basar la voz. Genera ~15, filtra por medida (incluido el juez de acento), y
la elegida se vuelve el perfil.

## 2. Dirección con vocabulario cerrado

El comando va entre corchetes delante del texto: `[angry] ¡Lárgate de aquí!`. Los comandos son en **inglés** y son
del modelo (no del idioma de la línea): se usan igual en español. Solo de una lista aprobada de oído; la dirección
libre cambia la voz. Lista que funcionó (efecto en el tiempo en [`06-calidad.md`](06-calidad.md) §5):
`[afraid, trembling]`, `[sad, holding back tears]`, `[crying]`, `[desperate, pleading]`, `[whispering]`,
`[cold, menacing, quiet]`, `[contemptuous, sneering]`, `[sarcastic]`, `[mocking, laughing]`, `[proud, confident]`,
`[determined, firm]`, `[exhausted, out of breath]`, `[in pain, gritting teeth]`, `[surprised]`,
`[confused, hesitant]`, `[bitter, resigned]`, `[tender, warm]`, `[calm, wise, measured]`, `[disgusted]`, `[angry]`.

Ejemplos: `[afraid, trembling] No... no me dejes aquí.` · `[cold, menacing, quiet] Vuelve a tocarla y te mato.` ·
`[tender, warm] Ya pasó. Estás a salvo.`

Quien elige la emoción es un modelo de lenguaje pequeño (p. ej. Qwen3-4B-Instruct) que lee la escena, con dos
reglas que evitaron errores graves:
- elegir la **manera de hablar**, no el tema (sin eso, líneas tranquilas que *hablaban* de dolor salían llorando);
- darle el nivel y la agitación **medidos en el audio del actor** (habla fuerte y agitada → determinación/enojo).

Revisa la lista final por muestreo: el miedo y la sorpresa todavía salen como enojo a veces.

## 3. La receta que sonó mejor

1. **Perfil de 3 referencias**: las 10 líneas más típicas del actor se vuelven 3 frases en **español
   latinoamericano**, dichas con la **voz del actor original** (un fragmento del actor como referencia) y **sin
   ninguna etiqueta de acento**; se queda el trío con mejor texto, acento y parecido con el actor.
   - Reutilizar un perfil en portugués o en inglés para hablar español fue **rechazado**: Whisper oyó portugués
     hasta con p 0,79.
   - **Reevalúa los candidatos en 4 líneas REALES del personaje** antes de fijar el perfil: perfiles que pasaron en
     la frase de prueba se deslizaron hacia el acento de España en el 25–58 % de las líneas reales.
2. **Perfil FUERTE** de la misma voz (3 frases con `[proud, confident, speaking loudly]` / `shouting`): se usa en las
   líneas en que el actor fuerza la voz. La referencia tranquila frena la fuerza y ninguna etiqueta lo compensa.
3. **Frase por frase**: cada frase es un pedido; pégalas con las pausas del actor. Una pregunta de sí/no tiene que
   **subir** al final cuando el actor sube (revisa la altura en el último 30 % de la frase).
4. **6 tomas por frase**, elección por medida: juez de misma persona, altura relativa a la del actor en esa línea,
   fuerza (esfuerzo espectral), aspereza y ritmo.
5. Grito sin palabras, gemido, golpe: **se queda el sonido del actor**.
6. Línea que no cabe en el tiempo: cámbiala por una toma más corta que pase (ventana de altura de 3,5 semitonos).
7. **Filtro de género**: revisa que la voz de cada toma esté en el género del personaje (altura media y
   clasificador); las voces cambiadas pasan desapercibidas en lote.
8. Opcional: ecualización fija por personaje (acerca el timbre al del actor; no es conversión de voz). A media
   intensidad.

## 4. Prohibido

- `[speaking slowly]`/`<slow>`: le quita la identidad a la voz.
- Dirección libre fuera de la lista.
- Voz original de otro idioma como referencia directa (trae el acento de ese idioma).
