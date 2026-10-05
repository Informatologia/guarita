#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Métricas de execução dos programas eleitorais (XVII Legislatura).

Entradas:
  data/manual/programas_l17.json        programas (coligações -> siglas, quem é governo)
  data/manual/promessas_l17.csv         registo de promessas, revisto por humanos
  data/processed/iniciativas_l17.json   iniciativas e votações da AR (camada 1)
  data/processed/partidos_l17.json      grupos parlamentares

Saída:
  data/processed/programas_l17.json

Só as ligações promessa→iniciativa confirmadas no CSV contam para as métricas.
As correspondências por palavras-chave são apenas sugestões para revisão.

Uso: python3 etl/programas/compute_programas.py
"""
import csv
import datetime
import json
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent.parent

ESTADOS = ["cumprida", "parcial", "em_curso", "nao_iniciada", "quebrada", "nao_avaliavel"]
AVALIAVEIS = {"cumprida", "parcial", "em_curso", "nao_iniciada", "quebrada"}
NATUREZAS = ["capital", "corrente", "receita", "regulatoria", "indefinida"]
FASES_PREF = ["Votação final global", "Votação global", "Votação na generalidade", "Votação Deliberação"]


def lista(s):
    return [x.strip() for x in (s or "").split("|") if x.strip()]


def sem_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")


def ler_promessas(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter=";"))
    out = []
    for r in rows:
        if not (r.get("id") or "").strip():
            continue
        custo = (r.get("custo_meur") or "").strip().replace(",", ".")
        out.append({
            "id": r["id"].strip(),
            "programa": r["programa"].strip(),
            "tema": (r.get("tema") or "").strip(),
            "texto": (r.get("texto") or "").strip(),
            "fonte_pagina": (r.get("fonte_pagina") or "").strip(),
            "fonte_documento": (r.get("fonte_documento") or "").strip(),
            "tipo": (r.get("tipo") or "").strip(),
            "mensuravel": (r.get("mensuravel") or "").strip().lower() == "sim",
            "indicador": (r.get("indicador") or "").strip(),
            "meta": (r.get("meta") or "").strip(),
            "prazo": (r.get("prazo") or "").strip(),
            "custo_meur": float(custo) if custo else None,
            "natureza": (r.get("natureza") or "").strip() or "indefinida",
            "palavras_chave": lista(r.get("palavras_chave")),
            "iniciativas_avanca": lista(r.get("iniciativas_avanca")),
            "iniciativas_contraria": lista(r.get("iniciativas_contraria")),
            "estado": (r.get("estado") or "").strip(),
            "evidencia": (r.get("evidencia") or "").strip(),
            "revisto_por": (r.get("revisto_por") or "").strip(),
            "data_revisao": (r.get("data_revisao") or "").strip(),
        })
    return out


def votacao_decisiva(ini):
    """A votação que melhor representa a decisão: final global > global > generalidade > deliberação > última."""
    vs = ini.get("votacoes") or []
    for fase in FASES_PREF:
        cands = [v for v in vs if v.get("fase") == fase]
        if cands:
            return cands[-1]
    return vs[-1] if vs else None


def sentido(v, sigla):
    if not v:
        return None
    for k, nome in (("a_favor", "favor"), ("contra", "contra"), ("abstencao", "abstencao")):
        if sigla in v.get(k, []):
            return nome
    return None


def sugerir(promessa, iniciativas, n=5):
    """Iniciativas cujo título contém palavras-chave da promessa (sugestão, não conta para métricas)."""
    kws = [sem_acentos(k) for k in promessa["palavras_chave"]]
    if not kws:
        return []
    ligadas = set(promessa["iniciativas_avanca"]) | set(promessa["iniciativas_contraria"])
    res = []
    for ini in iniciativas:
        if ini["id"] in ligadas:
            continue
        t = sem_acentos(ini["titulo"])
        score = sum(1 for k in kws if k in t)
        if score:
            res.append((score, ini["id"]))
    res.sort(key=lambda x: (-x[0], x[1]))
    return [i for _, i in res[:n]]


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def calcular(cfg, promessas, iniciativas, partidos, temas=None):
    by_id = {i["id"]: i for i in iniciativas}
    autor_gov = cfg.get("autor_governo", "Governo")
    nomes_gp = {p["sigla"]: p for p in partidos}

    enriched = []
    for p in promessas:
        prog = cfg["programas"].get(p["programa"])
        siglas = prog["siglas"] if prog else []
        autores_validos = set(siglas) | ({autor_gov} if prog and prog.get("governo") else set())
        ligs = []
        for direcao, ids in (("avanca", p["iniciativas_avanca"]), ("contraria", p["iniciativas_contraria"])):
            for iid in ids:
                ini = by_id.get(iid)
                if not ini:
                    ligs.append({"id": iid, "direcao": direcao, "erro": "iniciativa não encontrada"})
                    continue
                v = votacao_decisiva(ini)
                votos = {s: sentido(v, s) for s in siglas}
                coer = {}
                for s, sv in votos.items():
                    if sv is None:
                        coer[s] = None
                    elif sv == "abstencao":
                        coer[s] = "abstencao"
                    else:
                        coer[s] = "coerente" if (sv == "favor") == (direcao == "avanca") else "incoerente"
                ligs.append({
                    "id": iid, "direcao": direcao, "titulo": ini["titulo"], "tipo": ini["tipo"], "nr": ini["nr"],
                    "link": ini.get("link"), "autores": ini["autores"],
                    "autoria_propria": bool(set(ini["autores"]) & autores_validos),
                    "votacao": {"fase": v["fase"], "data": v["data"], "resultado": v["resultado"]} if v else None,
                    "votos": votos, "coerencia": coer,
                })
        enriched.append({**p, "ligacoes": ligs, "sugestoes": sugerir(p, iniciativas)})

    resumo = []
    for chave, prog in cfg["programas"].items():
        if not any(nomes_gp.get(s, {}).get("lugares", 0) > 0 for s in prog["siglas"]):
            continue  # só partidos com assento parlamentar
        ps = [p for p in enriched if p["programa"] == chave]
        n = len(ps)
        estados = {e: sum(1 for p in ps if p["estado"] == e) for e in ESTADOS}
        estados["por_avaliar"] = sum(1 for p in ps if p["estado"] not in ESTADOS)
        n_aval = sum(estados[e] for e in AVALIAVEIS)
        coer = {"coerente": 0, "incoerente": 0, "abstencao": 0}
        for p in ps:
            for l in p["ligacoes"]:
                for c in (l.get("coerencia") or {}).values():
                    if c in coer:
                        coer[c] += 1
        com_iniciativa = sum(1 for p in ps if any(l.get("autoria_propria") and l["direcao"] == "avanca" for l in p["ligacoes"]))
        resumo.append({
            "programa": chave, "nome": prog["nome"], "siglas": prog["siglas"], "governo": prog.get("governo", False),
            "lugares": sum(nomes_gp.get(s, {}).get("lugares", 0) for s in prog["siglas"]),
            "url": prog.get("url"),
            "n_promessas": n,
            # qualidade do programa
            "pct_mensuraveis": pct(sum(1 for p in ps if p["mensuravel"]), n),
            "pct_com_custo": pct(sum(1 for p in ps if p["custo_meur"] is not None), n),
            "natureza": {k: sum(1 for p in ps if p["natureza"] == k) for k in NATUREZAS},
            # execução
            "estados": estados, "n_avaliadas": n_aval,
            "taxa_execucao": pct(estados["cumprida"] + 0.5 * estados["parcial"], n_aval),
            # esforço e coerência no Parlamento
            "pct_com_iniciativa_propria": pct(com_iniciativa, n),
            "coerencia": coer,
            "pct_coerencia": pct(coer["coerente"], coer["coerente"] + coer["incoerente"]),
        })

    resumo.sort(key=lambda r: (-r["lugares"], r["programa"]))

    # agregação por tema comum: quantas promessas cada programa tem em cada tema
    nomes_temas = temas or sorted({p["tema"] for p in enriched if p["tema"]})
    progs = [r["programa"] for r in resumo]
    por_tema = []
    for t in nomes_temas:
        cont = {k: sum(1 for p in enriched if p["tema"] == t and p["programa"] == k) for k in progs}
        por_tema.append({"tema": t, "contagens": cont, "total": sum(cont.values())})
    return {
        "build": datetime.date.today().isoformat(),
        "legislatura": cfg["legislatura"], "eleicao": cfg["eleicao"],
        "resumo": resumo, "promessas": enriched, "por_tema": por_tema,
        "iniciativas_ref": {i: {"titulo": by_id[i]["titulo"], "tipo": by_id[i]["tipo"], "nr": by_id[i]["nr"], "link": by_id[i].get("link")}
                            for p in enriched for i in p["sugestoes"]},
    }


def main():
    cfg = json.loads((BASE / "data/manual/programas_l17.json").read_text(encoding="utf-8"))
    promessas = ler_promessas(BASE / "data/manual/promessas_l17.csv")
    iniciativas = json.loads((BASE / "data/processed/iniciativas_l17.json").read_text(encoding="utf-8"))
    partidos = json.loads((BASE / "data/processed/partidos_l17.json").read_text(encoding="utf-8"))
    invalidos = [p["id"] for p in promessas if p["programa"] not in cfg["programas"]]
    if invalidos:
        raise SystemExit(f"Promessas com programa desconhecido: {invalidos}")
    temas = [t["nome"] for t in json.loads((BASE / "data/manual/temas_programas.json").read_text(encoding="utf-8"))["temas"]]
    fora = sorted({p["tema"] for p in promessas} - set(temas))
    if fora:
        raise SystemExit(f"Temas fora da taxonomia: {fora}")
    out = calcular(cfg, promessas, iniciativas, partidos, temas)
    dest = BASE / "data/processed/programas_l17.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK: {dest} · {len(promessas)} promessas")
    print(f"{'programa':<5} {'n':>4} {'mens%':>6} {'custo%':>6} {'exec%':>6} {'inic%':>6} {'coer%':>6}")
    f = lambda v: "-" if v is None else f"{v:.0f}"
    for r in out["resumo"]:
        print(f"{r['programa']:<5} {r['n_promessas']:>4} {f(r['pct_mensuraveis']):>6} {f(r['pct_com_custo']):>6} "
              f"{f(r['taxa_execucao']):>6} {f(r['pct_com_iniciativa_propria']):>6} {f(r['pct_coerencia']):>6}")


if __name__ == "__main__":
    main()
