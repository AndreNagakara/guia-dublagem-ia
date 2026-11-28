# -*- coding: utf-8 -*-
"""Juiz de texto: a tomada disse o que devia?

- nota de semelhança (0 a 1) entre o texto pedido e o que o Whisper ouviu, com normalização: sem acento, sem
  pontuação, sem comandos entre colchetes, números por extenso (num2words, se instalado);
- comparação também "pelo som" (o Whisper escreve "sem" quando ouve "cem");
- PALAVRAS CRÍTICAS conferidas à parte: negações, números e nomes. Faltou ou mudou uma -> reprovado, mesmo com
  nota alta (90% de texto pode esconder um "não" que sumiu);
- fala de até 3 sílabas abaixo da porta -> inconclusivo (o Whisper inventa em fala curta).

As funções julga_transcricao/nota/palavras_criticas não precisam de modelo nenhum (dá para testar e usar com a
transcrição de outro reconhecedor). julga_texto transcreve com faster-whisper.
"""
from __future__ import annotations

import difflib
import re
import unicodedata

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado

NEGACOES = {"nao", "nunca", "nem", "jamais", "nenhum", "nenhuma", "ninguem", "nada"}

_ATE19 = ("zero um dois tres quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis "
          "dezessete dezoito dezenove").split()
_DEZ = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()


def sem_acento(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def por_extenso(n: int) -> str:
    try:
        from num2words import num2words  # noqa: PLC0415

        return sem_acento(num2words(n, lang="pt_BR")).replace("-", " ")
    except Exception:  # sem num2words: até 100 por conta própria
        if n == 100:
            return "cem"
        if n < 20:
            return _ATE19[n]
        if n < 100:
            d, u = divmod(n, 10)
            return _DEZ[d] if u == 0 else f"{_DEZ[d]} e {_ATE19[u]}"
        return str(n)


def palavras(s: str) -> list[str]:
    """Palavras normalizadas: sem comandos [..] e <..>, sem acento, números por extenso."""
    s = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", s)
    s = sem_acento(s)
    s = re.sub(r"\d+", lambda m: " " + por_extenso(int(m.group())) + " ", s)
    s = s.replace("catorze", "quatorze")
    return re.findall(r"[a-z]+", s)


_SOM = [
    (r"(?<=[aeiou])h\b", ""), (r"\bh", ""), (r"ph", "f"), (r"w", "u"), (r"y", "i"), (r"sh|ch", "x"),
    (r"ss|sc(?=[ei])|xc(?=[ei])|c(?=[ei])", "S"), (r"qu(?=[ei])", "k"), (r"qu", "ku"), (r"c|q", "k"),
    (r"gu(?=[ei])", "G"), (r"g(?=[ei])", "j"), (r"G", "g"), (r"(?<=[aeiou])s(?=[aeiou])", "z"), (r"z\b", "s"),
    (r"(?<=[aeiou])l\b", "u"), (r"ao\b", "au"), (r"(?<=[aeiou])m(?=[pb])|(?<=[aeiou])[mn]\b", "n"),
]


def chave_de_som(s: str) -> str:
    out = []
    for p in palavras(s.replace("ç", "ss")):
        for de, para in _SOM:
            p = re.sub(de, para, p)
        out.append(p.lower())
    return "".join(out)


def nota(esperado: str, ouvido: str) -> float:
    """Semelhança 0..1 entre o pedido e o ouvido; vale a maior entre a grafia e o som."""
    a, b = "".join(palavras(esperado)), "".join(palavras(ouvido))
    if not a:
        return 1.0
    n = difflib.SequenceMatcher(None, a, b).ratio()
    sa, sb = chave_de_som(esperado), chave_de_som(ouvido)
    if sa:
        n = max(n, difflib.SequenceMatcher(None, sa, sb).ratio())
    return round(n, 3)


def silabas(texto: str) -> int:
    """Conta sílabas pelos grupos de vogais (bom o bastante para portas e tempo)."""
    t = sem_acento(re.sub(r"\[[^\]]*\]|<[^>]*>", " ", texto))
    return max(1, len(re.findall(r"[aeiou]+", t)))


def palavras_criticas(esperado: str, ouvido: str, nomes: list[str] | None = None) -> list[str]:
    """Críticas do pedido que NÃO aparecem no ouvido: negações, números (por extenso) e os nomes dados.
    Devolve a lista do que faltou (vazia = tudo certo)."""
    pe, po = palavras(esperado), set(palavras(ouvido))
    po_som = {chave_de_som(p) for p in po}
    faltam = []
    for p in pe:
        if p in NEGACOES and p not in po:
            faltam.append(p)
    numeros = re.findall(r"\d+", re.sub(r"\[[^\]]*\]|<[^>]*>", " ", esperado))
    for n in numeros:
        for p in por_extenso(int(n)).split():
            if p not in ("e",) and p not in po:
                faltam.append(n)
                break
    for nome in nomes or []:
        if not _nome_presente(nome, ouvido, po, po_som):
            faltam.append(nome)
    return faltam


def _nome_presente(nome: str, ouvido: str, po: set, po_som: set, limiar: float = 0.75) -> bool:
    """Nome próprio inventado o reconhecedor escreve aproximado ("StormGrip" -> "Stormripe", "Storm Grip"): vale a
    melhor janela do ouvido, colado e pelo som, com semelhança >= limiar. Nome que SUMIU fica bem abaixo disso."""
    alvo = palavras(nome)
    if not alvo:
        return True
    if all(x in po or chave_de_som(x) in po_som for x in alvo):
        return True
    a = chave_de_som("".join(alvo))
    o = chave_de_som("".join(palavras(ouvido)))
    melhor = 0.0
    for tam in range(max(1, len(a) - 2), len(a) + 3):
        for i in range(0, max(1, len(o) - tam + 1)):
            melhor = max(melhor, difflib.SequenceMatcher(None, a, o[i:i + tam]).ratio())
    return melhor >= limiar


def julga_transcricao(esperado: str, ouvido: str, porta: float = 0.9, nomes: list[str] | None = None) -> Resultado:
    """O juiz sem modelo: recebe a transcrição pronta."""
    n = nota(esperado, ouvido)
    faltam = palavras_criticas(esperado, ouvido, nomes)
    curta = silabas(esperado) <= 3
    if faltam:
        estado, det = REPROVADO, "palavra crítica faltando ou trocada: " + ", ".join(faltam)
    elif n >= porta:
        estado, det = APROVADO, ""
    elif curta:
        estado, det = INCONCLUSIVO, "fala de até 3 sílabas: o reconhecedor não é confiável aqui"
    else:
        estado, det = REPROVADO, "texto diferente do pedido"
    return Resultado("texto", estado, n, f">= {porta}", det, {"ouvido": ouvido, "criticas_faltando": faltam})


class Transcritor:
    """faster-whisper (large-v3-turbo por padrão). Em placa AMD o faster-whisper não usa a GPU: deixe na CPU."""

    def __init__(self, modelo: str = "large-v3-turbo", device: str = "cpu", compute_type: str = "int8",
                 threads: int = 6) -> None:
        self.args = dict(model_size_or_path=modelo, device=device, compute_type=compute_type, cpu_threads=threads)
        self._m = None

    def __call__(self, y16k, idioma: str = "pt") -> str:
        import numpy as np  # noqa: PLC0415

        if self._m is None:
            from faster_whisper import WhisperModel  # noqa: PLC0415

            self._m = WhisperModel(**self.args)
        folga = np.zeros(int(0.4 * 16000), dtype=np.float32)   # silêncio nas pontas ajuda a não comer a 1ª sílaba
        x = np.concatenate([folga, np.asarray(y16k, dtype=np.float32), folga])
        segs, _ = self._m.transcribe(x, language=idioma, beam_size=1, without_timestamps=True,
                                     condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segs)


_TRANSCRITOR: Transcritor | None = None


def julga_texto(y16k, esperado: str, porta: float = 0.9, nomes: list[str] | None = None,
                transcritor: Transcritor | None = None) -> Resultado:
    global _TRANSCRITOR
    if transcritor is None:
        _TRANSCRITOR = _TRANSCRITOR or Transcritor()
        transcritor = _TRANSCRITOR
    try:
        ouvido = transcritor(y16k)
    except Exception as e:  # noqa: BLE001
        return Resultado("texto", INCONCLUSIVO, None, f">= {porta}", f"transcrição indisponível: {e}")
    return julga_transcricao(esperado, ouvido, porta, nomes)
