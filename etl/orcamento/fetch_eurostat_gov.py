#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recolhe do Eurostat as séries das administrações públicas (S13) de Portugal
necessárias às "três perguntas" da página de orçamento.

  1. O investimento repõe o capital?   P51G (FBCF) vs P51C (consumo de capital fixo), gov_10a_main
  2. O Estado cresce menos que o país? despesa corrente primária vs PIB nominal
  3. Quanto vale e quanto deve?        dívida bruta (Maastricht) e ativos/passivos financeiros

Saída: data/processed/orcamento_eurostat.json (+ tabela de verificação no ecrã).
Cada série é pedida em separado; se uma falhar, fica registada em "_falhas" e as
restantes continuam (a página usa então os valores de referência para essa pergunta).

Uso: python3 etl/orcamento/fetch_eurostat_gov.py
"""
import json
import urllib.request
from pathlib import Path

BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
SINCE = 1995
OUT = Path(__file__).resolve().parent.parent.parent / "data" / "processed" / "orcamento_eurostat.json"


def get(ds, **filters):
    parts = [f"{k}={v}" for k, v in filters.items()] + [f"sinceTimePeriod={SINCE}"]
    u = BASE + ds + "?" + "&".join(parts)
    req = urllib.request.Request(u, headers={"User-Agent": "guarita/0.1"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def series(d):
    """Pedidos com todas as dimensões fixas excepto o tempo -> {ano: valor}."""
    i2y = {v: k for k, v in d["dimension"]["time"]["category"]["index"].items()}
    return {i2y[int(k)]: v for k, v in d["value"].items()}


R, FALHAS = {}, []


def tenta(nome, alternativas):
    """Experimenta (dataset, filtros) por ordem até um devolver valores."""
    for ds, filt in alternativas:
        try:
            s = series(get(ds, **filt))
            if s:
                R[nome] = s
                R.setdefault("_fontes", {})[nome] = {"dataset": ds, **filt}
                return s
        except Exception as e:  # noqa: BLE001 — registar e seguir
            FALHAS.append(f"{nome}: {ds} {filt} -> {e}")
    FALHAS.append(f"{nome}: sem dados")
    return None


PT = dict(geo="PT")
# PIB nominal
tenta("pib_meur", [("nama_10_gdp", dict(**PT, unit="CP_MEUR", na_item="B1GQ"))])
# FBCF e consumo de capital fixo das administrações públicas
for item, nome in [("P51G", "fbcf_meur"), ("P51C", "ccf_meur")]:
    tenta(nome, [("gov_10a_main", dict(**PT, unit="MIO_EUR", sector="S13", na_item=item))]
          + [("nasa_10_nf_tr", dict(**PT, unit="CP_MEUR", sector="S13", direct=d, na_item=item))
             for d in ("PAID", "RECV")])
# Componentes da despesa (gov_10a_main, M€)
for item, nome in [("TE", "despesa_total_meur"), ("P5", "formacao_capital_meur"),
                   ("NP", "ativos_nao_produzidos_meur"), ("D9PAY", "transf_capital_meur"),
                   ("D41PAY", "juros_meur")]:
    tenta(nome, [("gov_10a_main", dict(**PT, unit="MIO_EUR", sector="S13", na_item=item))])
# Dívida bruta (Maastricht), % PIB
tenta("divida_pct_pib", [("gov_10dd_edpt1", dict(**PT, unit="PC_GDP", sector="S13", na_item="GD"))])
# Balanço financeiro consolidado das AP, % PIB
for fp, nome in [("ASS", "ativos_financeiros_pct_pib"), ("LIAB", "passivos_financeiros_pct_pib")]:
    tenta(nome, [("nasa_10_f_bs", dict(**PT, unit="PC_GDP", sector="S13", co_nco="CO", finpos=fp, na_item="F"))])

# Stock líquido de ativos fixos das AP (preços correntes, M€); terrenos não publicados para PT
tenta("ativos_fixos_meur", [("nama_10_nfa_bs", dict(**PT, unit="CP_MEUR", sector="S13", asset10="N11N"))])

# Derivados
anos = sorted(R.get("pib_meur", {}))
pib = R.get("pib_meur", {})


def pct(nome):
    s = R.get(nome, {})
    return {a: round(100 * s[a] / pib[a], 2) for a in anos if a in s and pib.get(a)}


R["fbcf_pct_pib"] = pct("fbcf_meur")
R["ativos_fixos_pct_pib"] = pct("ativos_fixos_meur")
R["ccf_pct_pib"] = pct("ccf_meur")
R["inv_liquido_pct_pib"] = {a: round(R["fbcf_pct_pib"][a] - R["ccf_pct_pib"][a], 2)
                            for a in R["fbcf_pct_pib"] if a in R["ccf_pct_pib"]}

# Despesa corrente primária = TE - (P5 + NP + D9) - D41
comp = ["despesa_total_meur", "formacao_capital_meur", "ativos_nao_produzidos_meur",
        "transf_capital_meur", "juros_meur"]
if all(c in R for c in comp):
    dcp = {}
    for a in anos:
        v = [R[c].get(a) for c in comp]
        if None not in v:
            dcp[a] = round(v[0] - v[1] - v[2] - v[3] - v[4], 1)
    R["desp_corr_prim_meur"] = dcp

    def cresc(s):
        ks = sorted(s)
        return {b: round(100 * (s[b] / s[a] - 1), 2) for a, b in zip(ks, ks[1:]) if s[a]}
    R["desp_corr_prim_cresc_pct"] = cresc(dcp)
    R["pib_cresc_pct"] = cresc(pib)

# só interessam as séries que ficaram mesmo sem dados
FALHAS = [f for f in FALHAS if f.split(":")[0] not in R]
R["_falhas"] = FALHAS
OUT.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")

print(f"OK: {OUT}")
print(f"\n{'ano':>4} {'FBCF%':>6} {'CCF%':>6} {'liq%':>6} {'DCP%Δ':>6} {'PIB%Δ':>6} {'dívida%':>8}")
for a in anos[-16:]:
    def f(n):
        v = R.get(n, {}).get(a)
        return f"{v:.2f}" if v is not None else "-"
    print(f"{a:>4} {f('fbcf_pct_pib'):>6} {f('ccf_pct_pib'):>6} {f('inv_liquido_pct_pib'):>6} "
          f"{f('desp_corr_prim_cresc_pct'):>6} {f('pib_cresc_pct'):>6} {f('divida_pct_pib'):>8}")
if FALHAS:
    print("\nFalhas:\n  " + "\n  ".join(FALHAS))
