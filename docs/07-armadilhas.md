# 07 — Armadilhas: o que mais custou, e a regra que nasceu de cada uma

| o que aconteceu | regra |
|---|---|
| Declarar o pacote "quase pronto" e o jogador achar metade do jogo em inglês (uma região inteira ficou fora do plano por uma linha de código) | Auditar o **pacote instalado**: categorias que somam o total; código de erro enquanto houver fala com texto saindo no original |
| A voz do protagonista "mudava" entre falas | Um personagem pode ter dois rótulos no jogo; perfil calculado uma vez; nunca cair para "referência direta" num personagem que tem perfil |
| Perfil tirado do inglês do ator: sotaque inglês em quase tudo | Perfil **em português**, gerado e escolhido por medida |
| Uma palavra em inglês no meio do português ("vazamento") | Referência curta em relação ao texto; detector por "gêmeo limpo" (a mesma fala com referência só em português) |
| Fala curta numa janela longa: o modelo inventou palavras para encher o tempo | Teto de duração pelo tamanho do texto; duração natural quando a tomada sai vazia |
| Direção livre de emoção ("furious, shouting") trocou a voz por outra pessoa | Vocabulário fechado, aprovado de ouvido; o modelo de linguagem só escolhe da lista |
| Falas calmas saíram chorando porque *falavam* de dor | Escolher o **jeito de falar**, não o assunto; dar ao modelo o nível medido no ator |
| Vozes femininas em personagens masculinos (e o contrário) | Porta de gênero no perfil e em cada tomada |
| Conversão de voz depois do TTS para "parecer mais" | Proibida: estragou texto e sotaque em 1 de cada 3 falas |
| `hash()` do Python como semente: a retomada gerava outro áudio | Semente por `zlib.crc32` da chave |
| Dois geradores na mesma placa: reset do PC sem tela azul | Um trabalho de GPU por vez; processos destacados e conferidos antes de relançar |
| Processo em segundo plano morto por limite de tempo, deixando outro órfão gravando o mesmo registro | Fila destacada do terminal, retomável, com registro por fala |
| TTS normalizado a 0 dBFS abafou o resto da cena | Nível igual ao RMS da fala original |
| Texto sem legenda ficou na língua errada e o pod falou português com voz espanhola | Conferir os textos antes de qualquer geração paga |
| Parênteses no texto: o modelo leu a frase da referência no lugar da fala | Tirar parênteses |
| Estimar o defeito por amostra errou por 2,7× | Censo completo (é barato numa GPU) |
| Uma medida "provou" que a voz estava boa e o ouvido dizia que não | O ouvido decide; teste a resolução da medida antes de discordar |
| Pod esquecido ligado / pod que sumiu sem ninguém ver | STOP automático + checagem humana a cada 15 min + sincronização a cada 3 min |
| Atualização do jogo pela loja desfez o mod (ou mudou os arquivos de lugar) | Instalador que confere a versão; refazer o mapeamento pelo conteúdo dos arquivos originais |
| Lip-sync gerado por IA substituindo a animação inteira quebrou o rosto no jogo | Só trocar curvas dentro da animação original, com a amplitude dela |
| Juiz que trata "não deu para medir" como "reprovou" (30 de 38 falas boas reprovadas) | Porta que não se aplica não conta como reprovação |
