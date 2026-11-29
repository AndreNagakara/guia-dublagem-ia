# 08 — Dónde descargar cada cosa, y las versiones que funcionaron

Direcciones verificadas el 28/11/2026. "Versión probada" es la que corrió en los doblajes de esta guía; las
versiones más nuevas probablemente funcionan, pero los comandos de la guía no se probaron en ellas. **Lee la
licencia de cada elemento antes de publicar un mod** (resumen al final).

## Generación de voz

| qué | dónde | licencia | versión probada | nota |
|---|---|---|---|---|
| OmniVoice (paquete `omnivoice`) | https://github.com/k2-fsa/OmniVoice · `pip install omnivoice` | código Apache-2.0; **pesos CC-BY-NC** | 0.2.1 | camino A; para español, el modelo base `k2-fsa/OmniVoice`, **no probado por nosotros en español**: haz un piloto pequeño primero |
| ajuste fino pt-BR de OmniVoice | https://huggingface.co/edwixx/omnivoice-brpt-v15 | la ficha dice Apache-2.0, pero deriva de los pesos CC-BY-NC | — | **solo portugués**: no sirve para español; ver "Licencias" |
| speech.cpp (corre Drama 3 en local, Vulkan) | https://github.com/nyosegawa/speech.cpp/releases (Windows: `speech-<versión>-windows-x64-vulkan.zip`) | MIT | **0.10.0** | camino B; verifica el `SHA256SUMS` de la release |
| Drama 3 en GGUF (para speech.cpp) | https://huggingface.co/sakasegawa/drama-3-GGUF (archivo `Drama-35B-A3B-v3-Q4_K.gguf`, ~21 GB) | Fish Audio Community License 1.0 | Q4_K | camino B; usado en doblajes al español latinoamericano |
| Drama 3 oficial en 4 bits (pod) | https://huggingface.co/fishaudio/drama-3-int4 | Fish Audio Community License 1.0 | — | camino C; usado en doblajes al español latinoamericano |
| SGLang-Omni (servidor del pod) | https://github.com/sgl-project/sglang-omni · receta: https://sgl-project.github.io/sglang-omni/cookbook/fishaudio_drama3.html | Apache-2.0 | — | `uv pip install -e ".[fishaudio]"`, `sgl-omni serve --model-path fishaudio/drama-3-int4` |

## Jueces (paquete [`../../juizes/`](../../juizes/) del repositorio)

| qué | dónde | licencia | versión probada |
|---|---|---|---|
| Whisper large-v3-turbo para faster-whisper (texto y **detección de idioma**, p(es) ≥ 0,90) | `WhisperModel("large-v3-turbo")` se descarga solo (hoy en https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo) | MIT | — |
| faster-whisper | https://github.com/SYSTRAN/faster-whisper · `pip install faster-whisper` | MIT | 1.2.1 (ctranslate2 4.7.2) |
| **acento español (es-419 × España)**, CommonAccent | https://huggingface.co/Jzuluaga/accent-id-commonaccent_xlsr-es-spanish (formato SpeechBrain) | MIT | — |
| acento pt-BR × pt-PT (solo para la guía en portugués) | https://huggingface.co/lgris/portuguese-accent-classifier | Apache-2.0 | — |
| embeddings de voz (ECAPA) | https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb · `pip install speechbrain` | Apache-2.0 | speechbrain 1.1.1 |
| números por extenso (`num2words(n, lang="es")`) | https://pypi.org/project/num2words/ | LGPL-2.1 | 0.5.14 |
| transformers / librosa / soundfile | PyPI | Apache-2.0 / ISC / BSD | 5.5.4 / 0.11.0 / 0.13.1 |

Calibración medida del juez de acento español: español de España forzado ≈ 0,58; México ≈ 0,08 (filtro:
p(España) ≤ 0,20). En líneas de ≤ 8 sílabas, los jueces de acento y de idioma no cuentan (inconcluso). En el
paquete, el español se activa con `--lingua es`.

Los jueces se probaron con Python 3.11.9 y PyTorch 2.12.0 (CPU). Instalación, desde la raíz del repositorio:
`pip install -r requirements-juizes.txt` ([`../../requirements-juizes.txt`](../../requirements-juizes.txt)).

## Herramientas y servicios

| qué | dónde | nota |
|---|---|---|
| ffmpeg | https://ffmpeg.org/download.html (Windows: https://www.gyan.dev/ffmpeg/builds/ o `winget install Gyan.FFmpeg`) | probado con 8.1.2 |
| PyTorch con CUDA (NVIDIA) | https://pytorch.org/get-started/locally/ | elige la versión de CUDA de tu driver |
| PyTorch con ROCm (AMD) en Windows | repositorio de AMD: https://repo.radeon.com/rocm/windows/ (p. ej., `torch-2.9.1+rocm7.2.1`, Python 3.12) | no viene de pytorch.org; verifica que tu tarjeta esté en la lista de soporte |
| RunPod (pod) | https://www.runpod.io/ | ver [`05-pod.md`](05-pod.md) |
| Kaggle (GPU gratis con límites) | https://www.kaggle.com/ | sesión de hasta 12 h, cuota semanal, T4 |

## Licencias: qué cambia para tu mod

- **OmniVoice: los pesos son CC-BY-NC (no comercial).** El ajuste fino pt-BR se declara Apache-2.0, pero deriva de
  esos pesos. El camino seguro es tratar todo lo que sale del camino A (modelo base o ajuste fino) como **uso no
  comercial**: mod gratuito, sin venta ni contenido de pago.
- **Drama 3 (int4 y GGUF): Fish Audio Community License 1.0.** La investigación y el uso no comercial son libres.
  El uso comercial solo para quien tiene ingresos anuales por debajo de US$ 500 mil, y está prohibido ofrecer el
  modelo como servicio alojado para terceros. El modelo base `fishaudio/drama-3` usa otra licencia, la de
  investigación.
- Las licencias cambian: revisa la página de cada modelo el día en que vayas a publicar.
