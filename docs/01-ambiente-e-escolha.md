# 01 — O que a sua máquina aguenta, e o que escolher

Números medidos em dublagens reais (não são promessa: variam com o tamanho das falas e a versão dos programas).

## 1. Requisitos por caminho

| | A. OmniVoice local | B. Drama 3 local | C. Drama 3 no pod |
|---|---|---|---|
| VRAM | 8 GB funciona; 12–16 GB confortável | 16 GB (metade do modelo fica na RAM) | não importa (é a do pod) |
| RAM | 16 GB | **32 GB ou mais** | 16 GB |
| Disco | ~30 GB de modelos + ~3× o áudio de voz do jogo | ~45 GB de modelos + idem | idem, no seu PC; o pod tem o próprio |
| Placa | NVIDIA (CUDA) ou AMD recente (ROCm). Apple Silicon: possível, não testado | qualquer uma com Vulkan (speech.cpp) | — |
| Velocidade medida | ~600 falas/h numa placa da classe RTX 5070 Ti; ~110 falas/h numa RX 9060 XT | ~30 falas/h no método completo (6 tomadas por frase, todos os juízes) | **~90 falas/min** no método completo numa RTX PRO 6000 96 GB; ~210/min no método simples |
| Custo externo | zero | zero | ver §4 |

Para ter ideia de escala: um jogo de ação com história tem de 5 mil a 35 mil falas. 8 mil falas são ~13 h numa
placa boa no caminho A, ~11 dias no B, e ~1h30 de geração no C.

## 2. Como escolher (o diagnóstico faz isso por você)

```
orçamento zero?
 ├─ sim → placa com ≥ 8 GB?  ── sim → A (OmniVoice)        ── e se tiver 16 GB VRAM + 32 GB RAM e paciência: B
 │                            └ não → A com cortes (§3) ou só os principais; CPU só para teste
 └─ não → C (pod) para gerar o jogo
```

Em qualquer caminho, **faça o piloto local primeiro** (20–30 falas): é onde se acerta a voz, o sotaque e o tempo,
de graça.

## 3. Máquina fraca: o que cortar, na ordem

Corte do que menos se ouve para o que mais se ouve:
1. **Escopo**: dublar primeiro as cenas (cutscenes) e os personagens principais; falas de multidão e grunhidos
   ficam no original (grunhido e grito sem palavra sempre ficam com o ator: o TTS faz mal).
2. **Tomadas**: de 6 para 3 por fala; fique com a primeira que passa nos juízes ("uma tomada por vez até passar").
3. **Juízes pesados**: mantenha **texto** (Whisper) e **sotaque**; tire os de altura, aspereza e ritmo.
4. **Whisper menor** (`small` em vez de `large-v3-turbo`) só para conferir texto; perde precisão em fala curta.
5. **Rodar em CPU**: só para um piloto de poucas falas. O jogo inteiro em CPU leva semanas.
6. Se nada disso bastar: **pod** só para a geração (caminho C), com tudo preparado em casa.

Nunca corte: o backup do jogo, a conferência do pacote instalado, a porta de sotaque.

## 4. Pod (aluguel de GPU por hora): custos e limites

- Cobra **por hora ligada**, inclusive enquanto você pensa ou corrige algo. Prepare tudo em casa; o pod só gera.
- Preço de referência (nov/2026, muda sempre): A100 80 GB por ~US$ 1,40/h na nuvem "Community" do RunPod, contra
  ~US$ 2,20/h na "Secure". RTX PRO 6000 96 GB rende ~2,5× a A100. Some disco e o tempo de subida (15–30 min).
- Um jogo de 8 mil falas no método completo: ~1h30 de geração + ~45 min de subida e teste ≈ **US$ 5 a 10**.
  Erros no kit (caminho errado, falta de memória) custaram até 1h30 extra numa rodada real.
- Riscos: pod esquecido ligado (cobra até o saldo acabar), pod sem volume persistente (o que não foi copiado para
  casa se perde no STOP), máquina que some (o vigia sozinho não basta: alguém tem de olhar a cada 15 min).
- Tudo isso está tratado em [`05-pod.md`](05-pod.md).

## 5. O que o diagnóstico não sabe

- Se o jogo usa um formato de áudio conhecido (Wwise, FMOD, arquivos soltos, Unreal IoStore) e se o texto pt-BR
  está acessível. Isso o agente descobre olhando a pasta do jogo (`02-cadeia-completa.md` §1).
- Se você vai jogar enquanto a GPU trabalha: geração e jogo na mesma placa travam os dois. Rode à noite ou com o
  jogo fechado.
