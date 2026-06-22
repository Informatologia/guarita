# Camada 3 — Modelo de implementação da participação

*Versão 0.1 · Junho 2026 · implementação de referência em `participacao/`*

## 1. Ciclo de vida de uma proposta

```
 rascunho ──► discussão ──► votação ──► encerrada ──► encaminhamento
 (autor/grupo) (pública,     (Sim/Não/    (resultado    (ILC 20k assin.,
                comentários   Abstenção,   publicado     petição ≥7,5k,
                e argumentos  delegação    e auditável)  OP municipal…)
                + IA)         activa)
```

- **Rascunho** — o autor (pessoa ou grupo) redige com o assistente IA: clarificação da ideia, verificação de leis/propostas existentes (camadas 1–2), estruturação em articulado.
- **Discussão** — aberta a todos, organizada por **tema** (taxonomia partilhada com as camadas 1–2, para cruzar com a actividade real do Parlamento/município). Comentários encadeados e marcados como *argumento a favor*, *argumento contra* ou *neutro* — o que permite à IA sintetizar o debate sem o enviesar. Cada tema tem também um fórum próprio para discussão a montante das propostas ("que problema devíamos atacar?").
- **Votação** — período fixo definido ao abrir; opções Sim / Não / Abstenção. Quem não vota directamente é representado pela sua delegação (ver §2). Os votos directos são registados num livro-razão encadeado (ver §3).
- **Encerrada / encaminhamento** — resultado publicado com decomposição auditável (votos directos vs. delegados); propostas vencedoras seguem para os canais formais.

## 2. Delegação de voto (democracia líquida)

O utilizador escolhe **outro utilizador** em quem delegar, em três âmbitos:

| Âmbito | Exemplo | Precedência |
|---|---|---|
| **Proposta** | "Nesta proposta concreta, segue o João" | 1.ª (mais específica) |
| **Tema** | "Em Habitação, segue a Maria" | 2.ª |
| **Global** | "Em tudo o resto, segue o Pedro" | 3.ª |

Regras (modelo LiquidFeedback, simplificado):

1. **Voto directo vence sempre** a delegação — quem vota, conta o seu próprio voto.
2. **Resolução transitiva**: se A delega em B e B delega em C, o voto de A segue C — a cadeia é seguida até encontrar alguém que votou directamente. Em cada salto usa-se a delegação mais específica desse utilizador para aquela proposta (proposta > tema > global).
3. **Ciclos**: rejeitados no momento da criação quando detectáveis no mesmo âmbito; na contagem, qualquer ciclo residual interrompe a cadeia (esses votos ficam "não exercidos" e são reportados como tal).
4. **Profundidade máxima** de cadeia: 20 saltos (protecção).
5. **Revogável a qualquer momento**; a delegação válida é a existente no fecho da votação.
6. **Transparência assimétrica**: cada um vê em quem delegou e quantos delegam em si; a contagem publica o peso agregado de cada votante directo (ex.: "voto de C contou por 5") sem expor quem delegou em quem.

## 2b. Adendas (alterações ao texto)

Qualquer participante pode submeter uma **adenda** a uma proposta não encerrada: um título e o texto da alteração. O autor da proposta decide o caminho: **aceitar** (incorporada no articulado, com rasto no livro-razão), **rejeitar**, ou **pôr à votação da comunidade** (24 h por omissão). A votação de adendas usa o mesmo motor de democracia líquida, com as delegações resolvidas **no contexto da proposta-mãe** (proposta → tema → global) — quem delegou para a proposta é representado da mesma forma nas suas adendas. No fim do prazo a adenda é aceite se sim > não.

## 2c. Action items

Cada proposta tem uma lista de acções — o trabalho necessário para a levar aos canais formais (recolher dados, pareceres, assinaturas, contactos). Uma acção tem título, descrição, responsável (opcional), prazo e estado (aberto → em curso → feito). Qualquer participante cria acções e actualiza estados; "As minhas acções" agrega o que está atribuído a cada utilizador. Tudo registado no livro-razão.

## 2d. Assistente IA

Quatro funções, sempre rotuladas e sem poder de decisão: **clarificar** (reformula e aponta o que falta: afectados, custo, lei alterada, âmbito), **articulado** (estrutura o texto em artigos), **definições** (identifica termos técnicos a definir no articulado) e **síntese do debate** (resume argumentos a favor e contra com espaço igual). Com `ANTHROPIC_API_KEY` definida usa a API da Anthropic (`AI_MODEL` configurável); sem chave corre em **modo offline** com heurísticas simples — suficiente para demonstração e testes, e o rótulo distingue sempre os dois modos.

## 3. Integridade e auditoria

**No protótipo** (`participacao/`): todos os eventos (voto, delegação, revogação, mudança de estado) entram num **livro-razão hash-chain** — cada registo inclui `sha256(hash_anterior + conteúdo)`. O endpoint `/api/ledger/verify` re-calcula a cadeia inteira; qualquer adulteração da base de dados é detectada. É o nível A da análise de opções (concepcao.md §4.3): suficiente para sondagens e priorizações.

**Em produção** (votações com efeito): o módulo de votação é substituível pelo **Vocdoni** (AGPL-3.0, ver concepcao.md §4.5) — o backend passa a publicar o censo (pseudónimos elegíveis derivados da autenticação CMD) e a votação corre no protocolo verificável ponta-a-ponta. **Nota**: a delegação é resolvida *antes* do censo — o censo de cada votação inclui cada utilizador com o seu peso (1 + delegações recebidas líquidas), porque o protocolo anónimo não pode seguir cadeias depois de os votos serem secretos. Implicação assumida: em produção, a delegação é fixada no momento da abertura da votação (snapshot), não no fecho.

**Identidade no protótipo**: troca de utilizador livre (demo). Em produção: Chave Móvel Digital, 1 pessoa = 1 conta.

## 4. API (implementada)

```
POST /api/users                          criar utilizador (demo)
GET  /api/users                          listar
GET  /api/temas                          temas + contagens
GET  /api/temas/{id}                     fórum do tema (tópicos/comentários)
POST /api/temas/{id}/comentarios         comentar no fórum do tema
POST /api/propostas                      criar proposta (estado: discussao)
GET  /api/propostas[?tema=&estado=]      listar
GET  /api/propostas/{id}                 detalhe + discussão
POST /api/propostas/{id}/comentarios     comentar/argumentar (a_favor|contra|neutro)
POST /api/propostas/{id}/abrir_votacao   discussao → votacao (autor)
POST /api/propostas/{id}/encerrar        votacao → encerrada (autor; ou fim do prazo)
POST /api/propostas/{id}/voto            voto directo {opcao: sim|nao|abstencao}
GET  /api/propostas/{id}/resultado       contagem com delegações resolvidas
POST /api/propostas/{id}/adendas         submeter alteração ao texto
POST /api/adendas/{id}/decidir           aceite|rejeitada (autor da proposta)
POST /api/adendas/{id}/abrir_votacao     pôr a adenda à votação da comunidade
POST /api/adendas/{id}/voto              voto directo na adenda
GET  /api/adendas/{id}/resultado         contagem (delegações da proposta-mãe)
POST /api/propostas/{id}/acoes           criar action item
PATCH /api/acoes/{id}                    estado|responsável|prazo
GET  /api/acoes                          as minhas acções pendentes
GET  /api/votacoes                       todas as votações abertas (propostas+adendas)
POST /api/ai/assistir                    {tipo: clarificar|articulado|definicao|resumo_debate}
POST /api/delegacoes                     {delegado, escopo: global|tema:<id>|proposta:<id>}
GET  /api/delegacoes                     as minhas + quantos delegam em mim
DELETE /api/delegacoes/{id}              revogar
GET  /api/ledger / GET /api/ledger/verify  auditoria
```

Autenticação do protótipo: header `X-User: <handle>` (substituído por sessão CMD em produção).

## 5. Correr

```bash
cd participacao
pip install -r requirements.txt
uvicorn main:app --reload     # UI em http://localhost:8000
```

A base (`participacao.db`) é criada e povoada no primeiro arranque com o **cenário de demonstração** (`demo.py`): 10 utilizadores, 5 propostas em todos os estados (em discussão, em votação, encerrada-aprovada, encerrada-rejeitada e uma municipal de Cascais), adendas nos 4 estados, 6 delegações incluindo a cadeia diogo→carla→ana, votos, action items e fóruns de tema. Reconstruir com `python3 demo.py --reset`.

Valores verificáveis na demo (conferíveis na UI e em `/api/.../resultado`): a proposta do IMT conta **sim 5 · não 2 · abstenção 2** (2 directos + 3 por delegação no "sim": carla e rita seguem a ana, diogo segue carla→ana; pedro segue bruno no "não"; marta segue nuno na abstenção; tiago não exerce — só delegou no tema Educação); a adenda em votação conta **sim 6 · não 2**; pesos: ana×4, bruno×2, nuno×2, eva×1. Os testes (`python3 test_api.py`) usam um mundo mínimo separado (`PARTICIPACAO_DEMO=0`).
