# 02 — A cadeia completa, na ordem

```
1 extrair áudio e texto do jogo ─► 2 manifesto (quem fala o quê, quanto tempo) ─► 3 perfis de voz pt-BR
   ─► 4 direção (emoção, pressa, pausas) ─► 5 gerar tomadas ─► 6 julgar e escolher ─► 7 montar no tempo do ator
   ─► 8 empacotar sem o áudio original ─► 9 testar numa cópia ─► 10 instalar com backup ─► 11 auditar o instalado
```

## 1. Extrair

- Descubra o motor de áudio: **Wwise** (`.pck`, `.bnk`, `.wem`), **FMOD** (`.bank`), Unreal **IoStore**
  (`.utoc/.ucas`, às vezes cifrado com chave AES), ou arquivos soltos (`.ogg`, `.wav`). Procure primeiro na internet
  pelas ferramentas da comunidade para aquele jogo: quase sempre alguém já abriu o formato.
- Extraia a voz do idioma que o jogo vai tocar e as **legendas** (texto por chave de fala) em inglês e no idioma
  alvo.
- Guarde uma cópia intocada dos arquivos originais **antes** de qualquer coisa.

## 2. Manifesto

Uma linha por fala: chave, personagem, arquivo de áudio, duração, texto original, texto alvo, cena/capítulo.
- **Quem fala** vem dos dados do jogo (nome do evento, tabela de diálogo), não de "parece a mesma voz". Confira por
  amostragem: o mesmo personagem às vezes tem dois rótulos (ex.: "Player" nas cenas e o nome dele no resto), e isso
  dá duas vozes diferentes ao mesmo personagem.
- **Janela** de cada fala: onde o ator começa e termina de falar dentro do arquivo (silêncio nas pontas não conta).
  Se o jogo tem lip-sync de outra língua românica (francês, espanhol), usar o tempo dela pode casar melhor a boca.
- Fala que é só grunhido, grito sem palavra, respiração ou risada: marque para **ficar com o som original**.

## 3. Perfis de voz pt-BR (um por personagem)

O perfil é a gravação curta que o modelo imita. A lição mais cara: **perfil tirado do inglês do ator traz sotaque
inglês**. O que funciona:
- uma frase **em português** dita na voz do personagem (gerada a partir do ator), escolhida por medida: texto certo,
  sotaque brasileiro, mais parecida com o ator, diferente dos outros personagens;
- um perfil **forte** da mesma voz para as falas gritadas/fortes (a referência calma "trava" a força da voz).

O perfil é calculado **uma vez** e guardado. Detalhes por caminho: `03` (OmniVoice) e `04` (Drama 3).

## 4. Direção

- **Emoção**: um modelo de linguagem pequeno lê a cena (falas antes e depois, quem fala) e escolhe **uma palavra
  de um vocabulário fechado** aprovado de ouvido (medo, raiva, tristeza, sussurro…). Direção livre ("[furious,
  screaming]") estraga a voz.
- **Tempo**: a matriz de aceleração (`06-qualidade.md` §5) prevê a duração e põe o comando de pressa onde precisa.
- **Pausas** onde o ator pausa entre frases.

## 5. Gerar

- Várias **tomadas** por fala (sementes diferentes); 3 a 6 é o normal. Melhor ainda, **adaptativo**: gere uma
  por vez até passar nos juízes, com um teto (6 a 10); a fala fácil sai com uma, e a placa vai para as difíceis.
- Modelos de voz entoam bem o **fim** de cada pedido: com o Drama 3, gerar **frase a frase** e colar com as pausas
  do ator melhorou entonação e perguntas.
- Trabalho em lotes **retomáveis**: tomada já gerada não se refaz; cada lote escreve uma linha de "FIM" no registro.
- **Identidade de cada tomada**: semente estável (`zlib.crc32`) não basta. Registre junto da tomada o que a
  produziu: id da fala, versão do texto, hash do perfil, modelo e versão, parâmetros, versão do método e número da
  tomada. Mudou um deles (perfil novo, texto corrigido), refaça **só** as tomadas afetadas, não o jogo inteiro.

## 6. Julgar e escolher

Cada tomada passa pelos juízes de `06-qualidade.md`: texto, sotaque, gênero/altura, mesma pessoa, tempo. Entre as
que passam, fica a mais parecida com o ator naquela fala (identidade, altura, força). Nenhuma passa → mais tomadas;
ainda nada → a fala fica no original (melhor que voz de outro personagem).

## 7. Montar

- A fala entra no **instante** em que o ator começa.
- Mais longa que a janela: acelera até **1,2×** sem mudar o tom (`ffmpeg -af atempo=…`). Pode passar até ~0,25 s
  do fim se o arquivo original ainda tiver silêncio ali.
- **Nível**: igual ao RMS da fala original (TTS normalizado a 0 dBFS abafa o resto da cena).
- Codifique no formato do jogo (Wwise: `WwiseConsole` converte `.wav` em `.wem`; guarde os marcadores de lip-sync do
  original quando o formato tiver).

## 8. Empacotar (mod público)

- O pacote leva **só as falas geradas**, indexadas pelo id do arquivo original que cada uma substitui.
- Um **instalador** roda na máquina do jogador: confere a versão do jogo, faz backup, e monta os arquivos do jogo a
  partir dos arquivos **dele** + as falas novas. Sem redistribuir nada do jogo.
- Se o jogo aceita um idioma novo (lista de idiomas editável), prefira um idioma próprio para a dublagem a
  substituir o inglês: o jogador escolhe no menu e o original continua intacto.

## 9. Testar numa cópia

Copie só as pastas que o instalador mexe para uma pasta de teste e instale ali, em dois cenários: jogo limpo, e
jogo com a versão anterior do mod. Compare, arquivo por arquivo, com um pacote de referência montado direto pelas
ferramentas. Zero diferenças → pode ir para o jogo.

## 10. Instalar

Jogo fechado, backup feito, desinstalador pronto. Depois de atualizar o jogo pela loja, o mod pode precisar ser
reinstalado (a loja restaura os arquivos originais).

## 11. Auditar o instalado

Abra o pacote instalado e conte: falas com texto que saem dubladas, no original, mudas; sotaque por personagem;
voz de gênero trocado; falas fora do tempo. Separe "no original **de propósito**" (grunhido, grito, risada) de
"no original **por falha**" (nenhuma tomada passou): a primeira é decisão, a segunda é pendência. As categorias
têm de **somar o total**. É aqui que se descobre o
"esqueci uma região inteira do jogo", não no ouvido do jogador.
