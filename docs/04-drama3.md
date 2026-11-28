# 04 — Caminhos B e C: Fish Drama 3 (local ou no pod)

O Fish Audio **Drama 3** aceita direção de emoção e de ritmo em colchetes e mantém a voz no registro do perfil
mesmo em falas emocionadas. Foi o modelo que deu as dublagens mais naturais. Confira a licença do modelo antes de
publicar algo.

## 1. Onde roda

| | local (B) | pod (C) |
|---|---|---|
| programa | `speech.cpp` 0.10.0 (Windows/Linux, Vulkan; github.com/nyosegawa/speech.cpp) com o GGUF **Q4_K** (`sakasegawa/drama-3-GGUF`, ~21 GB) | **SGLang-Omni** com `fishaudio/drama-3-int4` (oficial, 4 bits) |
| memória | 16 GB de VRAM + o resto do modelo na RAM (32 GB de RAM ou mais) | 80–96 GB de VRAM |
| ritmo | ~3 s de máquina por 1 s de fala | ~90 falas aprovadas/min no método completo, ~210/min no simples, numa RTX PRO 6000 (`05-pod.md`) |

Local:
```
speech voice MODELO perfil.wav --transcript "<texto exato do perfil>" p_personagem.voice.gguf
speech serve MODELO --port 8080 --add-voice p_personagem=p_personagem.voice.gguf
POST /v1/audio/speech  {"input": "<texto>", "voice": "p_personagem", "seed": 1, "response_format": "wav"}
```
Pod (SGLang-Omni): `POST /v1/audio/speech` com `{"input", "references": [{"audio_path", "text"}], "temperature":
1.0, "top_p": 0.9, "top_k": 30, "max_new_tokens": 2048, "response_format": "wav"}`.

**Não há controle de duração**: `max_seconds` só corta. O tempo se controla pela matriz (`06-qualidade.md` §5).

**Voz sem referência**: com `"voice": "none"` e uma descrição curta da voz entre colchetes na frente do texto
(`[Brazilian old man, deep raspy voice, calm] ...`), ele inventa uma voz; a semente escolhe qual. Útil para
personagem sem ator a clonar. Gere ~15, filtre por medida, e a escolhida vira perfil.

## 2. Direção por vocabulário fechado

O comando vai entre colchetes na frente do texto: `[angry] Saia daqui!`. Só de uma lista aprovada de ouvido;
direção livre muda a voz. Lista que funcionou (efeito no tempo em `06-qualidade.md` §5):
`[afraid, trembling]`, `[sad, holding back tears]`, `[crying]`, `[desperate, pleading]`, `[whispering]`,
`[cold, menacing, quiet]`, `[contemptuous, sneering]`, `[sarcastic]`, `[mocking, laughing]`, `[proud, confident]`,
`[determined, firm]`, `[exhausted, out of breath]`, `[in pain, gritting teeth]`, `[surprised]`,
`[confused, hesitant]`, `[bitter, resigned]`, `[tender, warm]`, `[calm, wise, measured]`, `[disgusted]`, `[angry]`.

Quem escolhe a emoção é um modelo de linguagem pequeno (ex. Qwen3-4B-Instruct) lendo a cena, com duas regras que
evitaram erros grosseiros:
- escolher o **jeito de falar**, não o assunto (sem isso, falas calmas que *falavam* de dor saíam chorando);
- dar a ele o nível e a agitação **medidos no áudio do ator** (fala alta e agitada → determinação/raiva).

Revise a lista final por amostragem: medo e surpresa ainda saem como raiva às vezes.

## 3. A receita que soou melhor

1. **Perfil de 3 referências**: as 10 falas mais típicas do ator viram 3 frases pt-BR; fica o trio com melhor
   texto, sotaque e semelhança com o ator.
2. **Perfil FORTE** da mesma voz (3 frases com `[proud, confident, speaking loudly]` / `shouting`): usado nas falas
   em que o ator força a voz. A referência calma trava a força e nenhuma tag compensa.
3. **Frase a frase**: cada frase é um pedido; cole com as pausas do ator. Pergunta de sim/não tem de **subir** no
   fim quando o ator sobe (confira a altura nos últimos 30% da frase).
4. **6 tomadas por frase**, escolha por medida: juiz de mesma pessoa, altura relativa à do ator naquela fala,
   força (esforço espectral), aspereza e ritmo.
5. Grito sem palavra, gemido, golpe: **fica o som do ator**.
6. Fala que não cabe no tempo: troque por uma tomada mais curta que passe (janela de altura de 3,5 semitons).
7. **Porta de gênero**: confira que a voz de cada tomada está no gênero do personagem (altura média e classificador);
   vozes trocadas passam despercebidas em lote.
8. Opcional: equalização fixa por personagem (aproxima o timbre do ator; não é conversão de voz). Meia força.

## 4. Proibido

- `[speaking slowly]`/`<slow>`: tira a identidade da voz.
- Direção livre fora da lista.
- Voz original de outra língua como referência direta (traz o sotaque daquela língua).
