#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
d = json.load(open("saida/dashboard_data.json", encoding="utf-8"))
DATA = json.dumps(d, ensure_ascii=False)

HTML = """<!DOCTYPE html>
<html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Democracy — Fiscalização de Contratação Pública (2026)</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
:root{--bg:#0f1419;--card:#1a212b;--card2:#212b38;--ink:#e6edf3;--muted:#8b98a9;--line:#2a3543;
--accent:#4aa3ff;--warn:#ffb454;--bad:#ff6b6b;--ok:#5ad19b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;line-height:1.5}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:16px;margin:34px 0 12px;color:var(--ink);
border-bottom:1px solid var(--line);padding-bottom:8px}
.sub{color:var(--muted);font-size:13px;margin-bottom:4px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px;margin-top:18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.kpi .v{font-size:22px;font-weight:700}.kpi .l{font-size:12px;color:var(--muted);margin-top:2px}
.kpi.warn .v{color:var(--warn)}.kpi.bad .v{color:var(--bad)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media(max-width:820px){.grid2{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.03em}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr:hover td{background:var(--card2)}
.tag{display:inline-block;font-size:10.5px;padding:1px 7px;border-radius:20px;border:1px solid var(--line)}
.tag.ad{color:var(--warn);border-color:var(--warn)}
.bar{height:6px;background:var(--card2);border-radius:4px;overflow:hidden;margin-top:3px}
.bar>span{display:block;height:100%;background:var(--accent)}
.note{font-size:12px;color:var(--muted);background:#171f1a;border:1px solid #294;border-radius:8px;
padding:10px 12px;margin:10px 0}
.note.q{background:#241c14;border-color:#5a3}
.foot{color:var(--muted);font-size:11.5px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}
code{background:var(--card2);padding:1px 5px;border-radius:4px;font-size:12px}
</style></head><body><div class="wrap">
<h1>Fiscalização da Contratação Pública</h1>
<div class="sub">Projeto Democracy · Piloto · Portal BASE / IMPIC (OCDS) · Contratos de 2026 (ano em curso)</div>
<div class="sub" id="gerado"></div>

<div class="kpis" id="kpis"></div>

<h2>Valor por tipo de procedimento</h2>
<div class="card"><canvas id="procChart" height="120"></canvas></div>

<div class="grid2">
<div><h2>Entidades com mais ajuste direto (valor)</h2>
<div class="card"><table id="tEnt"></table></div></div>
<div><h2>Maiores fornecedores (valor)</h2>
<div class="card"><table id="tForn"></table>
<div class="note q">⚠ Linhas com NIF <code>-</code> indicam fornecedor sem NIF divulgado na fonte; podem agregar registos distintos e não representam um único fornecedor real.</div>
</div></div>
</div>

<h2>🚩 Sinais de risco — contratos a 95–100% de um limiar legal (CCP)</h2>
<div class="sub">Ajuste direto: 20.000€ (bens/serviços) / 30.000€ (obras) · Consulta prévia: 75.000€ / 150.000€. Proximidade do teto pode indicar valor ajustado para evitar procedimento mais exigente.</div>
<div class="card"><table id="tLimiar"></table></div>

<h2>🚩 Sinais de risco — possível fracionamento da despesa</h2>
<div class="sub">Mesmo par entidade–fornecedor com ≥5 ajustes diretos na mesma divisão CPV. Pode indicar fracionamento para evitar concurso. Nota: em saúde (CPV 33), parte é explicável por exclusividade de medicamentos.</div>
<div class="card"><table id="tFrac"></table></div>

<div class="foot" id="foot"></div>
</div>
<script>
const D=__DATA__;
const eur=v=>(v>=1e9?(v/1e9).toFixed(2)+' mM€':v>=1e6?(v/1e6).toFixed(1)+' M€':v>=1e3?(v/1e3).toFixed(0)+' k€':v.toFixed(0)+' €');
const eurF=v=>v.toLocaleString('pt-PT',{minimumFractionDigits:0,maximumFractionDigits:0})+' €';
const num=v=>v.toLocaleString('pt-PT');
document.getElementById('gerado').textContent='Gerado em '+D.gerado.replace('T',' ')+' · fonte: dados.gov.pt / IMPIC';
const k=D.kpi;
const kpis=[['n_contratos','Contratos',num(k.n_contratos),''],
['valor_total','Valor contratual total',eur(k.valor_total),''],
['n_entidades','Entidades adjudicantes',num(k.n_entidades),''],
['n_fornecedores','Fornecedores',num(k.n_fornecedores),''],
['ad','Valor por ajuste direto',eur(k.valor_ajuste_direto)+' ('+k.pct_valor_ad+'%)','warn'],
['fl','Contratos junto ao limiar',num(k.n_flag_limiar),'bad'],
['fr','Pares c/ sinal de fracionamento',num(k.n_flag_fracionamento),'bad']];
document.getElementById('kpis').innerHTML=kpis.map(x=>
`<div class="kpi ${x[3]}"><div class="v">${x[2]}</div><div class="l">${x[1]}</div></div>`).join('');

new Chart(document.getElementById('procChart'),{type:'bar',
data:{labels:D.por_procedimento.slice(0,9).map(p=>p.tipo.length>34?p.tipo.slice(0,32)+'…':p.tipo),
datasets:[{label:'Valor (€)',data:D.por_procedimento.slice(0,9).map(p=>p.valor),
backgroundColor:'#4aa3ff'}]},
options:{indexAxis:'y',plugins:{legend:{display:false},
tooltip:{callbacks:{label:c=>eurF(c.raw)}}},
scales:{x:{ticks:{color:'#8b98a9',callback:v=>eur(v)},grid:{color:'#2a3543'}},
y:{ticks:{color:'#e6edf3',font:{size:11}},grid:{display:false}}}}});

function tbl(id,cols,rows,rowfn){
 const h='<tr>'+cols.map(c=>`<th class="${c[1]||''}">${c[0]}</th>`).join('')+'</tr>';
 document.getElementById(id).innerHTML=h+rows.map(rowfn).join('');
}
const maxAd=Math.max(...D.top_entidades_ad.map(e=>e.valor_ajuste_direto));
tbl('tEnt',[['Entidade'],['Ajuste direto','n'],['% valor','n'],['Total','n']],
D.top_entidades_ad,e=>`<tr><td>${e.nome}</td>
<td class="n">${eur(e.valor_ajuste_direto)}<div class="bar"><span style="width:${100*e.valor_ajuste_direto/maxAd}%"></span></div></td>
<td class="n">${e.pct_valor_ad}%</td><td class="n">${eur(e.valor_total)}</td></tr>`);

tbl('tForn',[['Fornecedor'],['NIF'],['Valor','n'],['Contr.','n'],['Compradores','n']],
D.top_fornecedores,f=>`<tr><td>${f.nome}${f.nif==='-'?' <span class="tag">sem NIF</span>':''}</td>
<td>${f.nif}</td><td class="n">${eur(f.valor_total)}</td><td class="n">${num(f.n_contratos)}</td>
<td class="n">${num(f.n_adjudicantes)}</td></tr>`);

tbl('tLimiar',[['Entidade'],['Fornecedor'],['Procedimento'],['Valor','n'],['% limiar','n'],['Objeto']],
D.flag_limiar_top,r=>`<tr><td>${r.adjudicante}</td><td>${r.adjudicatario}</td>
<td><span class="tag ad">${r.tipo_procedimento.replace('Ajuste Direto Regime Geral','Ajuste direto')}</span></td>
<td class="n">${eurF(r.valor)}</td><td class="n">${r.pct_limiar}%</td>
<td style="color:#8b98a9">${r.objeto}</td></tr>`);

tbl('tFrac',[['Entidade'],['Fornecedor'],['CPV'],['Nº AD','n'],['Valor total AD','n']],
D.flag_fracionamento_top,r=>`<tr><td>${r.adjudicante}</td><td>${r.fornecedor}</td>
<td>${r.cpv_divisao}</td><td class="n">${r.n_contratos_ad}</td>
<td class="n">${eurF(r.valor_total_ad)}</td></tr>`);

document.getElementById('foot').innerHTML=
'Dados: Portal BASE / IMPIC via dados.gov.pt (licença domínio público), ficheiro Contratos2026 (atualização quinzenal). '+
'Indicadores são <b>sinais para investigação</b>, não prova de irregularidade. Limiares do Código dos Contratos Públicos (DL 111-B/2017). '+
'Normalização de entidades por NIF. Valor reconciliado: '+eurF(k.valor_total)+'.';
</script></body></html>"""

out = HTML.replace("__DATA__", DATA)
open("dashboard_contratos_2026.html","w",encoding="utf-8").write(out)
print("OK", len(out), "bytes")
