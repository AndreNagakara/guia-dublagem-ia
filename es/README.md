# Guía de doblaje de videojuegos con IA (español latinoamericano)

> **Adaptación al español** de la guía original en portugués de Brasil ([`../README.md`](../README.md)). El
> idioma de destino aquí es el **español latinoamericano (es-419)**; el español de España también es posible, pero
> todas nuestras mediciones son en es-419.

Una guía práctica para doblar las líneas de diálogo de videojuegos al español latinoamericano con voces generadas
por IA, basadas en los actores originales. Se escribió a partir de varios doblajes completos de juegos (decenas de
miles de líneas) y reúne lo que funcionó, lo que salió mal y cuánto cuesta cada camino.

Está hecha para seguirse **junto con un agente de IA de programación** (por ejemplo, Claude Code): el agente lee
las instrucciones, examina tu computadora, pregunta lo que necesita y propone el camino que cabe en tu máquina y en
tu bolsillo. También puedes leerla y seguirla a mano.

> **Uso responsable.** El doblaje de juegos con IA es para uso personal o mod de fans. Respeta los términos del
> juego y de la plataforma de mods, **nunca redistribuyas el audio original del juego** (el método de esta guía
> arma el mod a partir de los archivos del propio jugador), deja claro que las voces son generadas por IA y no uses
> la voz de nadie fuera de ese contexto.
>
> - Reconstruir los archivos en la computadora del jugador evita redistribuir el audio del juego, pero **no da, por
>   sí solo, autorización** para publicar voces sintéticas parecidas a las de actores reales. Antes de publicar un
>   mod, lee los términos del juego, de la plataforma de mods y la **licencia de cada modelo**: los pesos de
>   OmniVoice son **CC-BY-NC (no comercial)** y Drama 3 usa la Fish Audio Community License
>   ([`docs/08-enlaces-y-versiones.md`](docs/08-enlaces-y-versiones.md)).
> - No envíes grabaciones de actores a servicios o máquinas de terceros sin evaluar si puedes hacerlo.
> - **Alternativa sin parecido con nadie**: voces **originales** inventadas por el modelo a partir de una
>   descripción escrita (en Drama 3, `"voice": "none"` + la descripción entre corchetes, ver
>   [`docs/04-drama3.md`](docs/04-drama3.md)).

## Curso en video

**[Cómo doblar cualquier juego al español con IA usando Claude — curso completo](https://youtu.be/X25Syyp-i8E)**:
esta guía paso a paso con la aplicación de Claude (pestaña Code), desde los requisitos del sistema hasta la auditoría
del juego instalado.

Versión en portugués de Brasil: https://youtu.be/u3hRcFEvgnw

☕ **Apoya con un cafecito:** ¿te gustó la guía? Apoya con un aporte de cualquier monto por LivePix; acepta
tarjeta de crédito y Open Finance: https://livepix.gg/longgrip

## Por dónde empezar

1. Instala el agente de tu preferencia y abre en él la carpeta de la guía.
2. Copia la skill `es/skill/doblaje-ia` a la carpeta de skills del agente (en Claude Code: `~/.claude/skills/`), o
   simplemente pide: *"lee es/AGENTE.md y ayúdame a doblar el juego X al español"*.
3. El agente ejecuta [`../tools/diagnostico.py`](../tools/diagnostico.py) (desde la raíz del repositorio:
   `python tools/diagnostico.py`), que examina tarjeta de video, memoria, procesador y disco y dice qué se puede
   hacer en tu computadora (la salida del diagnóstico está en portugués). Respondes algunas preguntas (juego,
   idioma, presupuesto) y él arma el `config.json` (plantilla en [`../config.exemplo.json`](../config.exemplo.json)).
4. No se enciende nada de pago ni se instala nada en el juego sin tu "sí" explícito.

## Los caminos, del más barato al más caro

| camino | costo externo | calidad | necesita |
|---|---|---|---|
| **A. 100% local con OmniVoice** | **cero** | **no medida por nosotros en español** (en portugués: buena, voz menos parecida al actor y menos emoción); haz un piloto pequeño antes | tarjeta con ≥ 8 GB de VRAM (NVIDIA o AMD reciente); se puede correr en CPU, muy lento |
| **B. Fish Drama 3 local** | cero | mejor emoción y dirección de voz; **el que usamos en doblajes al español latinoamericano** | ≥ 16 GB de VRAM **y** ≥ 32 GB de RAM; lento (~3 s de máquina por 1 s de voz) |
| **C. Drama 3 en un pod alquilado** | algunos dólares por juego (GPU por hora) | la misma de B, en horas en vez de semanas; **el que usamos en español** | cuenta en RunPod (o similar) y tarjeta de crédito |

Para el español recomendamos **B o C**: son los caminos con los que doblamos juegos al español latinoamericano. El
camino A usa el modelo base de OmniVoice, que no probamos en español (el ajuste fino que usamos en la guía en
portugués solo habla portugués).

Detalles, límites y costos de cada uno: [`docs/01-entorno-y-eleccion.md`](docs/01-entorno-y-eleccion.md).

## Contenido

| archivo | tema |
|---|---|
| [AGENTE.md](AGENTE.md) | **instrucciones para el agente**: diagnóstico, preguntas, configuración, reglas de seguridad y de costo |
| [docs/01-entorno-y-eleccion.md](docs/01-entorno-y-eleccion.md) | qué aguanta cada máquina, qué recortar cuando no aguanta, costos y límites del pod |
| [docs/02-cadena-completa.md](docs/02-cadena-completa.md) | la cadena de punta a punta: extraer, emparejar texto y audio, perfiles, generar, juzgar, montar, empaquetar, instalar |
| [docs/03-local-omnivoice.md](docs/03-local-omnivoice.md) | **camino A**: la receta 100% local, sin costo externo |
| [docs/04-drama3.md](docs/04-drama3.md) | **caminos B y C**: Fish Drama 3, dirección de emoción, frase por frase |
| [docs/05-pod.md](docs/05-pod.md) | generar el máximo de líneas por hora pagada en un pod, y no dejar el pod encendido sin motivo |
| [docs/06-calidad.md](docs/06-calidad.md) | los jueces automáticos (texto, acento, género, misma persona) y la matriz de tiempo |
| [docs/07-trampas.md](docs/07-trampas.md) | los errores que más tiempo costaron, y la regla que nació de cada uno |
| [docs/08-enlaces-y-versiones.md](docs/08-enlaces-y-versiones.md) | dónde descargar cada modelo y herramienta, versiones probadas y **licencias** |
| [../juizes/](../juizes/) | **jueces listos** en Python (texto, acento, tiempo, tono, género, misma persona), con los tres estados; `python -m juizes --ajuda` (con `--lingua es` para español) |
| [../tools/diagnostico.py](../tools/diagnostico.py) | examina la máquina y recomienda un camino (solo Python, sin instalar nada) |
| [../config.exemplo.json](../config.exemplo.json) | la plantilla de configuración que el agente llena contigo |

Los archivos compartidos (`tools/`, `juizes/`, `tests/`, `config.exemplo.json`, `requirements-juizes.txt`) están en
la raíz del repositorio y no se tradujeron: sus nombres, opciones y mensajes siguen en portugués.

## Tres ideas que valen más que cualquier parámetro

1. **Tu oído es el juez final.** Las mediciones automáticas encuentran defectos antes que tú; nunca deben ganarle
   a lo que escuchaste.
2. **Revisa lo que va al juego, no el plan.** Antes de decir "listo", mide el paquete instalado: ¿toda línea con
   texto está doblada? ¿Alguna salió en inglés, muda o con acento de España?
3. **Empieza en pequeño.** Doblar las primeras 20 líneas de un personaje, escuchar y ajustar cuesta minutos;
   descubrir un defecto después de generar el juego entero cuesta días (o dinero de pod).

## Licencia

[MIT](../LICENSE): úsala, cópiala, modifícala y distribúyela libremente, manteniendo el aviso de copyright.
