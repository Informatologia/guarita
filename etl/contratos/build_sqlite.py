#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3, csv, os

DB = "/tmp/democracy.sqlite"
if os.path.exists(DB): os.remove(DB)
con = sqlite3.connect(DB); cur = con.cursor()

cur.executescript("""
create table entidade(nif text primary key, nome text, is_pme integer);
create table contrato(
  idcontrato text primary key, tipo_contrato text, id_procedimento text,
  tipo_procedimento text, objeto text, fundamentacao text,
  procedimento_centralizado text, regime text, data_publicacao text,
  data_celebracao text, data_decisao text, preco_contratual real,
  preco_base real, prazo_execucao integer, cpv_principal text, cpv_divisao text,
  distrito text, concelho text, nuts text, criterio text, ano integer);
create table contrato_adjudicante(idcontrato text, nif text, primary key(idcontrato,nif));
create table contrato_adjudicatario(idcontrato text, nif text, primary key(idcontrato,nif));
create table ind_entidade(nif text primary key, nome text, n_contratos integer,
  valor_total real, n_ajuste_direto integer, valor_ajuste_direto real, pct_valor_ad real);
create table ind_fornecedor(nif text, nome text, n_contratos integer, valor_total real,
  n_adjudicantes integer, n_ajuste_direto integer);
create table flag_limiar(idcontrato text, adjudicante text, adjudicatario text,
  tipo_procedimento text, valor real, limiar real, pct_limiar real, objeto text);
create table flag_fracionamento(adjudicante_nif text, adjudicante text, fornecedor_nif text,
  fornecedor text, cpv_divisao text, n_contratos_ad integer, valor_total_ad real);
create table pt2030_beneficiario(nif text primary key, nome text, n_operacoes integer,
  fundo_aprovado real, fundo_pago real, custo_total real);
create table cruz_contratos_pt2030(nif text primary key, nome text, valor_contratos real,
  n_contratos integer, n_adjudicantes integer, fundo_pt2030_aprovado real,
  fundo_pt2030_pago real, n_operacoes_pt2030 integer, total_publico real);
create table concelho_contratos(concelho text, distrito text, n_contratos integer,
  valor_total real, populacao_ine integer, valor_per_capita real);
""")

def load(path, table):
    with open(path, encoding="utf-8") as f:
        r = csv.reader(f); header = next(r)
        rows = list(r)
    ph = ",".join(["?"]*len(header))
    cur.executemany(f"insert or ignore into {table}({','.join(header)}) values({ph})", rows)
    return len(rows)

jobs = [
 ("saida/entidade.csv","entidade"),
 ("saida/contrato.csv","contrato"),
 ("saida/contrato_adjudicante.csv","contrato_adjudicante"),
 ("saida/contrato_adjudicatario.csv","contrato_adjudicatario"),
 ("saida/ind_entidade.csv","ind_entidade"),
 ("saida/ind_fornecedor.csv","ind_fornecedor"),
 ("saida/flag_limiar.csv","flag_limiar"),
 ("saida/flag_fracionamento.csv","flag_fracionamento"),
 ("saida/pt2030_beneficiario.csv","pt2030_beneficiario"),
 ("saida/cruz_contratos_pt2030.csv","cruz_contratos_pt2030"),
 ("saida/concelho_contratos.csv","concelho_contratos"),
]
for p,t in jobs:
    n = load(p,t); con.commit()
    cur.execute(f"select count(*) from {t}")
    print(f"{t:28s} csv={n:>7}  bd={cur.fetchone()[0]:>7}")

cur.executescript("""
create index ix_c_proc on contrato(tipo_procedimento);
create index ix_c_concelho on contrato(concelho);
create index ix_c_cpv on contrato(cpv_divisao);
create index ix_adjte on contrato_adjudicante(nif);
create index ix_adjto on contrato_adjudicatario(nif);

-- vista: contratos com adjudicante e fornecedor principais
create view v_contrato_full as
select c.*, te.nif as adjudicante_nif, et.nome as adjudicante,
       to_.nif as fornecedor_nif, ef.nome as fornecedor
from contrato c
left join (select idcontrato, min(nif) nif from contrato_adjudicante group by idcontrato) te on te.idcontrato=c.idcontrato
left join entidade et on et.nif=te.nif
left join (select idcontrato, min(nif) nif from contrato_adjudicatario group by idcontrato) to_ on to_.idcontrato=c.idcontrato
left join entidade ef on ef.nif=to_.nif;
""")
con.commit()

cur.execute("select count(*), round(sum(preco_contratual),2) from contrato")
n,v = cur.fetchone()
print(f"\nVERIFICAÇÃO: contratos={n}  valor_total={v}")
cur.execute("select round(sum(valor_ajuste_direto),2) from ind_entidade")
print("Valor ajuste direto (soma indicadores):", cur.fetchone()[0])
con.close()
print("OK ->", DB)
