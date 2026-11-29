# -*- coding: utf-8 -*-
"""python -m juizes TOMADA.wav --texto "o que devia ser dito" [opções]

  --janela S        janela do ator em segundos (juiz de tempo)
  --genero m|f      gênero do personagem
  --ref-hz HZ       altura de referência (o ator naquela fala, ou o perfil)
  --perfil A.wav    referência(s) de voz para "mesma pessoa" (pode repetir)
  --porta-voz X     porta de mesma pessoa (calibre com a régua do ator; padrão 0,45)
  --nome NOME       nome próprio que tem de aparecer (pode repetir)
  --grito           a fala é grito (o juiz de voz fica inconclusivo)
  --lingua pt|es    pt = português do Brasil (padrão); es = espanhol latino (CommonAccent + idioma pelo Whisper)
  --json            saída em JSON (uma linha por tomada; bom para registro)
"""
from __future__ import annotations

import argparse
import json
import sys

from . import carrega_16k, julga_tomada, veredito


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m juizes", add_help=False)
    ap.add_argument("tomadas", nargs="*")
    ap.add_argument("--texto")
    ap.add_argument("--janela", type=float)
    ap.add_argument("--genero")
    ap.add_argument("--ref-hz", type=float)
    ap.add_argument("--perfil", action="append", default=[])
    ap.add_argument("--porta-voz", type=float, default=0.45)
    ap.add_argument("--nome", action="append", default=[])
    ap.add_argument("--grito", action="store_true")
    ap.add_argument("--lingua", default="pt", choices=["pt", "es"])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ajuda", "-h", "--help", action="store_true")
    a = ap.parse_args(argv)
    if a.ajuda or not a.tomadas or not a.texto:
        print(__doc__)
        return 0 if a.ajuda else 2
    refs = [carrega_16k(p) for p in a.perfil]
    pior = 0
    for arq in a.tomadas:
        rs = julga_tomada(carrega_16k(arq), a.texto, a.janela, a.genero, a.ref_hz, refs, a.porta_voz, a.nome, a.grito,
                          a.lingua)
        v = veredito(rs)
        pior = max(pior, 1 if v == "reprovado" else 0)
        if a.json:
            print(json.dumps({"tomada": arq, "veredito": v, "juizes": [r.como_dict() for r in rs]}, ensure_ascii=False))
            continue
        print(f"\n{arq}: {v.upper()}")
        for r in rs:
            val = "" if r.valor is None else f" {r.valor}"
            print(f"  {r.juiz:<13} {r.estado:<13}{val}  [{r.porta}] {r.detalhe}")
            if r.juiz == "texto" and r.extra.get("ouvido"):
                print(f"  {'':<13} ouvido: {r.extra['ouvido']!r}")
    return pior


if __name__ == "__main__":
    sys.exit(main())
