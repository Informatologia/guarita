#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Injeta uma barra de navegação partilhada no cabeçalho de todos os templates da plataforma."""
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "app"
LINKS = [("index.html","Parlamento"),("programas.html","Programas"),("evolucao.html","Evolução"),
         ("orcamento.html","Orçamento"),("contratos.html","Contratação"),("emprego.html","Trabalho"),
         ("iefp.html","Desemprego")]
TEMPLATES = {  # template -> página ativa
 "template.html":"index.html","template_evolucao.html":"evolucao.html",
 "template_contratos.html":"contratos.html","template_emprego.html":"emprego.html",
 "template_iefp.html":"iefp.html","template_orcamento.html":"orcamento.html",
 "template_programas.html":"programas.html"}

NAV_CSS = ("\n.nav{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}"
 ".nav a{color:#bcd3c9;text-decoration:none;font-size:13px;padding:4px 11px;border-radius:20px;border:1px solid rgba(255,255,255,.15)}"
 ".nav a:hover{background:rgba(255,255,255,.10)}"
 ".nav a.on{background:#9fd6bd;color:#10241c;font-weight:600;border-color:#9fd6bd}\n")

def nav_html(active):
    parts=[]
    for h,t in LINKS:
        cls=' class="on"' if h==active else ''
        parts.append('<a href="'+h+'"'+cls+'>'+t+'</a>')
    return '<nav class="nav">'+''.join(parts)+'</nav>'

for tpl,active in TEMPLATES.items():
    p=APP/tpl
    s=p.read_text(encoding="utf-8")
    if 'class="nav"' in s:
        print(f"{tpl}: já tem nav, a substituir")
        import re
        s=re.sub(r'<nav class="nav">.*?</nav>','',s,flags=re.S)
        s=re.sub(r'\.nav\{.*?\.nav a\.on\{[^}]*\}\n?','',s,flags=re.S)
    # CSS antes do primeiro </style>
    i=s.find("</style>")
    s=s[:i]+NAV_CSS+s[i:]
    # nav antes do primeiro </header>
    j=s.find("</header>")
    s=s[:j]+nav_html(active)+"\n"+s[j:]
    p.write_text(s,encoding="utf-8")
    print(f"{tpl}: nav inserida (ativo={active})")
