# -*- coding: utf-8 -*-
"""Juízes de voz: altura, gênero e mesma pessoa.

- altura: mediana da F0 (librosa.pyin, 60–500 Hz) a até ±5 semitons da referência (o ator NAQUELA fala, ou o
  perfil). Voz que sobe ou desce demais vira outra pessoa ou outro gênero.
- gênero: pela altura mediana (homem < 150 Hz, mulher > 180 Hz; entre os dois, inconclusivo). É a versão simples;
  a melhor é o classificador treinado com os personagens do próprio jogo (docs/06-qualidade.md §3), e dá para
  passar a probabilidade dele em `p_feminino`.
- mesma pessoa: cosseno entre embeddings ECAPA (`speechbrain/spkrec-ecapa-voxceleb`) da tomada e das referências.
  A porta NÃO é universal: calibre com `regua()` (o ator contra ele mesmo) e use uma fração dela. Trecho < 0,9 s ou
  grito: inconclusivo.
"""
from __future__ import annotations

import os

import numpy as np

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado

SR = 16000


def semitons(a: float, b: float) -> float:
    return float(12 * np.log2(a / b))


def altura_hz(y16k) -> float | None:
    import librosa  # noqa: PLC0415

    y = np.asarray(y16k, dtype=np.float32)
    if len(y) < SR * 0.3:
        return None
    f0, voz, _ = librosa.pyin(y, fmin=60, fmax=500, sr=SR, frame_length=1024)
    f0 = f0[voz & ~np.isnan(f0)]
    return float(np.median(f0)) if len(f0) >= 5 else None


def julga_altura(y16k, ref_hz: float, max_semitons: float = 5.0) -> Resultado:
    hz = altura_hz(y16k)
    porta = f"±{max_semitons} semitons de {ref_hz:.0f} Hz"
    if hz is None:
        return Resultado("altura", INCONCLUSIVO, None, porta, "trecho curto ou sem voz medível")
    d = semitons(hz, ref_hz)
    return Resultado("altura", APROVADO if abs(d) <= max_semitons else REPROVADO, round(hz, 1), porta,
                     f"{d:+.1f} semitons", {"semitons": round(d, 2)})


def julga_genero(y16k, esperado: str, p_feminino: float | None = None) -> Resultado:
    """esperado: 'm' ou 'f'. Com p_feminino (do seu classificador): porta < 0,35 para homem, > 0,65 para mulher."""
    esperado = esperado.lower()[:1]
    if p_feminino is not None:
        ok = p_feminino < 0.35 if esperado == "m" else p_feminino > 0.65
        meio = 0.35 <= p_feminino <= 0.65
        estado = INCONCLUSIVO if meio else (APROVADO if ok else REPROVADO)
        return Resultado("genero", estado, round(p_feminino, 3), "P(fem) < 0,35 (m) / > 0,65 (f)")
    hz = altura_hz(y16k)
    if hz is None:
        return Resultado("genero", INCONCLUSIVO, None, "altura", "sem voz medível")
    if 150 <= hz <= 180:
        return Resultado("genero", INCONCLUSIVO, round(hz, 1), "m < 150 Hz / f > 180 Hz", "altura ambígua")
    ok = hz < 150 if esperado == "m" else hz > 180
    return Resultado("genero", APROVADO if ok else REPROVADO, round(hz, 1), "m < 150 Hz / f > 180 Hz",
                     "" if ok else "voz do outro gênero")


class Locutor:
    """Embeddings ECAPA (speechbrain). Baixa o modelo na 1ª vez para ~/.cache/juizes-ecapa."""

    def __init__(self, modelo: str = "speechbrain/spkrec-ecapa-voxceleb", device: str = "cpu") -> None:
        self.modelo, self.device, self._m = modelo, device, None

    def emb(self, y16k) -> np.ndarray:
        import torch  # noqa: PLC0415

        if self._m is None:
            try:
                from speechbrain.inference.speaker import EncoderClassifier  # noqa: PLC0415
            except ImportError:  # speechbrain < 1.0
                from speechbrain.pretrained import EncoderClassifier  # noqa: PLC0415
            kw = {}
            try:  # no Windows, link simbólico costuma falhar: copia os arquivos
                from speechbrain.utils.fetching import LocalStrategy  # noqa: PLC0415

                kw["local_strategy"] = LocalStrategy.COPY
            except Exception:  # noqa: BLE001
                pass
            dest = os.path.join(os.path.expanduser("~"), ".cache", "juizes-ecapa")
            self._m = EncoderClassifier.from_hparams(source=self.modelo, savedir=dest,
                                                     run_opts={"device": self.device}, **kw)
        with torch.no_grad():
            e = self._m.encode_batch(torch.tensor(np.asarray(y16k, dtype=np.float32))[None])
        e = e.squeeze().cpu().numpy()
        return e / (np.linalg.norm(e) + 1e-9)


_LOCUTOR: Locutor | None = None


def _loc(loc: Locutor | None) -> Locutor:
    global _LOCUTOR
    if loc is not None:
        return loc
    _LOCUTOR = _LOCUTOR or Locutor()
    return _LOCUTOR


def regua(trechos_do_ator: list, loc: Locutor | None = None) -> float:
    """Semelhança média do ator com ele mesmo (pares de trechos diferentes). A porta de 'mesma pessoa' deve ser uma
    fração disso (ex.: 0,65 × régua), não um número fixo: a escala muda de um modelo de embedding para outro."""
    es = [_loc(loc).emb(t) for t in trechos_do_ator if len(t) >= 0.9 * SR]
    sims = [float(es[i] @ es[j]) for i in range(len(es)) for j in range(i + 1, len(es))]
    if not sims:
        raise ValueError("precisa de pelo menos 2 trechos de >= 0,9 s")
    return float(np.mean(sims))


def julga_mesma_pessoa(y16k, referencias: list, porta: float = 0.45, grito: bool = False,
                       loc: Locutor | None = None) -> Resultado:
    p = f"cosseno ECAPA >= {porta}"
    if len(y16k) < 0.9 * SR:
        return Resultado("mesma_pessoa", INCONCLUSIVO, None, p, "trecho < 0,9 s")
    if grito:
        return Resultado("mesma_pessoa", INCONCLUSIVO, None, p, "grito: o juiz de voz não vale")
    refs = [r for r in referencias if len(r) >= 0.9 * SR]
    if not refs:
        return Resultado("mesma_pessoa", INCONCLUSIVO, None, p, "sem referência de >= 0,9 s")
    try:
        e = _loc(loc).emb(y16k)
        sims = [float(e @ _loc(loc).emb(r)) for r in refs]
    except Exception as ex:  # noqa: BLE001
        return Resultado("mesma_pessoa", INCONCLUSIVO, None, p, f"modelo indisponível: {ex}")
    s = float(np.mean(sims))
    return Resultado("mesma_pessoa", APROVADO if s >= porta else REPROVADO, round(s, 3), p,
                     "" if s >= porta else "voz de outra pessoa")
