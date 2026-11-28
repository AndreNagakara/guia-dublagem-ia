# -*- coding: utf-8 -*-
"""Juiz de sotaque pt-BR x pt-PT: `lgris/portuguese-accent-classifier` (wav2vec2), p(pt-PT) = média do softmax em
janelas de 5 s (janela final < 1 s descartada). Porta: p(pt-PT) <= 0,2.

- fala de até 8 sílabas: inconclusivo (o classificador não vale em fala curta);
- limite honesto: das falas que ele MARCA como europeias, o ouvido concordou em ~53%. Serve para varrer e para
  escolher entre tomadas, não como prova (docs/06-qualidade.md §2);
- calibre com controle positivo: gere de propósito uma voz com sotaque de Portugal; se ele não acusar, algo quebrou.
"""
from __future__ import annotations

import numpy as np

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado

MODELO = "lgris/portuguese-accent-classifier"


class Sotaque:
    def __init__(self, modelo: str = MODELO, device: str = "cpu") -> None:
        self.modelo, self.device = modelo, device
        self._fe = self._md = None
        self._i_pt = None

    def _carrega(self):
        from transformers import AutoFeatureExtractor, Wav2Vec2ForSequenceClassification  # noqa: PLC0415

        self._fe = AutoFeatureExtractor.from_pretrained(self.modelo)
        self._md = Wav2Vec2ForSequenceClassification.from_pretrained(self.modelo).eval().to(self.device)
        rotulos = {i: str(r).lower() for i, r in self._md.config.id2label.items()}
        cand = [i for i, r in rotulos.items() if "pt" in r and ("pt_pt" in r or "portugal" in r or r.endswith("pt"))
                and "br" not in r]
        self._i_pt = int(cand[0]) if cand else 1   # no modelo publicado: 0 = pt_br, 1 = pt_pt

    def p_pt(self, y16k) -> float | None:
        import torch  # noqa: PLC0415

        if self._md is None:
            self._carrega()
        sr = 16000
        y = np.asarray(y16k, dtype=np.float32)
        ps = []
        for a in range(0, max(1, len(y)), sr * 5):
            s = y[a:a + sr * 5]
            if len(s) < sr:
                if a:
                    continue
                s = np.pad(s, (0, sr - len(s)))
            ent = self._fe(s, sampling_rate=sr, return_tensors="pt")
            with torch.no_grad():
                lg = self._md(**{k: v.to(self.device) for k, v in ent.items()}).logits
            ps.append(float(torch.softmax(lg, -1)[0, self._i_pt]))
        return float(np.mean(ps)) if ps else None


_SOTAQUE: Sotaque | None = None


def julga_sotaque(y16k, silabas_da_fala: int, porta: float = 0.2, juiz: Sotaque | None = None) -> Resultado:
    global _SOTAQUE
    if silabas_da_fala <= 8:
        return Resultado("sotaque", INCONCLUSIVO, None, f"p(pt-PT) <= {porta}", "fala de até 8 sílabas")
    if juiz is None:
        _SOTAQUE = _SOTAQUE or Sotaque()
        juiz = _SOTAQUE
    try:
        p = juiz.p_pt(y16k)
    except Exception as e:  # noqa: BLE001
        return Resultado("sotaque", INCONCLUSIVO, None, f"p(pt-PT) <= {porta}", f"classificador indisponível: {e}")
    if p is None:
        return Resultado("sotaque", INCONCLUSIVO, None, f"p(pt-PT) <= {porta}", "áudio vazio")
    return Resultado("sotaque", APROVADO if p <= porta else REPROVADO, round(p, 3), f"p(pt-PT) <= {porta}",
                     "" if p <= porta else "sotaque europeu")
