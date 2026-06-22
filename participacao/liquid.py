"""Resolução de delegações (democracia líquida).

Precedência: voto directo > delegação na proposta > delegação no tema > global.
Transitiva, com detecção de ciclos e profundidade máxima.
"""
import sqlite3

MAX_PROFUNDIDADE = 20


def delegacao_efectiva(c: sqlite3.Connection, user_id: int,
                       proposta_id: int, tema_id: int):
    """Delegado mais específico deste utilizador para esta proposta, ou None."""
    for escopo in (f"proposta:{proposta_id}", f"tema:{tema_id}", "global"):
        r = c.execute(
            "SELECT delegado_id FROM delegacoes WHERE delegante_id=? AND escopo=?",
            (user_id, escopo)).fetchone()
        if r:
            return r["delegado_id"]
    return None


def resolver_voto(c: sqlite3.Connection, user_id: int,
                  proposta_id: int, tema_id: int, votos_directos: dict):
    """Segue a cadeia de delegações até um voto directo.

    Devolve (votante_final_id | None, motivo) onde motivo ∈
    {'directo','delegado','sem_voto','ciclo','profundidade'}.
    """
    if user_id in votos_directos:
        return user_id, "directo"
    visitados = {user_id}
    actual = user_id
    for _ in range(MAX_PROFUNDIDADE):
        prox = delegacao_efectiva(c, actual, proposta_id, tema_id)
        if prox is None:
            return None, "sem_voto"
        if prox in visitados:
            return None, "ciclo"
        if prox in votos_directos:
            return prox, "delegado"
        visitados.add(prox)
        actual = prox
    return None, "profundidade"


def criaria_ciclo(c: sqlite3.Connection, delegante_id: int,
                  delegado_id: int, escopo: str) -> bool:
    """Verifica se delegante→delegado criaria um ciclo seguindo o MESMO escopo.

    (Conservador: cadeias mistas entre escopos são tratadas na contagem.)
    """
    visitados = {delegante_id}
    actual = delegado_id
    for _ in range(MAX_PROFUNDIDADE):
        if actual in visitados:
            return True
        visitados.add(actual)
        r = c.execute(
            "SELECT delegado_id FROM delegacoes WHERE delegante_id=? AND escopo=?",
            (actual, escopo)).fetchone()
        if not r:
            return False
        actual = r["delegado_id"]
    return True  # profundidade excessiva tratada como ciclo


def contar(c: sqlite3.Connection, proposta_id: int, tema_id: int,
           votos_directos: dict | None = None) -> dict:
    """Contagem com delegações resolvidas para todos os utilizadores.

    `votos_directos` permite reutilizar o motor para outras votações
    (ex.: adendas), resolvendo as delegações no contexto da proposta-mãe.
    """
    if votos_directos is None:
        votos_directos = {
            r["user_id"]: r["opcao"]
            for r in c.execute("SELECT user_id, opcao FROM votos WHERE proposta_id=?",
                               (proposta_id,))
        }
    users = [r["id"] for r in c.execute("SELECT id FROM users")]
    contagem = {"sim": 0, "nao": 0, "abstencao": 0}
    pesos = {}          # votante directo -> peso total (1 + delegações)
    nao_exercidos = {"sem_voto": 0, "ciclo": 0, "profundidade": 0}
    via_delegacao = 0
    for u in users:
        final, motivo = resolver_voto(c, u, proposta_id, tema_id, votos_directos)
        if final is None:
            nao_exercidos[motivo] += 1
            continue
        contagem[votos_directos[final]] += 1
        pesos[final] = pesos.get(final, 0) + 1
        if motivo == "delegado":
            via_delegacao += 1
    total = sum(contagem.values())
    return {
        "contagem": contagem,
        "total_exercidos": total,
        "votos_directos": len(votos_directos),
        "via_delegacao": via_delegacao,
        "nao_exercidos": nao_exercidos,
        "pesos_votantes": pesos,   # auditável: peso de cada votante directo
        "resultado": ("aprovada" if contagem["sim"] > contagem["nao"] else
                      "rejeitada" if contagem["nao"] > contagem["sim"] else "empate")
        if total else "sem_votos",
    }
