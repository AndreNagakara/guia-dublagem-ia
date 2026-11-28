# 03 — Caminho A: 100% local com OmniVoice (custo externo zero)

Foi o método das primeiras dublagens completas (dezenas de milhares de falas). A voz fica um pouco menos parecida
com o ator e com menos emoção que no Drama 3, mas roda numa placa doméstica e não custa nada além de luz.

## 1. O que instalar

- Python 3.10–3.12 num ambiente separado (venv).
- PyTorch com GPU: CUDA (NVIDIA) ou ROCm (AMD; no Windows, só placas suportadas pela AMD, ex. RDNA 4).
- O pacote `omnivoice` (siga a instalação do repositório oficial do OmniVoice) e o ajuste fino em português do
  Brasil **`edwixx/omnivoice-brpt-v15`** (Hugging Face). **Os pesos do OmniVoice são CC-BY-NC (não comercial)**:
  trate o que sair deste caminho como uso não comercial. Links e versões em `08-links-e-versoes.md`.
- `faster-whisper` (texto) — na AMD ele não usa a GPU: use o Whisper do próprio PyTorch ou rode na CPU.
- ffmpeg.

Placa AMD com ROCm: exporte `MIOPEN_FIND_MODE=2` (sem isso, cada fala de tamanho novo custa ~25 s de busca de
algoritmo) e rode a parte de geração em **bf16** (4–5× mais rápido; converta só a pilha do modelo de linguagem, não
o tokenizador de áudio, que espera float32).

## 2. A chamada

```python
from omnivoice import OmniVoice, OmniVoiceGenerationConfig
m = OmniVoice.from_pretrained('edwixx/omnivoice-brpt-v15').to('cuda').eval()
gc = OmniVoiceGenerationConfig(num_step=32, guidance_scale=2.0, t_shift=0.1, layer_penalty_factor=5.0,
                               position_temperature=5.0, class_temperature=0.0, denoise=True,
                               pad_duration=0.15, fade_duration=0.08)
p = m.create_voice_clone_prompt('referencia.wav', ref_text='texto exato da referência', preprocess_prompt=True)
torch.manual_seed(zlib.crc32(chave.encode()) % 2**31)          # semente estável por fala
w = m.generate(text=texto_pt, language='pt', voice_clone_prompt=p,
               instruct='portuguese accent',                   # o gatilho do pt-BR deste ajuste fino
               duration=duracao_pedida, generation_config=gc)
```

Três detalhes que valem mais que qualquer parâmetro:
- **`instruct='portuguese accent'`**: o ajuste fino foi treinado com essa instrução; sem ela o sotaque piora
  (medido: 0,36 → 0,29 de sotaque estrangeiro, identidade 0,37 → 0,42). Leia o cartão do modelo.
- **Semente por `zlib.crc32`**, nunca `hash()` do Python (que muda a cada execução e quebra a retomada).
- **Duração pedida = o trecho falado do ator + 0,28 s**. Sem teto, fala curta numa janela longa faz o modelo
  inventar palavras para encher o tempo; com teto rígido demais, palavra curta sai cortada. Quando uma tomada sair
  vazia ou cortada, tente a duração natural (sem `duration`).

## 3. A referência (onde mora o sotaque)

- **Perfil em português, não em inglês.** Gere uma frase **inventada em pt-BR**, de 4–6 s, com os sons que
  denunciam sotaque estrangeiro (dia/tia, não/mãe/bem, "l" final, "rr" de carro), usando como referência a fala
  mais *típica* do ator; fique com a tomada que passa em texto, sotaque brasileiro e mesma pessoa; corte 3 s num
  vale de energia. Isso virou o perfil do personagem. Medido: com perfil tirado do inglês, 0 de 32 tomadas de um
  protagonista saíam sem sotaque; com o perfil em português, quase todas.
- **Referência de cada fala** = perfil pt (3 s) + 0,30 s de silêncio + o inglês **daquela** fala (traz a entonação
  do ator). Grito: só o perfil.
- O prompt tem de ficar curto em relação ao texto gerado: referência longa demais com texto curto faz o modelo
  **continuar em inglês** ("vazamento": uma palavra inglesa no meio do português).
- O perfil é calculado **uma vez** e reutilizado; se cada lote recalcular, o mesmo personagem ganha duas vozes.

## 4. Uma tomada por vez, com portas

Gere uma tomada, confira tudo, e fique com a **primeira que passa**; se não passar, nova semente (até ~6). Portas:
1. **Texto**: Whisper contra o texto pedido, semelhança ≥ 0,9 (ignore nomes próprios do jogo).
2. **Sotaque**: classificador de sotaque pt-BR × pt-PT (`06-qualidade.md`), e um detector de **vazamento de
   inglês**: gere a mesma fala com uma referência limpa só em português ("gêmeo limpo") e compare; palavra que só
   aparece na versão com o inglês é vazamento.
3. **Mesma pessoa**: juiz de voz contra o perfil e falas do próprio personagem.
4. **Altura**: dentro de ±5 semitons do ator (voz que sobe demais vira outra pessoa ou outro gênero).
5. **Tempo**: cabe na janela até 1,2× de aceleração.
6. **Não muda**: tomada vazia, truncada ou com chiado é refeita.

Uma porta que **não se aplica** (fala curta demais para medir sotaque, por exemplo) não conta como reprovação.

## 5. Ritmo e escala

- ~600 falas/h numa placa da classe RTX 5070 Ti; ~110/h numa RX 9060 XT (com bf16 e `MIOPEN_FIND_MODE=2`).
- Dois geradores na mesma placa de 16 GB não cabem: um por vez.
- Trabalho em lotes retomáveis, destacados da janela (o processo tem de sobreviver se você fechar o terminal), com
  registro de cada fala (tomada, notas, aprovada ou não).

## 6. Proibido (testado e reprovado)

- Conversão de voz depois do TTS (Seed-VC etc.): estragou texto e sotaque em uma de cada três falas.
- Pitch shift para "engrossar" a voz.
- Perfil de um personagem cobrindo outro.
