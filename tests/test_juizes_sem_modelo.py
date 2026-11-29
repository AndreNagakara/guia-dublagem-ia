# -*- coding: utf-8 -*-
"""Testes dos juízes que NÃO precisam de modelo (rodam em segundos, em qualquer máquina):

    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from juizes import (APROVADO, INCONCLUSIVO, REPROVADO, Resultado, julga_tempo, julga_transcricao,  # noqa: E402
                    meta_silabas, nota, palavras_criticas, permitida, silabas, veredito)
from juizes.tempo import duracao_falada, prevista  # noqa: E402
from juizes.voz import julga_genero, julga_mesma_pessoa  # noqa: E402


class Texto(unittest.TestCase):
    def test_igual_com_pontuacao_acento_e_comando(self):
        self.assertEqual(nota("[angry] Você não vai passar!", "voce nao vai passar"), 1.0)

    def test_numero_por_extenso(self):
        self.assertGreaterEqual(nota("Tenho 16 GB de vídeo.", "Tenho dezesseis GB de vídeo."), 0.95)

    def test_som_igual_grafia_diferente(self):
        self.assertGreaterEqual(nota("cem moedas", "sem moedas"), 0.9)

    def test_negacao_que_sumiu_reprova_mesmo_com_nota_alta(self):
        r = julga_transcricao("Eu não vou deixar você entrar no castelo hoje à noite.",
                              "Eu vou deixar você entrar no castelo hoje à noite.")
        self.assertGreaterEqual(r.valor, 0.9)
        self.assertEqual(r.estado, REPROVADO)
        self.assertIn("nao", r.extra["criticas_faltando"])

    def test_numero_trocado_reprova(self):
        self.assertEqual(palavras_criticas("São 3 guardas no portão.", "São dois guardas no portão."), ["3"])

    def test_nome_junto_ou_separado(self):
        self.assertEqual(palavras_criticas("Eu sou o StormGrip.", "Eu sou o Storm Grip.", ["StormGrip"]), [])
        self.assertEqual(palavras_criticas("Fale com Kaelen.", "Fale com ele.", ["Kaelen"]), ["Kaelen"])

    def test_nome_inventado_escrito_aproximado_passa(self):
        # o Whisper ouviu "Stormripe" numa tomada boa de "StormGrip" (caso parecido com um real)
        self.assertEqual(palavras_criticas("Eu sou o StormGrip.", "Eu sou o Stormripe.", ["StormGrip"]), [])
        self.assertEqual(palavras_criticas("Chame o Kaelen agora.", "Chame o Kailen agora.", ["Kaelen"]), [])
        self.assertEqual(palavras_criticas("Chame o Kaelen agora.", "Chame o guarda agora.", ["Kaelen"]), ["Kaelen"])

    def test_fala_curta_ruim_e_inconclusiva(self):
        r = julga_transcricao("Ei!", "Hã?")
        self.assertEqual(r.estado, INCONCLUSIVO)

    def test_frase_longa_ruim_reprova(self):
        r = julga_transcricao("A ponte caiu durante a tempestade de ontem.", "A gente saiu durante a festa.")
        self.assertEqual(r.estado, REPROVADO)

    def test_silabas(self):
        self.assertEqual(silabas("cavalo"), 3)
        self.assertEqual(silabas("[angry] pão"), 1)


class Espanhol(unittest.TestCase):
    def test_numero_por_extenso_em_espanhol(self):
        self.assertGreaterEqual(nota("Tengo 16 GB de video.", "Tengo dieciséis GB de video.", "es"), 0.95)

    def test_negacao_em_espanhol_reprova(self):
        r = julga_transcricao("No vas a pasar de aquí esta noche, guerrero.", "Vas a pasar de aquí esta noche, guerrero.",
                              lingua="es")
        self.assertEqual(r.estado, REPROVADO)
        self.assertIn("no", r.extra["criticas_faltando"])

    def test_frase_certa_em_espanhol(self):
        r = julga_transcricao("¡Hola, gente! Hoy tenemos 3 juegos nuevos.", "Hola gente, hoy tenemos tres juegos nuevos.",
                              lingua="es")
        self.assertEqual(r.estado, APROVADO)


class Tempo(unittest.TestCase):
    def test_regra_de_caber(self):
        self.assertAlmostEqual(permitida(2.0), 2.52)
        self.assertEqual(julga_tempo(2.5, 2.0).estado, APROVADO)
        self.assertEqual(julga_tempo(2.6, 2.0).estado, REPROVADO)
        self.assertEqual(julga_tempo(2.6, None).estado, INCONCLUSIVO)

    def test_meta_encurta_e_nao_alonga(self):
        texto = "Esta frase tem sílabas demais para a janela curta do ator"
        meta = meta_silabas(texto, duracao_prevista=4.0, janela=2.0)
        self.assertLess(meta, silabas(texto))

    def test_prevista_conta_reticencia_no_meio(self):
        self.assertAlmostEqual(prevista("Eu... não sei", 0.2), silabas("Eu não sei") * 0.2 + 0.5)

    def test_duracao_sem_silencio_nas_pontas(self):
        sr = 16000
        y = np.concatenate([np.zeros(sr), np.sin(np.arange(sr * 2) * 0.1), np.zeros(sr)])
        self.assertAlmostEqual(duracao_falada(y, sr), 2.0, places=2)


class Estados(unittest.TestCase):
    def test_inconclusivo_nao_reprova(self):
        rs = [Resultado("a", APROVADO), Resultado("b", INCONCLUSIVO)]
        self.assertEqual(veredito(rs), "aprovado com ressalvas")
        self.assertEqual(veredito(rs + [Resultado("c", REPROVADO)]), REPROVADO)

    def test_genero_por_probabilidade(self):
        self.assertEqual(julga_genero(None, "m", p_feminino=0.1).estado, APROVADO)
        self.assertEqual(julga_genero(None, "m", p_feminino=0.9).estado, REPROVADO)
        self.assertEqual(julga_genero(None, "f", p_feminino=0.5).estado, INCONCLUSIVO)

    def test_mesma_pessoa_trecho_curto_e_grito(self):
        curto = np.zeros(8000, dtype=np.float32)
        self.assertEqual(julga_mesma_pessoa(curto, [curto]).estado, INCONCLUSIVO)
        longo = np.zeros(32000, dtype=np.float32)
        self.assertEqual(julga_mesma_pessoa(longo, [longo], grito=True).estado, INCONCLUSIVO)


if __name__ == "__main__":
    unittest.main()
