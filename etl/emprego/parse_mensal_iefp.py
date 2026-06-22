#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extrai o retrato nacional do desemprego registado do PDF mensal do IEFP (abril/2025)."""
import re, json

txt=open("mensal.txt",encoding="utf-8").read().splitlines()

def section(name_start, name_end):
    a=b=None
    for i,l in enumerate(txt):
        if name_start in l and a is None: a=i
        elif name_end in l and a is not None and i>a: b=i; break
    return txt[a:b] if a else []

def nums(line):
    cells=re.split(r"\s{2,}", line.strip())
    out=[]
    for c in cells:
        c2=c.replace(" ","")
        if re.fullmatch(r"\d+", c2): out.append(int(c2))
    return out

def row(lines, label):
    for l in lines:
        s=l.strip()
        if s.startswith(label) and re.match(re.escape(label)+r"\s+\d", s):
            return nums(s[len(label):])
    return None

# Q1: TOTAL e Continente -> [primeiro, novo, total_desemp, ...]
q1=section("QUADRO 1","QUADRO 2")
q1=section("QUADRO 1","QUADRO 2")  # primeira ocorrência basta
tot1=row(q1,"TOTAL")          # linha TOTAL do Q1 (fim do mês)
cont1=row(q1,"Continente")
# Q6: duração x idade
q6a=None
for i,l in enumerate(txt):
    if "QUADRO 6" in l: q6a=i; break
q7a=None
for i,l in enumerate(txt):
    if "QUADRO 7" in l: q7a=i; break
q6=txt[q6a:q7a]
tot6=row(q6,"TOTAL"); cont6=row(q6,"Continente")
# Q3: Continente sexo (último triplo = desemprego por sexo)
q3a=[i for i,l in enumerate(txt) if "QUADRO 3" in l][0]
q4a=[i for i,l in enumerate(txt) if "QUADRO 4" in l][0]
cont3=row(txt[q3a:q4a],"Continente")

print("Q1 TOTAL:",tot1)
print("Q1 Continente:",cont1)
print("Q6 TOTAL:",tot6)
print("Q6 Continente:",cont6)
print("Q3 Continente:",cont3)

# montar retrato (nacional = TOTAL; usar continente p/ sexo)
total=tot6[0]
m1=-1
snap={
 "mes":"2025-04","fonte":"IEFP, Estatísticas Mensais (PDF), abril 2025",
 "total_nacional":total, "total_continente":cont6[0],
 "primeiro_emprego":tot1[0], "novo_emprego":tot1[1],
 "duracao":{"menos_1ano":tot6[1],"mais_1ano":tot6[2],
            "pct_longa":round(100*tot6[2]/total,1)},
 "idade":{"<25":tot6[3],"25-34":tot6[4],"35-54":tot6[5],"55+":tot6[6]},
 "idade_pct":{k:round(100*v/total,1) for k,v in zip(["<25","25-34","35-54","55+"],tot6[3:7])},
 "sexo_continente":{"H":cont3[-3],"M":cont3[-2],"pct_M":round(100*cont3[-2]/cont3[-1],1)},
 "pct_primeiro":round(100*tot1[0]/total,1),
}
json.dump(snap,open("iefp_atual.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("\nRETRATO abr/2025:")
print(json.dumps(snap,ensure_ascii=False,indent=1))
print("\nVERIF idade soma:",sum(snap['idade'].values()),"vs total",total)
print("VERIF duração soma:",snap['duracao']['menos_1ano']+snap['duracao']['mais_1ano'],"vs total",total)
