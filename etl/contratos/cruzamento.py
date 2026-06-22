#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cruzamento: fornecedores de contratos publicos x beneficiarios Portugal 2030 (por NIF).
Tambem agrega despesa de contratos por concelho (dimensao municipal)."""
import openpyxl, csv, collections, json, os

OUT="saida"
def num(x):
    try: return float(x)
    except: return 0.0
def valid_nif(n):
    return n and n.strip().isdigit() and len(n.strip())>=8

# ---- 1) PT2030 operacoes -> agregação por NIF beneficiário ----
wb=openpyxl.load_workbook("pt2030/operacoes.xlsx", read_only=True)
ws=wb.active
it=ws.iter_rows(values_only=True)
hdr=[str(c).strip() for c in next(it)]
idx={h:i for i,h in enumerate(hdr)}
def g(row,col):
    i=idx.get(col);
    return row[i] if i is not None and i<len(row) else None

pt=collections.defaultdict(lambda:{"nome":"","n":0,"aprov":0.0,"pago":0.0,"custo":0.0,"areas":collections.Counter()})
n_op=0; fundo_total=0.0
for row in it:
    nif=str(g(row,"Nif Beneficiário") or "").strip()
    if not nif: continue
    n_op+=1
    s=pt[nif]
    s["n"]+=1
    s["nome"]=g(row,"Nome do Beneficiário") or s["nome"]
    s["aprov"]+=num(g(row,"Fundo Aprovado"))
    s["pago"]+=num(g(row,"Fundo Pago"))
    s["custo"]+=num(g(row,"Custo Total Elegível Aprovado"))
    a=g(row,"Área Temática")
    if a: s["areas"][str(a)]+=1
    fundo_total+=num(g(row,"Fundo Aprovado"))
wb.close()
print(f"PT2030: {n_op} operações | {len(pt)} beneficiários distintos | Fundo aprovado total: {fundo_total:,.0f} €")

# guardar dimensão PT2030
with open(f"{OUT}/pt2030_beneficiario.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["nif","nome","n_operacoes","fundo_aprovado","fundo_pago","custo_total"])
    for nif,s in pt.items():
        w.writerow([nif,s["nome"],s["n"],round(s["aprov"],2),round(s["pago"],2),round(s["custo"],2)])

# ---- 2) Fornecedores de contratos ----
forn={}
with open(f"{OUT}/ind_fornecedor.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f):
        forn[r["nif"]]={"nome":r["nome"],"valor":float(r["valor_total"]),
                        "n":int(r["n_contratos"]),"n_adj":int(r["n_adjudicantes"])}

# ---- 3) Cruzamento por NIF (interseção) ----
cross=[]
for nif,fs in forn.items():
    if not valid_nif(nif): continue
    if nif in pt:
        ps=pt[nif]
        cross.append({"nif":nif,"nome":fs["nome"] or ps["nome"],
            "valor_contratos":round(fs["valor"],2),"n_contratos":fs["n"],"n_adjudicantes":fs["n_adj"],
            "fundo_pt2030_aprovado":round(ps["aprov"],2),"fundo_pt2030_pago":round(ps["pago"],2),
            "n_operacoes_pt2030":ps["n"],
            "total_publico":round(fs["valor"]+ps["pago"],2)})
cross.sort(key=lambda x:-x["total_publico"])
with open(f"{OUT}/cruz_contratos_pt2030.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(cross[0].keys())); w.writeheader(); w.writerows(cross)

forn_validos=[n for n in forn if valid_nif(n)]
overlap_val_contr=sum(c["valor_contratos"] for c in cross)
overlap_val_fundo=sum(c["fundo_pt2030_pago"] for c in cross)
print(f"\nFornecedores c/ NIF válido: {len(forn_validos)}")
print(f"  destes, também beneficiários PT2030: {len(cross)} ({100*len(cross)/len(forn_validos):.1f}%)")
print(f"  valor em contratos (dessas entidades): {overlap_val_contr:,.0f} €")
print(f"  fundo PT2030 pago (dessas entidades): {overlap_val_fundo:,.0f} €")

# ---- 4) Despesa de contratos por concelho ----
conc=collections.defaultdict(lambda:{"n":0,"v":0.0,"distrito":""})
with open(f"{OUT}/contrato.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f):
        c=r["concelho"].strip()
        if not c: continue
        s=conc[c]; s["n"]+=1; s["v"]+=float(r["preco_contratual"] or 0); s["distrito"]=r["distrito"]
rows=[{"concelho":k,"distrito":v["distrito"],"n_contratos":v["n"],"valor_total":round(v["v"],2)}
      for k,v in conc.items()]
rows.sort(key=lambda x:-x["valor_total"])
with open(f"{OUT}/concelho_contratos.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"\nConcelhos com contratos: {len(rows)}")

# ---- 5) dados p/ UI ----
out={"pt2030":{"n_operacoes":n_op,"n_beneficiarios":len(pt),"fundo_aprovado_total":round(fundo_total,2)},
     "cruz":{"n_fornecedores_validos":len(forn_validos),"n_tambem_pt2030":len(cross),
             "pct":round(100*len(cross)/len(forn_validos),1),
             "valor_contratos":round(overlap_val_contr,2),"fundo_pt2030_pago":round(overlap_val_fundo,2)},
     "cruz_top":cross[:25],
     "concelho_top":rows[:25]}
json.dump(out,open(f"{OUT}/cruzamento_data.json","w",encoding="utf-8"),ensure_ascii=False)
print("\nOK -> saida/cruz_contratos_pt2030.csv, concelho_contratos.csv, cruzamento_data.json")
