# 05 — Pod: o máximo de falas por hora paga

O pod (GPU alugada por hora, ex. RunPod) serve para uma coisa: **gerar e julgar** o jogo inteiro. Ele cobra por
hora ligada, inclusive enquanto alguém pensa ou corrige. Meta: placa perto de 100% do primeiro ao último minuto, e
pod parado no minuto em que acaba.

**Métrica para comparar**: segundos de áudio gerado por segundo de pod, contando subida e julgamento. Num pod bem
regulado medimos ~14 s de áudio por segundo de máquina (falas curtas de jogo, método simples).

Não misture as métricas, elas medem coisas diferentes:

| métrica | o que conta | exemplo medido |
|---|---|---|
| tomadas brutas por minuto | tudo o que o motor gerou, aprovado ou não | — |
| **falas aprovadas por minuto** | falas que passaram nos juízes (o que interessa para o prazo) | ~90/min (completo) e ~210/min (simples), RTX PRO 6000 |
| segundos de áudio bruto por segundo de pod | velocidade do motor | ~14 s/s (método simples, falas curtas) |
| segundos de áudio **aprovado** por segundo de pod | velocidade útil, já descontadas as reprovadas | calcule no seu teste |

Planeje o custo pelas falas **aprovadas**, não pelas tomadas geradas.

## 1. Antes de ligar (em casa, de graça)

- [ ] Textos, direção, matriz de tempo, perfis e listas prontos. **Calibre a pressa** no modo em que vai gerar
      (frase a frase encurta mais que fala inteira).
- [ ] Nenhum texto enviado em outra língua por engano; sem parênteses (o Drama 3 lê a referência no lugar).
- [ ] Caminhos **Linux** em todos os arquivos do kit.
- [ ] Juiz de sotaque incluído e testado com 5 áudios de nota conhecida.
- [ ] Juízes aguentam fala estranha (muda, curtíssima, sem altura medível) sem derrubar o processo.
- [ ] Medidas caras (ex. altura por pyin) calculadas uma vez por tomada.
- [ ] Kit testado em casa com um servidor falso que devolve áudio qualquer: o encanamento inteiro roda.
- [ ] Trabalho em partes de ~250 falas, retomável, com linha de "FIM" por parte.
- [ ] Estimativa de horas × preço mostrada e aprovada.

## 2. Que pod pedir

- **Nuvem "Community"** (mais barata que a "Secure" para a mesma placa; no RunPod vem Secure por padrão). Se a
  placa não estiver disponível, espere ou escolha outra mostrando o preço.
- Placa: RTX PRO 6000 96 GB (melhor rendimento medido) ou A100/H100 80 GB. Na A100 a subida do servidor é lenta
  (`SGLANG_OMNI_STARTUP_TIMEOUT=3600`); na Blackwell use `SGLANG_ENABLE_JIT_DEEPGEMM=0`.
- **≥ 32 vCPU** (os juízes que rodam no processador são o gargalo seguinte), disco do tamanho do trabalho
  (~120–160 GB), **sem volume persistente** (cobra à parte), imagem PyTorch + CUDA 12.x, SSH exposto.

## 3. As cinco coisas que dão o ritmo

1. **Servidor com lote contínuo** (SGLang-Omni + Drama 3 int4): junta pedidos diferentes na mesma passada da GPU
   (até 32). Gerar uma fala por vez, como num script de exemplo, deixa a placa parada: >10× mais lento.
2. **Muitos pedidos em voo**: vários processos × várias threads mandando pedidos (~3× as vagas do motor).
3. **Juízes no próprio pod**, junto com a geração (Whisper, sotaque, juiz de voz na GPU); tomada reprovada se refaz
   ali mesmo.
4. **Dividir a memória**: o motor reserva o que você mandar, não o que usa. Reserve ~35% para ele e deixe o resto
   para os processos de juízes (~3–4 GB cada). Isso levou a placa de ~30% para ~97% de uso numa rodada real.
5. **Limitar threads de CPU por processo** (`OMP_NUM_THREADS` etc. = vCPU ÷ processos): sem isso, cada processo
   tenta usar todos os núcleos e a CPU estrangula.

## 4. Ligado: piloto automático e vigilância

- Tudo destacado no pod: `(setsid bash script.sh > log 2>&1 < /dev/null &)` (um `nohup &` simples prende o SSH).
- **Teto de horas e de gasto: obrigatórios.** Antes de ligar, combine com a pessoa quanto ela autoriza gastar e
  converta em horas (US$ ÷ preço/h). O vigia para o pod nesse teto, terminado ou não.
- **Vigia de parada** num processo separado: STOP quando terminar, quando falhar sem conserto, após 45 min sem
  arquivo novo, ou no teto de horas. Ele usa a chave da API que o próprio pod expõe no ambiente.
- **Um segundo vigia fora do pod** (no seu PC, pela API do provedor): se o pod travar inteiro, o vigia de dentro
  trava junto. O de fora confere o teto e o andamento e dá STOP se o pod não responde.
- **Confira as regras do provedor antes de cada pod**: o que acontece com os arquivos no STOP e se o disco/volume
  continua cobrando parado mudam de provedor para provedor e de tipo de armazenamento. Não suponha.
- **Piloto**: instala (2 tentativas), sobe o motor (2 tentativas; reinicia se cair), roda um **teste curto** (zero
  falas = para tudo), roda o jogo, repete as partes que caíram, e marca o fim.
- **Sincronize para casa a cada 3 min**: o pod sem volume persistente perde tudo no STOP. O vigia só para depois que
  o PC confirmar que trouxe tudo.
- **Vigie de verdade**: minuto a minuto na subida e no teste; depois, a cada 15 min por SSH (log, uso da GPU, log do
  vigia) até confirmar o STOP. Um vigia automático sozinho já deixou um pod sumir sem ninguém saber por quê.
- **STOP, nunca terminate** (a menos que a pessoa peça). Depois do STOP o endereço passa para outra máquina: não
  conecte mais.

## 5. Ajuste depois do teste (5 min de medida)

| sintoma | causa | ação |
|---|---|---|
| GPU < 80%, memória sobrando | poucos pedidos em voo | mais processos/threads |
| GPU < 80%, memória cheia | motor reservou demais | reduzir a fração do motor e subir processos |
| falta de memória nos processos | processos demais | um a menos e relançar (retoma) |
| carga de CPU acima dos núcleos | threads sem limite | limitar threads por processo |
| julgar 1 tomada > 0,6 s | medida repetida / juízes na CPU | memoizar; mover juízes para a GPU |

## 6. Erros que custaram horas de pod

| erro | conserto |
|---|---|
| teste com zero falas (caminhos do Windows no kit) | preparar o kit com caminhos Linux; o teste curto pegou antes de gastar o jogo |
| rodada inteira caiu por falta de memória | fração do motor menor; menos processos |
| 25 min de subida na A100 | timeout de subida maior |
| centenas de falas na língua errada | conferir os textos antes de enviar |
| pod "parado" pago | vigia de inatividade + STOP no fim + checagem humana a cada 15 min |
