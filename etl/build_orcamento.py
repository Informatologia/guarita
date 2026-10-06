"""Gera app/orcamento.html — "Três perguntas ao Orçamento" — só com dados oficiais.

Entradas:
  data/processed/orcamento_eurostat.json   séries oficiais (etl/orcamento/fetch_eurostat_gov.py)
  data/manual/orcamento_fontes.json        leituras de enquadramento e documentos oficiais pendentes

Nenhum número vem de artigos de opinião. As perguntas usam definições das contas nacionais
(SEC 2010), sem limiares próprios: investimento líquido = FBCF − consumo de capital fixo;
despesa corrente primária = despesa total − formação de capital − ativos não produzidos −
transferências de capital − juros. Escreve também data/processed/orcamento.json.

Uso: python3 etl/build_orcamento.py
"""
import datetime
import json
from pathlib import Path

base = Path(__file__).parent.parent
EU = json.loads((base / "data/processed/orcamento_eurostat.json").read_text(encoding="utf-8"))
FONTES = json.loads((base / "data/manual/orcamento_fontes.json").read_text(encoding="utf-8"))


def pt(v, d=1):
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def serie(nome):
    return {int(a): v for a, v in EU.get(nome, {}).items()}


fbcf, ccf, liq = serie("fbcf_pct_pib"), serie("ccf_pct_pib"), serie("inv_liquido_pct_pib")
dcp, pibc = serie("desp_corr_prim_cresc_pct"), serie("pib_cresc_pct")
divida, afin, pfin, afix = (serie("divida_pct_pib"), serie("ativos_financeiros_pct_pib"),
                            serie("passivos_financeiros_pct_pib"), serie("ativos_fixos_pct_pib"))
FONTE = "Eurostat"
fontes_eu = EU.get("_fontes", {})


def ds(*nomes):
    return ", ".join(sorted({fontes_eu[n]["dataset"] for n in nomes if n in fontes_eu}))


perguntas = []

# 1. O investimento público cobre a depreciação do capital público?
if liq:
    a = max(liq)
    neg = [y for y in sorted(liq) if y >= 2010 and liq[y] < 0]
    perguntas.append({
        "id": "capital",
        "pergunta": "O investimento público cobre a depreciação do capital público?",
        "estado": "cumpre" if liq[a] >= 0 else "nao_cumpre",
        "resposta": "Sim" if liq[a] >= 0 else "Não",
        "ano": a,
        "numero": f"{pt(fbcf[a], 2)}% vs {pt(ccf[a], 2)}%",
        "numero_legenda": f"do PIB em {a}: investimento (FBCF) vs. depreciação (consumo de capital fixo)",
        "frase": (f"Investimento líquido de {pt(liq[a], 2)} p.p. do PIB em {a}. Entre 2010 e {a}, o investimento "
                  f"ficou abaixo da depreciação em {len(neg)} anos ({neg[0]}–{neg[-1]}): nesses anos o capital "
                  f"público líquido diminuiu." if neg else f"Investimento líquido de {pt(liq[a], 2)} p.p. do PIB em {a}."),
        "fonte": f"{FONTE} {ds('fbcf_meur', 'ccf_meur', 'pib_meur')} (S13: P51G, P51C; B1GQ)",
    })

# 2. A despesa corrente primária cresce mais ou menos do que o PIB nominal?
comuns = sorted(set(dcp) & set(pibc))
if comuns:
    a = comuns[-1]
    ult = [y for y in comuns if y >= a - 9]
    n_mais = sum(1 for y in ult if dcp[y] > pibc[y])
    mais = dcp[a] > pibc[a]
    perguntas.append({
        "id": "corrente",
        "pergunta": "A despesa corrente primária cresce mais ou menos do que a economia?",
        "estado": "nao_cumpre" if mais else "cumpre",
        "resposta": "Mais" if mais else "Menos",
        "ano": a,
        "numero": f"{'+' if dcp[a] >= 0 else ''}{pt(dcp[a])}% vs {'+' if pibc[a] >= 0 else ''}{pt(pibc[a])}%",
        "numero_legenda": f"crescimento nominal em {a}: despesa corrente primária vs. PIB",
        "frase": (f"Nos {len(ult)} anos de {ult[0]} a {a}, a despesa corrente primária cresceu mais do que o PIB "
                  f"nominal em {n_mais}. No ano anterior ({comuns[-2]}): {pt(dcp[comuns[-2]])}% vs {pt(pibc[comuns[-2]])}%."),
        "fonte": f"{FONTE} {ds('despesa_total_meur', 'pib_meur')} (S13: TE, P5, NP, D9, D41; B1GQ)",
    })

# 3. Quanto vale o Estado e quanto deve?
if divida:
    a_d = max(divida)
    comum = sorted(set(afix) & set(afin) & set(pfin))
    conhecido = [f"Dívida bruta (Maastricht): {pt(divida[a_d])}% do PIB ({a_d})"]
    if afin:
        a_f = max(afin)
        conhecido.append(f"Ativos financeiros: {pt(afin[a_f])}% do PIB; passivos financeiros: {pt(pfin[a_f])}% do PIB ({a_f})")
    if afix:
        a_x = max(afix)
        conhecido.append(f"Ativos fixos líquidos (edifícios, estradas, equipamento, software…): {pt(afix[a_x])}% do PIB ({a_x})")
    frase = "Não há um balanço completo publicado: os terrenos e outros ativos não produzidos das administrações públicas não constam das estatísticas."
    numero, legenda = "—", "sem balanço completo"
    if comum:
        a_c = comum[-1]
        pl = afix[a_c] + afin[a_c] - pfin[a_c]
        numero = f"{'+' if pl >= 0 else ''}{pt(pl)}% do PIB"
        legenda = f"património líquido parcial em {a_c}: ativos fixos + ativos financeiros − passivos financeiros"
        frase += (f" Com o que é publicado, o património líquido parcial era {pt(pl)}% do PIB em {a_c}. "
                  f"Exclui terrenos e não inclui responsabilidades futuras com pensões.")
    perguntas.append({
        "id": "balanco", "pergunta": "Quanto vale o Estado e quanto deve?",
        "estado": "parcial", "resposta": "Em parte", "ano": a_d,
        "numero": numero, "numero_legenda": legenda, "frase": frase, "conhecido": conhecido,
        "fonte": f"{FONTE} {ds('divida_pct_pib', 'ativos_financeiros_pct_pib', 'ativos_fixos_meur')} (S13; consolidado)",
    })

anos = sorted(set(fbcf) & set(ccf))
D = {
    "build": datetime.date.today().isoformat(),
    "perguntas": perguntas,
    "serie_capital": {"anos": anos, "investimento": [fbcf[a] for a in anos], "depreciacao": [ccf[a] for a in anos]},
    "serie_corrente": {"anos": comuns, "despesa": [dcp[a] for a in comuns], "pib": [pibc[a] for a in comuns]},
    "balanco": {"anos": sorted(set(divida) | set(afix)),
                "divida": divida, "ativos_fixos": afix, "ativos_financeiros": afin, "passivos_financeiros": pfin},
    "fontes_eurostat": fontes_eu,
    "fontes": FONTES,
}
(base / "data/processed/orcamento.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
tpl = (base / "app/template_orcamento.html").read_text(encoding="utf-8")
out = tpl.replace("__DATA__", json.dumps(D, ensure_ascii=False)).replace("__BUILD_DATE__", D["build"])
dest = base / "app/orcamento.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB)")
for p in perguntas:
    print(f"  {p['pergunta']}  →  {p['resposta']}  ({p['numero']})")
