"""Agrega as votações de várias legislaturas para a vista de evolução.

Gera data/processed/evolucao.json com, por legislatura:
estatísticas, partidos presentes e matriz de alinhamento (acordos/total por par).

Uso: python3 etl/aggregate.py
"""
import json
from itertools import combinations
from pathlib import Path

BASE = Path(__file__).parent.parent
LEGS = [
    ("l8", "VIII", "1999–2002", "PS (Guterres II)", "1999-10-25", "2002-04-04"),
    ("l9", "IX", "2002–2005", "PSD/CDS-PP (Durão Barroso; Santana Lopes)", "2002-04-05", "2005-03-09"),
    ("l10", "X", "2005–2009", "PS (Sócrates I)", "2005-03-10", "2009-10-14"),
    ("l11", "XI", "2009–2011", "PS (Sócrates II)", "2009-10-15", "2011-06-19"),
    ("l12", "XII", "2011–2015", "PSD/CDS-PP (Passos Coelho)", "2011-06-20", "2015-10-22"),
    ("l13", "XIII", "2015–2019", "PS (Costa I, acordos à esquerda)", "2015-10-23", "2019-10-24"),
    ("l14", "XIV", "2019–2022", "PS (Costa II)", "2019-10-25", "2022-03-28"),
    ("l15", "XV", "2022–2024", "PS maioria absoluta (Costa III)", "2022-03-29", "2024-03-25"),
    ("l16", "XVI", "2024–2025", "PSD/CDS-PP — AD (Montenegro I)", "2024-03-26", "2025-06-02"),
    ("l17", "XVII", "2025–", "PSD/CDS-PP — AD (Montenegro II)", "2025-06-03", "9999-12-31"),
]

NORMALIZA = {"CDS": "CDS-PP", "Os Verdes": "PEV", "NINSC": "Ninsc",
             "N insc.": "Ninsc", "Ninsc.": "Ninsc", "IND": "Ninsc"}


def norm_sigla(s):
    return NORMALIZA.get(s, s)


def leg_da_data(data, default_key):
    """Atribui uma votação à legislatura pela data (iniciativas transitadas
    são votadas já na legislatura seguinte)."""
    if not data:
        return default_key
    for key, _, _, _, dt_ini, dt_fim in LEGS:
        if dt_ini <= data <= dt_fim:
            return key
    return default_key


def main():
    # 1ª passagem: agrupa todas as votações pela legislatura da sua data
    votos_por_leg = {key: [] for key, *_ in LEGS}
    regs_por_leg = {}
    for key, *_ in LEGS:
        f = BASE / "data" / "processed" / f"iniciativas_{key}.json"
        if not f.exists():
            print(f"aviso: falta {f.name}, ignorada")
            continue
        regs = json.loads(f.read_text(encoding="utf-8"))
        regs_por_leg[key] = regs
        for r in regs:
            for v in r["votacoes"]:
                votos_por_leg.setdefault(leg_da_data(v["data"], key), []).append(v)

    out = []
    for key, nome, periodo, governo, dt_ini, dt_fim in LEGS:
        if key not in regs_por_leg:
            continue
        regs = regs_por_leg[key]
        partidos = set()
        pares = {}      # "A|B" -> [acordos, total]
        sentidos = {}   # sigla -> {F,C,A}
        n_vot = n_det = 0
        if True:
            for v in votos_por_leg[key]:
                n_vot += 1
                m = {}
                for s in v["a_favor"]:
                    m[norm_sigla(s)] = "F"
                for s in v["contra"]:
                    m[norm_sigla(s)] = "C"
                for s in v["abstencao"]:
                    m[norm_sigla(s)] = "A"
                if not m:
                    continue
                n_det += 1
                partidos.update(m)
                for s, x in m.items():
                    sentidos.setdefault(s, {"F": 0, "C": 0, "A": 0})[x] += 1
                for a, b in combinations(sorted(m), 2):
                    p = pares.setdefault(f"{a}|{b}", [0, 0])
                    p[1] += 1
                    if m[a] == m[b]:
                        p[0] += 1
        aprov = sum(1 for r in regs if any(
            (v["resultado"] or "").startswith("Aprovado") for v in r["votacoes"]))
        out.append({
            "key": key, "nome": nome, "periodo": periodo, "governo": governo,
            "n_iniciativas": len(regs), "n_votacoes": n_vot,
            "n_votacoes_detalhe": n_det, "n_inis_aprovadas": aprov,
            "partidos": sorted(partidos),
            "pares": pares, "sentidos": sentidos,
        })
    dest = BASE / "data" / "processed" / "evolucao.json"
    dest.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB, {len(out)} legislaturas)")
    for o in out:
        print(f"  {o['nome']:>5} {o['periodo']:<10} inis={o['n_iniciativas']:<5} "
              f"vot.detalhe={o['n_votacoes_detalhe']:<6} partidos={','.join(o['partidos'])}")


if __name__ == "__main__":
    main()
