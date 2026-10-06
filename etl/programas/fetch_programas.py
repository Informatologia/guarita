#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Descarrega os programas eleitorais (Legislativas 2025) dos sites oficiais dos partidos
com assento parlamentar e extrai o texto, página a página.

Para cada programa em data/manual/programas_l17.json:
  - se 'url' estiver preenchido, descarrega esse PDF;
  - senão, procura no 'site' (página inicial e 'paginas_procura') ligações para PDF
    cujo endereço ou texto contenha "programa", e lista-as para confirmação — não
    descarrega um candidato sem confirmação, para não registar o documento errado.

Saída (data/raw/, não versionado):
  data/raw/programas/<PROG>.pdf
  data/raw/programas/<PROG>.txt   texto com marcadores "=== página N ==="
Atualiza no JSON de configuração: 'url', 'sha256', 'paginas', 'obtido_em'
(a proveniência fica versionada; o PDF não).

Só programas cujos grupos parlamentares têm lugares em data/processed/partidos_l17.json.

Requer: pdftotext (poppler-utils). Sem dependências Python externas.

Uso:
  python3 etl/programas/fetch_programas.py            # todos
  python3 etl/programas/fetch_programas.py PS IL      # só estes

Sites que bloqueiam acesso automático: descarregar o PDF à mão do site oficial para
data/raw/programas/<PROG>.pdf, deixar 'url' vazio, correr o script (extrai o texto e regista
o hash) e depois preencher 'url' com o endereço de origem.
"""
import datetime
import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent.parent
CFG_PATH = BASE / "data/manual/programas_l17.json"
OUT = BASE / "data/raw/programas"
UA = {"User-Agent": "Mozilla/5.0 (guarita; transparencia civica)"}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self._href, self._txt = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._txt = dict(attrs).get("href"), []

    def handle_data(self, data):
        if self._href is not None:
            self._txt.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.links.append((self._href, " ".join("".join(self._txt).split())))
            self._href = None


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def candidatos(site, paginas):
    """Ligações para PDF com 'programa' no endereço ou no texto, nas páginas indicadas."""
    vistos, res = set(), []
    for p in [site] + [urllib.parse.urljoin(site, x) for x in paginas]:
        try:
            html, _ = get(p, timeout=30)
        except Exception as e:  # noqa: BLE001
            print(f"    ! {p}: {e}")
            continue
        lp = Links()
        lp.feed(html.decode("utf-8", "replace"))
        for href, txt in lp.links:
            u = urllib.parse.urljoin(p, href)
            alvo = (u + " " + txt).lower()
            if u in vistos or ".pdf" not in u.lower() or "programa" not in alvo:
                continue
            vistos.add(u)
            score = sum(k in alvo for k in ("2025", "legislativas", "eleitoral"))
            res.append((score, u, txt))
    return sorted(res, key=lambda x: -x[0])


def extrair_texto(pdf, txt, layout=True):
    """layout=True preserva a disposição (bom para listas numa coluna); layout=False segue a
    ordem de leitura — necessário em programas paginados a duas colunas (ex.: IL)."""
    args = ["pdftotext"] + (["-layout"] if layout else []) + [str(pdf), "-"]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    paginas = raw.decode("utf-8", "replace").split("\f")
    if paginas and not paginas[-1].strip():
        paginas.pop()
    txt.write_text("".join(f"\n=== página {i} ===\n{p}" for i, p in enumerate(paginas, 1)), encoding="utf-8")
    return len(paginas)


def main():
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    lugares = {p["sigla"]: p["lugares"] for p in json.loads((BASE / "data/processed/partidos_l17.json").read_text(encoding="utf-8"))}
    pedidos = set(sys.argv[1:])
    alterado = False
    OUT.mkdir(parents=True, exist_ok=True)
    for chave, prog in cfg["programas"].items():
        if pedidos and chave not in pedidos:
            continue
        if not any(lugares.get(s, 0) > 0 for s in prog["siglas"]):
            print(f"{chave}: sem assento parlamentar — ignorado")
            continue
        print(f"{chave}: {prog['nome']}")
        url = prog.get("url")
        local = OUT / f"{chave}.pdf"
        if not url and local.exists():
            # descarregado à mão do site oficial (sites que bloqueiam acesso automático)
            data = local.read_bytes()
            if not data.startswith(b"%PDF"):
                print(f"    ! {local.relative_to(BASE)} não é PDF")
                continue
            n = extrair_texto(local, OUT / f"{chave}.txt", prog.get("texto_layout", True))
            prog.update({"sha256": hashlib.sha256(data).hexdigest(), "paginas": n,
                         "obtido_em": datetime.date.today().isoformat(), "obtido_manualmente": True})
            alterado = True
            print(f"    OK (ficheiro local) {len(data)/1e6:.1f} MB · {n} páginas — preencher 'url' com o endereço oficial de origem")
            continue
        if not url:
            cands = candidatos(prog["site"], prog.get("paginas_procura", []))
            if not cands:
                print("    sem candidatos — procurar à mão e preencher 'url'")
            for s, u, t in cands[:5]:
                print(f"    candidato [{s}] {u}  «{t[:70]}»")
            print("    confirmar o documento certo e preencher 'url' em data/manual/programas_l17.json")
            continue
        try:
            data, ctype = get(url, timeout=120)
        except Exception as e:  # noqa: BLE001
            print(f"    ! falhou: {e}")
            continue
        if not data.startswith(b"%PDF"):
            print(f"    ! não é PDF ({ctype}) — verificar 'url'")
            continue
        pdf, txt = OUT / f"{chave}.pdf", OUT / f"{chave}.txt"
        pdf.write_bytes(data)
        n = extrair_texto(pdf, txt, prog.get("texto_layout", True))
        prog.update({"sha256": hashlib.sha256(data).hexdigest(), "paginas": n,
                     "obtido_em": datetime.date.today().isoformat()})
        alterado = True
        print(f"    OK {len(data)/1e6:.1f} MB · {n} páginas · {txt.relative_to(BASE)}")
        for doc in prog.get("documentos_adicionais", []):
            # documento adicional declarado pelo próprio partido como parte do compromisso
            try:
                data, _ = get(doc["url"], timeout=180)
            except Exception as e:  # noqa: BLE001
                print(f"    ! {doc['chave']}: {e}")
                continue
            if not data.startswith(b"%PDF"):
                print(f"    ! {doc['chave']}: não é PDF")
                continue
            dpdf = OUT / f"{doc['chave']}.pdf"
            dpdf.write_bytes(data)
            n = extrair_texto(dpdf, OUT / f"{doc['chave']}.txt", doc.get("texto_layout", True))
            doc.update({"sha256": hashlib.sha256(data).hexdigest(), "paginas": n,
                        "obtido_em": datetime.date.today().isoformat()})
            alterado = True
            print(f"    + {doc['chave']}: {len(data)/1e6:.1f} MB · {n} páginas")
    if alterado:
        CFG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
