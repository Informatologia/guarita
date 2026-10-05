"""Gera app/orcamento.html — "Três perguntas ao Orçamento" — a partir de:

  data/manual/orcamento_referencias.json   valores citados, com fonte e estado de verificação
  data/processed/orcamento_eurostat.json   séries oficiais (opcional; etl/orcamento/fetch_eurostat_gov.py)

As séries do Eurostat, quando existem, têm prioridade sobre as referências.
Escreve também data/processed/orcamento.json (o que a página mostra).

Uso: python3 etl/build_orcamento.py
"""
import datetime
import json
from pathlib import Path

base = Path(__file__).parent.parent
REF = json.loads((base / "data" / "manual" / "orcamento_referencias.json").read_text(encoding="utf-8"))
eu_file = base / "data" / "processed" / "orcamento_eurostat.json"
EU = json.loads(eu_file.read_text(encoding="utf-8")) if eu_file.exists() else {}

FOLGA = 0.25  # p.p. do PIB: abaixo disto, "à justa"


def ultimo(s):
    """(ano, valor) mais recente de uma série {ano: valor}."""
    if not s:
        return None, None
    a = max(s)
    return a, s[a]


def pt(v, d=1):
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


# ---------- Pergunta 1: o investimento repõe o capital? ----------
inv = {p["ano"]: p for p in REF["investimento_pct_pib"]["pontos"]}
man = {p["ano"]: p for p in REF["manutencao_pct_pib"]["pontos"]}
i27, m27 = inv[2027]["valor"], man[2027]["valor"]
liq27 = round(i27 - m27, 2)
estado1 = "a_justa" if abs(liq27) <= FOLGA else ("cumpre" if liq27 > 0 else "nao_cumpre")
p1 = {
    "id": "capital",
    "pergunta": "O investimento de 2027 chega para repor o que se deprecia?",
    "estado": estado1,
    "resposta": {"a_justa": "À justa", "cumpre": "Sim", "nao_cumpre": "Não"}[estado1],
    "numero": f"{pt(i27)}% vs {pt(m27)}%",
    "numero_legenda": "do PIB: investimento previsto vs. necessário para manter o capital",
    "frase": (f"Em 2027 o investimento público cai de {pt(inv[2026]['valor'])}% para {pt(i27)}% do PIB com o fim do PRR — "
              f"exatamente o mínimo para não voltar a perder capital. Entre 2013 e 2024 o capital público real caiu "
              f"{pt(abs(REF['capital_publico']['variacao_real_2013_2024_pct']))}%."),
    "fonte": "Previsão do Governo para 2027; depreciação: Faria e Castro (2026)",
    "verificado": False,
}
a, liq = ultimo(EU.get("inv_liquido_pct_pib"))
if a:
    neg = sorted(y for y, v in EU["inv_liquido_pct_pib"].items() if v < 0 and y >= "2010")
    p1["observado"] = {
        "ano": a, "inv_liquido_pct_pib": liq,
        "fbcf_pct_pib": EU["fbcf_pct_pib"][a], "ccf_pct_pib": EU["ccf_pct_pib"][a],
        "anos_negativos_desde_2010": neg,
        "frase": (f"Último ano oficial ({a}): investimento {pt(EU['fbcf_pct_pib'][a],2)}% vs depreciação "
                  f"{pt(EU['ccf_pct_pib'][a],2)}% do PIB → investimento líquido {pt(liq,2)} p.p. "
                  f"Desde 2010, {len(neg)} anos com investimento líquido negativo (capital a encolher)."),
        "fonte": "Eurostat nasa_10_nf_tr (S13: P51G, P51C) e nama_10_gdp",
        "verificado": True,
    }

# ---------- Pergunta 2: a despesa corrente cresce menos do que a economia? ----------
dcp = EU.get("desp_corr_prim_cresc_pct", {})
pibc = EU.get("pib_cresc_pct", {})
comuns = sorted(set(dcp) & set(pibc))
if comuns:
    a = comuns[-1]
    mais = dcp[a] > pibc[a]
    ult10 = comuns[-10:]
    n_mais = sum(1 for y in ult10 if dcp[y] > pibc[y])
    p2 = {
        "id": "corrente",
        "pergunta": "A despesa corrente cresce mais ou menos do que a economia?",
        "estado": "nao_cumpre" if mais else "cumpre",
        "resposta": "Mais" if mais else "Menos",
        "numero": f"{pt(dcp[a])}% vs {pt(pibc[a])}%",
        "numero_legenda": f"crescimento em {a}: despesa corrente primária vs. PIB nominal",
        "frase": (f"Nos últimos {len(ult10)} anos com dados, a despesa corrente primária cresceu mais do que o PIB "
                  f"nominal em {n_mais}. A regra proposta: crescer sempre menos do que a economia."),
        "fonte": "Eurostat gov_10a_main (TE − P5 − NP − D9 − D41) e nama_10_gdp",
        "verificado": True,
    }
else:
    r = REF["despesa_corrente_primaria"]["pontos"][-1]
    p2 = {
        "id": "corrente",
        "pergunta": "A despesa corrente cresce mais ou menos do que a economia?",
        "estado": "por_apurar",
        "resposta": "Por apurar",
        "numero": f"+{pt(r['crescimento_pct'])}%",
        "numero_legenda": f"crescimento da despesa corrente primária em {r['ano']}",
        "frase": (f"Em {r['ano']} a despesa corrente primária cresceu {pt(r['crescimento_pct'])}%; {r['nota']}. "
                  "Falta a série oficial do PIB nominal para a comparação (correr etl/orcamento/fetch_eurostat_gov.py)."),
        "fonte": REF["despesa_corrente_primaria"]["fonte"],
        "verificado": False,
    }

# ---------- Pergunta 3: quanto vale o Estado e quanto deve? ----------
B = REF["balanco_estado"]
a_d, div = ultimo(EU.get("divida_pct_pib"))
div_txt = (f"Dívida bruta {pt(div)}% do PIB ({a_d}, Eurostat)" if a_d
           else f"Dívida bruta {pt(REF['divida']['pct_pib'])}% do PIB ({REF['divida']['data']}, Banco de Portugal)")
a_f, atv = ultimo(EU.get("ativos_financeiros_pct_pib"))
p3 = {
    "id": "balanco",
    "pergunta": "Quanto vale o Estado e quanto deve?",
    "estado": "nao_sabemos",
    "resposta": "Não sabemos",
    "numero": "—",
    "numero_legenda": "não existe balanço do Estado com ativos valorizados e depreciados",
    "frase": (f"A lei exige-o desde {B['ano_lei']}; a aplicação plena foi adiada para o {B['aplicacao_plena_prevista']}. "
              f"A última estimativa ({B['ultima_estimativa']['entidade']}, {B['ultima_estimativa']['ano']}) deu um património "
              f"líquido de {B['ultima_estimativa']['patrimonio_liquido_pct_pib']}% do PIB."),
    "conhecido": [div_txt] + ([f"Ativos financeiros {pt(atv)}% do PIB ({a_f}, Eurostat)"] if a_f else [])
                 + ["Ativos físicos (estradas, escolas, hospitais): não publicados"],
    "fonte": B["lei"] + " · " + B["reservas_tc"],
    "verificado": False,
}

# ---------- Série de capital (para o gráfico) ----------
if EU.get("fbcf_pct_pib") and EU.get("ccf_pct_pib"):
    anos = sorted(set(EU["fbcf_pct_pib"]) & set(EU["ccf_pct_pib"]))
    serie = {"origem": "eurostat", "anos": [int(y) for y in anos],
             "investimento": [EU["fbcf_pct_pib"][y] for y in anos],
             "depreciacao": [EU["ccf_pct_pib"][y] for y in anos]}
else:
    serie = {"origem": "referencias", "anos": [],
             "pontos_inv": REF["investimento_pct_pib"]["pontos"],
             "pontos_dep": REF["manutencao_pct_pib"]["pontos"]}

D = {
    "build": datetime.date.today().isoformat(),
    "eurostat": bool(EU) and not all(k.startswith("_") for k in EU),
    "falhas": EU.get("_falhas", []),
    "perguntas": [p1, p2, p3],
    "serie_capital": serie,
    "ref": REF,
}

payload = json.dumps(D, ensure_ascii=False)
(base / "data" / "processed" / "orcamento.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
tpl = (base / "app" / "template_orcamento.html").read_text(encoding="utf-8")
out = tpl.replace("__DATA__", payload).replace("__BUILD_DATE__", D["build"])
dest = base / "app" / "orcamento.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB) · Eurostat: {'sim' if D['eurostat'] else 'não (referências citadas)'}")
for p in D["perguntas"]:
    print(f"  {p['pergunta']}  →  {p['resposta']}  ({p['numero']})")
