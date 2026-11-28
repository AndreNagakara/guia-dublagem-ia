# -*- coding: utf-8 -*-
"""Contrato comum de todos os juízes: cada um devolve um Resultado com um de três estados.

  aprovado      medida válida, dentro da porta
  reprovado     medida válida, fora da porta  -> tomada nova (ou a fala fica no original)
  inconclusivo  fala curta demais para o juiz, confiança baixa ou medida indisponível -> NÃO reprova

Ver docs/06-qualidade.md. Guarde o Resultado de cada juiz por tomada (como_dict): é o que permite reauditar
depois sem gerar de novo.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

APROVADO = "aprovado"
REPROVADO = "reprovado"
INCONCLUSIVO = "inconclusivo"


@dataclass
class Resultado:
    juiz: str
    estado: str
    valor: float | str | None = None
    porta: str = ""
    detalhe: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def reprova(self) -> bool:
        return self.estado == REPROVADO

    def como_dict(self) -> dict:
        return asdict(self)


def veredito(resultados: list[Resultado]) -> str:
    """Tomada reprovada se QUALQUER juiz reprovou; inconclusivo não reprova.
    Devolve 'aprovado', 'reprovado', ou 'aprovado com ressalvas' (algum inconclusivo, nenhum reprovado)."""
    if any(r.reprova for r in resultados):
        return REPROVADO
    if any(r.estado == INCONCLUSIVO for r in resultados):
        return "aprovado com ressalvas"
    return APROVADO
