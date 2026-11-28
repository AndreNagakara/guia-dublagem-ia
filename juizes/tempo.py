# -*- coding: utf-8 -*-
"""Juiz de tempo e as contas da matriz de aceleração (docs/06-qualidade.md §5). Nada aqui precisa de modelo.

  cabe:       fala <= (janela + 0,1) × 1,2     (acelera até 1,2× na montagem; 0,1 s de margem de medida)
  prevista:   sílabas × s/sílaba do perfil × efeito da emoção + pausas + 0,5 s por reticência no meio
  meta:       sílabas × (duração permitida ÷ duração prevista) × 0,92   (só para o que nem acelerado cabe)
"""
from __future__ import annotations

import re

import numpy as np

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado
from .texto import silabas

ACELERACAO_MAX = 1.2
MARGEM_MEDIDA = 0.1


def duracao_falada(y, sr: int = 16000, limiar: float = 0.02) -> float:
    """Duração sem o silêncio das pontas (corte a 2% do pico)."""
    x = np.abs(np.asarray(y, dtype=np.float32))
    if not len(x) or x.max() <= 0:
        return 0.0
    i = np.nonzero(x > limiar * x.max())[0]
    return float((i[-1] - i[0]) / sr) if len(i) else 0.0


def permitida(janela: float) -> float:
    return (janela + MARGEM_MEDIDA) * ACELERACAO_MAX


def julga_tempo(duracao_fala: float, janela: float | None) -> Resultado:
    if not janela:
        return Resultado("tempo", INCONCLUSIVO, round(duracao_fala, 3), "sem janela", "janela do ator desconhecida")
    lim = permitida(janela)
    acel = duracao_fala / janela if janela else 0
    return Resultado("tempo", APROVADO if duracao_fala <= lim else REPROVADO, round(duracao_fala, 3),
                     f"<= ({janela:.2f} + {MARGEM_MEDIDA}) × {ACELERACAO_MAX} = {lim:.2f} s",
                     f"precisa de {max(1.0, acel):.2f}× de aceleração" if duracao_fala > janela else "",
                     {"aceleracao": round(max(1.0, acel), 3)})


def prevista(texto: str, s_por_silaba: float, efeito_emocao: float = 1.0, pausas_s: float = 0.0) -> float:
    reticencias = len(re.findall(r"\.\.\.|…", texto.strip().rstrip(".…")))
    return silabas(texto) * s_por_silaba * efeito_emocao + pausas_s + 0.5 * reticencias


def meta_silabas(texto: str, duracao_prevista: float, janela: float) -> int:
    """Quantas sílabas o texto reescrito deve ter para caber (mirando 92% do permitido)."""
    return max(1, int(silabas(texto) * (permitida(janela) / duracao_prevista) * 0.92))
