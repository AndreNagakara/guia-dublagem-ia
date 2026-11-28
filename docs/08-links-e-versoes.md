# 08 — Onde baixar cada coisa, e as versões que funcionaram

Endereços conferidos em 28/11/2026. "Versão testada" é a que rodou nas dublagens deste guia; versões mais novas
provavelmente funcionam, mas os comandos do guia não foram testados nelas. **Leia a licença de cada item antes de
publicar um mod** (resumo no fim).

## Geração de voz

| o quê | onde | licença | versão testada | nota |
|---|---|---|---|---|
| OmniVoice (pacote `omnivoice`) | https://github.com/k2-fsa/OmniVoice · `pip install omnivoice` | código Apache-2.0; **pesos CC-BY-NC** | 0.2.1 | caminho A |
| ajuste fino pt-BR do OmniVoice | https://huggingface.co/edwixx/omnivoice-brpt-v15 | o card diz Apache-2.0, mas é derivado dos pesos CC-BY-NC | — | ver "Licenças" |
| speech.cpp (roda o Drama 3 local, Vulkan) | https://github.com/nyosegawa/speech.cpp/releases (Windows: `speech-<versão>-windows-x64-vulkan.zip`) | MIT | **0.10.0** | caminho B; confira o `SHA256SUMS` da release |
| Drama 3 em GGUF (para o speech.cpp) | https://huggingface.co/sakasegawa/drama-3-GGUF (arquivo `Drama-35B-A3B-v3-Q4_K.gguf`, ~21 GB) | Fish Audio Community License 1.0 | Q4_K | caminho B |
| Drama 3 oficial em 4 bits (pod) | https://huggingface.co/fishaudio/drama-3-int4 | Fish Audio Community License 1.0 | — | caminho C |
| SGLang-Omni (servidor do pod) | https://github.com/sgl-project/sglang-omni · receita: https://sgl-project.github.io/sglang-omni/cookbook/fishaudio_drama3.html | Apache-2.0 | — | `uv pip install -e ".[fishaudio]"`, `sgl-omni serve --model-path fishaudio/drama-3-int4` |

## Juízes (pacote `juizes/` deste repositório)

| o quê | onde | licença | versão testada |
|---|---|---|---|
| Whisper large-v3-turbo para faster-whisper | `WhisperModel("large-v3-turbo")` baixa sozinho (hoje em https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo) | MIT | — |
| faster-whisper | https://github.com/SYSTRAN/faster-whisper · `pip install faster-whisper` | MIT | 1.2.1 (ctranslate2 4.7.2) |
| sotaque pt-BR × pt-PT | https://huggingface.co/lgris/portuguese-accent-classifier | Apache-2.0 | — |
| sotaque espanhol (es-419 × Espanha) | https://huggingface.co/Jzuluaga/accent-id-commonaccent_xlsr-es-spanish (formato SpeechBrain) | MIT | — |
| embeddings de voz (ECAPA) | https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb · `pip install speechbrain` | Apache-2.0 | speechbrain 1.1.1 |
| números por extenso | https://pypi.org/project/num2words/ | LGPL-2.1 | 0.5.14 |
| transformers / librosa / soundfile | PyPI | Apache-2.0 / ISC / BSD | 5.5.4 / 0.11.0 / 0.13.1 |

Os juízes foram testados com Python 3.11.9 e PyTorch 2.12.0 (CPU). Instalação: `pip install -r requirements-juizes.txt`.

## Ferramentas e serviços

| o quê | onde | nota |
|---|---|---|
| ffmpeg | https://ffmpeg.org/download.html (Windows: https://www.gyan.dev/ffmpeg/builds/ ou `winget install Gyan.FFmpeg`) | testado com 8.1.2 |
| PyTorch com CUDA (NVIDIA) | https://pytorch.org/get-started/locally/ | escolha a versão de CUDA do seu driver |
| PyTorch com ROCm (AMD) no Windows | repositório da AMD: https://repo.radeon.com/rocm/windows/ (ex.: `torch-2.9.1+rocm7.2.1`, Python 3.12) | não vem do pytorch.org; confira se a sua placa está na lista de suporte |
| RunPod (pod) | https://www.runpod.io/ | ver `05-pod.md` |
| Kaggle (GPU grátis com limites) | https://www.kaggle.com/ | sessão de até 12 h, cota semanal, T4 |

## Licenças: o que muda para o seu mod

- **OmniVoice: os pesos são CC-BY-NC (não comercial).** O ajuste fino pt-BR se declara Apache-2.0, mas é derivado
  desses pesos. O caminho seguro é tratar tudo o que sai do caminho A como **uso não comercial**: mod gratuito,
  sem venda nem conteúdo pago.
- **Drama 3 (int4 e GGUF): Fish Audio Community License 1.0.** Pesquisa e uso não comercial são livres. Uso
  comercial só para quem tem receita anual abaixo de US$ 500 mil, e é proibido oferecer o modelo como serviço
  hospedado para terceiros. O modelo base `fishaudio/drama-3` usa outra licença, a de pesquisa.
- Licenças mudam: confira a página de cada modelo no dia em que for publicar.
