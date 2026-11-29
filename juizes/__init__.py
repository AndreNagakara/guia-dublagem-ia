# -*- coding: utf-8 -*-
"""Juízes automáticos de dublagem por IA (pt-BR), prontos para usar em vez de reescrever a cada projeto.

Todos devolvem Resultado(juiz, estado, valor, porta, detalhe, extra), com estado em
{aprovado, reprovado, inconclusivo}; inconclusivo NÃO reprova. Ver docs/06-qualidade.md.

    from juizes import carrega_16k, julga_tomada
    y = carrega_16k("tomada.wav")
    rs = julga_tomada(y, "Você não vai passar daqui!", janela=2.4, genero="m", ref_hz=118,
                      referencias=[carrega_16k("perfil.wav")], nomes=["Kaelen"])
    for r in rs: print(r.juiz, r.estado, r.valor, r.detalhe)

Espanhol (es-419): julga_tomada(..., lingua="es") troca o sotaque pelo CommonAccent (p(Espanha) <= 0,20), acrescenta
o juiz de idioma (Whisper p(es) >= 0,90) e normaliza números e negações em espanhol.

Linha de comando: python -m juizes --ajuda
"""
from __future__ import annotations

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado, veredito
from .sotaque import julga_sotaque
from .sotaque_es import julga_sotaque_es
from .tempo import duracao_falada, julga_tempo, meta_silabas, permitida, prevista
from .texto import julga_idioma, julga_texto, julga_transcricao, nota, palavras_criticas, silabas
from .voz import julga_altura, julga_genero, julga_mesma_pessoa, regua

__all__ = ["APROVADO", "REPROVADO", "INCONCLUSIVO", "Resultado", "veredito", "carrega_16k", "julga_tomada",
           "julga_texto", "julga_transcricao", "julga_idioma", "nota", "palavras_criticas", "silabas", "julga_sotaque",
           "julga_sotaque_es",
           "julga_altura", "julga_genero", "julga_mesma_pessoa", "regua", "julga_tempo", "duracao_falada",
           "permitida", "prevista", "meta_silabas"]


def carrega_16k(arq: str):
    import librosa  # noqa: PLC0415

    y, _ = librosa.load(arq, sr=16000, mono=True)
    return y


def julga_tomada(y16k, texto: str, janela: float | None = None, genero: str | None = None,
                 ref_hz: float | None = None, referencias: list | None = None, porta_voz: float = 0.45,
                 nomes: list[str] | None = None, grito: bool = False, lingua: str = "pt") -> list[Resultado]:
    """Passa a tomada por todos os juízes que têm o que precisam. Juiz sem dado (sem janela, sem referência...)
    não roda; os que rodam devolvem os três estados. lingua: "pt" (pt-BR) ou "es" (espanhol latino)."""
    n_sil = silabas(texto)
    rs = [julga_texto(y16k, texto, nomes=nomes, lingua=lingua)]
    if lingua == "es":
        rs += [julga_idioma(y16k, "es", n_sil), julga_sotaque_es(y16k, n_sil)]
    else:
        rs.append(julga_sotaque(y16k, n_sil))
    rs.append(julga_tempo(duracao_falada(y16k), janela))
    if ref_hz:
        rs.append(julga_altura(y16k, ref_hz))
    if genero:
        rs.append(julga_genero(y16k, genero))
    if referencias:
        rs.append(julga_mesma_pessoa(y16k, referencias, porta_voz, grito=grito))
    return rs
