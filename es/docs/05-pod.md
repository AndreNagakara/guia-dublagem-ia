# 05 — Pod: el máximo de líneas por hora pagada

El pod (GPU rentada por hora, p. ej. RunPod) sirve para una sola cosa: **generar y juzgar** el juego entero. Cobra
por hora encendido, incluso mientras alguien piensa o corrige. Meta: la tarjeta cerca del 100 % desde el primer
hasta el último minuto, y el pod detenido en el minuto en que termina.

**Métrica para comparar**: segundos de audio generado por segundo de pod, contando el arranque y el juicio. En un pod
bien ajustado medimos ~14 s de audio por segundo de máquina (líneas cortas de juego, método simple).

No mezcles las métricas, miden cosas distintas:

| métrica | qué cuenta | ejemplo medido |
|---|---|---|
| tomas brutas por minuto | todo lo que generó el motor, aprobado o no | — |
| **líneas aprobadas por minuto** | líneas que pasaron los jueces (lo que importa para el plazo) | ~90/min (completo) y ~210/min (simple), RTX PRO 6000 |
| segundos de audio bruto por segundo de pod | velocidad del motor | ~14 s/s (método simple, líneas cortas) |
| segundos de audio **aprobado** por segundo de pod | velocidad útil, ya descontadas las rechazadas | calcúlalo en tu prueba |

Planea el costo por las líneas **aprobadas**, no por las tomas generadas.

## 1. Antes de encender (en casa, gratis)

- [ ] Textos, dirección, matriz de tiempo, perfiles y listas listos. **Calibra la prisa** en el modo en que vas a
      generar (frase por frase acorta más que la línea entera).
- [ ] Ningún texto enviado en otro idioma por error; sin paréntesis (el Drama 3 lee la referencia en su lugar).
- [ ] Rutas **Linux** en todos los archivos del kit.
- [ ] Juez de acento incluido y probado con 5 audios de nota conocida.
- [ ] Los jueces aguantan una línea rara (muda, cortísima, sin altura medible) sin tumbar el proceso.
- [ ] Medidas caras (p. ej. altura con pyin) calculadas una vez por toma.
- [ ] Kit probado en casa con un servidor falso que devuelve cualquier audio: toda la tubería corre.
- [ ] Trabajo en partes de ~250 líneas, reanudable, con una línea de "FIN" por parte.
- [ ] Estimación de horas × precio mostrada y aprobada.

## 2. Qué pod pedir

- **Nube "Community"** (más barata que la "Secure" para la misma tarjeta; en RunPod viene Secure por defecto). Si la
  tarjeta no está disponible, espera o elige otra mostrando el precio.
- Tarjeta: RTX PRO 6000 96 GB (mejor rendimiento medido) o A100/H100 80 GB. En la A100 el arranque del servidor es
  lento (`SGLANG_OMNI_STARTUP_TIMEOUT=3600`); en Blackwell usa `SGLANG_ENABLE_JIT_DEEPGEMM=0`.
- **≥ 32 vCPU** (los jueces que corren en el procesador son el siguiente cuello de botella), disco del tamaño del
  trabajo (~120–160 GB), **sin volumen persistente** (se cobra aparte), imagen PyTorch + CUDA 12.x, SSH expuesto.

## 3. Las cinco cosas que marcan el ritmo

1. **Servidor con lote continuo** (SGLang-Omni + Drama 3 int4): junta pedidos distintos en la misma pasada de la GPU
   (hasta 32). Generar una línea a la vez, como en un script de ejemplo, deja la tarjeta parada: >10× más lento.
2. **Muchos pedidos en vuelo**: varios procesos × varios hilos enviando pedidos (~3× las plazas del motor).
3. **Jueces en el propio pod**, junto con la generación (Whisper, acento, juez de voz en la GPU); una toma rechazada
   se rehace ahí mismo.
4. **Repartir la memoria**: el motor reserva lo que le indiques, no lo que usa. Reserva ~35 % para él y deja el resto
   para los procesos de jueces (~3–4 GB cada uno). Eso llevó la tarjeta de ~30 % a ~97 % de uso en una corrida real.
5. **Limitar los hilos de CPU por proceso** (`OMP_NUM_THREADS`, etc. = vCPU ÷ procesos): sin eso, cada proceso
   intenta usar todos los núcleos y la CPU se ahoga.

## 4. Encendido: piloto automático y vigilancia

- Todo separado de la sesión en el pod: `(setsid bash script.sh > log 2>&1 < /dev/null &)` (un `nohup &` simple
  deja el SSH colgado).
- **Tope de horas y de gasto: obligatorios.** Antes de encender, acuerda con la persona cuánto autoriza gastar y
  conviértelo en horas (US$ ÷ precio/h). El vigilante detiene el pod en ese tope, haya terminado o no.
- **Vigilante de parada** en un proceso separado: STOP cuando termine, cuando falle sin arreglo, tras 45 min sin
  archivo nuevo, o en el tope de horas. Usa la clave de la API que el propio pod expone en el entorno.
- **Un segundo vigilante fuera del pod** (en tu computadora, por la API del proveedor): si el pod se congela entero,
  el vigilante de adentro se congela con él. El de afuera revisa el tope y el avance y da STOP si el pod no
  responde.
- **Revisa las reglas del proveedor antes de cada pod**: qué pasa con los archivos en el STOP y si el disco/volumen
  sigue cobrando detenido cambian de proveedor a proveedor y según el tipo de almacenamiento. No lo supongas.
- **Piloto**: instala (2 intentos), levanta el motor (2 intentos; lo reinicia si se cae), corre una **prueba corta**
  (cero líneas = detiene todo), corre el juego, repite las partes que se cayeron y marca el fin.
- **Sincroniza a casa cada 3 min**: el pod sin volumen persistente pierde todo en el STOP. El vigilante solo detiene
  después de que la computadora confirme que trajo todo.
- **Vigila de verdad**: minuto a minuto durante el arranque y la prueba; después, cada 15 min por SSH (log, uso de la
  GPU, log del vigilante) hasta confirmar el STOP. Un vigilante automático solo ya dejó desaparecer un pod sin que
  nadie supiera por qué.
- **STOP, nunca terminate** (a menos que la persona lo pida). Después del STOP la dirección pasa a otra máquina: no
  te vuelvas a conectar.

## 5. Ajuste después de la prueba (5 min de medición)

| síntoma | causa | acción |
|---|---|---|
| GPU < 80 %, memoria sobrante | pocos pedidos en vuelo | más procesos/hilos |
| GPU < 80 %, memoria llena | el motor reservó de más | reducir la fracción del motor y subir procesos |
| falta de memoria en los procesos | demasiados procesos | uno menos y relanzar (reanuda) |
| carga de CPU por encima de los núcleos | hilos sin límite | limitar los hilos por proceso |
| juzgar 1 toma > 0,6 s | medida repetida / jueces en la CPU | memoizar; mover los jueces a la GPU |

## 6. Errores que costaron horas de pod

| error | arreglo |
|---|---|
| prueba con cero líneas (rutas de Windows en el kit) | preparar el kit con rutas Linux; la prueba corta lo detectó antes de gastar el juego |
| la corrida entera se cayó por falta de memoria | fracción del motor menor; menos procesos |
| 25 min de arranque en la A100 | timeout de arranque mayor |
| cientos de líneas en el idioma equivocado | revisar los textos antes de enviar |
| pod "parado" pagado | vigilante de inactividad + STOP al final + revisión humana cada 15 min |
