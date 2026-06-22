#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recolhe séries nacionais (PT) do Eurostat para a contabilidade do mercado de trabalho.
Saída: eurostat_nacional.json + impressão de verificação."""
import urllib.request, json
BASE="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
YEARS=list(range(2014,2025))

def get(ds, **filters):
    parts=[f"{k}={v}" for k,v in filters.items()]
    parts+=[f"time={y}" for y in YEARS]
    u=BASE+ds+"?"+"&".join(parts)
    req=urllib.request.Request(u, headers={"User-Agent":"democracy/0.1"})
    return json.load(urllib.request.urlopen(req, timeout=45))

def series(d):
    """Assume todas as dims size 1 exceto time -> {ano:valor}."""
    tindex=d["dimension"]["time"]["category"]["index"]  # ano->pos
    i2y={v:k for k,v in tindex.items()}
    tpos=d["id"].index("time")
    # como só time varia, flat index == time index
    out={}
    for k,v in d["value"].items():
        out[i2y[int(k)]]=v
    return out

R={}
# 1) Ativos e empregados (milhares) 15-64
R["ativos_15_64"]=series(get("lfsi_emp_a",geo="PT",sex="T",age="Y15-64",unit="THS_PER",indic_em="ACT"))
R["empregados_15_64"]=series(get("lfsi_emp_a",geo="PT",sex="T",age="Y15-64",unit="THS_PER",indic_em="EMP_LFS"))
# jovens 15-29 (para nem-nem)
R["ativos_15_29"]=series(get("lfsi_emp_a",geo="PT",sex="T",age="Y15-29",unit="THS_PER",indic_em="ACT"))
R["empregados_15_29"]=series(get("lfsi_emp_a",geo="PT",sex="T",age="Y15-29",unit="THS_PER",indic_em="EMP_LFS"))

# 2) População por grupo etário (demo_pjangroup usa bandas de 5 anos -> agregar)
_cache={}
def band(a):
    if a not in _cache:
        _cache[a]=series(get("demo_pjangroup",geo="PT",sex="T",age=a,unit="NR"))
    return _cache[a]
def soma(bands):
    out={}
    for b in bands:
        for y,v in band(b).items():
            out[y]=out.get(y,0)+(v or 0)
    return out
B_0_14=["Y_LT5","Y5-9","Y10-14"]
B_15_64=["Y15-19","Y20-24","Y25-29","Y30-34","Y35-39","Y40-44","Y45-49","Y50-54","Y55-59","Y60-64"]
B_15_29=["Y15-19","Y20-24","Y25-29"]
R["pop_total"]=band("TOTAL")
R["pop_0_14"]=soma(B_0_14)
R["pop_15_64"]=soma(B_15_64)
R["pop_15_29"]=soma(B_15_29)
R["pop_65"]={y:(R["pop_total"][y]-R["pop_0_14"].get(y,0)-R["pop_15_64"].get(y,0)) for y in R["pop_total"]}

# 3) NEET rate 15-29 (tenta datasets alternativos)
neet=None
for ds,filt in [("lfsi_neet_a",dict(geo="PT",sex="T",age="Y15-29",unit="PC_POP")),
                ("edat_lfse_20",dict(geo="PT",sex="T",age="Y15-29",unit="PC",wstatus="POP",training="NEET"))]:
    try:
        neet=series(get(ds,**filt)); R["neet_rate_15_29"]=neet; R["_neet_src"]=ds; break
    except Exception as e:
        print("neet tentativa falhou:",ds,e)

json.dump(R, open("eurostat_nacional.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

print("\n=== VERIFICAÇÃO (milhares p/ trabalho; pessoas p/ população) ===")
print(f"{'ano':>4} {'pop_tot':>9} {'15-64':>9} {'ativ':>7} {'empr':>7} {'desemp':>7} {'inativ':>7} {'NEET%':>6}")
for y in map(str,YEARS):
    pt=R["pop_total"].get(y); p64=R["pop_15_64"].get(y)
    ac=R["ativos_15_64"].get(y); em=R["empregados_15_64"].get(y)
    de=(ac-em) if ac and em else None
    ina=(p64/1000-ac) if p64 and ac else None
    nt=R.get("neet_rate_15_29",{}).get(y)
    def f(x,d=0): return ("%.*f"%(d,x)) if x is not None else "-"
    print(f"{y:>4} {f(pt):>9} {f(p64):>9} {f(ac):>7} {f(em):>7} {f(de):>7} {f(ina):>7} {f(nt,1):>6}")
print("\nNEET fonte:", R.get("_neet_src"))
