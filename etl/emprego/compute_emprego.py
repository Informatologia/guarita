#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Calcula a contabilidade do mercado de trabalho (nacional, 2014-2024) e o
detalhe dos nem-nem (NEET). Lê eurostat_nacional.json; busca o corte do NEET."""
import urllib.request, json
BASE="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
YEARS=[str(y) for y in range(2014,2025)]
R=json.load(open("eurostat_nacional.json",encoding="utf-8"))

def get(ds,**f):
    parts=[f"{k}={v}" for k,v in f.items()]+[f"time={y}" for y in YEARS]
    req=urllib.request.Request(BASE+ds+"?"+"&".join(parts),headers={"User-Agent":"d/0.1"})
    return json.load(urllib.request.urlopen(req,timeout=45))
def series(d):
    i2y={v:k for k,v in d["dimension"]["time"]["category"]["index"].items()}
    return {i2y[int(k)]:v for k,v in d["value"].items()}

# NEET 15-29 dividido: desempregados (procuram) vs inativos (desligados)
R["neet_une_15_29"]=series(get("edat_lfse_20",geo="PT",sex="T",age="Y15-29",
    training="NO_FE_NO_NFE",wstatus="UNE",unit="PC"))
R["neet_inac_15_29"]=series(get("edat_lfse_20",geo="PT",sex="T",age="Y15-29",
    training="NO_FE_NO_NFE",wstatus="INAC",unit="PC"))

rows=[]
for y in YEARS:
    pt=R["pop_total"][y]; p64=R["pop_15_64"][y]; p29=R["pop_15_29"][y]; p014=R["pop_0_14"][y]; p65=R["pop_65"][y]
    ac=R["ativos_15_64"][y]*1000; em=R["empregados_15_64"][y]*1000
    de=ac-em                      # desempregados ILO (pessoas)
    ina=p64-ac                    # inativos 15-64 (pessoas)
    nao_trab=de+ina               # não trabalham (15-64)
    neet_r=R["neet_rate_15_29"][y]
    neet_abs=p29*neet_r/100
    neet_inac_abs=p29*R["neet_inac_15_29"][y]/100
    neet_une_abs=p29*R["neet_une_15_29"][y]/100
    rows.append({"ano":int(y),"pop_total":pt,"pop_0_14":p014,"pop_15_64":p64,"pop_65":p65,"pop_15_29":p29,
        "empregados":round(em),"desempregados_ilo":round(de),"inativos_15_64":round(ina),
        "nao_trabalham_15_64":round(nao_trab),
        "taxa_emprego_15_64":round(em/p64*100,1),
        "taxa_inatividade_15_64":round(ina/p64*100,1),
        "neet_rate_15_29":round(neet_r,1),"neet_abs_15_29":round(neet_abs),
        "neet_desligados_15_29":round(neet_inac_abs),"neet_procuram_15_29":round(neet_une_abs)})

import csv
with open("saida_emprego.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump({"gerado":__import__("datetime").date.today().isoformat(),
           "fonte":"Eurostat (LFS + demografia), PT, 2014-2024","serie":rows},
          open("emprego_nacional_processed.json","w",encoding="utf-8"),ensure_ascii=False)

print(f"{'ano':>4} {'pop_tot':>9} {'15-64':>9} {'empreg':>8} {'desemp':>7} {'inativ':>8} {'ñ_trab':>8} {'t_emp%':>6} {'NEET%':>5} {'NEETabs':>7}")
for r in rows:
    print(f"{r['ano']:>4} {r['pop_total']:>9} {r['pop_15_64']:>9} {r['empregados']:>8} {r['desempregados_ilo']:>7} "
          f"{r['inativos_15_64']:>8} {r['nao_trabalham_15_64']:>8} {r['taxa_emprego_15_64']:>6} {r['neet_rate_15_29']:>5} {r['neet_abs_15_29']:>7}")
r=rows[-1]
print(f"\n2024: dos {r['neet_abs_15_29']:,} nem-nem (15-29) -> {r['neet_desligados_15_29']:,} desligados (não procuram) e {r['neet_procuram_15_29']:,} à procura")
print("Reconciliação 15-64 (2024):", r['empregados']+r['desempregados_ilo']+r['inativos_15_64'], "vs pop", r['pop_15_64'])
