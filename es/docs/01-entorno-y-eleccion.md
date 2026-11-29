# 01 — Lo que aguanta tu computadora, y qué elegir

Números medidos en doblajes reales (no son una promesa: varían con la longitud de las líneas y la versión de los
programas).

## 1. Requisitos por camino

| | A. OmniVoice local | B. Drama 3 local | C. Drama 3 en el pod |
|---|---|---|---|
| VRAM | 8 GB funciona; 12–16 GB cómodo | 16 GB (la mitad del modelo queda en la RAM) | no importa (es la del pod) |
| RAM | 16 GB | **32 GB o más** | 16 GB |
| Disco | ~30 GB de modelos + ~3× el audio de voz del juego | ~45 GB de modelos + ídem | ídem, en tu computadora; el pod tiene el suyo |
| Tarjeta de video | NVIDIA (CUDA) o AMD reciente (ROCm). Apple Silicon: posible, no probado | cualquiera con Vulkan (speech.cpp) | — |
| Velocidad medida | ~600 líneas/h en una tarjeta de la clase RTX 5070 Ti; ~110 líneas/h en una RX 9060 XT (medido en portugués) | ~30 líneas/h en el método completo (6 tomas por frase, todos los jueces) | **~90 líneas/min** en el método completo en una RTX PRO 6000 96 GB; ~210/min en el método simple |
| Español | **no probado por nosotros** (modelo base `k2-fsa/OmniVoice`); piloto primero | **usado** en doblajes al español latinoamericano | **usado** en doblajes al español latinoamericano |
| Costo externo | cero | cero | ver §4 |

Para tener una idea de escala: un juego de acción con historia tiene de 5 mil a 35 mil líneas. 8 mil líneas son
~13 h en una tarjeta buena en el camino A, ~11 días en el B, y ~1h30 de generación en el C.

## 2. Cómo elegir (el diagnóstico lo hace por ti)

El diagnóstico (`../tools/diagnostico.py`) sugiere el camino pensando en el portugués. Para español, el orden
cambia: B y C son los caminos que usamos en doblajes al español latinoamericano; A queda como opción de costo cero
que primero hay que validar con un piloto.

```
¿presupuesto cero?
 ├─ sí → ¿16 GB de VRAM + 32 GB de RAM y paciencia? ── sí → B (Drama 3 local)
 │        └ no → ¿tarjeta con ≥ 8 GB? ── sí → A (OmniVoice base, no probado en español: piloto primero)
 │                                     └ no → A con recortes (§3) o solo los principales; CPU solo para prueba
 └─ no → C (pod) para generar el juego
```

En cualquier camino, **haz primero el piloto local** (20–30 líneas): es donde se ajustan la voz, el acento y el
tiempo, gratis. En el camino A el piloto decide además si el modelo base sirve en español para ese juego: si el
acento o el idioma no pasan los jueces, cambia a B o C.

## 3. Máquina débil: qué recortar, en orden

Recorta de lo que menos se oye a lo que más se oye:
1. **Alcance**: dobla primero las escenas (cinemáticas) y los personajes principales; las líneas de multitud y los
   gruñidos se quedan en el original (gruñido y grito sin palabras siempre se quedan con el actor: el TTS los hace
   mal).
2. **Tomas**: de 6 a 3 por línea; quédate con la primera que pase los jueces ("una toma a la vez hasta que pase").
3. **Jueces pesados**: mantén **texto** (Whisper) y **acento** (CommonAccent + idioma detectado por Whisper); quita
   los de tono, aspereza y ritmo.
4. **Whisper más pequeño** (`small` en vez de `large-v3-turbo`) solo para revisar el texto; pierde precisión en
   líneas cortas.
5. **Correr en CPU**: solo para un piloto de pocas líneas. El juego entero en CPU tarda semanas.
6. Si nada de esto alcanza: **pod** solo para la generación (camino C), con todo preparado en casa.

Nunca recortes: el respaldo del juego, la revisión del paquete instalado, el filtro de acento.

## 4. Pod (alquiler de GPU por hora): costos y límites

- Cobra **por hora encendido**, incluso mientras piensas o corriges algo. Prepara todo en casa; el pod solo genera.
- Precio de referencia (nov/2026, cambia siempre): A100 80 GB por ~US$ 1,40/h en la nube "Community" de RunPod,
  contra ~US$ 2,20/h en la "Secure". La RTX PRO 6000 96 GB rinde ~2,5× la A100. Suma disco y el tiempo de arranque
  (15–30 min).
- Un juego de 8 mil líneas en el método completo: ~1h30 de generación + ~45 min de arranque y prueba ≈
  **US$ 5 a 10**. Errores en el kit (ruta equivocada, falta de memoria) costaron hasta 1h30 extra en una corrida
  real.
- **Tope de horas y de gasto obligatorio** antes de encender el pod (`config.json`, sección de presupuesto).
- Riesgos: pod olvidado encendido (cobra hasta que se acabe el saldo), pod sin volumen persistente (lo que no se
  copió a casa se pierde en el STOP), máquina que desaparece (el vigilante solo no basta: alguien tiene que revisar
  cada 15 min). STOP al final, nunca *terminate*.
- Todo esto se trata en [`05-pod.md`](05-pod.md).

## 5. Lo que el diagnóstico no sabe

- Si el juego usa un formato de audio conocido (Wwise, FMOD, archivos sueltos, Unreal IoStore) y si el texto en
  español está accesible (subtítulos oficiales en español). Eso lo descubre el agente mirando la carpeta del juego
  ([`02-cadena-completa.md`](02-cadena-completa.md) §1).
- Si vas a jugar mientras la GPU trabaja: generación y juego en la misma tarjeta traban los dos. Córrelo de noche o
  con el juego cerrado.
