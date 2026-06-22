"""Assistente IA para definição de propostas e síntese de debate.

Dois modos:
- **IA** (se ANTHROPIC_API_KEY estiver definida): chama a API da Anthropic.
- **Offline** (sem chave): regras heurísticas — útil para demo e testes.

A IA fomenta e clarifica; nunca decide. Todas as respostas são rotuladas
com o modo usado.
"""
import json
import os
import re
import urllib.request

MODELO = os.environ.get("AI_MODEL", "claude-haiku-4-5-20251001")
API_URL = "https://api.anthropic.com/v1/messages"

PROMPTS = {
    "clarificar": (
        "És um assistente cívico neutro. Ajuda o cidadão a clarificar a sua "
        "proposta SEM tomar posição. Responde em português europeu, conciso. "
        "Devolve: 1) reformulação clara do problema e da solução proposta; "
        "2) perguntas em falta (quem é afectado, custo, lei existente, âmbito); "
        "3) riscos de ambiguidade no texto."),
    "articulado": (
        "És um redactor legislativo neutro. Converte a proposta do cidadão num "
        "articulado simples em português europeu: Artigo 1.º (Objecto), "
        "Artigo 2.º (Definições, se necessário), artigos operativos, "
        "Artigo final (Entrada em vigor). Não acrescentes políticas novas — "
        "apenas estruturas o que foi proposto."),
    "definicao": (
        "És um assistente cívico neutro. Identifica os termos técnicos ou "
        "jurídicos no texto e propõe uma definição clara e neutra para cada um, "
        "em português europeu, indicando quando a definição deve constar do "
        "articulado (Artigo de Definições)."),
    "resumo_debate": (
        "És um sintetizador de debate neutro. Recebes argumentos a favor e "
        "contra uma proposta. Resume os principais argumentos de cada lado de "
        "forma equilibrada (mesmo espaço para cada lado), em português europeu. "
        "Não indiques qual o lado mais forte."),
}


def _api(tipo: str, texto: str, key: str) -> str:
    body = json.dumps({
        "model": MODELO,
        "max_tokens": 1200,
        "system": PROMPTS[tipo],
        "messages": [{"role": "user", "content": texto[:12000]}],
    }).encode()
    req = urllib.request.Request(API_URL, data=body, headers={
        "Content-Type": "application/json",
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read())
    return "".join(b.get("text", "") for b in data.get("content", []))


# ------------------------------------------------------------- modo offline
_CHECKLIST = [
    ("problema", ["problema", "falta", "insuficien", "dificuldade", "atraso"],
     "Qual é exactamente o problema? Há dados que o demonstrem?"),
    ("afectados", ["cidadão", "famílias", "empresas", "jovens", "idosos",
                   "trabalhadores", "munícipes", "quem"],
     "Quem é afectado pela proposta (beneficiados e prejudicados)?"),
    ("custo", ["custo", "€", "euro", "orçament", "receita", "despesa",
               "financiamento"],
     "Qual o custo ou impacto orçamental estimado? Como se financia?"),
    ("lei", ["lei", "decreto", "código", "regulamento", "artigo", "diploma"],
     "Que lei ou regulamento existente é alterado (ou trata-se de matéria nova)?"),
    ("ambito", ["nacional", "municip", "concelho", "freguesia", "região"],
     "Qual o âmbito territorial (nacional ou municipal)?"),
]


def _offline_clarificar(texto: str) -> str:
    t = texto.lower()
    faltas = [q for _, kws, q in _CHECKLIST if not any(k in t for k in kws)]
    out = ["**Análise (modo offline — regras simples):**"]
    if faltas:
        out.append("A proposta ainda não responde a estas perguntas:")
        out += [f"- {q}" for q in faltas]
    else:
        out.append("A proposta cobre os elementos essenciais (problema, "
                   "afectados, custo, enquadramento legal, âmbito).")
    out.append("\nSugestão de estrutura: 1 frase de problema → 1 frase de "
               "solução → a quem se aplica → custo → lei alterada.")
    return "\n".join(out)


def _offline_articulado(texto: str) -> str:
    frases = [f.strip() for f in re.split(r"(?<=[.;])\s+", texto) if len(f.strip()) > 15]
    corpo = "\n\n".join(
        f"Artigo {i + 2}.º\n{f}" for i, f in enumerate(frases[:4]))
    return ("**Esboço de articulado (modo offline — estrutura mecânica, rever!):**\n\n"
            "Artigo 1.º (Objecto)\nA presente proposta estabelece "
            f"{frases[0][:160] if frases else '…'}\n\n{corpo}\n\n"
            f"Artigo {min(len(frases[:4]), 4) + 2}.º (Entrada em vigor)\n"
            "A presente lei entra em vigor no dia seguinte ao da sua publicação.")


def _offline_definicao(texto: str) -> str:
    termos = sorted({m.group(0) for m in re.finditer(
        r"\b(IMT|IRS|IRC|IVA|SNS|ILC|RGPD|CMD|habitação própria[\w ]*|"
        r"alojamento local|orçamento participativo|taxa[\w ]*|isenção[\w ]*)\b",
        texto, re.IGNORECASE)})
    if not termos:
        return ("**(modo offline)** Não identifiquei termos técnicos óbvios. "
                "Com a API de IA activa, esta função propõe definições para "
                "qualquer termo ambíguo do texto.")
    return ("**Termos a definir no articulado (modo offline — lista mecânica):**\n" +
            "\n".join(f"- «{t}» — acrescentar definição no Artigo de Definições."
                      for t in termos))


def _offline_resumo(texto: str) -> str:
    blocos = {"a_favor": [], "contra": [], "neutro": []}
    for linha in texto.splitlines():
        m = re.match(r"\[(a_favor|contra|neutro)\]\s*(.+)", linha.strip())
        if m:
            blocos[m.group(1)].append(m.group(2))
    return ("**Síntese do debate (modo offline — extractiva):**\n\n"
            f"A favor ({len(blocos['a_favor'])}):\n" +
            "\n".join(f"- {a[:200]}" for a in blocos["a_favor"][:5] or ["—"]) +
            f"\n\nContra ({len(blocos['contra'])}):\n" +
            "\n".join(f"- {a[:200]}" for a in blocos["contra"][:5] or ["—"]) +
            f"\n\nNeutros/questões: {len(blocos['neutro'])}")


def assistir(tipo: str, texto: str) -> dict:
    """Devolve {'modo': 'ia'|'offline', 'resposta': str}."""
    if tipo not in PROMPTS:
        raise ValueError("tipo inválido")
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        try:
            return {"modo": "ia", "modelo": MODELO, "resposta": _api(tipo, texto, key)}
        except Exception as e:  # cai para offline com aviso
            aviso = f"(falha na API de IA: {e}; resposta em modo offline)\n\n"
            return {"modo": "offline", "resposta": aviso + _offline(tipo, texto)}
    return {"modo": "offline", "resposta": _offline(tipo, texto)}


def _offline(tipo: str, texto: str) -> str:
    return {"clarificar": _offline_clarificar, "articulado": _offline_articulado,
            "definicao": _offline_definicao, "resumo_debate": _offline_resumo}[tipo](texto)
