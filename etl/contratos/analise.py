#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, csv, re, collections, datetime, os

SRC = "ex2026/Contratos2026.json"
OUT = "saida"
os.makedirs(OUT, exist_ok=True)

def parse_date(s):
    if not s: return None
    try:
        d = datetime.datetime.strptime(s.strip(), "%d/%m/%Y").date()
        return d.isoformat()
    except Exception:
        return None

def split_ent(s):
    # "502834846 - Município do Montijo" -> ("502834846","Município do Montijo")
    if not s: return None, None
    parts = s.split(" - ", 1)
    nif = parts[0].strip()
    nome = parts[1].strip() if len(parts) > 1 else ""
    return nif, nome

def first(lst):
    return lst[0] if isinstance(lst, list) and lst else None

print("A carregar JSON...")
with open(SRC, "r", encoding="utf-8") as fh:
    data = json.load(fh)
print("Registos (bruto):", len(data))
# dedup por idcontrato (duplicados exatos na fonte)
_seen = set(); _dedup = []
for r in data:
    idc = str(r.get("idcontrato") or "").strip()
    if idc and idc in _seen:
        continue
    _seen.add(idc); _dedup.append(r)
print("Registos (deduplicado):", len(_dedup), "| removidos:", len(data)-len(_dedup))
data = _dedup

entidades = {}          # nif -> nome (canonical: most frequent)
nome_counts = collections.defaultdict(collections.Counter)
pmes = set()

contratos = []          # normalized rows
adj_te = []             # (idcontrato, nif)
adj_to = []             # (idcontrato, nif)

AJUSTE = re.compile(r"^ajuste direto", re.I)

total_val = 0.0
for r in data:
    idc = str(r.get("idcontrato") or "").strip()
    if not idc:
        continue
    tipo_contrato = ", ".join(r.get("tipoContrato") or [])
    tproc = (r.get("tipoprocedimento") or "").strip()
    preco = r.get("precoContratual") or 0
    try: preco = float(preco)
    except: preco = 0.0
    base = r.get("precoBaseProcedimento") or 0
    try: base = float(base)
    except: base = 0.0
    total_val += preco

    cpv0 = first(r.get("cpv")) or ""
    cpv_code = cpv0.split(" - ")[0].strip() if cpv0 else ""
    cpv_div = cpv_code[:2] if len(cpv_code) >= 2 and cpv_code[:2].isdigit() else None

    local0 = first(r.get("localExecucao")) or ""
    distrito = concelho = None
    if local0:
        p = [x.strip() for x in local0.split(",")]
        if len(p) >= 2: distrito = p[1]
        if len(p) >= 3: concelho = p[2]
    nuts0 = first(r.get("NUTs")) or ""
    nuts = nuts0.split(" - ")[0].strip() if nuts0 else None

    contratos.append({
        "idcontrato": idc,
        "tipo_contrato": tipo_contrato,
        "id_procedimento": (r.get("idprocedimento") or "").strip(),
        "tipo_procedimento": tproc,
        "objeto": (r.get("objectoContrato") or "")[:500],
        "fundamentacao": (r.get("fundamentacao") or "")[:300],
        "procedimento_centralizado": (r.get("ProcedimentoCentralizado") == "Sim"),
        "regime": (r.get("regime") or "")[:200],
        "data_publicacao": parse_date(r.get("dataPublicacao")),
        "data_celebracao": parse_date(r.get("dataCelebracaoContrato")),
        "data_decisao": parse_date(r.get("dataDecisaoAdjudicacao")),
        "preco_contratual": round(preco, 2),
        "preco_base": round(base, 2),
        "prazo_execucao": r.get("prazoExecucao") if isinstance(r.get("prazoExecucao"), int) else None,
        "cpv_principal": cpv0[:150],
        "cpv_divisao": cpv_div,
        "distrito": distrito,
        "concelho": concelho,
        "nuts": nuts,
        "criterio": (r.get("TipoCriterioAdjudicacao") or "").strip(),
        "ano": r.get("Ano") if isinstance(r.get("Ano"), int) else 2026,
    })

    for pme in (r.get("adjudicatarioPMEs") or []):
        pmes.add(str(pme).strip())

    for a in (r.get("adjudicante") or []):
        nif, nome = split_ent(a)
        if nif:
            nome_counts[nif][nome] += 1
            adj_te.append((idc, nif))
    for a in (r.get("adjudicatarios") or []):
        nif, nome = split_ent(a)
        if nif:
            nome_counts[nif][nome] += 1
            adj_to.append((idc, nif))

# canonical names
for nif, c in nome_counts.items():
    entidades[nif] = c.most_common(1)[0][0]

print("Entidades:", len(entidades), "| PMEs:", len(pmes))
print("Valor total reconciliação (€): {:,.2f}".format(total_val))

# ---- write base CSVs ----
with open(f"{OUT}/entidade.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["nif","nome","is_pme"])
    for nif,nome in entidades.items():
        w.writerow([nif, nome, nif in pmes])

cols = list(contratos[0].keys())
with open(f"{OUT}/contrato.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for c in contratos: w.writerow(c)

# dedup links
adj_te = list(set(adj_te)); adj_to = list(set(adj_to))
with open(f"{OUT}/contrato_adjudicante.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["idcontrato","nif"]); w.writerows(adj_te)
with open(f"{OUT}/contrato_adjudicatario.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["idcontrato","nif"]); w.writerows(adj_to)

# ---- indicators ----
# primary adjudicante / adjudicatario = first in original arrays
prim_te = {}; prim_to = {}
for r in data:
    idc=str(r.get("idcontrato") or "").strip()
    if not idc: continue
    a=first(r.get("adjudicante")); b=first(r.get("adjudicatarios"))
    if a: prim_te[idc]=split_ent(a)[0]
    if b: prim_to[idc]=split_ent(b)[0]

cmap={c["idcontrato"]:c for c in contratos}

# 1) Ajuste direto por entidade adjudicante
ent_stat=collections.defaultdict(lambda:{"n":0,"v":0.0,"n_ad":0,"v_ad":0.0})
for idc,nif in prim_te.items():
    c=cmap[idc]; v=c["preco_contratual"]; isad=bool(AJUSTE.match(c["tipo_procedimento"]))
    s=ent_stat[nif]; s["n"]+=1; s["v"]+=v
    if isad: s["n_ad"]+=1; s["v_ad"]+=v
ind_ent=[]
for nif,s in ent_stat.items():
    pct = (s["v_ad"]/s["v"]*100) if s["v"]>0 else 0
    ind_ent.append({"nif":nif,"nome":entidades.get(nif,""),"n_contratos":s["n"],
        "valor_total":round(s["v"],2),"n_ajuste_direto":s["n_ad"],
        "valor_ajuste_direto":round(s["v_ad"],2),"pct_valor_ad":round(pct,1)})
ind_ent.sort(key=lambda x:-x["valor_ajuste_direto"])
with open(f"{OUT}/ind_entidade.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(ind_ent[0].keys())); w.writeheader(); w.writerows(ind_ent)

# 2) Top fornecedores + concentração
forn=collections.defaultdict(lambda:{"n":0,"v":0.0,"clientes":set(),"ad":0})
for idc,nif in prim_to.items():
    c=cmap[idc]; v=c["preco_contratual"]
    s=forn[nif]; s["n"]+=1; s["v"]+=v; s["clientes"].add(prim_te.get(idc))
    if AJUSTE.match(c["tipo_procedimento"]): s["ad"]+=1
ind_forn=[]
for nif,s in forn.items():
    ind_forn.append({"nif":nif,"nome":entidades.get(nif,""),"n_contratos":s["n"],
        "valor_total":round(s["v"],2),"n_adjudicantes":len(s["clientes"]),
        "n_ajuste_direto":s["ad"]})
ind_forn.sort(key=lambda x:-x["valor_total"])
with open(f"{OUT}/ind_fornecedor.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(ind_forn[0].keys())); w.writeheader(); w.writerows(ind_forn)

# 3) Proximidade de limiares legais (CCP DL111-B/2017)
def ceiling(tipo_contrato, tproc):
    works = "empreitada" in (tipo_contrato or "").lower()
    if tproc and tproc.lower().startswith("ajuste direto"):
        return 30000 if works else 20000
    if tproc and tproc.lower().startswith("consulta pr"):
        return 150000 if works else 75000
    return None
flagged_thr=[]
for c in contratos:
    cap=ceiling(c["tipo_contrato"], c["tipo_procedimento"])
    if cap:
        v=c["preco_contratual"]
        if 0.95*cap <= v < cap:
            flagged_thr.append({"idcontrato":c["idcontrato"],"adjudicante":entidades.get(prim_te.get(c["idcontrato"]),""),
                "adjudicatario":entidades.get(prim_to.get(c["idcontrato"]),""),
                "tipo_procedimento":c["tipo_procedimento"],"valor":v,"limiar":cap,
                "pct_limiar":round(v/cap*100,1),"objeto":c["objeto"][:120]})
flagged_thr.sort(key=lambda x:-x["pct_limiar"])
with open(f"{OUT}/flag_limiar.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(flagged_thr[0].keys())); w.writeheader(); w.writerows(flagged_thr)

# 4) Fracionamento: par (adjudicante, adjudicatario, cpv_divisao) com varios ajustes diretos
frac=collections.defaultdict(lambda:{"n":0,"v":0.0})
for idc in cmap:
    c=cmap[idc]
    if not AJUSTE.match(c["tipo_procedimento"]): continue
    te=prim_te.get(idc); to=prim_to.get(idc); cd=c["cpv_divisao"]
    if not(te and to and cd): continue
    k=(te,to,cd); frac[k]["n"]+=1; frac[k]["v"]+=c["preco_contratual"]
flag_frac=[]
for (te,to,cd),s in frac.items():
    if s["n"]>=5 and s["v"]>=20000:
        flag_frac.append({"adjudicante_nif":te,"adjudicante":entidades.get(te,""),
            "fornecedor_nif":to,"fornecedor":entidades.get(to,""),"cpv_divisao":cd,
            "n_contratos_ad":s["n"],"valor_total_ad":round(s["v"],2)})
flag_frac.sort(key=lambda x:-x["valor_total_ad"])
with open(f"{OUT}/flag_fracionamento.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(flag_frac[0].keys())); w.writeheader(); w.writerows(flag_frac)

# ---- KPIs + dashboard data ----
n_ad=sum(1 for c in contratos if AJUSTE.match(c["tipo_procedimento"]))
v_ad=sum(c["preco_contratual"] for c in contratos if AJUSTE.match(c["tipo_procedimento"]))
proc_count=collections.Counter(c["tipo_procedimento"] for c in contratos)
proc_val=collections.defaultdict(float)
for c in contratos: proc_val[c["tipo_procedimento"]]+=c["preco_contratual"]
concelho_val=collections.defaultdict(float); concelho_n=collections.Counter()
for c in contratos:
    if c["concelho"]: concelho_val[c["concelho"]]+=c["preco_contratual"]; concelho_n[c["concelho"]]+=1

dash={
 "gerado": datetime.datetime.now().isoformat(timespec="seconds"),
 "kpi":{"n_contratos":len(contratos),"valor_total":round(total_val,2),
        "n_entidades":len(ent_stat),"n_fornecedores":len(forn),
        "n_ajuste_direto":n_ad,"valor_ajuste_direto":round(v_ad,2),
        "pct_valor_ad":round(v_ad/total_val*100,1),
        "n_flag_limiar":len(flagged_thr),"n_flag_fracionamento":len(flag_frac)},
 "por_procedimento":[{"tipo":k,"n":proc_count[k],"valor":round(proc_val[k],2)}
                     for k in sorted(proc_val,key=lambda x:-proc_val[x])],
 "top_entidades_ad":ind_ent[:15],
 "top_fornecedores":ind_forn[:15],
 "top_concelhos":[{"concelho":k,"valor":round(concelho_val[k],2),"n":concelho_n[k]}
                  for k in sorted(concelho_val,key=lambda x:-concelho_val[x])[:15]],
 "flag_limiar_top":flagged_thr[:25],
 "flag_fracionamento_top":flag_frac[:25],
}
with open(f"{OUT}/dashboard_data.json","w",encoding="utf-8") as f:
    json.dump(dash,f,ensure_ascii=False)

print("\n=== VERIFICAÇÃO ===")
print("Contratos:", len(contratos))
print("Valor total: {:,.2f} €".format(total_val))
print("Ajuste direto: {} contratos | {:,.2f} € | {:.1f}% do valor".format(n_ad,v_ad,v_ad/total_val*100))
print("Flag proximidade limiar:", len(flagged_thr))
print("Flag fracionamento (pares):", len(flag_frac))
print("Ficheiros em", OUT, ":", os.listdir(OUT))
