#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Análise dimensional do desemprego registado IEFP (out/2015, microdados por concelho)."""
import json, collections, csv, os

OUT="saida"; os.makedirs(OUT,exist_ok=True)
EDU_ORD=["< 1º Ciclo EB","1º Ciclo EB","2º Ciclo EB","3º Ciclo EB","Secundário","Superior"]
AGE_ORD=["< 25 Anos","25 - 34 Anos","35 - 54 Anos","55 Anos e +"]

def is_stock(r): return r["ctipomovimento"] in ("01","1")
def is_desemp(r): return r["ccategoria"] in ("1","2")

d=json.load(open("iefp_201510.json",encoding="utf-8"))["d"]
recs=[r for r in d if is_stock(r) and is_desemp(r)]
TOT=sum(int(r["contagem"]) for r in recs)
print("Total desemprego registado (out/2015):", f"{TOT:,}")

def breakdown(key, order=None):
    c=collections.Counter()
    for r in recs: c[r[key]]+=int(r["contagem"])
    items=[(k,c[k]) for k in (order or sorted(c,key=lambda x:-c[x]))]
    return [{"cat":k,"n":v,"pct":round(100*v/TOT,1)} for k,v in items]

res={"mes":"2015-10","total":TOT,
 "escolaridade":breakdown("dhabilitacao",EDU_ORD),
 "idade":breakdown("grupoetario",AGE_ORD),
 "sexo":breakdown("sexo"),
 "duracao":breakdown("tempoinscricao",["< 12 Meses",">= 12 Meses"]),
 "categoria":breakdown("dcategoria")}

# cruzamento escolaridade x duração (% longa duração por escolaridade)
def cross_long(key, order):
    tot=collections.Counter(); lon=collections.Counter()
    for r in recs:
        c=int(r["contagem"]); tot[r[key]]+=c
        if r["tempoinscricao"]==">= 12 Meses": lon[r[key]]+=c
    return [{"cat":k,"n":tot[k],"longa":lon[k],"pct_longa":round(100*lon[k]/tot[k],1) if tot[k] else 0} for k in order]
res["longa_por_escolaridade"]=cross_long("dhabilitacao",EDU_ORD)
res["longa_por_idade"]=cross_long("grupoetario",AGE_ORD)

# idade x categoria (1º emprego concentra-se nos jovens?)
def cross_primeiro(key,order):
    tot=collections.Counter(); pri=collections.Counter()
    for r in recs:
        c=int(r["contagem"]); tot[r[key]]+=c
        if r["ccategoria"]=="1": pri[r[key]]+=c
    return [{"cat":k,"n":tot[k],"primeiro":pri[k],"pct_primeiro":round(100*pri[k]/tot[k],1) if tot[k] else 0} for k in order]
res["primeiro_por_idade"]=cross_primeiro("grupoetario",AGE_ORD)

# geografia: por região e top concelhos
reg=collections.Counter(); regl=collections.Counter()
conc=collections.defaultdict(lambda:{"n":0,"l":0,"reg":""})
for r in recs:
    c=int(r["contagem"]); reg[r["ddr"]]+=c
    if r["tempoinscricao"]==">= 12 Meses": regl[r["ddr"]]+=c
    s=conc[r["dconcelho"]]; s["n"]+=c; s["reg"]=r["ddr"]
    if r["tempoinscricao"]==">= 12 Meses": s["l"]+=c
res["regiao"]=[{"cat":k,"n":reg[k],"pct":round(100*reg[k]/TOT,1),"pct_longa":round(100*regl[k]/reg[k],1)} for k in sorted(reg,key=lambda x:-reg[x])]
conc_rows=[{"concelho":k,"regiao":v["reg"],"n":v["n"],"pct_longa":round(100*v["l"]/v["n"],1) if v["n"] else 0} for k,v in conc.items()]
res["top_concelhos"]=sorted(conc_rows,key=lambda x:-x["n"])[:15]
# concelhos com maior % longa duração (com dimensão mínima)
res["top_longa_concelhos"]=sorted([c for c in conc_rows if c["n"]>=1000],key=lambda x:-x["pct_longa"])[:15]

# tendência (do trend.jsonl) + 201402 normalizado já será adicionado fora
trend=[]
for line in open("trend.jsonl",encoding="utf-8"):
    o=json.loads(line)
    if o["total"]>0: trend.append(o)
trend.sort(key=lambda x:x["mes"])
res["trend"]=[{"mes":o["mes"][:4]+"-"+o["mes"][4:],"total":o["total"],
              "pct_longa":round(100*o["longa"]/o["total"],1),
              "pct_superior":round(100*o["superior"]/o["total"],1)} for o in trend]

json.dump(res,open(f"{OUT}/iefp_data.json","w",encoding="utf-8"),ensure_ascii=False)

print("\n== Escolaridade ==")
for x in res["escolaridade"]: print(f"  {x['cat']:14s} {x['n']:>8,} {x['pct']:>5}%")
print("\n== % longa duração por escolaridade ==")
for x in res["longa_por_escolaridade"]: print(f"  {x['cat']:14s} longa {x['pct_longa']:>5}%")
print("\n== Idade ==")
for x in res["idade"]: print(f"  {x['cat']:14s} {x['n']:>8,} {x['pct']:>5}%  (1º emprego {next(p['pct_primeiro'] for p in res['primeiro_por_idade'] if p['cat']==x['cat'])}%)")
print("\n== Duração / Categoria / Sexo ==")
for x in res["duracao"]: print(f"  {x['cat']:14s} {x['n']:>8,} {x['pct']:>5}%")
for x in res["categoria"]: print(f"  {x['cat']:28s} {x['n']:>8,} {x['pct']:>5}%")
for x in res["sexo"]: print(f"  sexo {x['cat']} {x['n']:>8,} {x['pct']:>5}%")
print("\n== Regiões ==")
for x in res["regiao"]: print(f"  {x['cat']:12s} {x['n']:>8,} {x['pct']:>5}%  longa {x['pct_longa']}%")
print("\nVERIF reconciliação escolaridade:", sum(x['n'] for x in res['escolaridade']), "==", TOT)
print("Tendência:", [(o['mes'],o['total']) for o in res['trend']])
