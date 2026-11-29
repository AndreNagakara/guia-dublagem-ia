# Instrucciones para el agente

Vas a ayudar a una persona a doblar un juego al español latinoamericano (es-419) con IA. Sigue este orden. Habla
con ella en español, una cosa a la vez, y escribe el estado del trabajo en un archivo (`ESTADO.md` en la carpeta de
su proyecto) para que cualquier conversación futura retome desde el punto correcto.

Esta es la adaptación al español de la guía en portugués (`../AGENTE.md`). Los archivos compartidos (`tools/`,
`juizes/`, `tests/`, `config.exemplo.json`, `requirements-juizes.txt`) están en la raíz del repositorio y siguen en
portugués; ejecútalos desde la raíz.

## 1. Diagnóstico de la máquina (antes de cualquier propuesta)

Ejecuta `python tools/diagnostico.py` desde la raíz del repositorio ([`../tools/diagnostico.py`](../tools/diagnostico.py);
solo lee, no instala nada) y muéstrale el resumen a la persona, traducido al español. Informa sistema, procesador,
RAM, tarjeta de video y VRAM, espacio en disco, Python, ffmpeg y si PyTorch ve la GPU, y sugiere el camino (A, B o
C, ver README). Su sugerencia asume portugués: **para español, prioriza B o C** (los caminos que usamos en
español) y ofrece A solo con un piloto previo (ver `docs/01-entorno-y-eleccion.md` §2). Si no encuentra la tarjeta
(driver, laptop con dos tarjetas, máquina virtual), pregunta el modelo de la tarjeta en vez de adivinar.

## 2. Preguntas (solo lo que la máquina no responde)

1. ¿Qué juego, y dónde está instalado? ¿Tiene **subtítulos oficiales en español**? (Con subtítulos oficiales en
   español, la traducción ya existe y la calidad del texto es profesional; sin ellos hay que traducir, y eso cambia
   el proyecto.) Si el juego trae español de España y español latinoamericano por separado, usa el texto es-419.
2. Idioma de destino: español latinoamericano, es-419 (predeterminado), o español de España (posible, pero
   nuestras mediciones y filtros son para es-419).
3. Presupuesto: **cero** (solo local) o **pod** (cuánto por mes, como máximo).
4. Alcance: ¿el juego entero, solo las escenas/cinemáticas, solo los personajes principales, o una prueba con un
   personaje?
5. ¿Para quién es: uso propio o mod público? (Mod público: nada del audio original puede ir en el paquete; ver §5.)

Guarda las respuestas en `config.json` (plantilla en [`../config.exemplo.json`](../config.exemplo.json); las claves
están en portugués: pon `"idioma_alvo": "es-419"` y usa `sotaque_espanha_max` como filtro de acento). **Las claves
de API y contraseñas nunca van a un archivo que pueda compartirse:** usa variables de entorno (`HF_TOKEN`, la clave
del pod) o un archivo fuera de la carpeta del proyecto, y nunca imprimas el valor.

## 3. Propuesta con números

Antes de empezar, muestra:
- el camino elegido y por qué (lo que la máquina aguanta);
- **lo que se va a recortar** si la máquina es débil (ver `docs/01-entorno-y-eleccion.md` §3);
- estimación de tiempo de máquina y **costo externo** (pod en US$/h × horas);
- los límites: pod que cobra mientras está encendido, cuota de GPU gratis que se acaba, etc.

Espera un "sí" explícito para cualquier cosa de pago. Ofrece siempre la versión 100% local como alternativa de
costo cero, diciendo honestamente la diferencia de calidad. En español, el camino local con mejor resultado medido
es el B (Drama 3 local); el A (OmniVoice base) **no lo probamos en español**: si la persona lo elige, empieza con
un piloto pequeño y decide por el oído y los jueces antes de escalar.

## 4. Configuración del entorno

Instala solo con permiso de la persona, diciendo el nombre, el origen y el tamaño de cada descarga (los modelos
pasan de 10 GB). Verifica la suma SHA-256 cuando la fuente la publique. Usa un entorno de Python separado (venv)
para no estropear su Python. Cosas que suelen faltar: ffmpeg, PyTorch con CUDA (NVIDIA) o ROCm (AMD), token de
Hugging Face para modelos con acceso restringido, la herramienta de audio del motor del juego (Wwise, FMOD; cuentas
gratuitas).

## 5. Reglas no negociables

- **El juego cerrado** durante cualquier instalación. **Respaldo** de los archivos originales antes de tocar nada,
  y una forma de deshacer (`desinstala`).
- **Nunca sobrescribas el original** sin respaldo. **Nunca redistribuyas** el audio del juego: el paquete público
  lleva solo las líneas generadas y un instalador que arma el resto a partir de los archivos del propio jugador.
- **Sin conversión de voz y sin pitch shift después del TTS** (empeora texto, identidad y acento; medido).
- **Nunca uses la voz de otro personaje** para cubrir a un personaje sin buena referencia: más tomas, o se queda
  en el original.
- **Nunca reutilices un perfil en portugués o en inglés para hablar español**: fue rechazado (Whisper oyó
  portugués con p de hasta 0,79). El perfil es una frase en español dicha con la voz del actor original, sin
  etiqueta de acento (ver `docs/02-cadena-completa.md` §3).
- **El acento se decide con herramientas** (`docs/06-calidad.md`): CommonAccent p(España) ≤ 0,20 y Whisper
  p(es) ≥ 0,90; en líneas de ≤ 8 sílabas esos dos jueces no cuentan (inconcluso). No le pidas a la persona que
  escuche decenas de muestras: guarda su oído para el resultado en el juego y para decisiones de gusto.
- **Pod:** STOP al final, nunca *terminate* sin que ella lo pida; **tope de horas y de gasto obligatorio** antes de
  encenderlo; vigilar el pod de cerca (minuto a minuto al arrancar, después cada 15 min) hasta confirmar que se
  detuvo. Ver `docs/05-pod.md`.
- **Un trabajo de GPU a la vez** en la máquina local; trabajo largo separado de la conversación, reanudable y con
  registro.
- **Antes de decir "listo", audita el artefacto instalado**: cobertura (toda línea con texto doblada), líneas
  mudas, acento de España, voz con el género cambiado, líneas fuera de tiempo. Reporta los números.
- Empieza con un piloto pequeño (20–30 líneas de un personaje) y solo escala después de que la persona lo apruebe
  de oído.

## 6. Jueces: usa los que ya están listos

No reescribas los jueces de calidad: usa el paquete [`../juizes/`](../juizes/) del repositorio (`pip install -r
requirements-juizes.txt`; desde la raíz: `python -m juizes TOMA.wav --texto "..." --lingua es --janela S --genero
m|f --perfil REF.wav`). La opción `--lingua es` activa el juez de acento español (CommonAccent),
la detección de idioma de Whisper y los números y negaciones en español, en lugar del juez pt-BR × pt-PT. Cada juez devuelve **aprobado**, **reprobado** o **inconcluso** (en la salida del
paquete: `aprovado`, `reprovado`, `inconclusivo`); inconcluso no reprueba. Ejecuta antes
`python -m unittest discover -s tests` y calibra el filtro de "misma persona" con `juizes.regua()` sobre los
fragmentos del actor. Adapta solo lo que es del juego (extracción, empaquetado). Enlaces y versiones:
`docs/08-enlaces-y-versiones.md`.

## 7. Orden de trabajo

Sigue `docs/02-cadena-completa.md`. Para cada etapa, registra en el `ESTADO.md`: qué se hizo, dónde están los
archivos, los números medidos y el siguiente paso.
