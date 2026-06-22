"""Base de dados SQLite + livro-razão hash-chain."""
import hashlib
import json
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).parent / "participacao.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  handle TEXT UNIQUE NOT NULL,
  nome TEXT NOT NULL,
  criado REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS temas (
  id INTEGER PRIMARY KEY,
  nome TEXT UNIQUE NOT NULL,
  descricao TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS propostas (
  id INTEGER PRIMARY KEY,
  titulo TEXT NOT NULL,
  resumo TEXT NOT NULL,
  articulado TEXT DEFAULT '',
  tema_id INTEGER NOT NULL REFERENCES temas(id),
  ambito TEXT NOT NULL DEFAULT 'nacional',      -- nacional | <concelho>
  autor_id INTEGER NOT NULL REFERENCES users(id),
  estado TEXT NOT NULL DEFAULT 'discussao',     -- discussao|votacao|encerrada
  ligacao_lei TEXT DEFAULT '',
  criada REAL NOT NULL,
  votacao_aberta REAL,
  votacao_fecho REAL
);
CREATE TABLE IF NOT EXISTS comentarios (
  id INTEGER PRIMARY KEY,
  proposta_id INTEGER REFERENCES propostas(id),
  tema_id INTEGER REFERENCES temas(id),
  parent_id INTEGER REFERENCES comentarios(id),
  autor_id INTEGER NOT NULL REFERENCES users(id),
  tipo TEXT NOT NULL DEFAULT 'neutro',          -- a_favor|contra|neutro
  texto TEXT NOT NULL,
  criado REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS delegacoes (
  id INTEGER PRIMARY KEY,
  delegante_id INTEGER NOT NULL REFERENCES users(id),
  delegado_id INTEGER NOT NULL REFERENCES users(id),
  escopo TEXT NOT NULL,                         -- 'global' | 'tema:<id>' | 'proposta:<id>'
  criada REAL NOT NULL,
  UNIQUE (delegante_id, escopo)
);
CREATE TABLE IF NOT EXISTS votos (
  id INTEGER PRIMARY KEY,
  proposta_id INTEGER NOT NULL REFERENCES propostas(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  opcao TEXT NOT NULL,                          -- sim|nao|abstencao
  criado REAL NOT NULL,
  UNIQUE (proposta_id, user_id)
);
CREATE TABLE IF NOT EXISTS adendas (
  id INTEGER PRIMARY KEY,
  proposta_id INTEGER NOT NULL REFERENCES propostas(id),
  autor_id INTEGER NOT NULL REFERENCES users(id),
  titulo TEXT NOT NULL,
  texto TEXT NOT NULL,
  estado TEXT NOT NULL DEFAULT 'proposta',  -- proposta|em_votacao|aceite|rejeitada
  criada REAL NOT NULL,
  votacao_fecho REAL
);
CREATE TABLE IF NOT EXISTS votos_adendas (
  id INTEGER PRIMARY KEY,
  adenda_id INTEGER NOT NULL REFERENCES adendas(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  opcao TEXT NOT NULL,
  criado REAL NOT NULL,
  UNIQUE (adenda_id, user_id)
);
CREATE TABLE IF NOT EXISTS action_items (
  id INTEGER PRIMARY KEY,
  proposta_id INTEGER NOT NULL REFERENCES propostas(id),
  titulo TEXT NOT NULL,
  descricao TEXT DEFAULT '',
  responsavel_id INTEGER REFERENCES users(id),
  prazo TEXT,                               -- ISO yyyy-mm-dd
  estado TEXT NOT NULL DEFAULT 'aberto',    -- aberto|em_curso|feito
  criador_id INTEGER NOT NULL REFERENCES users(id),
  criado REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS ledger (
  seq INTEGER PRIMARY KEY,
  ts REAL NOT NULL,
  tipo TEXT NOT NULL,
  payload TEXT NOT NULL,
  prev_hash TEXT NOT NULL,
  hash TEXT NOT NULL
);
"""

GENESIS = "0" * 64


def conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def init() -> None:
    c = conn()
    c.executescript(SCHEMA)
    c.commit()
    c.close()


def ledger_append(c: sqlite3.Connection, tipo: str, payload: dict) -> str:
    """Acrescenta um evento ao livro-razão encadeado. Devolve o hash."""
    row = c.execute("SELECT hash FROM ledger ORDER BY seq DESC LIMIT 1").fetchone()
    prev = row["hash"] if row else GENESIS
    ts = time.time()
    body = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    h = hashlib.sha256(f"{prev}|{tipo}|{ts:.6f}|{body}".encode()).hexdigest()
    c.execute("INSERT INTO ledger (ts, tipo, payload, prev_hash, hash) VALUES (?,?,?,?,?)",
              (ts, tipo, body, prev, h))
    return h


def ledger_verify(c: sqlite3.Connection) -> dict:
    """Re-calcula toda a cadeia; devolve estado e primeiro ponto de falha."""
    prev = GENESIS
    n = 0
    for r in c.execute("SELECT * FROM ledger ORDER BY seq"):
        h = hashlib.sha256(
            f"{prev}|{r['tipo']}|{r['ts']:.6f}|{r['payload']}".encode()).hexdigest()
        if h != r["hash"] or r["prev_hash"] != prev:
            return {"valido": False, "falha_no_seq": r["seq"], "registos": n}
        prev = r["hash"]
        n += 1
    return {"valido": True, "registos": n, "ultimo_hash": prev}
