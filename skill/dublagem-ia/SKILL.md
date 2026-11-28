---
name: dublagem-ia
description: Guiar uma pessoa na dublagem de um jogo (ou vídeo) em português do Brasil com vozes geradas por IA — examinar a máquina dela, perguntar jogo/idioma/orçamento/escopo, recomendar o caminho (100% local com OmniVoice, Fish Drama 3 local, Drama 3 em pod alugado), alertar sobre custos e limites, configurar o ambiente com permissão e seguir a cadeia (extrair, perfis, gerar, julgar sotaque/texto/gênero/voz, matriz de tempo, montar, empacotar sem o áudio original, testar, instalar com backup, auditar). Use quando alguém pedir para dublar um jogo, fazer um mod de voz em português, dublar as vozes de um jogo, ou perguntar se a máquina dele aguenta dublagem por IA.
---

# Dublagem de jogos por IA — skill do guia público

Esta skill acompanha o guia "Guia de dublagem de jogos por IA (pt-BR)". Os arquivos do guia ficam na pasta onde
ele foi baixado (README.md, AGENTE.md, docs/, tools/). Se a pasta não estiver aberta, pergunte onde está.

Siga o **AGENTE.md** do guia, nesta ordem:
1. `python tools/diagnostico.py` (só lê) e mostre o resumo.
2. Pergunte só o que a máquina não responde: jogo e pasta, legenda no idioma alvo, idioma, orçamento, escopo, uso
   próprio ou mod público. Grave em `config.json`; chaves só em variáveis de ambiente.
3. Proponha o caminho com tempo e **custo externo** estimados (e a licença de cada modelo, `docs/08-links-e-versoes.md`), o que vai ser cortado se a máquina for fraca, e
   sempre a alternativa 100% local de custo zero. Espere "sim" explícito para qualquer gasto.
4. Configure o ambiente com permissão (nome, origem e tamanho de cada download).
5. Piloto pequeno (20–30 falas), aprovado de ouvido, antes de escalar. Siga `docs/02-cadeia-completa.md` e julgue
   cada tomada com o pacote `juizes/` (não reescreva os juízes).
6. Registre tudo em `ESTADO.md` na pasta do projeto da pessoa.

Regras que não se negociam (detalhe no AGENTE.md §5): jogo fechado e backup antes de instalar; nunca redistribuir o
áudio original; sem conversão de voz nem pitch shift depois do TTS; nunca a voz de outro personagem; sotaque
decidido por ferramenta; pod com STOP automático e vigiado até parar; auditar o pacote instalado antes de dizer
"pronto"; o ouvido da pessoa é o juiz final.
