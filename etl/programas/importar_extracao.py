#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Valida e importa promessas extraídas (JSONL) para data/manual/promessas_l17.csv.

Cada linha JSONL é uma promessa:
  {"pagina": 74, "tema": "educacao", "texto": "...citação literal...", "tipo": "acao",
   "mensuravel": false, "indicador": "", "meta": "", "prazo": "", "custo_meur": null,
   "natureza": "regulatoria", "palavras_chave": ["autonomia", "escolas"]}

Validação (uma promessa que falhe é rejeitada e listada, não importada):
  - tema existe em data/manual/temas_programas.json
  - tipo, natureza dentro dos valores permitidos
  - o texto existe LITERALMENTE no programa, na página indicada (ou a atravessar para a seguinte),
    ignorando espaços, quebras de linha e hifenização
Duplicados (mesmo texto normalizado) são fundidos. Os ids (PROG-001, ...) seguem a ordem das páginas.

Substitui as promessas desse programa no CSV; recusa-se se alguma já tiver revisão humana
(usar --forcar para substituir mesmo assim).

Uso: python3 etl/programas/importar_extracao.py AD extracao/AD_*.jsonl [--verificar] [--forcar]
     python3 etl/programas/importar_extracao.py BE extracao/BE-2024_*.jsonl --documento=BE-2024
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent.parent
CSV_PATH = BASE / "data/manual/promessas_l17.csv"
TIPOS = {"acao", "resultado"}
NATUREZAS = {"capital", "corrente", "receita", "regulatoria", "indefinida"}


def norm(s):
    """Para comparação: sem espaços, hífenes, marcadores de lista, aspas tipográficas; minúsculas."""
    s = unicodedata.normalize("NFC", s or "").replace("­", "")
    s = re.sub(r"[“”«»\"']", "", s)
    return re.sub(r"[\s\-‐‑–—•·▪●]+", "", s).lower()


def paginas_texto(prog):
    raw = (BASE / f"data/raw/programas/{prog}.txt").read_text(encoding="utf-8")
    partes = re.split(r"\n=== página (\d+) ===\n", raw)
    # retira o número de página impresso (linha só com dígitos no fim), para que uma
    # citação que atravessa a mudança de página continue contígua
    # (também rodapés com texto curto, ex.: "Programa Eleitoral do PAN 212")
    sem_rodape = lambda t: re.sub(r"\n[ \t]*[^\n]{0,60}?\b\d{1,3}\s*$", "\n", t.rstrip())
    # e o cabeçalho no topo da página seguinte (ex.: "O FUTURO É JÁ"), usado só na
    # comparação de citações que continuam de uma página para a outra
    # cabeçalho = primeira linha que se repete no topo de pelo menos 15% das páginas
    textos = [partes[i + 1] for i in range(1, len(partes) - 1, 2)]
    primeiras = [next((l.strip() for l in t.splitlines() if l.strip()), "") for t in textos]
    freq = {l: primeiras.count(l) for l in set(primeiras) if l}
    cabecalhos = {l for l, n in freq.items() if n >= max(3, 0.15 * len(textos))}

    def sem_cabecalho(t):
        linhas = t.lstrip("\n").split("\n")
        if linhas and (linhas[0].strip() in cabecalhos or len(linhas[0].strip()) <= 40):
            linhas = linhas[1:]
        return "\n".join(linhas)
    pags = {}
    for i in range(1, len(partes) - 1, 2):
        t = sem_rodape(partes[i + 1])
        sc = sem_cabecalho(t)
        pags[int(partes[i])] = (norm(t), norm(sc), t, sc)
    return pags


def completar_corte(r, pags):
    """Se a citação acaba exatamente no fim da página, sem pontuação final, continua-a no
    início da página seguinte até ao fim do item (";", ponto final, novo marcador ou linha
    em branco). Só quando a página seguinte começa por minúscula ou algarismo, ou seja,
    quando é mesmo a continuação da frase. Devolve True se completou."""
    t, p = r["texto"].rstrip(), r["pagina"]
    if not t or t[-1] in ".;:!?)" or p + 1 not in pags or not pags[p][0].endswith(norm(t)):
        return False
    cont = pags[p + 1][3].lstrip()
    if not cont or not (cont[0].islower() or cont[0].isdigit()) or re.match(r"\d+(\.\d+)*\.?\s+[A-ZÁÉÍÓÚÂÊÔ]", cont):
        return False  # numeração de secção ("9.2. Livro e leitura") não é continuação
    m = re.search(r";|\.\s*(\n|$)|\n\s*[•●▪–]\s|\n\s*\n", cont)
    trecho = cont[:m.start()] if m else ""
    trecho = " ".join(re.sub(r"(\w)-\n\s*(\w)", r"\1\2", trecho).split())
    if not trecho or len(trecho) > 400:
        return False
    r["texto"] = (t[:-1] if t.endswith("-") else t + " ") + trecho
    return True


def validar(r, pags, temas):
    erros = []
    if r.get("tema") not in temas:
        erros.append(f"tema inválido: {r.get('tema')}")
    if r.get("tipo") not in TIPOS:
        erros.append(f"tipo inválido: {r.get('tipo')}")
    if r.get("natureza") not in NATUREZAS:
        erros.append(f"natureza inválida: {r.get('natureza')}")
    t = norm(r.get("texto"))
    p = r.get("pagina")
    if len(t) < 15:
        erros.append("texto demasiado curto")
    elif not isinstance(p, int) or p not in pags:
        erros.append(f"página inválida: {p}")
    elif not (t in pags[p][0]
              or t in pags[p][0] + pags.get(p + 1, ("", ""))[0]
              or t in pags[p][0] + pags.get(p + 1, ("", ""))[1]):
        alt = [q for q, (txt, _) in pags.items() if t in txt]
        erros.append("citação não encontrada na página" + (f" (encontrada na p. {alt[0]})" if alt else ""))
    return erros


def main():
    # --documento CHAVE: documento adicional do mesmo programa (ex.: BE-2024), com texto em
    # data/raw/programas/CHAVE.txt; as promessas ficam com ids CHAVE-NNN e fonte_documento=CHAVE
    documento = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--documento=")), "")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    forcar = "--forcar" in sys.argv
    prog, ficheiros = args[0], args[1:]
    temas = {t["id"]: t["nome"] for t in json.loads((BASE / "data/manual/temas_programas.json").read_text(encoding="utf-8"))["temas"]}
    pags = paginas_texto(documento or prog)

    with open(CSV_PATH, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh, delimiter=";")
        campos, linhas = list(rd.fieldnames), list(rd)
    if "fonte_documento" not in campos:
        campos.insert(campos.index("fonte_pagina") + 1, "fonte_documento")
    do_alvo = lambda l: l["programa"] == prog and (l.get("fonte_documento") or "") == documento
    if any(do_alvo(l) and l.get("revisto_por") for l in linhas) and not forcar:
        raise SystemExit(f"{prog} já tem promessas revistas por humanos; usar --forcar para substituir")

    aceites, rejeitadas, vistos, completadas = [], [], set(), []
    for f in ficheiros:
        for n, linha in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
            if not linha.strip():
                continue
            try:
                r = json.loads(linha)
            except json.JSONDecodeError as e:
                rejeitadas.append((f"{f}:{n}", [f"JSON inválido: {e}"], linha[:80]))
                continue
            erros = validar(r, pags, temas)
            if not erros and completar_corte(r, pags):
                if validar(r, pags, temas):  # a continuação tem de continuar literal
                    r["texto"] = linha and json.loads(linha)["texto"]
                else:
                    completadas.append(r["texto"][-90:])
            if erros:
                rejeitadas.append((f"{f}:{n}", erros, (r.get("texto") or "")[:80]))
                continue
            k = norm(r["texto"])
            if k in vistos:
                continue
            vistos.add(k)
            aceites.append(r)

    if "--verificar" in sys.argv:  # só valida, não escreve
        print(f"{documento or prog}: {len(aceites)} válidas · {len(rejeitadas)} rejeitadas · {len(completadas)} citações completadas na página seguinte")
        for onde, erros, txt in rejeitadas:
            print(f"  ✗ {onde}: {'; '.join(erros)} «{txt}»")
        return
    aceites.sort(key=lambda r: r["pagina"])
    novas = []
    for i, r in enumerate(aceites, 1):
        custo = r.get("custo_meur")
        novas.append({c: "" for c in campos} | {
            "id": f"{documento or prog}-{i:03d}", "programa": prog, "fonte_documento": documento,
            "tema": temas[r["tema"]],
            "texto": unicodedata.normalize("NFC", " ".join(r["texto"].split())), "fonte_pagina": str(r["pagina"]),
            "tipo": r["tipo"], "mensuravel": "sim" if r.get("mensuravel") else "nao",
            "indicador": r.get("indicador") or "", "meta": r.get("meta") or "", "prazo": str(r.get("prazo") or ""),
            "custo_meur": "" if custo in (None, "") else str(custo), "natureza": r["natureza"],
            "palavras_chave": "|".join(r.get("palavras_chave") or []),
        })
    linhas = [{c: l.get(c, "") for c in campos} for l in linhas if not do_alvo(l)] + novas
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter=";")
        w.writeheader()
        w.writerows(linhas)

    print(f"{documento or prog}: {len(novas)} promessas importadas · {len(rejeitadas)} rejeitadas · {len(completadas)} citações completadas")
    for onde, erros, txt in rejeitadas:
        print(f"  ✗ {onde}: {'; '.join(erros)} «{txt}»")


if __name__ == "__main__":
    main()
