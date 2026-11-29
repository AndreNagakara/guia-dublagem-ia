# Guia de dublagem de jogos por IA (pt-BR)

🇪🇸 **Versión en español** (para doblar juegos al español latino): [es/README.md](es/README.md)

Um guia prático para dublar falas de jogos em português do Brasil com vozes geradas por IA, parecidas com as dos
atores originais. Ele foi escrito a partir de várias dublagens completas de jogos (dezenas de milhares de falas) e
reúne o que deu certo, o que deu errado e quanto custa cada caminho.

Ele foi feito para ser seguido **junto com um agente de IA de programação** (por exemplo, o Claude Code): o agente
lê as instruções, examina o seu computador, pergunta o que precisa e propõe o caminho que cabe na sua máquina e no
seu bolso. Você também pode ler e seguir à mão.

> **Uso responsável.** Dublagem por IA de jogo é para uso pessoal ou mod de fã. Respeite os termos do jogo e da
> plataforma de mods, **nunca redistribua o áudio original do jogo** (o método aqui monta o mod a partir dos
> arquivos do próprio jogador), deixe claro que as vozes são geradas por IA e não use a voz de ninguém fora desse
> contexto.
>
> - Reconstruir os arquivos na máquina do jogador evita redistribuir o áudio do jogo, mas **não dá, sozinho,
>   autorização** para publicar vozes sintéticas parecidas com as de atores reais. Antes de publicar um mod, leia
>   os termos do jogo, da plataforma de mods e a **licença de cada modelo**: os pesos do OmniVoice são
>   **CC-BY-NC (não comercial)** e o Drama 3 usa a Fish Audio Community License (`docs/08-links-e-versoes.md`).
> - Não envie gravações de atores para serviços ou máquinas de terceiros sem avaliar se você pode.
> - **Alternativa sem semelhança com ninguém**: vozes **originais** inventadas pelo modelo a partir de uma
>   descrição escrita (no Drama 3, `"voice": "none"` + a descrição entre colchetes, ver `docs/04-drama3.md`).

## Curso em vídeo

**[Como dublar qualquer jogo em português com IA usando o Claude — curso completo](https://youtu.be/u3hRcFEvgnw)**:
passo a passo deste guia com o aplicativo do Claude (aba Code), dos requisitos do sistema à auditoria do jogo
instalado. Em espanhol: [Cómo doblar cualquier juego al español con IA usando Claude](https://youtu.be/X25Syyp-i8E).

☕ **Cafezinho:** gostou do guia? Apoie com um Pix de qualquer valor (a partir de R$ 1):
https://livepix.gg/longgrip

## Por onde começar

1. Instale o agente de sua preferência e abra esta pasta nele.
2. Copie a skill `skill/dublagem-ia` para a pasta de skills do agente (no Claude Code: `~/.claude/skills/`), ou
   apenas peça: *"leia o AGENTE.md e me ajude a dublar o jogo X"*.
3. O agente roda `python tools/diagnostico.py`, que examina placa de vídeo, memória, processador e disco e diz o que
   dá para fazer aqui. Você responde algumas perguntas (jogo, idioma, orçamento) e ele monta o `config.json`.
4. Nada pago é ligado e nada é instalado no jogo sem o seu "sim" explícito.

## Os caminhos, do mais barato ao mais caro

| caminho | custo externo | qualidade | precisa de |
|---|---|---|---|
| **A. 100% local com OmniVoice** | **zero** | boa; voz menos parecida com o ator e menos emoção | placa com ≥ 8 GB de VRAM (NVIDIA ou AMD recente); dá para rodar em CPU, muito devagar |
| **B. Fish Drama 3 local** | zero | melhor emoção e direção de fala | ≥ 16 GB de VRAM **e** ≥ 32 GB de RAM; lento (~3 s de máquina por 1 s de fala) |
| **C. Drama 3 num pod alugado** | alguns dólares por jogo (GPU por hora) | a mesma do B, em horas em vez de semanas | conta no RunPod (ou similar) e cartão |

Detalhes, limites e custos de cada um: [`docs/01-ambiente-e-escolha.md`](docs/01-ambiente-e-escolha.md).

## Conteúdo

| arquivo | assunto |
|---|---|
| [AGENTE.md](AGENTE.md) | **instruções para o agente**: diagnóstico, perguntas, configuração, regras de segurança e de custo |
| [docs/01-ambiente-e-escolha.md](docs/01-ambiente-e-escolha.md) | o que cada máquina aguenta, o que cortar quando não aguenta, custos e limites do pod |
| [docs/02-cadeia-completa.md](docs/02-cadeia-completa.md) | a cadeia ponta a ponta: extrair, casar texto e áudio, perfis, gerar, julgar, montar, empacotar, instalar |
| [docs/03-local-omnivoice.md](docs/03-local-omnivoice.md) | **caminho A**: a receita 100% local, sem custo externo |
| [docs/04-drama3.md](docs/04-drama3.md) | **caminhos B e C**: Fish Drama 3, direção de emoção, frase a frase |
| [docs/05-pod.md](docs/05-pod.md) | gerar o máximo de falas por hora paga num pod, e não deixar o pod ligado à toa |
| [docs/06-qualidade.md](docs/06-qualidade.md) | os juízes automáticos (texto, sotaque, gênero, mesma pessoa) e a matriz de tempo |
| [docs/07-armadilhas.md](docs/07-armadilhas.md) | os erros que mais custaram tempo, e a regra que nasceu de cada um |
| [docs/08-links-e-versoes.md](docs/08-links-e-versoes.md) | onde baixar cada modelo e ferramenta, versões testadas e **licenças** |
| [juizes/](juizes/) | **juízes prontos** em Python (texto, sotaque, tempo, altura, gênero, mesma pessoa), com os três estados; `python -m juizes --ajuda` |
| [tools/diagnostico.py](tools/diagnostico.py) | examina a máquina e recomenda um caminho (só Python, sem instalar nada) |
| [config.exemplo.json](config.exemplo.json) | o modelo de configuração que o agente preenche com você |

## Três ideias que valem mais que qualquer parâmetro

1. **O seu ouvido é o juiz final.** As medidas automáticas acham defeitos antes de você; nunca devem vencer o que
   você ouviu.
2. **Confira o que vai para o jogo, não o plano.** Antes de dizer "pronto", meça o pacote instalado: toda fala com
   texto está dublada? Alguma saiu em inglês, muda ou com sotaque de Portugal?
3. **Comece pequeno.** Dublar as 20 primeiras falas de um personagem, ouvir e ajustar custa minutos; descobrir um
   defeito depois de gerar o jogo inteiro custa dias (ou dinheiro de pod).

## Licença

[MIT](LICENSE): use, copie, modifique e distribua à vontade, mantendo o aviso de copyright.
