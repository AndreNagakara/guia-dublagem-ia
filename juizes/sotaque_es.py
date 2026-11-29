# -*- coding: utf-8 -*-
"""Juiz de sotaque ESPANHOL: América Latina × Espanha, com o CommonAccent
(`Jzuluaga/accent-id-commonaccent_xlsr-es-spanish`, MIT): XLSR-53 -> layer_norm na saída -> média no tempo ->
2 × (Linear 1024 + LeakyReLU) -> Linear 6 -> softmax. Classes: 0 Espanha (sul), 1 México, 2 andino, 3 caribe,
4 rio-platense, 5 chileno. Nota = p(Espanha). Porta: p(Espanha) <= 0,20.

Carregado SEM o código do SpeechBrain (só torch + transformers). Os pesos vêm do Hugging Face na 1ª vez; para usar
uma cópia local, aponte JUIZES_COMMONACCENT_DIR para a pasta com wav2vec2.ckpt e model.ckpt.

Calibração medida: Espanha forçada ~0,58; México ~0,08; ator sem etiqueta ~0,10. Fala de até 8 sílabas: inconclusivo.
Alarme falso acontece (risada/gaguejo que o Whisper não transcreve, nome estrangeiro, interjeição curta): leia a
transcrição antes de gastar GPU com outra tomada.
"""
from __future__ import annotations

import os

import numpy as np

from .base import APROVADO, INCONCLUSIVO, REPROVADO, Resultado

MODELO = "Jzuluaga/accent-id-commonaccent_xlsr-es-spanish"
CLASSES = ["espanha", "mexico", "andino", "caribe", "rioplatense", "chileno"]


def _arquivo(nome):
    local = os.environ.get("JUIZES_COMMONACCENT_DIR")
    if local:
        return os.path.join(local, nome)
    from huggingface_hub import hf_hub_download  # noqa: PLC0415

    return hf_hub_download(MODELO, nome)


class SotaqueEs:
    def __init__(self, device: str = "cpu") -> None:
        self.device = device
        self._ok = False

    def _carrega(self):
        import torch  # noqa: PLC0415
        from transformers import Wav2Vec2Config, Wav2Vec2Model  # noqa: PLC0415

        cfg = Wav2Vec2Config.from_pretrained("facebook/wav2vec2-large-xlsr-53")
        cfg.mask_time_prob = 0.0
        cfg.layerdrop = 0.0
        self.w2v = Wav2Vec2Model(cfg)
        sd = torch.load(_arquivo("wav2vec2.ckpt"), map_location="cpu")
        falta = self.w2v.load_state_dict({k[len("model."):]: v for k, v in sd.items()}, strict=False)
        assert not [k for k in falta.missing_keys if "masked_spec" not in k], falta.missing_keys
        m = torch.load(_arquivo("model.ckpt"), map_location="cpu")
        self.l1, self.l2 = torch.nn.Linear(1024, 1024), torch.nn.Linear(1024, 1024)
        self.l3 = torch.nn.Linear(1024, 6, bias=False)
        self.l1.load_state_dict({"weight": m["0.linear.w.weight"], "bias": m["0.linear.w.bias"]})
        self.l2.load_state_dict({"weight": m["0.linear_0.w.weight"], "bias": m["0.linear_0.w.bias"]})
        self.l3.load_state_dict({"weight": m["1.w.weight"]})
        for x in (self.w2v, self.l1, self.l2, self.l3):
            x.to(self.device).eval()
        self._ok = True

    def probs(self, y16k) -> np.ndarray:
        import torch  # noqa: PLC0415
        import torch.nn.functional as F  # noqa: PLC0415

        if not self._ok:
            self._carrega()
        with torch.inference_mode():
            w = torch.tensor(np.asarray(y16k, dtype=np.float32), device=self.device)[None]
            w = F.layer_norm(w, w.shape[1:])
            h = self.w2v(w).last_hidden_state
            h = F.layer_norm(h, h.shape[-1:])
            e = h.mean(1)
            e = F.leaky_relu(self.l1(e))
            e = F.leaky_relu(self.l2(e))
            return torch.softmax(self.l3(e), -1)[0].float().cpu().numpy()

    def p_espanha(self, y16k) -> float:
        return float(self.probs(y16k)[0])


_SOTAQUE_ES: SotaqueEs | None = None


def julga_sotaque_es(y16k, silabas_da_fala: int, porta: float = 0.2, juiz: SotaqueEs | None = None) -> Resultado:
    global _SOTAQUE_ES
    nome, p_txt = "sotaque", f"p(Espanha) <= {porta}"
    if silabas_da_fala <= 8:
        return Resultado(nome, INCONCLUSIVO, None, p_txt, "fala de até 8 sílabas")
    if juiz is None:
        _SOTAQUE_ES = _SOTAQUE_ES or SotaqueEs()
        juiz = _SOTAQUE_ES
    try:
        pr = juiz.probs(y16k)
    except Exception as e:  # noqa: BLE001
        return Resultado(nome, INCONCLUSIVO, None, p_txt, f"classificador indisponível: {e}")
    p = float(pr[0])
    return Resultado(nome, APROVADO if p <= porta else REPROVADO, round(p, 3), p_txt,
                     "" if p <= porta else "sotaque da Espanha",
                     {"classe": CLASSES[int(pr.argmax())]})
