# -*- coding: utf-8 -*-
"""Juiz de texto: a tomada disse o que devia?

- nota de semelhança (0 a 1) entre o texto pedido e o que o Whisper ouviu, com normalização: sem acento, sem
  pontuação, sem comandos entre colchetes, números por extenso (num2words, se instalado);
- comparação também "pelo som" (o Whisper escreve "sem" quando ouve "cem");
- PALAVRAS CRÍTICAS conferidas à parte: negações, números e nomes. Faltou ou mudou uma -> reprovado, mesmo com
  nota alta (90% de texto pode esconder um "não" que sumiu);
- fala de até 3 sílabas abaixo da porta -> inconclusivo (o Whisper inventa em fala curta);
- lingua="es" (espanhol): números por extenso em espanhol, negações em espanhol e Whisper em espanhol; e o juiz de
  idioma (julga_idioma) confere que o Whisper reconhece espanhol (p(es) >= 0,90; sotaque estrangeiro puxa pt/en).

As funções julga_transcricao/nota/palavras_criticas não precisam de modelo nenhum (dá para testar e usar com a
transcrição de outro reconhecedor). julga_texto transcreve com faster-whisper.
"""
from __future__ import annotations

import difflib
import re
import unicodedata

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado

NEGACOES = {"pt": {"nao", "nunca", "nem", "jamais", "nenhum", "nenhuma", "ninguem", "nada"},
            "es": {"no", "nunca", "ni", "jamas", "ningun", "ninguno", "ninguna", "nadie", "nada", "tampoco"}}
_N2W = {"pt": "pt_BR", "es": "es"}

_ATE19 = ("zero um dois tres quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis "
          "dezessete dezoito dezenove").split()
_DEZ = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()


def sem_acento(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def por_extenso(n: int, lingua: str = "pt") -> str:
    try:
        from num2words import num2words  # noqa: PLC0415

        return sem_acento(num2words(n, lang=_N2W.get(lingua, lingua))).replace("-", " ")
    except Exception:  # sem num2words: até 100 por conta própria (só em português)
        if lingua != "pt":
            return str(n)
        if n == 100:
            return "cem"
        if n < 20:
            return _ATE19[n]
        if n < 100:
            d, u = divmod(n, 10)
            return _DEZ[d] if u == 0 else f"{_DEZ[d]} e {_ATE19[u]}"
        return str(n)


def palavras(s: str, lingua: str = "pt") -> list[str]:
    """Palavras normalizadas: sem comandos [..] e <..>, sem acento, números por extenso."""
    s = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", s)
    s = sem_acento(s)
    s = re.sub(r"\d+", lambda m: " " + por_extenso(int(m.group()), lingua) + " ", s)
    s = s.replace("catorze", "quatorze")
    return re.findall(r"[a-z]+", s)


_SOM = [
    (r"(?<=[aeiou])h\b", ""), (r"\bh", ""), (r"ph", "f"), (r"w", "u"), (r"y", "i"), (r"sh|ch", "x"),
    (r"ss|sc(?=[ei])|xc(?=[ei])|c(?=[ei])", "S"), (r"qu(?=[ei])", "k"), (r"qu", "ku"), (r"c|q", "k"),
    (r"gu(?=[ei])", "G"), (r"g(?=[ei])", "j"), (r"G", "g"), (r"(?<=[aeiou])s(?=[aeiou])", "z"), (r"z\b", "s"),
    (r"(?<=[aeiou])l\b", "u"), (r"ao\b", "au"), (r"(?<=[aeiou])m(?=[pb])|(?<=[aeiou])[mn]\b", "n"),
]


def chave_de_som(s: str, lingua: str = "pt") -> str:
    out = []
    for p in palavras(s.replace("ç", "ss"), lingua):
        for de, para in _SOM:
            p = re.sub(de, para, p)
        out.append(p.lower())
    return "".join(out)


def nota(esperado: str, ouvido: str, lingua: str = "pt") -> float:
    """Semelhança 0..1 entre o pedido e o ouvido; vale a maior entre a grafia e o som."""
    a, b = "".join(palavras(esperado, lingua)), "".join(palavras(ouvido, lingua))
    if not a:
        return 1.0
    n = difflib.SequenceMatcher(None, a, b).ratio()
    sa, sb = chave_de_som(esperado, lingua), chave_de_som(ouvido, lingua)
    if sa:
        n = max(n, difflib.SequenceMatcher(None, sa, sb).ratio())
    return round(n, 3)


def silabas(texto: str) -> int:
    """Conta sílabas pelos grupos de vogais (bom o bastante para portas e tempo)."""
    t = sem_acento(re.sub(r"\[[^\]]*\]|<[^>]*>", " ", texto))
    return max(1, len(re.findall(r"[aeiou]+", t)))


def palavras_criticas(esperado: str, ouvido: str, nomes: list[str] | None = None, lingua: str = "pt") -> list[str]:
    """Críticas do pedido que NÃO aparecem no ouvido: negações, números (por extenso) e os nomes dados.
    Devolve a lista do que faltou (vazia = tudo certo)."""
    pe, po = palavras(esperado, lingua), set(palavras(ouvido, lingua))
    po_som = {chave_de_som(p, lingua) for p in po}
    faltam = []
    for p in pe:
        if p in NEGACOES.get(lingua, set()) and p not in po:
            faltam.append(p)
    numeros = re.findall(r"\d+", re.sub(r"\[[^\]]*\]|<[^>]*>", " ", esperado))
    for n in numeros:
        for p in por_extenso(int(n), lingua).split():
            if p not in ("e", "y") and p not in po:
                faltam.append(n)
                break
    for nome in nomes or []:
        if not _nome_presente(nome, ouvido, po, po_som, lingua=lingua):
            faltam.append(nome)
    return faltam


def _nome_presente(nome: str, ouvido: str, po: set, po_som: set, limiar: float = 0.75, lingua: str = "pt") -> bool:
    """Nome próprio inventado o reconhecedor escreve aproximado ("StormGrip" -> "Stormripe", "Storm Grip"): vale a
    melhor janela do ouvido, colado e pelo som, com semelhança >= limiar. Nome que SUMIU fica bem abaixo disso."""
    alvo = palavras(nome, lingua)
    if not alvo:
        return True
    if all(x in po or chave_de_som(x, lingua) in po_som for x in alvo):
        return True
    a = chave_de_som("".join(alvo), lingua)
    o = chave_de_som("".join(palavras(ouvido, lingua)), lingua)
    melhor = 0.0
    for tam in range(max(1, len(a) - 2), len(a) + 3):
        for i in range(0, max(1, len(o) - tam + 1)):
            melhor = max(melhor, difflib.SequenceMatcher(None, a, o[i:i + tam]).ratio())
    return melhor >= limiar


def julga_transcricao(esperado: str, ouvido: str, porta: float = 0.9, nomes: list[str] | None = None,
                      lingua: str = "pt") -> Resultado:
    """O juiz sem modelo: recebe a transcrição pronta."""
    n = nota(esperado, ouvido, lingua)
    faltam = palavras_criticas(esperado, ouvido, nomes, lingua)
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

    def _modelo(self):
        if self._m is None:
            from faster_whisper import WhisperModel  # noqa: PLC0415

            self._m = WhisperModel(**self.args)
        return self._m

    @staticmethod
    def _folga(y16k):
        import numpy as np  # noqa: PLC0415

        folga = np.zeros(int(0.4 * 16000), dtype=np.float32)   # silêncio nas pontas ajuda a não comer a 1ª sílaba
        return np.concatenate([folga, np.asarray(y16k, dtype=np.float32), folga])

    def __call__(self, y16k, idioma: str = "pt") -> str:
        segs, _ = self._modelo().transcribe(self._folga(y16k), language=idioma, beam_size=1,
                                            without_timestamps=True, condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segs)

    def idioma(self, y16k) -> tuple[str, float]:
        """Idioma que o Whisper reconhece sozinho e a probabilidade dele."""
        _, info = self._modelo().transcribe(self._folga(y16k), language=None, beam_size=1,
                                            without_timestamps=True, condition_on_previous_text=False)
        return info.language, float(info.language_probability)


_TRANSCRITOR: Transcritor | None = None


def _transcritor(t: Transcritor | None) -> Transcritor:
    global _TRANSCRITOR
    if t is not None:
        return t
    _TRANSCRITOR = _TRANSCRITOR or Transcritor()
    return _TRANSCRITOR


def julga_texto(y16k, esperado: str, porta: float = 0.9, nomes: list[str] | None = None,
                transcritor: Transcritor | None = None, lingua: str = "pt") -> Resultado:
    try:
        ouvido = _transcritor(transcritor)(y16k, idioma=lingua)
    except Exception as e:  # noqa: BLE001
        return Resultado("texto", INCONCLUSIVO, None, f">= {porta}", f"transcrição indisponível: {e}")
    return julga_transcricao(esperado, ouvido, porta, nomes, lingua)


def julga_idioma(y16k, lingua: str, silabas_da_fala: int, porta: float = 0.9,
                 transcritor: Transcritor | None = None) -> Resultado:
    """O Whisper reconhece a tomada como a língua pedida? Sotaque estrangeiro forte puxa para outra língua."""
    p_txt = f"p({lingua}) >= {porta}"
    if silabas_da_fala <= 8:
        return Resultado("idioma", INCONCLUSIVO, None, p_txt, "fala de até 8 sílabas")
    try:
        lang, prob = _transcritor(transcritor).idioma(y16k)
    except Exception as e:  # noqa: BLE001
        return Resultado("idioma", INCONCLUSIVO, None, p_txt, f"detecção indisponível: {e}")
    p = prob if lang == lingua else 0.0
    return Resultado("idioma", APROVADO if p >= porta else REPROVADO, round(p, 3), p_txt,
                     "" if p >= porta else f"o Whisper ouviu {lang} ({prob:.2f})", {"ouvido_como": lang})
