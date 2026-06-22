"""Teste ponta-a-ponta do sistema de participação/votação/delegação.

Correr: python3 test_api.py   (usa uma base de dados temporária)
"""
import os
import tempfile
import time
from pathlib import Path

os.environ["PARTICIPACAO_DEMO"] = "0"                 # mundo mínimo próprio
import db                                              # noqa: E402
db.DB_PATH = Path(tempfile.mkdtemp()) / "teste.db"    # antes de importar main

import main  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

cl = TestClient(main.app)


def fixture():
    """Mundo mínimo: 6 utilizadores, temas, P1 (Habitação, em votação), P2."""
    c = db.conn()
    now = time.time()
    for h, n in [("ana", "Ana Martins"), ("bruno", "Bruno Costa"),
                 ("carla", "Carla Pinto"), ("diogo", "Diogo Silva"),
                 ("eva", "Eva Rodrigues"), ("nuno", "Nuno Amorim")]:
        c.execute("INSERT INTO users (handle, nome, criado) VALUES (?,?,?)",
                  (h, n, now))
    for t in main.TEMAS_BASE:
        c.execute("INSERT INTO temas (nome) VALUES (?)", (t,))
    hab = c.execute("SELECT id FROM temas WHERE nome='Habitação'").fetchone()["id"]
    edu = c.execute("SELECT id FROM temas WHERE nome='Educação'").fetchone()["id"]
    ana = c.execute("SELECT id FROM users WHERE handle='ana'").fetchone()["id"]
    eva = c.execute("SELECT id FROM users WHERE handle='eva'").fetchone()["id"]
    c.execute("INSERT INTO propostas (titulo, resumo, tema_id, autor_id, estado,"
              " votacao_aberta, votacao_fecho, criada) VALUES (?,?,?,?,?,?,?,?)",
              ("Isenção de IMT na primeira habitação própria até 250 mil euros",
               "Alargar a isenção de IMT até 250.000 € sem limite de idade.",
               hab, ana, "votacao", now, now + 72 * 3600, now))
    c.execute("INSERT INTO propostas (titulo, resumo, tema_id, autor_id, criada)"
              " VALUES (?,?,?,?,?)",
              ("Programa nacional de literacia mediática nas escolas",
               "Formação obrigatória em literacia mediática no 3.º ciclo.",
               edu, eva, now))
    db.ledger_append(c, "seed", {"fixture": "teste"})
    c.commit()
    c.close()


fixture()


def call(m, p, user=None, **kw):
    h = {"X-User": user} if user else {}
    r = cl.request(m, p, headers=h, **kw)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, r.text


def run():
    # votos directos
    assert call("POST", "/api/propostas/1/voto", "ana", json={"opcao": "sim"})[0] == 201
    assert call("POST", "/api/propostas/1/voto", "bruno", json={"opcao": "nao"})[0] == 201

    temas = call("GET", "/api/temas")[1]
    hab = [t for t in temas if t["nome"] == "Habitação"][0]["id"]

    # cadeia: eva →(proposta) diogo →(tema) carla →(global) ana[votou sim]
    call("POST", "/api/delegacoes", "carla", json={"delegado": "ana", "escopo": "global"})
    call("POST", "/api/delegacoes", "diogo", json={"delegado": "carla", "escopo": f"tema:{hab}"})
    call("POST", "/api/delegacoes", "eva", json={"delegado": "diogo", "escopo": "proposta:1"})

    # ciclos e auto-delegação rejeitados
    assert call("POST", "/api/delegacoes", "ana",
                json={"delegado": "carla", "escopo": "global"})[0] == 409
    assert call("POST", "/api/delegacoes", "ana",
                json={"delegado": "ana", "escopo": "global"})[0] == 400

    res = call("GET", "/api/propostas/1/resultado")[1]
    assert res["contagem"] == {"sim": 4, "nao": 1, "abstencao": 0}
    assert res["pesos_votantes"] == {"ana": 4, "bruno": 1}
    assert res["via_delegacao"] == 3

    # precedência: delegação na proposta vence a global
    call("POST", "/api/delegacoes", "eva", json={"delegado": "bruno", "escopo": "global"})
    assert call("GET", "/api/propostas/1/resultado")[1]["contagem"]["sim"] == 4

    # voto directo vence delegação
    call("POST", "/api/propostas/1/voto", "eva", json={"opcao": "abstencao"})
    assert call("GET", "/api/propostas/1/resultado")[1]["contagem"] == \
        {"sim": 3, "nao": 1, "abstencao": 1}

    # revogação corta a cadeia (carla e diogo ficam sem voto)
    ds = call("GET", "/api/delegacoes", "carla")[1]
    call("DELETE", f"/api/delegacoes/{ds['minhas'][0]['id']}", "carla")
    res = call("GET", "/api/propostas/1/resultado")[1]
    assert res["contagem"] == {"sim": 1, "nao": 1, "abstencao": 1}
    assert res["nao_exercidos"]["sem_voto"] == 3

    # discussão e permissões
    assert call("POST", "/api/propostas/1/comentarios", "diogo",
                json={"texto": "Alarga o acesso à habitação.", "tipo": "a_favor"})[0] == 201
    assert call("POST", f"/api/temas/{hab}/comentarios", "nuno",
                json={"texto": "Discutir o licenciamento."})[0] == 201
    assert call("POST", "/api/propostas/2/abrir_votacao", "nuno",
                json={"duracao_horas": 1})[0] == 403   # não é autor
    assert call("POST", "/api/propostas/2/abrir_votacao", "eva",
                json={"duracao_horas": 1})[0] == 200

    # adendas: criar, votar com delegação, decidir, incorporar
    sc, a = call("POST", "/api/propostas/1/adendas", "bruno",
                 json={"titulo": "Manter residência 5 anos",
                       "texto": "O imóvel mantém-se residência própria durante 5 anos."})
    assert sc == 201
    aid = a["id"]
    assert call("POST", f"/api/adendas/{aid}/abrir_votacao", "bruno",
                json={})[0] == 403          # só o autor da proposta
    assert call("POST", f"/api/adendas/{aid}/abrir_votacao", "ana",
                json={"duracao_horas": 24})[0] == 200
    call("POST", f"/api/adendas/{aid}/voto", "ana", json={"opcao": "sim"})
    call("POST", f"/api/adendas/{aid}/voto", "diogo", json={"opcao": "nao"})
    res = call("GET", f"/api/adendas/{aid}/resultado")[1]
    # eva delegou em diogo no âmbito desta proposta -> segue o "não" dele
    assert res["contagem"] == {"sim": 1, "nao": 2, "abstencao": 0}
    assert res["via_delegacao"] == 1
    sc, a2 = call("POST", "/api/propostas/1/adendas", "eva",
                  json={"titulo": "Isenção de IMI no 1.º ano",
                        "texto": "Acresce isenção de IMI no primeiro ano."})
    assert call("POST", f"/api/adendas/{a2['id']}/decidir", "ana",
                json={"decisao": "aceite"})[0] == 200
    p = call("GET", "/api/propostas/1")[1]
    assert "[Adenda aceite]" in p["articulado"] and len(p["adendas"]) == 2

    # action items
    sc, ac = call("POST", "/api/propostas/1/acoes", "ana",
                  json={"titulo": "Pedir parecer à ANMP", "responsavel": "diogo",
                        "prazo": "2026-07-01"})
    assert sc == 201
    assert call("PATCH", f"/api/acoes/{ac['id']}", "diogo",
                json={"estado": "em_curso"})[0] == 200
    minhas = call("GET", "/api/acoes", "diogo")[1]
    assert len(minhas) == 1 and minhas[0]["estado"] == "em_curso"

    # votações abertas (proposta 2 aberta acima + adenda 1)
    v = call("GET", "/api/votacoes")[1]
    assert len(v["adendas"]) == 1

    # assistente IA (modo offline sem chave)
    r = call("POST", "/api/ai/assistir", "ana",
             json={"tipo": "clarificar", "texto": "Acabar com o IMT para jovens."})[1]
    assert r["modo"] in ("offline", "ia") and len(r["resposta"]) > 50
    r = call("POST", "/api/ai/assistir", "ana",
             json={"tipo": "resumo_debate", "proposta_id": 1})[1]
    assert "favor" in r["resposta"].lower()

    # ledger íntegro; adulteração detectada
    assert call("GET", "/api/ledger/verify")[1]["valido"]
    c = db.conn()
    c.execute("UPDATE ledger SET payload=replace(payload,'sim','nao') WHERE tipo='voto'")
    c.commit(); c.close()
    assert not call("GET", "/api/ledger/verify")[1]["valido"]

    print("TODOS OS TESTES PASSARAM ✔")


if __name__ == "__main__":
    run()
