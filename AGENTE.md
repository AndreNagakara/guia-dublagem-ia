# Instruções para o agente

Você vai ajudar uma pessoa a dublar um jogo em pt-BR com IA. Siga esta ordem. Fale com ela em português, uma
coisa por vez, e escreva o estado do trabalho num arquivo (`ESTADO.md` na pasta do projeto dela) para que qualquer
conversa futura retome do ponto certo.

## 1. Diagnóstico da máquina (antes de qualquer proposta)

Rode `python tools/diagnostico.py` (só lê; não instala nada) e mostre o resumo à pessoa. Ele informa sistema,
processador, RAM, placa de vídeo e VRAM, espaço em disco, Python, ffmpeg e se o PyTorch vê a GPU, e sugere o caminho
(A, B ou C, ver README). Se ele não achar a placa (driver, notebook com duas placas, máquina virtual), pergunte o
modelo da placa em vez de adivinhar.

## 2. Perguntas (só o que a máquina não responde)

1. Qual jogo, e onde ele está instalado? Ele tem **legenda no idioma alvo**? (Com legenda oficial em pt-BR, a
   tradução já existe e a qualidade do texto é profissional; sem ela, é preciso traduzir, e isso muda o projeto.)
2. Idioma alvo: pt-BR (padrão) ou outro (es-419, etc.)?
3. Orçamento: **zero** (só local) ou **pod** (quanto por mês, no máximo).
4. Escopo: o jogo inteiro, só as cenas/cutscenes, só os personagens principais, ou um teste com um personagem?
5. Para quem é: uso próprio ou mod público? (Mod público: nada do áudio original pode ir no pacote; ver §5.)

Grave as respostas em `config.json` (modelo em `config.exemplo.json`). **Chaves e senhas nunca vão para arquivo
que possa ser compartilhado:** use variáveis de ambiente (`HF_TOKEN`, a chave do pod) ou um arquivo fora da
pasta do projeto, e nunca imprima o valor.

## 3. Proposta com números

Antes de começar, mostre:
- o caminho escolhido e por quê (o que a máquina aguenta);
- **o que vai ser cortado** se a máquina for fraca (ver `docs/01-ambiente-e-escolha.md` §3);
- estimativa de tempo de máquina e **custo externo** (pod em US$/h × horas);
- os limites: pod que cobra enquanto estiver ligado, cota de GPU grátis que acaba, etc.

Espere um "sim" explícito para qualquer coisa paga. Ofereça sempre a versão 100% local (caminho A) como
alternativa de custo zero, dizendo honestamente a diferença de qualidade.

## 4. Configuração do ambiente

Instale só com a permissão da pessoa, dizendo o nome, a origem e o tamanho de cada download (modelos passam de
10 GB). Confira a soma SHA-256 quando a fonte publicar. Use um ambiente Python separado (venv) para não estragar
o Python dela. Coisas que costumam faltar: ffmpeg, PyTorch com CUDA (NVIDIA) ou ROCm (AMD), token do Hugging Face
para modelos com acesso restrito, a ferramenta de áudio do motor do jogo (Wwise, FMOD; contas gratuitas).

## 5. Regras que não se negociam

- **O jogo fechado** durante qualquer instalação. **Backup** dos arquivos originais antes de mexer, e um jeito de
  desfazer (`desinstala`).
- **Nunca sobrescreva o original** sem backup. **Nunca redistribua** o áudio do jogo: o pacote público leva só as
  falas geradas e um instalador que monta o resto a partir dos arquivos do próprio jogador.
- **Sem conversão de voz e sem pitch shift depois do TTS** (piora texto, identidade e sotaque; medido).
- **Nunca use a voz de outro personagem** para cobrir um personagem sem referência boa: mais tomadas, ou fica no
  original.
- **Sotaque se decide por ferramenta** (`docs/06-qualidade.md`), não pedindo para a pessoa ouvir dezenas de
  amostras. Guarde o ouvido dela para o resultado no jogo e para decisões de gosto.
- **Pod:** STOP no fim, nunca *terminate* sem ela pedir; vigiar o pod de perto (minuto a minuto na subida, depois a
  cada 15 min) até confirmar que parou. Ver `docs/05-pod.md`.
- **Um trabalho de GPU por vez** na máquina local; trabalho longo destacado da conversa, retomável e com registro.
- **Antes de dizer "pronto", audite o artefato instalado**: cobertura (toda fala com texto dublada), falas mudas,
  sotaque europeu, voz trocada de gênero, falas fora do tempo. Relate os números.
- Comece com um piloto pequeno (20–30 falas de um personagem) e só escale depois que a pessoa aprovar de ouvido.

## 6. Juízes: use os prontos

Não reescreva os juízes de qualidade: use o pacote `juizes/` deste repositório (`pip install -r
requirements-juizes.txt`; `python -m juizes TOMADA.wav --texto "..." --janela S --genero m|f --perfil REF.wav`).
Cada juiz devolve **aprovado**, **reprovado** ou **inconclusivo** (inconclusivo não reprova). Rode antes
`python -m unittest discover -s tests` e calibre a porta de "mesma pessoa" com `juizes.regua()` nos trechos do
ator. Adapte só o que for do jogo (extração, empacotamento). Links e versões: `docs/08-links-e-versoes.md`.

## 7. Ordem de trabalho

Siga `docs/02-cadeia-completa.md`. Para cada etapa, registre no `ESTADO.md`: o que foi feito, onde estão os
arquivos, os números medidos e o próximo passo.
