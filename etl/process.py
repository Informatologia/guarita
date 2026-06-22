"""Transforma os JSON oficiais da AR num dataset compacto para o dashboard.

Extrai, por iniciativa: tipo, número, título, autoria, e cada votação
(fase, data, resultado, sentido de voto por partido e por deputado individual).

Uso:
    python3 etl/process.py [L17] [data/raw] [data/processed]
"""
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

# Siglas reconhecidas (VIII–XVII Legislaturas)
SIGLAS = {"PSD", "PS", "CH", "IL", "BE", "PCP", "L", "PAN", "CDS-PP", "CDS",
          "JPP", "PEV", "Os Verdes", "L/TDA", "Ninsc", "NINSC", "N insc.",
          "Ninsc.", "IND"}

TAG_RE = re.compile(r"<[^>]+>")
SECT_RE = re.compile(
    r"(A Favor|Contra|Absten[cç][aã]o|Aus[eê]ncia[s]?)\s*:", re.IGNORECASE)

TEMAS = {
    "Habitação": ["habitação", "arrendamento", "renda", "alojamento local", "imt ", "casas"],
    "Saúde": ["saúde", "sns", "hospital", "médic", "enfermeir", "utente", "cuidados continuados"],
    "Educação": ["educação", "escola", "professor", "ensino", "propina", "estudante", "creche"],
    "Trabalho e Segurança Social": ["trabalho", "salário", "pensão", "pensões", "segurança social",
                                    "reforma antecipada", "subsídio", "laboral", "férias"],
    "Impostos e Finanças": ["irs", "irc", "iva", "imposto", "fiscal", "orçament", "taxa", "finanças"],
    "Justiça e Direitos": ["justiça", "tribunal", "penal", "crime", "corrupção", "direitos",
                           "liberdade", "igualdade", "discriminação"],
    "Imigração": ["imigra", "estrangeiro", "nacionalidade", "asilo", "fronteira", "aima"],
    "Ambiente e Energia": ["ambiente", "clima", "energia", "renováve", "água", "floresta",
                           "incêndio", "lítio", "poluição"],
    "Habitação Política e Estado": ["eleitoral", "partidos", "referendo", "autarquia",
                                    "descentralização", "região", "estado"],
    "Defesa e Segurança": ["defesa", "forças armadas", "polícia", "gnr", "psp", "segurança interna"],
    "Agricultura e Mar": ["agricultura", "pesca", "mar", "rural", "pecuária"],
    "Cultura e Comunicação": ["cultura", "património", "comunicação social", "media", "rtp"],
    "Animais": ["animal", "animais", "touradas", "veterinár"],
}


def strip_tags(s: str) -> str:
    return html.unescape(TAG_RE.sub("", s or "")).strip()


def norm(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def parse_detalhe(detalhe: str):
    """Converte o campo 'detalhe' (HTML) em sentidos de voto.

    Devolve {"a_favor": [...], "contra": [...], "abstencao": [...], "ausencia": [...]}
    onde cada lista contém siglas de GP e/ou nomes de deputados individuais.
    """
    if not detalhe:
        return None
    txt = norm(strip_tags(detalhe))
    parts = SECT_RE.split(txt)
    out = {"a_favor": [], "contra": [], "abstencao": [], "ausencia": []}
    key_map = {"a favor": "a_favor", "contra": "contra",
               "abstencao": "abstencao", "abstenção": "abstencao",
               "ausencia": "ausencia", "ausência": "ausencia",
               "ausencias": "ausencia", "ausências": "ausencia"}
    i = 1
    while i < len(parts) - 1:
        key = key_map.get(parts[i].strip().lower())
        vals = [v.strip() for v in parts[i + 1].split(",")]
        if key:
            out[key].extend(v for v in vals if v)
        i += 2
    return out


def split_partidos_deputados(lst):
    partidos, deputados = [], []
    for v in lst:
        if v in SIGLAS or v.upper() in SIGLAS:
            partidos.append("Ninsc" if v.upper() == "NINSC" else v)
        else:
            deputados.append(v)
    return partidos, deputados


def classifica_tema(titulo: str) -> str:
    t = titulo.lower()
    for tema, kws in TEMAS.items():
        if any(k in t for k in kws):
            return tema
    return "Outros"


def autores(ini):
    gps = [g.get("GP") for g in (ini.get("IniAutorGruposParlamentares") or []) if g.get("GP")]
    outros = ini.get("IniAutorOutros") or {}
    nome_outro = outros.get("nome")
    if gps:
        return gps, "GP"
    if nome_outro:
        return [nome_outro], "Outro"
    return [], "?"


def main():
    leg = sys.argv[1] if len(sys.argv) > 1 else "L17"
    raw_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent.parent / "data" / "raw"
    out_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).parent.parent / "data" / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    inis = json.load(open(raw_dir / f"iniciativas_{leg.lower()}.json"))

    # Partidos e lugares (deputados em efectividade), se houver Informação Base
    partidos, ativos = [], Counter()
    infobase = raw_dir / f"infobase_{leg.lower()}.json"
    if infobase.exists():
        info = json.load(open(infobase))
        for dep in info["Deputados"]:
            sit = dep.get("DepSituacao") or []
            atual = [s for s in sit if not s.get("sioDtFim")]
            if any(s.get("sioDes", "").startswith("Efetivo") for s in atual):
                gps = dep.get("DepGP") or []
                if gps:
                    ativos[gps[-1].get("gpSigla", "?")] += 1
        partidos = [{"sigla": g.get("sigla"), "nome": g.get("nome"),
                     "lugares": ativos.get(g.get("sigla"), 0)}
                    for g in info["GruposParlamentares"]]

    registos = []
    for ini in inis:
        gps, tipo_autor = autores(ini)
        titulo = norm(ini.get("IniTitulo") or "")
        votacoes = []
        for ev in (ini.get("IniEventos") or []):
            for v in (ev.get("Votacao") or []):
                det = parse_detalhe(v.get("detalhe"))
                unanime = (v.get("unanime") or "").lower() == "unanime"
                if det:
                    pf, df = split_partidos_deputados(det["a_favor"])
                    pc, dc = split_partidos_deputados(det["contra"])
                    pa, da = split_partidos_deputados(det["abstencao"])
                else:
                    pf = pc = pa = df = dc = da = []
                votacoes.append({
                    "fase": ev.get("Fase"),
                    "data": v.get("data"),
                    "resultado": v.get("resultado"),
                    "unanime": unanime,
                    "a_favor": pf, "contra": pc, "abstencao": pa,
                    "dep_a_favor": df, "dep_contra": dc, "dep_abstencao": da,
                })
        registos.append({
            "id": ini.get("IniId"),
            "tipo": ini.get("IniDescTipo"),
            "nr": ini.get("IniNr"),
            "leg": ini.get("IniLeg"),
            "titulo": titulo,
            "tema": classifica_tema(titulo),
            "autores": gps,
            "tipo_autor": tipo_autor,
            "link": ini.get("IniLinkTexto"),
            "votacoes": votacoes,
        })

    (out_dir / f"iniciativas_{leg.lower()}.json").write_text(
        json.dumps(registos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if partidos:
        (out_dir / f"partidos_{leg.lower()}.json").write_text(
            json.dumps(partidos, ensure_ascii=False, indent=1), encoding="utf-8")

    com_votacao = [r for r in registos if r["votacoes"]]
    com_detalhe = [r for r in registos
                   if any(v["a_favor"] or v["contra"] or v["abstencao"] for v in r["votacoes"])]
    print(f"{leg}: {len(registos)} iniciativas | {len(com_votacao)} com votação "
          f"| {len(com_detalhe)} com detalhe por partido")
    print("Lugares por GP:", dict(ativos))


if __name__ == "__main__":
    main()
