# 06 — Qualidade: os juízes automáticos e a matriz de tempo

Ninguém ouve 30 mil falas. Os juízes acham os defeitos antes do jogador; **o ouvido de quem dubla decide** o que
eles não decidem (gosto, emoção, "essa voz não é ele").

## 1. Texto

Whisper (`large-v3-turbo` com faster-whisper; em AMD, pelo PyTorch) transcreve a tomada; semelhança com o texto
pedido ≥ 0,9 (`difflib.SequenceMatcher` sobre texto normalizado; números por extenso com `num2words`). Ignore nomes
próprios do jogo, risadas e gaguejos (o Whisper não transcreve, e isso gera alarme falso). Em fala de até ~3
sílabas, não reprove só pelo texto.

## 2. Sotaque (obrigatório, sempre por ferramenta)

Modelos de voz puxam sotaque europeu. Medido: um modelo marcou pt-PT em ~60% dos candidatos a perfil; noutro jogo,
16% das falas publicadas saíram pt-PT e jogadores reclamaram.

| idioma | juiz | porta |
|---|---|---|
| pt-BR | `lgris/portuguese-accent-classifier` (wav2vec2) → p(pt-PT), média de janelas de 5 s | **≤ 0,2** |
| es-419 | CommonAccent es (`Jzuluaga/accent-id-commonaccent_xlsr-es-spanish`) → p(Espanha) | **≤ 0,2** + Whisper p(es) ≥ 0,9 |

- Fala de até 8 sílabas: o juiz não vale; não aplique a porta.
- Aplique nos candidatos a **perfil**, em **cada tomada**, no pod (conferido com 5 áudios de nota conhecida) e no
  **pacote final**, por personagem.
- Calibre com **controles positivos**: gere de propósito uma voz com sotaque europeu; se o juiz não acusar, ele está
  quebrado.
- Limite honesto: o juiz de pt concordou com o ouvido humano em ~53% das falas que marcou. Serve para varrer e
  escolher entre tomadas, não como prova.
- Personagem que continua europeu: perfil novo e **redublar o personagem inteiro** (trocar o perfil só nas falas
  ruins faz a voz mudar entre falas).

## 3. Gênero

Perfis escolhidos só por texto e sotaque já deram voz feminina a dezenas de personagens masculinos (e o contrário),
porque nenhuma outra porta olha gênero. Classificador simples: embeddings ECAPA (speechbrain voxceleb) + regressão
logística treinada com personagens de gênero óbvio. Porta: P(feminino) < 0,35 para homem, > 0,65 para mulher, no
perfil e em cada tomada. Audite por personagem (mediana), não só por fala.

## 4. Mesma pessoa

Um juiz de semelhança de voz (embeddings de locutor, ex. ECAPA ou o codificador de locutor de um modelo TTS, com
cosseno, ou melhor, um LDA treinado nos próprios personagens do jogo). Régua: o ator comparado com ele mesmo
(~0,70 no nosso juiz). Cuidados:
- não vale em trecho < ~0,9 s nem em grito;
- altura e "parecido" se medem contra **a mesma fala** do ator, não contra a média dele;
- a voz perde semelhança a cada passo (ator → perfil → falas): meça as falas finais, não só o perfil.

## 5. A matriz de aceleração (tempo)

O modelo não tem controle de duração. O tempo se controla em quatro degraus, do mais barato ao mais caro:

**1. Previsão antes de gerar**
```
prevista = sílabas × segundos por sílaba do perfil × efeito da emoção + pausas + ~0,5 s por reticência no meio
fator    = prevista / janela do ator
fator > 1,05 → acrescenta [speaking quickly, hurried]
```
Segundos por sílaba: meça com a frase do perfil (tipicamente 0,15–0,28 s).

Efeito medido de cada comando no tempo (× a duração sem comando), no Drama 3:

| comando | × | comando | × |
|---|---|---|---|
| `[cold, menacing, quiet]` | 1,32 | `[determined, firm]` | 1,04 |
| `[in pain, gritting teeth]` | 1,23 | `[exhausted, out of breath]` | 1,04 |
| `[confused, hesitant]` | 1,19 | `[angry]` | 1,04 |
| `[whispering]` | 1,15 | `[bitter, resigned]` | 1,03 |
| `[afraid, trembling]` | 1,10 | `[sad, holding back tears]`, `[sarcastic]`, `[proud, confident]`, `[calm, wise, measured]` | 1,01 |
| `[mocking, laughing]` | 1,06 | (sem comando) | 1,00 |
| `[crying]`, `[tender, warm]` | 1,05 | `[contemptuous, sneering]` | 0,98 |
| `[desperate, pleading]` | 1,04 | `[disgusted]` | 0,95 |
| | | `[surprised]` | 0,91 |

| comando de tempo | efeito |
|---|---|
| `[speaking quickly, hurried]` | 0,84 na fala inteira; **~0,73 gerando frase a frase** (0,60–0,81 por personagem) |
| `<fast>…</fast>` | 0,88 |
| `[pause]` / `[long pause]` | +0,7 s / +1,1 s (onde o ator pausa > 0,45 / > 1,2 s) |
| `[speaking slowly]` | **proibido** (tira a identidade da voz) |

**2. Escolha da tomada**: se a melhor não cabe, troque pela mais curta que passa nos juízes (janela de altura de
3,5 semitons; com uma janela estreita, a escolha acaba ficando com a tomada mais longa).

**3. Montagem**: acelera até 1,2× (`atempo`, sem mudar o tom), com até 0,25 s além do fim do ator se houver
silêncio. Regra de caber: `fala ≤ (janela + 0,1) × 1,2`.

**4. Encurtar o texto**, só o que nem assim cabe: meta de sílabas = sílabas × fator, mirando 92% do teto. Reescreva
mantendo o sentido; avise quem dubla das perdas (nome cortado, palavrão que saiu). A legenda do jogo não muda
sozinha.

**Recalibre**: meça o efeito real da pressa logo depois do primeiro teste (frases de ≥ 6 sílabas com e sem o
comando) e use o medido no resto do jogo. Numa rodada real, não recalibrar deixou ~18% das falas fora do tempo e
custou dois dias de conserto; com a matriz inteira, sobraram ~1% (excesso mediano de 0,08 s).
