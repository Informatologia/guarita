#!/usr/bin/env python3
"""Testes do motor de métricas dos programas (dados sintéticos, sem tocar em data/).

Uso: python3 etl/programas/test_programas.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compute_programas import calcular, votacao_decisiva  # noqa: E402

CFG = {"legislatura": "T", "eleicao": "2025-01-01", "autor_governo": "Governo", "programas": {
    "AD": {"nome": "AD", "siglas": ["PSD", "CDS-PP"], "governo": True},
    "XX": {"nome": "XX", "siglas": ["XX"], "governo": False},
    "ZZ": {"nome": "ZZ", "siglas": ["ZZ"], "governo": False}}}  # sem assento
PARTIDOS = [{"sigla": "PSD", "lugares": 10}, {"sigla": "CDS-PP", "lugares": 2}, {"sigla": "XX", "lugares": 5}]


def ini(iid, titulo, autores, fav, con, abst=(), fase="Votação final global"):
    return {"id": iid, "titulo": titulo, "tipo": "Projeto de Lei", "nr": iid, "autores": list(autores), "votacoes": [
        {"fase": "Votação na generalidade", "data": "2025-02-01", "resultado": "Aprovado", "a_favor": ["PSD", "CDS-PP", "XX"], "contra": [], "abstencao": []},
        {"fase": fase, "data": "2025-03-01", "resultado": "Aprovado", "a_favor": list(fav), "contra": list(con), "abstencao": list(abst)}]}


INIS = [
    ini("1", "Redução do IRS jovem", ["Governo"], ["PSD", "CDS-PP"], ["XX"]),
    ini("2", "Aumento do IRS sobre rendimentos", ["XX"], ["XX"], ["PSD"], ["CDS-PP"]),
    ini("3", "Construção de habitação pública", ["XX"], ["PSD", "CDS-PP", "XX"], []),
]


def prom(pid, prog, estado, avanca=(), contraria=(), mens=True, custo=None, natureza="corrente", kws=()):
    return {"id": pid, "programa": prog, "tema": "", "texto": "", "fonte_pagina": "", "tipo": "acao",
            "mensuravel": mens, "indicador": "", "meta": "", "prazo": "", "custo_meur": custo, "natureza": natureza,
            "palavras_chave": list(kws), "iniciativas_avanca": list(avanca), "iniciativas_contraria": list(contraria),
            "estado": estado, "evidencia": "", "revisto_por": "", "data_revisao": ""}


class T(unittest.TestCase):
    def setUp(self):
        ps = [
            prom("a1", "AD", "cumprida", avanca=["1"], contraria=["2"], custo=500, kws=["irs"]),
            prom("a2", "AD", "parcial", mens=False),
            prom("a3", "AD", "quebrada"),
            prom("a4", "AD", "nao_avaliavel"),
            prom("x1", "XX", "", avanca=["3"], natureza="capital", kws=["habitação"]),
        ]
        out = calcular(CFG, ps, INIS, PARTIDOS)
        self.R = {r["programa"]: r for r in out["resumo"]}
        self.P = {p["id"]: p for p in out["promessas"]}

    def test_execucao(self):
        ad = self.R["AD"]
        self.assertEqual(ad["n_avaliadas"], 3)              # nao_avaliavel não conta
        self.assertEqual(ad["taxa_execucao"], 50.0)         # (1 + 0.5) / 3
        self.assertIsNone(self.R["XX"]["taxa_execucao"])    # nada avaliado
        self.assertEqual(self.R["XX"]["estados"]["por_avaliar"], 1)

    def test_qualidade(self):
        self.assertEqual(self.R["AD"]["pct_mensuraveis"], 75.0)
        self.assertEqual(self.R["AD"]["pct_com_custo"], 25.0)
        self.assertEqual(self.R["XX"]["natureza"]["capital"], 1)

    def test_coerencia(self):
        c = self.R["AD"]["coerencia"]
        # ini 1 avança: PSD e CDS a favor -> 2 coerentes; ini 2 contraria: PSD contra (coerente), CDS abstém
        self.assertEqual(c, {"coerente": 3, "incoerente": 0, "abstencao": 1})
        self.assertEqual(self.R["AD"]["pct_coerencia"], 100.0)

    def test_autoria_governo(self):
        # iniciativa do Governo conta como própria para o programa de governo
        self.assertEqual(self.R["AD"]["pct_com_iniciativa_propria"], 25.0)
        self.assertEqual(self.R["XX"]["pct_com_iniciativa_propria"], 100.0)

    def test_sugestoes_excluem_ligadas(self):
        self.assertNotIn("1", self.P["a1"]["sugestoes"])
        self.assertNotIn("2", self.P["a1"]["sugestoes"])
        self.assertEqual(self.P["x1"]["sugestoes"], [])     # a única correspondência já está ligada

    def test_votacao_decisiva(self):
        self.assertEqual(votacao_decisiva(INIS[0])["fase"], "Votação final global")
        self.assertEqual(votacao_decisiva(ini("9", "t", [], [], [], fase="Requerimento"))["fase"], "Votação na generalidade")

    def test_por_tema(self):
        out = calcular(CFG, [prom("a1", "AD", "", kws=[]) | {"tema": "Saúde"},
                             prom("x1", "XX", "") | {"tema": "Saúde"}], INIS, PARTIDOS, ["Saúde", "Habitação"])
        t = {r["tema"]: r for r in out["por_tema"]}
        self.assertEqual(t["Saúde"]["contagens"], {"AD": 1, "XX": 1})
        self.assertEqual(t["Habitação"]["total"], 0)

    def test_so_partidos_com_assento(self):
        self.assertNotIn("ZZ", self.R)

    def test_lugares_coligacao(self):
        self.assertEqual(self.R["AD"]["lugares"], 12)


if __name__ == "__main__":
    unittest.main()
