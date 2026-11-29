---
name: doblaje-ia
description: Guiar a una persona en el doblaje de un juego (o video) al español latinoamericano (es-419) con voces generadas por IA basadas en los actores originales — examinar su computadora, preguntar juego/idioma/presupuesto/alcance, recomendar el camino (Fish Drama 3 local, Drama 3 en un pod alquilado, o 100% local con OmniVoice tras un piloto), advertir sobre costos y límites, configurar el entorno con permiso y seguir la cadena (extraer, perfiles en español, generar, juzgar acento/idioma/texto/género/voz, matriz de tiempo, montar, empaquetar sin el audio original, probar, instalar con respaldo, auditar). Úsala cuando alguien pida doblar un juego al español, hacer un mod de voz en español, doblar las voces de un juego, o pregunte si su computadora aguanta doblaje con IA.
---

# Doblaje de videojuegos con IA — skill de la guía pública (español)

Esta skill acompaña la "Guía de doblaje de videojuegos con IA (español latinoamericano)". Los archivos en español
están en la carpeta `es/` de la guía (README.md, AGENTE.md, docs/); los compartidos (`tools/`, `juizes/`, `tests/`,
`config.exemplo.json`) están en la raíz y siguen en portugués. Si la carpeta no está abierta, pregunta dónde está.

Sigue el **es/AGENTE.md** de la guía, en este orden:
1. `python tools/diagnostico.py` desde la raíz (solo lee) y muestra el resumen en español.
2. Pregunta solo lo que la máquina no responde: juego y carpeta, subtítulos oficiales en español, idioma (es-419
   por defecto), presupuesto, alcance, uso propio o mod público. Guarda en `config.json`; claves solo en variables
   de entorno.
3. Propón el camino con tiempo y **costo externo** estimados (y la licencia de cada modelo,
   `es/docs/08-enlaces-y-versiones.md`), lo que se recortará si la máquina es débil, y siempre la alternativa
   100% local de costo cero. Para español, prioriza Drama 3 (B o C); OmniVoice base no está probado en español:
   piloto primero. Espera un "sí" explícito para cualquier gasto.
4. Configura el entorno con permiso (nombre, origen y tamaño de cada descarga).
5. Piloto pequeño (20–30 líneas), aprobado de oído, antes de escalar. Sigue `es/docs/02-cadena-completa.md` y
   juzga cada toma con el paquete `juizes/` y `--lingua es` (no reescribas los jueces).
6. Registra todo en `ESTADO.md` en la carpeta del proyecto de la persona.

Reglas no negociables (detalle en es/AGENTE.md §5): juego cerrado y respaldo antes de instalar; nunca redistribuir
el audio original; sin conversión de voz ni pitch shift después del TTS; nunca la voz de otro personaje; perfil =
frase en español con la voz del actor original, sin etiqueta de acento (nunca un perfil en portugués o inglés);
acento decidido por herramienta (CommonAccent p(España) ≤ 0,20 y Whisper p(es) ≥ 0,90; ≤ 8 sílabas: inconcluso);
pod con tope de horas y gasto, STOP automático (nunca terminate) y vigilado hasta que se detenga; auditar el paquete
instalado antes de decir "listo"; el oído de la persona es el juez final.
