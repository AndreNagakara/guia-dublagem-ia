# 03 — Camino A: 100 % local con OmniVoice (costo externo cero)

> **Antes de empezar, en español:** este camino fue el método de nuestras primeras doblajes completas **al
> portugués** (decenas de miles de líneas). **No lo probamos en español.** Lo que sigue describe el mismo método
> como punto de partida; si lo intentas, haz primero un **piloto pequeño** (unas 20 líneas de un personaje,
> escuchadas y medidas). Para español latinoamericano recomendamos el **Drama 3** ([`04-drama3.md`](04-drama3.md)),
> que es lo que usamos de verdad en nuestras doblajes de juegos al español latinoamericano.

En portugués, la voz quedaba un poco menos parecida al actor y con menos emoción que en el Drama 3, pero corre en
una tarjeta de video doméstica y no cuesta nada más que la luz.

## 1. Qué instalar

- Python 3.10–3.12 en un entorno separado (venv).
- PyTorch con GPU: CUDA (NVIDIA) o ROCm (AMD; en Windows, solo tarjetas soportadas por AMD, p. ej. RDNA 4).
- El paquete `omnivoice` (sigue la instalación del repositorio oficial de OmniVoice) y el modelo base
  **`k2-fsa/OmniVoice`** (Hugging Face). **Los pesos de OmniVoice son CC-BY-NC (no comercial)**: trata lo que salga
  de este camino como uso no comercial. Enlaces y versiones en [`08-enlaces-y-versiones.md`](08-enlaces-y-versiones.md).
  - El ajuste fino que usamos en portugués, `edwixx/omnivoice-brpt-v15`, es **solo para portugués de Brasil**: no
    sirve para español.
- `faster-whisper` (texto) — en AMD no usa la GPU: usa el Whisper del propio PyTorch o córrelo en la CPU.
- ffmpeg.

Tarjeta AMD con ROCm: exporta `MIOPEN_FIND_MODE=2` (sin eso, cada línea de duración nueva cuesta ~25 s de búsqueda
de algoritmo) y corre la parte de generación en **bf16** (4–5× más rápido; convierte solo la pila del modelo de
lenguaje, no el tokenizador de audio, que espera float32).

## 2. La llamada

```python
from omnivoice import OmniVoice, OmniVoiceGenerationConfig
m = OmniVoice.from_pretrained('k2-fsa/OmniVoice').to('cuda').eval()
gc = OmniVoiceGenerationConfig(num_step=32, guidance_scale=2.0, t_shift=0.1, layer_penalty_factor=5.0,
                               position_temperature=5.0, class_temperature=0.0, denoise=True,
                               pad_duration=0.15, fade_duration=0.08)
p = m.create_voice_clone_prompt('referencia.wav', ref_text='texto exacto de la referencia', preprocess_prompt=True)
torch.manual_seed(zlib.crc32(clave.encode()) % 2**31)          # semilla estable por línea
w = m.generate(text=texto_es, language='es',                    # confirma el código de idioma en la ficha del modelo
               voice_clone_prompt=p,
               duration=duracion_pedida, generation_config=gc)
```

Tres detalles que valen más que cualquier parámetro:
- **Sin instrucción de acento.** En portugués, el ajuste fino brasileño se entrenó con `instruct='portuguese
  accent'` y sin ella el acento empeoraba (medido: 0,36 → 0,29 de acento extranjero, identidad 0,37 → 0,42). Esa
  instrucción es **de ese ajuste fino y solo del portugués**. Para español no probamos ninguna instrucción
  equivalente: no supongas que existe; lee la ficha del modelo y mide.
- **Semilla por `zlib.crc32`**, nunca `hash()` de Python (que cambia en cada ejecución y rompe la reanudación).
- **Duración pedida = el tramo hablado del actor + 0,28 s**. Sin tope, una línea corta en una ventana larga hace que
  el modelo invente palabras para llenar el tiempo; con un tope demasiado rígido, una palabra corta sale cortada.
  Cuando una toma salga vacía o cortada, prueba la duración natural (sin `duration`).

## 3. La referencia (donde vive el acento)

- **Perfil en español, no en inglés ni en portugués.** Genera una frase **inventada en español latinoamericano**, de
  4–6 s, con la **voz del actor original** (un fragmento del actor como referencia, de preferencia su línea más
  *típica*) y **sin ninguna etiqueta de acento**. Que la frase tenga sonidos que delatan el acento de España (por
  ejemplo "z", "ce", "ci", muchas "s" y "j"); quédate con la toma que pasa en texto, acento latinoamericano y misma
  persona; corta 3 s en un valle de energía. Eso se vuelve el perfil del personaje.
  - Reutilizar un perfil en portugués o en inglés para hablar español fue **rechazado**: Whisper oyó portugués
    hasta con p 0,79. (En nuestras doblajes al portugués, con perfil sacado del inglés, 0 de 32 tomas de un
    protagonista salían sin acento; con el perfil en el idioma de destino, casi todas.)
  - **Reevalúa los candidatos en 4 líneas REALES del personaje**: perfiles que pasaron en la frase de prueba se
    deslizaron hacia el acento de España en el 25–58 % de las líneas reales.
- **Referencia de cada línea** = perfil en español (3 s) + 0,30 s de silencio + el inglés **de esa** línea (trae la
  entonación del actor). Grito: solo el perfil.
- El prompt tiene que ser corto en relación con el texto generado: una referencia demasiado larga con un texto corto
  hace que el modelo **siga en inglés** ("fuga": una palabra en inglés en medio del español).
- El perfil se calcula **una vez** y se reutiliza; si cada lote lo recalcula, el mismo personaje termina con dos
  voces.

## 4. Una toma a la vez, con filtros

Genera una toma, revisa todo y quédate con la **primera que pasa**; si no pasa, semilla nueva (hasta ~6). Filtros:
1. **Texto**: Whisper contra el texto pedido, similitud ≥ 0,9 (ignora los nombres propios del juego).
2. **Acento**: clasificador CommonAccent, p(España) ≤ 0,20, más la detección de idioma de Whisper, p(es) ≥ 0,90
   ([`06-calidad.md`](06-calidad.md) §2); y un detector de **fuga de inglés**: genera la misma línea con una
   referencia limpia solo en español ("gemelo limpio") y compara; una palabra que solo aparece en la versión con el
   inglés es fuga.
3. **Misma persona**: juez de voz contra el perfil y contra líneas del propio personaje.
4. **Altura**: dentro de ±5 semitonos del actor (una voz que sube demasiado se vuelve otra persona u otro género).
5. **Tiempo**: cabe en la ventana con hasta 1,2× de aceleración.
6. **No está muda**: una toma vacía, truncada o con ruido (siseo) se rehace.

Un filtro que **no aplica** (línea demasiado corta para medir el acento, por ejemplo) no cuenta como reprobación.

Los jueces listos están en [`../../juizes/`](../../juizes/): `python -m juizes TOMA.wav --texto "..." --lingua es`.

## 5. Ritmo y escala

Medido en nuestras doblajes al portugués:
- ~600 líneas/h en una tarjeta de la clase RTX 5070 Ti; ~110/h en una RX 9060 XT (con bf16 y `MIOPEN_FIND_MODE=2`).
- Dos generadores en la misma tarjeta de 16 GB no caben: uno a la vez.
- Trabajo en lotes reanudables, separados de la ventana (el proceso tiene que sobrevivir si cierras la terminal),
  con registro de cada línea (toma, notas, aprobada o no).

## 6. Prohibido (probado y rechazado)

- Conversión de voz después del TTS (Seed-VC, etc.): estropeó el texto y el acento en una de cada tres líneas.
- Cambio de tono (pitch shift) para "engrosar" la voz.
- Perfil de un personaje cubriendo a otro.
