"""Democracia PT — camada de participação (protótipo).

FastAPI + SQLite + livro-razão hash-chain + democracia líquida.
Correr: uvicorn main:app --reload
"""
import os
import time
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import ai
import db
import liquid

app = FastAPI(title="Democracia PT — Participação", version="0.1")

TEMAS_BASE = [
    "Habitação", "Saúde", "Educação", "Trabalho e Segurança Social",
    "Impostos e Finanças", "Justiça e Direitos", "Imigração",
    "Ambiente e Energia", "Defesa e Segurança", "Agricultura e Mar",
    "Cultura e Comunicação", "Animais", "Outros",
]


# ---------------------------------------------------------------- modelos
class UserIn(BaseModel):
    handle: str = Field(min_length=2, max_length=30, pattern=r"^[a-z0-9_.-]+$")
    nome: str = Field(min_length=2, max_length=80)


class PropostaIn(BaseModel):
    titulo: str = Field(min_length=8, max_length=200)
    resumo: str = Field(min_length=20, max_length=2000)
    articulado: str = ""
    tema_id: int
    ambito: str = "nacional"
    ligacao_lei: str = ""


class ComentarioIn(BaseModel):
    texto: str = Field(min_length=2, max_length=4000)
    tipo: str = Field(default="neutro", pattern="^(a_favor|contra|neutro)$")
    parent_id: Optional[int] = None


class VotoIn(BaseModel):
    opcao: str = Field(pattern="^(sim|nao|abstencao)$")


class DelegacaoIn(BaseModel):
    delegado: str                      # handle
    escopo: str = Field(pattern=r"^(global|tema:\d+|proposta:\d+)$")


class VotacaoIn(BaseModel):
    duracao_horas: float = Field(default=72, gt=0, le=24 * 30)


class AdendaIn(BaseModel):
    titulo: str = Field(min_length=5, max_length=160)
    texto: str = Field(min_length=10, max_length=6000)


class DecisaoIn(BaseModel):
    decisao: str = Field(pattern="^(aceite|rejeitada)$")


class AcaoIn(BaseModel):
    titulo: str = Field(min_length=3, max_length=200)
    descricao: str = ""
    responsavel: Optional[str] = None     # handle
    prazo: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")


class AcaoPatch(BaseModel):
    estado: Optional[str] = Field(default=None, pattern="^(aberto|em_curso|feito)$")
    responsavel: Optional[str] = None
    prazo: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")


class AiIn(BaseModel):
    tipo: str = Field(pattern="^(clarificar|articulado|definicao|resumo_debate)$")
    texto: str = Field(default="", max_length=12000)
    proposta_id: Optional[int] = None


# ---------------------------------------------------------------- helpers
def get_db():
    c = db.conn()
    try:
        yield c
    finally:
        c.close()


def auth(x_user: str = Header(..., description="handle do utilizador (demo)"),
         c=Depends(get_db)) -> dict:
    r = c.execute("SELECT * FROM users WHERE handle=?", (x_user,)).fetchone()
    if not r:
        raise HTTPException(401, f"utilizador '{x_user}' desconhecido")
    return dict(r)


def row_user(c, uid):
    r = c.execute("SELECT handle, nome FROM users WHERE id=?", (uid,)).fetchone()
    return {"handle": r["handle"], "nome": r["nome"]} if r else None


def fecha_se_expirada(c, p) -> dict:
    p = dict(p)
    if p["estado"] == "votacao" and p["votacao_fecho"] and time.time() > p["votacao_fecho"]:
        c.execute("UPDATE propostas SET estado='encerrada' WHERE id=?", (p["id"],))
        db.ledger_append(c, "estado", {"proposta": p["id"], "estado": "encerrada",
                                       "motivo": "prazo"})
        c.commit()
        p["estado"] = "encerrada"
    return p


# ---------------------------------------------------------------- users
@app.post("/api/users", status_code=201)
def criar_user(u: UserIn, c=Depends(get_db)):
    try:
        cur = c.execute("INSERT INTO users (handle, nome, criado) VALUES (?,?,?)",
                        (u.handle, u.nome, time.time()))
    except Exception:
        raise HTTPException(409, "handle já existe")
    db.ledger_append(c, "user", {"id": cur.lastrowid, "handle": u.handle})
    c.commit()
    return {"id": cur.lastrowid, "handle": u.handle, "nome": u.nome}


@app.get("/api/users")
def listar_users(c=Depends(get_db)):
    return [dict(r) for r in c.execute(
        "SELECT id, handle, nome FROM users ORDER BY handle")]


# ---------------------------------------------------------------- temas
@app.get("/api/temas")
def listar_temas(c=Depends(get_db)):
    return [dict(r) for r in c.execute("""
        SELECT t.id, t.nome,
               (SELECT COUNT(*) FROM propostas p WHERE p.tema_id=t.id) AS propostas,
               (SELECT COUNT(*) FROM comentarios cm WHERE cm.tema_id=t.id) AS comentarios
        FROM temas t ORDER BY t.nome""")]


@app.get("/api/temas/{tema_id}")
def tema_detalhe(tema_id: int, c=Depends(get_db)):
    t = c.execute("SELECT * FROM temas WHERE id=?", (tema_id,)).fetchone()
    if not t:
        raise HTTPException(404)
    coms = [dict(r) | {"autor": row_user(c, r["autor_id"])} for r in c.execute(
        "SELECT * FROM comentarios WHERE tema_id=? ORDER BY criado", (tema_id,))]
    props = [dict(r) for r in c.execute(
        "SELECT id, titulo, estado FROM propostas WHERE tema_id=? ORDER BY criada DESC",
        (tema_id,))]
    return dict(t) | {"comentarios": coms, "propostas": props}


@app.post("/api/temas/{tema_id}/comentarios", status_code=201)
def comentar_tema(tema_id: int, com: ComentarioIn, user=Depends(auth), c=Depends(get_db)):
    if not c.execute("SELECT 1 FROM temas WHERE id=?", (tema_id,)).fetchone():
        raise HTTPException(404)
    cur = c.execute(
        "INSERT INTO comentarios (tema_id, parent_id, autor_id, tipo, texto, criado)"
        " VALUES (?,?,?,?,?,?)",
        (tema_id, com.parent_id, user["id"], com.tipo, com.texto, time.time()))
    db.ledger_append(c, "comentario_tema", {"id": cur.lastrowid, "tema": tema_id,
                                            "autor": user["handle"]})
    c.commit()
    return {"id": cur.lastrowid}


# ---------------------------------------------------------------- propostas
@app.post("/api/propostas", status_code=201)
def criar_proposta(p: PropostaIn, user=Depends(auth), c=Depends(get_db)):
    if not c.execute("SELECT 1 FROM temas WHERE id=?", (p.tema_id,)).fetchone():
        raise HTTPException(400, "tema inexistente")
    cur = c.execute(
        "INSERT INTO propostas (titulo, resumo, articulado, tema_id, ambito,"
        " autor_id, ligacao_lei, criada) VALUES (?,?,?,?,?,?,?,?)",
        (p.titulo, p.resumo, p.articulado, p.tema_id, p.ambito,
         user["id"], p.ligacao_lei, time.time()))
    db.ledger_append(c, "proposta", {"id": cur.lastrowid, "titulo": p.titulo,
                                     "autor": user["handle"]})
    c.commit()
    return {"id": cur.lastrowid, "estado": "discussao"}


@app.get("/api/propostas")
def listar_propostas(tema: Optional[int] = None, estado: Optional[str] = None,
                     c=Depends(get_db)):
    q = ("SELECT p.*, t.nome AS tema FROM propostas p JOIN temas t ON t.id=p.tema_id"
         " WHERE 1=1")
    args = []
    if tema:
        q += " AND p.tema_id=?"; args.append(tema)
    if estado:
        q += " AND p.estado=?"; args.append(estado)
    q += " ORDER BY p.criada DESC"
    out = []
    for r in c.execute(q, args):
        p = fecha_se_expirada(c, r)
        p["autor"] = row_user(c, p["autor_id"])
        out.append(p)
    return out


@app.get("/api/propostas/{pid}")
def proposta_detalhe(pid: int, c=Depends(get_db)):
    r = c.execute(
        "SELECT p.*, t.nome AS tema FROM propostas p JOIN temas t ON t.id=p.tema_id"
        " WHERE p.id=?", (pid,)).fetchone()
    if not r:
        raise HTTPException(404)
    p = fecha_se_expirada(c, r)
    p["autor"] = row_user(c, p["autor_id"])
    p["comentarios"] = [dict(x) | {"autor": row_user(c, x["autor_id"])} for x in c.execute(
        "SELECT * FROM comentarios WHERE proposta_id=? ORDER BY criado", (pid,))]
    p["n_votos_directos"] = c.execute(
        "SELECT COUNT(*) AS n FROM votos WHERE proposta_id=?", (pid,)).fetchone()["n"]
    p["adendas"] = [adenda_out(c, a) for a in c.execute(
        "SELECT * FROM adendas WHERE proposta_id=? ORDER BY criada", (pid,))]
    p["acoes"] = [acao_out(c, a) for a in c.execute(
        "SELECT * FROM action_items WHERE proposta_id=? ORDER BY criado", (pid,))]
    return p


@app.post("/api/propostas/{pid}/comentarios", status_code=201)
def comentar_proposta(pid: int, com: ComentarioIn, user=Depends(auth), c=Depends(get_db)):
    p = c.execute("SELECT estado FROM propostas WHERE id=?", (pid,)).fetchone()
    if not p:
        raise HTTPException(404)
    if p["estado"] == "encerrada":
        raise HTTPException(409, "proposta encerrada")
    cur = c.execute(
        "INSERT INTO comentarios (proposta_id, parent_id, autor_id, tipo, texto, criado)"
        " VALUES (?,?,?,?,?,?)",
        (pid, com.parent_id, user["id"], com.tipo, com.texto, time.time()))
    db.ledger_append(c, "comentario", {"id": cur.lastrowid, "proposta": pid,
                                       "autor": user["handle"], "tipo": com.tipo})
    c.commit()
    return {"id": cur.lastrowid}


@app.post("/api/propostas/{pid}/abrir_votacao")
def abrir_votacao(pid: int, v: VotacaoIn, user=Depends(auth), c=Depends(get_db)):
    p = c.execute("SELECT * FROM propostas WHERE id=?", (pid,)).fetchone()
    if not p:
        raise HTTPException(404)
    if p["autor_id"] != user["id"]:
        raise HTTPException(403, "só o autor pode abrir a votação")
    if p["estado"] != "discussao":
        raise HTTPException(409, f"estado actual: {p['estado']}")
    fecho = time.time() + v.duracao_horas * 3600
    c.execute("UPDATE propostas SET estado='votacao', votacao_aberta=?, votacao_fecho=?"
              " WHERE id=?", (time.time(), fecho, pid))
    db.ledger_append(c, "estado", {"proposta": pid, "estado": "votacao",
                                   "fecho": fecho})
    c.commit()
    return {"estado": "votacao", "fecho": fecho}


@app.post("/api/propostas/{pid}/encerrar")
def encerrar(pid: int, user=Depends(auth), c=Depends(get_db)):
    p = c.execute("SELECT * FROM propostas WHERE id=?", (pid,)).fetchone()
    if not p:
        raise HTTPException(404)
    if p["autor_id"] != user["id"]:
        raise HTTPException(403)
    if p["estado"] != "votacao":
        raise HTTPException(409, f"estado actual: {p['estado']}")
    c.execute("UPDATE propostas SET estado='encerrada' WHERE id=?", (pid,))
    db.ledger_append(c, "estado", {"proposta": pid, "estado": "encerrada",
                                   "motivo": "autor"})
    c.commit()
    return {"estado": "encerrada"}


@app.post("/api/propostas/{pid}/voto", status_code=201)
def votar(pid: int, voto: VotoIn, user=Depends(auth), c=Depends(get_db)):
    p = fecha_se_expirada(c, c.execute(
        "SELECT * FROM propostas WHERE id=?", (pid,)).fetchone() or {})
    if not p:
        raise HTTPException(404)
    if p["estado"] != "votacao":
        raise HTTPException(409, "a proposta não está em votação")
    c.execute("INSERT INTO votos (proposta_id, user_id, opcao, criado) VALUES (?,?,?,?)"
              " ON CONFLICT(proposta_id, user_id) DO UPDATE SET opcao=?, criado=?",
              (pid, user["id"], voto.opcao, time.time(), voto.opcao, time.time()))
    db.ledger_append(c, "voto", {"proposta": pid, "user": user["handle"],
                                 "opcao": voto.opcao})
    c.commit()
    return {"ok": True, "opcao": voto.opcao}


@app.get("/api/propostas/{pid}/resultado")
def resultado(pid: int, c=Depends(get_db)):
    p = c.execute("SELECT * FROM propostas WHERE id=?", (pid,)).fetchone()
    if not p:
        raise HTTPException(404)
    if p["estado"] == "discussao":
        raise HTTPException(409, "votação ainda não aberta")
    res = liquid.contar(c, pid, p["tema_id"])
    res["pesos_votantes"] = {
        row_user(c, int(uid))["handle"]: peso
        for uid, peso in res["pesos_votantes"].items()
    }
    res["estado"] = p["estado"]
    return res


# ---------------------------------------------------------------- delegações
@app.post("/api/delegacoes", status_code=201)
def delegar(d: DelegacaoIn, user=Depends(auth), c=Depends(get_db)):
    alvo = c.execute("SELECT id FROM users WHERE handle=?", (d.delegado,)).fetchone()
    if not alvo:
        raise HTTPException(404, "delegado desconhecido")
    if alvo["id"] == user["id"]:
        raise HTTPException(400, "não podes delegar em ti próprio")
    if d.escopo.startswith("tema:") and not c.execute(
            "SELECT 1 FROM temas WHERE id=?", (d.escopo[5:],)).fetchone():
        raise HTTPException(400, "tema inexistente")
    if d.escopo.startswith("proposta:") and not c.execute(
            "SELECT 1 FROM propostas WHERE id=?", (d.escopo[9:],)).fetchone():
        raise HTTPException(400, "proposta inexistente")
    if liquid.criaria_ciclo(c, user["id"], alvo["id"], d.escopo):
        raise HTTPException(409, "esta delegação criaria um ciclo")
    c.execute("INSERT INTO delegacoes (delegante_id, delegado_id, escopo, criada)"
              " VALUES (?,?,?,?) ON CONFLICT(delegante_id, escopo)"
              " DO UPDATE SET delegado_id=?, criada=?",
              (user["id"], alvo["id"], d.escopo, time.time(), alvo["id"], time.time()))
    db.ledger_append(c, "delegacao", {"de": user["handle"], "para": d.delegado,
                                      "escopo": d.escopo})
    c.commit()
    return {"ok": True}


@app.get("/api/delegacoes")
def minhas_delegacoes(user=Depends(auth), c=Depends(get_db)):
    minhas = [dict(r) | {"delegado": row_user(c, r["delegado_id"])} for r in c.execute(
        "SELECT * FROM delegacoes WHERE delegante_id=?", (user["id"],))]
    recebidas = c.execute(
        "SELECT escopo, COUNT(*) AS n FROM delegacoes WHERE delegado_id=?"
        " GROUP BY escopo", (user["id"],)).fetchall()
    return {"minhas": minhas, "recebidas": [dict(r) for r in recebidas]}


@app.delete("/api/delegacoes/{did}")
def revogar(did: int, user=Depends(auth), c=Depends(get_db)):
    r = c.execute("SELECT * FROM delegacoes WHERE id=? AND delegante_id=?",
                  (did, user["id"])).fetchone()
    if not r:
        raise HTTPException(404)
    c.execute("DELETE FROM delegacoes WHERE id=?", (did,))
    db.ledger_append(c, "revogacao", {"de": user["handle"], "escopo": r["escopo"]})
    c.commit()
    return {"ok": True}


# ---------------------------------------------------------------- adendas
def adenda_fecha_se_expirada(c, a) -> dict:
    """Fecha a votação da adenda no fim do prazo: aceite se sim>não."""
    a = dict(a)
    if a["estado"] == "em_votacao" and a["votacao_fecho"] and time.time() > a["votacao_fecho"]:
        p = c.execute("SELECT tema_id FROM propostas WHERE id=?",
                      (a["proposta_id"],)).fetchone()
        votos = {r["user_id"]: r["opcao"] for r in c.execute(
            "SELECT user_id, opcao FROM votos_adendas WHERE adenda_id=?", (a["id"],))}
        res = liquid.contar(c, a["proposta_id"], p["tema_id"], votos_directos=votos)
        novo = "aceite" if res["resultado"] == "aprovada" else "rejeitada"
        c.execute("UPDATE adendas SET estado=? WHERE id=?", (novo, a["id"]))
        db.ledger_append(c, "adenda_estado", {"adenda": a["id"], "estado": novo,
                                              "motivo": "prazo"})
        c.commit()
        a["estado"] = novo
    return a


def adenda_out(c, a) -> dict:
    a = adenda_fecha_se_expirada(c, a)
    a["autor"] = row_user(c, a["autor_id"])
    a["n_votos"] = c.execute("SELECT COUNT(*) AS n FROM votos_adendas WHERE adenda_id=?",
                             (a["id"],)).fetchone()["n"]
    return a


@app.post("/api/propostas/{pid}/adendas", status_code=201)
def criar_adenda(pid: int, ad: AdendaIn, user=Depends(auth), c=Depends(get_db)):
    p = c.execute("SELECT estado FROM propostas WHERE id=?", (pid,)).fetchone()
    if not p:
        raise HTTPException(404)
    if p["estado"] == "encerrada":
        raise HTTPException(409, "proposta encerrada")
    cur = c.execute("INSERT INTO adendas (proposta_id, autor_id, titulo, texto, criada)"
                    " VALUES (?,?,?,?,?)", (pid, user["id"], ad.titulo, ad.texto,
                                            time.time()))
    db.ledger_append(c, "adenda", {"id": cur.lastrowid, "proposta": pid,
                                   "autor": user["handle"], "titulo": ad.titulo})
    c.commit()
    return {"id": cur.lastrowid, "estado": "proposta"}


def _adenda_e_autor_proposta(c, aid, user):
    a = c.execute("SELECT * FROM adendas WHERE id=?", (aid,)).fetchone()
    if not a:
        raise HTTPException(404)
    p = c.execute("SELECT * FROM propostas WHERE id=?", (a["proposta_id"],)).fetchone()
    if p["autor_id"] != user["id"]:
        raise HTTPException(403, "só o autor da proposta pode decidir adendas")
    return a, p


@app.post("/api/adendas/{aid}/decidir")
def decidir_adenda(aid: int, d: DecisaoIn, user=Depends(auth), c=Depends(get_db)):
    a, _ = _adenda_e_autor_proposta(c, aid, user)
    if a["estado"] not in ("proposta",):
        raise HTTPException(409, f"estado actual: {a['estado']}")
    c.execute("UPDATE adendas SET estado=? WHERE id=?", (d.decisao, aid))
    if d.decisao == "aceite":   # incorpora no articulado
        c.execute("UPDATE propostas SET articulado = articulado || ? WHERE id=?",
                  (f"\n\n[Adenda aceite] {a['titulo']}\n{a['texto']}", a["proposta_id"]))
    db.ledger_append(c, "adenda_estado", {"adenda": aid, "estado": d.decisao,
                                          "por": user["handle"]})
    c.commit()
    return {"estado": d.decisao}


@app.post("/api/adendas/{aid}/abrir_votacao")
def abrir_votacao_adenda(aid: int, v: VotacaoIn, user=Depends(auth), c=Depends(get_db)):
    a, _ = _adenda_e_autor_proposta(c, aid, user)
    if a["estado"] != "proposta":
        raise HTTPException(409, f"estado actual: {a['estado']}")
    fecho = time.time() + v.duracao_horas * 3600
    c.execute("UPDATE adendas SET estado='em_votacao', votacao_fecho=? WHERE id=?",
              (fecho, aid))
    db.ledger_append(c, "adenda_estado", {"adenda": aid, "estado": "em_votacao",
                                          "fecho": fecho})
    c.commit()
    return {"estado": "em_votacao", "fecho": fecho}


@app.post("/api/adendas/{aid}/voto", status_code=201)
def votar_adenda(aid: int, voto: VotoIn, user=Depends(auth), c=Depends(get_db)):
    a = c.execute("SELECT * FROM adendas WHERE id=?", (aid,)).fetchone()
    if not a:
        raise HTTPException(404)
    a = adenda_fecha_se_expirada(c, a)
    if a["estado"] != "em_votacao":
        raise HTTPException(409, "a adenda não está em votação")
    c.execute("INSERT INTO votos_adendas (adenda_id, user_id, opcao, criado)"
              " VALUES (?,?,?,?) ON CONFLICT(adenda_id, user_id)"
              " DO UPDATE SET opcao=?, criado=?",
              (aid, user["id"], voto.opcao, time.time(), voto.opcao, time.time()))
    db.ledger_append(c, "voto_adenda", {"adenda": aid, "user": user["handle"],
                                        "opcao": voto.opcao})
    c.commit()
    return {"ok": True}


@app.get("/api/adendas/{aid}/resultado")
def resultado_adenda(aid: int, c=Depends(get_db)):
    a = c.execute("SELECT * FROM adendas WHERE id=?", (aid,)).fetchone()
    if not a:
        raise HTTPException(404)
    if a["estado"] == "proposta":
        raise HTTPException(409, "votação não aberta")
    p = c.execute("SELECT tema_id FROM propostas WHERE id=?",
                  (a["proposta_id"],)).fetchone()
    votos = {r["user_id"]: r["opcao"] for r in c.execute(
        "SELECT user_id, opcao FROM votos_adendas WHERE adenda_id=?", (aid,))}
    res = liquid.contar(c, a["proposta_id"], p["tema_id"], votos_directos=votos)
    res["pesos_votantes"] = {row_user(c, int(u))["handle"]: w
                             for u, w in res["pesos_votantes"].items()}
    res["estado"] = a["estado"]
    return res


# ---------------------------------------------------------------- action items
def acao_out(c, a) -> dict:
    a = dict(a)
    a["responsavel"] = row_user(c, a["responsavel_id"]) if a["responsavel_id"] else None
    a["criador"] = row_user(c, a["criador_id"])
    return a


@app.post("/api/propostas/{pid}/acoes", status_code=201)
def criar_acao(pid: int, ac: AcaoIn, user=Depends(auth), c=Depends(get_db)):
    if not c.execute("SELECT 1 FROM propostas WHERE id=?", (pid,)).fetchone():
        raise HTTPException(404)
    resp_id = None
    if ac.responsavel:
        r = c.execute("SELECT id FROM users WHERE handle=?",
                      (ac.responsavel.lstrip("@"),)).fetchone()
        if not r:
            raise HTTPException(404, "responsável desconhecido")
        resp_id = r["id"]
    cur = c.execute(
        "INSERT INTO action_items (proposta_id, titulo, descricao, responsavel_id,"
        " prazo, criador_id, criado) VALUES (?,?,?,?,?,?,?)",
        (pid, ac.titulo, ac.descricao, resp_id, ac.prazo, user["id"], time.time()))
    db.ledger_append(c, "acao", {"id": cur.lastrowid, "proposta": pid,
                                 "titulo": ac.titulo, "por": user["handle"]})
    c.commit()
    return {"id": cur.lastrowid}


@app.patch("/api/acoes/{aid}")
def actualizar_acao(aid: int, patch: AcaoPatch, user=Depends(auth), c=Depends(get_db)):
    a = c.execute("SELECT * FROM action_items WHERE id=?", (aid,)).fetchone()
    if not a:
        raise HTTPException(404)
    sets, args = [], []
    if patch.estado:
        sets.append("estado=?"); args.append(patch.estado)
    if patch.responsavel is not None:
        if patch.responsavel == "":
            sets.append("responsavel_id=NULL")
        else:
            r = c.execute("SELECT id FROM users WHERE handle=?",
                          (patch.responsavel.lstrip("@"),)).fetchone()
            if not r:
                raise HTTPException(404, "responsável desconhecido")
            sets.append("responsavel_id=?"); args.append(r["id"])
    if patch.prazo:
        sets.append("prazo=?"); args.append(patch.prazo)
    if not sets:
        raise HTTPException(400, "nada para actualizar")
    c.execute(f"UPDATE action_items SET {', '.join(sets)} WHERE id=?", (*args, aid))
    db.ledger_append(c, "acao_update", {"id": aid, "por": user["handle"],
                                        "patch": patch.model_dump(exclude_none=True)})
    c.commit()
    return acao_out(c, c.execute("SELECT * FROM action_items WHERE id=?",
                                 (aid,)).fetchone())


@app.get("/api/acoes")
def minhas_acoes(user=Depends(auth), c=Depends(get_db)):
    return [acao_out(c, a) | {"proposta_titulo": c.execute(
        "SELECT titulo FROM propostas WHERE id=?",
        (a["proposta_id"],)).fetchone()["titulo"]}
        for a in c.execute(
            "SELECT * FROM action_items WHERE responsavel_id=? AND estado!='feito'"
            " ORDER BY COALESCE(prazo,'9999')", (user["id"],))]


# ---------------------------------------------------------------- votações
@app.get("/api/votacoes")
def votacoes_abertas(c=Depends(get_db)):
    props = []
    for r in c.execute("SELECT * FROM propostas WHERE estado='votacao'"):
        p = fecha_se_expirada(c, r)
        if p["estado"] == "votacao":
            p["autor"] = row_user(c, p["autor_id"])
            p["tipo_votacao"] = "proposta"
            props.append(p)
    adds = []
    for r in c.execute("SELECT * FROM adendas WHERE estado='em_votacao'"):
        a = adenda_fecha_se_expirada(c, r)
        if a["estado"] == "em_votacao":
            a["autor"] = row_user(c, a["autor_id"])
            a["proposta_titulo"] = c.execute(
                "SELECT titulo FROM propostas WHERE id=?",
                (a["proposta_id"],)).fetchone()["titulo"]
            a["tipo_votacao"] = "adenda"
            adds.append(a)
    return {"propostas": props, "adendas": adds}


# ---------------------------------------------------------------- assistente IA
@app.post("/api/ai/assistir")
def ai_assistir(req: AiIn, user=Depends(auth), c=Depends(get_db)):
    texto = req.texto
    if req.tipo == "resumo_debate":
        if not req.proposta_id:
            raise HTTPException(400, "resumo_debate requer proposta_id")
        coms = c.execute("SELECT tipo, texto FROM comentarios WHERE proposta_id=?"
                         " ORDER BY criado", (req.proposta_id,)).fetchall()
        if not coms:
            return {"modo": "n/a", "resposta": "Ainda não há comentários para sintetizar."}
        texto = "\n".join(f"[{x['tipo']}] {x['texto']}" for x in coms)
    elif not texto.strip():
        raise HTTPException(400, "texto vazio")
    return ai.assistir(req.tipo, texto)


# ---------------------------------------------------------------- auditoria
@app.get("/api/ledger")
def ledger(limit: int = 100, c=Depends(get_db)):
    return [dict(r) for r in c.execute(
        "SELECT * FROM ledger ORDER BY seq DESC LIMIT ?", (limit,))]


@app.get("/api/ledger/verify")
def ledger_verify(c=Depends(get_db)):
    return db.ledger_verify(c)


# ---------------------------------------------------------------- UI
@app.get("/", include_in_schema=False)
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


# ---------------------------------------------------------------- seed
def seed():
    """No primeiro arranque, povoa a BD com o cenário de demonstração completo
    (ver demo.py; reconstruir com `python3 demo.py --reset`).
    Definir PARTICIPACAO_DEMO=0 para arrancar com a BD vazia (usado nos testes)."""
    if os.environ.get("PARTICIPACAO_DEMO", "1") == "0":
        return
    c = db.conn()
    vazia = c.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"] == 0
    c.close()
    if vazia:
        import demo
        demo.build()


db.init()
seed()
