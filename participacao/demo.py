"""Dados de demonstração/prova para o sistema de participação.

Cria um cenário completo e verificável:
- 10 utilizadores e 13 temas
- 5 propostas: em discussão, em votação, encerrada-aprovada, encerrada-rejeitada,
  e uma municipal (Cascais) em discussão
- adendas nos 4 estados (pendente, em votação, aceite, rejeitada)
- delegações global/tema/proposta, incluindo a cadeia diogo→carla→ana
- votos directos, comentários a favor/contra, fóruns de tema e action items

Uso:
    python3 demo.py            # povoa se a BD estiver vazia
    python3 demo.py --reset    # apaga a BD e reconstrói a demo
"""
import sys
import time
from pathlib import Path

import db

DIA = 86400


def _u(c, handle, nome, ts):
    c.execute("INSERT INTO users (handle, nome, criado) VALUES (?,?,?)",
              (handle, nome, ts))
    db.ledger_append(c, "user", {"handle": handle})
    return c.execute("SELECT id FROM users WHERE handle=?", (handle,)).fetchone()["id"]


def _prop(c, ts, **kw):
    cur = c.execute(
        "INSERT INTO propostas (titulo, resumo, articulado, tema_id, ambito, autor_id,"
        " estado, ligacao_lei, criada, votacao_aberta, votacao_fecho)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (kw["titulo"], kw["resumo"], kw.get("articulado", ""), kw["tema_id"],
         kw.get("ambito", "nacional"), kw["autor_id"], kw.get("estado", "discussao"),
         kw.get("ligacao_lei", ""), ts, kw.get("votacao_aberta"), kw.get("votacao_fecho")))
    db.ledger_append(c, "proposta", {"id": cur.lastrowid, "titulo": kw["titulo"]})
    return cur.lastrowid


def _com(c, ts, pid=None, tema_id=None, autor=None, tipo="neutro", texto=""):
    c.execute("INSERT INTO comentarios (proposta_id, tema_id, autor_id, tipo, texto,"
              " criado) VALUES (?,?,?,?,?,?)", (pid, tema_id, autor, tipo, texto, ts))
    db.ledger_append(c, "comentario", {"proposta": pid, "tema": tema_id, "tipo": tipo})


def _voto(c, ts, pid, uid, opcao):
    c.execute("INSERT INTO votos (proposta_id, user_id, opcao, criado) VALUES (?,?,?,?)",
              (pid, uid, opcao, ts))
    db.ledger_append(c, "voto", {"proposta": pid, "user": uid, "opcao": opcao})


def _deleg(c, ts, de, para, escopo):
    c.execute("INSERT INTO delegacoes (delegante_id, delegado_id, escopo, criada)"
              " VALUES (?,?,?,?)", (de, para, escopo, ts))
    db.ledger_append(c, "delegacao", {"de": de, "para": para, "escopo": escopo})


def _adenda(c, ts, pid, autor, titulo, texto, estado="proposta", fecho=None):
    cur = c.execute("INSERT INTO adendas (proposta_id, autor_id, titulo, texto, estado,"
                    " criada, votacao_fecho) VALUES (?,?,?,?,?,?,?)",
                    (pid, autor, titulo, texto, estado, ts, fecho))
    db.ledger_append(c, "adenda", {"id": cur.lastrowid, "proposta": pid,
                                   "estado": estado})
    return cur.lastrowid


def _voto_ad(c, ts, aid, uid, opcao):
    c.execute("INSERT INTO votos_adendas (adenda_id, user_id, opcao, criado)"
              " VALUES (?,?,?,?)", (aid, uid, opcao, ts))
    db.ledger_append(c, "voto_adenda", {"adenda": aid, "user": uid, "opcao": opcao})


def _acao(c, ts, pid, criador, titulo, resp=None, prazo=None, estado="aberto",
          descricao=""):
    c.execute("INSERT INTO action_items (proposta_id, titulo, descricao,"
              " responsavel_id, prazo, estado, criador_id, criado)"
              " VALUES (?,?,?,?,?,?,?,?)",
              (pid, titulo, descricao, resp, prazo, estado, criador, ts))
    db.ledger_append(c, "acao", {"proposta": pid, "titulo": titulo, "estado": estado})


def build():
    from main import TEMAS_BASE  # taxonomia partilhada
    c = db.conn()
    if c.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]:
        c.close()
        print("BD já tem dados — usa --reset para reconstruir a demo.")
        return
    t0 = time.time() - 30 * DIA      # a história começa há 30 dias

    # ---- utilizadores e temas
    nomes = [("ana", "Ana Martins"), ("bruno", "Bruno Costa"), ("carla", "Carla Pinto"),
             ("diogo", "Diogo Silva"), ("eva", "Eva Rodrigues"), ("nuno", "Nuno Amorim"),
             ("marta", "Marta Lopes"), ("pedro", "Pedro Nunes"), ("rita", "Rita Faria"),
             ("tiago", "Tiago Mendes")]
    U = {h: _u(c, h, n, t0) for h, n in nomes}
    for t in TEMAS_BASE:
        c.execute("INSERT INTO temas (nome) VALUES (?)", (t,))
    T = {r["nome"]: r["id"] for r in c.execute("SELECT * FROM temas")}

    # ---- delegações (cadeia diogo→carla→ana em Habitação via global da carla)
    _deleg(c, t0 + 1 * DIA, U["carla"], U["ana"], "global")
    _deleg(c, t0 + 1 * DIA, U["diogo"], U["carla"], f"tema:{T['Habitação']}")
    _deleg(c, t0 + 2 * DIA, U["rita"], U["ana"], f"tema:{T['Habitação']}")
    _deleg(c, t0 + 2 * DIA, U["pedro"], U["bruno"], "global")
    _deleg(c, t0 + 3 * DIA, U["tiago"], U["eva"], f"tema:{T['Educação']}")
    _deleg(c, t0 + 3 * DIA, U["marta"], U["nuno"], "global")

    # ================= P1: Habitação — EM VOTAÇÃO =================
    p1 = _prop(c, t0 + 4 * DIA,
               titulo="Isenção de IMT na primeira habitação própria até 250 mil euros",
               resumo="Alargar a isenção de IMT a todas as aquisições de primeira "
                      "habitação própria e permanente até 250.000 €, eliminando o "
                      "limite de idade dos 35 anos. Custo estimado: 180 M€/ano, "
                      "compensado pela receita de IMT sobre segundas habitações.",
               articulado="Artigo 1.º (Objecto)\nA presente lei alarga a isenção de "
                          "IMT na aquisição de primeira habitação própria e "
                          "permanente.\n\nArtigo 2.º (Âmbito)\nA isenção aplica-se a "
                          "aquisições até 250.000 €, independentemente da idade do "
                          "adquirente.",
               tema_id=T["Habitação"], autor_id=U["ana"], estado="votacao",
               ligacao_lei="https://www.parlamento.pt",
               votacao_aberta=time.time() - 2 * DIA,
               votacao_fecho=time.time() + 5 * DIA)
    _com(c, t0 + 5 * DIA, pid=p1, autor=U["diogo"], tipo="a_favor",
         texto="Remove uma barreira real à compra da primeira casa; o limite de "
               "idade era arbitrário.")
    _com(c, t0 + 5 * DIA, pid=p1, autor=U["marta"], tipo="a_favor",
         texto="Beneficia sobretudo quem sai tarde de casa dos pais por falta de "
               "rendimentos.")
    _com(c, t0 + 6 * DIA, pid=p1, autor=U["bruno"], tipo="contra",
         texto="Perda de receita municipal significativa sem garantia de descida de "
               "preços; pode até inflacioná-los.")
    _com(c, t0 + 6 * DIA, pid=p1, autor=U["pedro"], tipo="neutro",
         texto="Qual é o impacto estimado por município? Os pequenos concelhos "
               "dependem mais do IMT.")
    # votos directos (carla/diogo/rita não votam — seguem a ana por delegação)
    _voto(c, time.time() - 1.5 * DIA, p1, U["ana"], "sim")
    _voto(c, time.time() - 1.2 * DIA, p1, U["eva"], "sim")
    _voto(c, time.time() - 1.0 * DIA, p1, U["bruno"], "nao")
    _voto(c, time.time() - 0.5 * DIA, p1, U["nuno"], "abstencao")
    # adendas nos 4 estados
    a_pend = _adenda(c, t0 + 7 * DIA, p1, U["pedro"],
                     "Compensação aos municípios",
                     "O Orçamento do Estado compensa anualmente os municípios pela "
                     "receita de IMT perdida com esta isenção.")
    a_vot = _adenda(c, t0 + 7 * DIA, p1, U["bruno"],
                    "Obrigação de residência por 5 anos",
                    "O imóvel mantém-se residência própria e permanente do adquirente "
                    "durante 5 anos, sob pena de devolução do imposto isentado.",
                    estado="em_votacao", fecho=time.time() + 1 * DIA)
    _voto_ad(c, time.time() - 0.8 * DIA, a_vot, U["ana"], "sim")
    _voto_ad(c, time.time() - 0.6 * DIA, a_vot, U["bruno"], "sim")
    _voto_ad(c, time.time() - 0.4 * DIA, a_vot, U["nuno"], "nao")
    a_ok = _adenda(c, t0 + 8 * DIA, p1, U["eva"],
                   "Isenção de IMI no primeiro ano",
                   "Acresce isenção de IMI no primeiro ano de propriedade.",
                   estado="aceite")
    c.execute("UPDATE propostas SET articulado = articulado || ? WHERE id=?",
              ("\n\n[Adenda aceite] Isenção de IMI no primeiro ano\nAcresce isenção "
               "de IMI no primeiro ano de propriedade.", p1))
    _adenda(c, t0 + 8 * DIA, p1, U["tiago"],
            "Alargar a segundas habitações em territórios do interior",
            "A isenção aplica-se também a segundas habitações no interior.",
            estado="rejeitada")
    # action items
    _acao(c, t0 + 9 * DIA, p1, U["ana"], "Levantar receita de IMT por município (INE)",
          resp=U["diogo"], prazo="2026-06-05", estado="feito",
          descricao="Dados 2023-2025 para fundamentar a compensação.")
    _acao(c, t0 + 9 * DIA, p1, U["ana"], "Pedir parecer à ANMP",
          resp=U["pedro"], prazo="2026-06-25", estado="em_curso")
    _acao(c, t0 + 10 * DIA, p1, U["bruno"], "Preparar página de recolha de apoios (ILC)",
          prazo="2026-07-15")

    # ================= P2: Educação — EM DISCUSSÃO =================
    p2 = _prop(c, t0 + 12 * DIA,
               titulo="Programa nacional de literacia mediática nas escolas",
               resumo="Introduzir formação obrigatória em literacia mediática e "
                      "identificação de desinformação no 3.º ciclo, com avaliação "
                      "independente ao fim de três anos e formação prévia de "
                      "professores.",
               tema_id=T["Educação"], autor_id=U["eva"])
    _com(c, t0 + 13 * DIA, pid=p2, autor=U["tiago"], tipo="a_favor",
         texto="É a competência base da cidadania digital; quanto mais cedo melhor.")
    _com(c, t0 + 14 * DIA, pid=p2, autor=U["rita"], tipo="contra",
         texto="O currículo do 3.º ciclo já está sobrecarregado — à custa de que "
               "disciplina entra?")
    _com(c, t0 + 14 * DIA, pid=p2, autor=U["nuno"], tipo="neutro",
         texto="Há avaliação do piloto que existiu em algumas escolas? Convém partir "
               "dos dados.")
    _adenda(c, t0 + 15 * DIA, p2, U["nuno"],
            "Integrar em Cidadania e Desenvolvimento",
            "O programa funciona dentro da disciplina existente de Cidadania e "
            "Desenvolvimento, sem nova disciplina.")
    _acao(c, t0 + 15 * DIA, p2, U["eva"], "Reunir estudos sobre pilotos de literacia "
          "mediática em PT e na UE", resp=U["tiago"], prazo="2026-06-30",
          estado="em_curso")

    # ================= P3: Saúde — ENCERRADA, APROVADA =================
    p3 = _prop(c, t0 + 2 * DIA,
               titulo="Garantia de médico de família através da expansão das USF "
                      "modelo C",
               resumo="Plano trienal para atribuir médico de família a todos os "
                      "utentes inscritos, abrindo concursos para USF modelo C nas "
                      "áreas descobertas, com avaliação pública semestral.",
               tema_id=T["Saúde"], autor_id=U["bruno"], estado="encerrada",
               votacao_aberta=t0 + 16 * DIA, votacao_fecho=t0 + 19 * DIA)
    _com(c, t0 + 16 * DIA, pid=p3, autor=U["ana"], tipo="a_favor",
         texto="O modelo C já mostrou resultados; o problema é a velocidade de "
               "contratualização.")
    _com(c, t0 + 17 * DIA, pid=p3, autor=U["diogo"], tipo="contra",
         texto="Risco de drenar médicos das USF A/B para as C pelo diferencial "
               "remuneratório.")
    for h, op in [("bruno", "sim"), ("ana", "sim"), ("eva", "sim"), ("nuno", "sim"),
                  ("diogo", "nao"), ("marta", "abstencao")]:
        _voto(c, t0 + 18 * DIA, p3, U[h], op)
    db.ledger_append(c, "estado", {"proposta": p3, "estado": "encerrada",
                                   "motivo": "prazo"})
    _acao(c, t0 + 20 * DIA, p3, U["bruno"],
          "Converter em petição à AR (≥7.500 assinaturas)", resp=U["bruno"],
          prazo="2026-07-31", estado="em_curso",
          descricao="Resultado: aprovada na plataforma — segue para canal formal.")

    # ================= P4: Ambiente — ENCERRADA, REJEITADA =================
    p4 = _prop(c, t0 + 3 * DIA,
               titulo="Moratória a novas licenças de exploração de lítio",
               resumo="Suspender por cinco anos a atribuição de novas licenças de "
                      "prospecção e exploração de lítio até estar concluída a "
                      "avaliação ambiental estratégica nacional.",
               tema_id=T["Ambiente e Energia"], autor_id=U["carla"],
               estado="encerrada",
               votacao_aberta=t0 + 20 * DIA, votacao_fecho=t0 + 23 * DIA)
    for h, op in [("carla", "sim"), ("rita", "sim"), ("bruno", "nao"), ("ana", "nao"),
                  ("nuno", "nao"), ("eva", "abstencao")]:
        _voto(c, t0 + 22 * DIA, p4, U[h], op)
    db.ledger_append(c, "estado", {"proposta": p4, "estado": "encerrada",
                                   "motivo": "prazo"})

    # ================= P5: municipal (Cascais) — EM DISCUSSÃO =================
    p5 = _prop(c, t0 + 25 * DIA,
               titulo="Programa municipal de arrendamento acessível em Cascais",
               resumo="Afectar 10% das receitas de taxas turísticas do concelho a um "
                      "fundo municipal de arrendamento acessível para residentes com "
                      "rendimentos até ao 6.º decil.",
               tema_id=T["Habitação"], ambito="Cascais", autor_id=U["nuno"])
    _com(c, t0 + 26 * DIA, pid=p5, autor=U["marta"], tipo="a_favor",
         texto="Cascais tem das maiores pressões turísticas — faz sentido o retorno "
               "ficar no concelho.")

    # ---- fóruns de tema
    _com(c, t0 + 5 * DIA, tema_id=T["Habitação"], autor=U["nuno"],
         texto="Para além do IMT: licenciamento demora anos — devíamos atacar os "
               "prazos camarários.")
    _com(c, t0 + 6 * DIA, tema_id=T["Habitação"], autor=U["rita"],
         texto="E o IMI agravado para casas devolutas, está a ser aplicado?")
    _com(c, t0 + 9 * DIA, tema_id=T["Educação"], autor=U["eva"],
         texto="Faltam dados públicos sobre colocação de professores por escola.")
    _com(c, t0 + 11 * DIA, tema_id=T["Imigração"], autor=U["pedro"],
         texto="Os prazos da AIMA são o problema número um — propostas concretas?")

    db.ledger_append(c, "seed", {"users": len(U), "propostas": 5})
    c.commit()
    c.close()
    print(f"Demo criada: {len(U)} utilizadores, 5 propostas, 5 adendas, "
          f"6 delegações, votos, acções e fóruns.")


if __name__ == "__main__":
    if "--reset" in sys.argv and db.DB_PATH.exists():
        db.DB_PATH.unlink()
        print("BD apagada.")
    db.init()
    build()
