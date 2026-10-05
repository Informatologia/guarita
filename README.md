# Guarita

Plataforma cívica em três camadas: transparência parlamentar, transparência municipal e participação cidadã com apoio de IA. Ver [docs/concepcao.md](docs/concepcao.md).

## Protótipo (camada 1)

`app/index.html` — dashboard auto-contido (abre directamente no browser, sem servidor) com os dados oficiais da XVII Legislatura: iniciativas, votações com direcção de voto por partido, matriz de alinhamento entre partidos, perfis dos partidos, temas e taxa de aprovação por origem (Governo / maioria / oposição).

`app/evolucao.html` — evolução do alinhamento partidário ao longo das últimas 10 legislaturas (VIII–XVII, 1999–presente): gráfico por par de partidos e matriz de alinhamento por legislatura.

`app/programas.html` — programas eleitorais: o que cada partido prometeu nas Legislativas de 2025 e o que fez. Métricas por programa: promessas mensuráveis e com custo, natureza da despesa prometida, taxa de execução, iniciativa própria e coerência de voto (ligando promessas às votações da AR). Ver [docs/programas.md](docs/programas.md).

Fonte: [Dados Abertos da Assembleia da República](https://www.parlamento.pt/Cidadania/paginas/dadosabertos.aspx) (reutilização livre com menção da fonte).

## Transparência municipal e socioeconómica (camada 2)

Todas as vistas partilham uma barra de navegação no cabeçalho (Parlamento · Programas · Evolução · Orçamento · Contratação · Trabalho · Desemprego) e seguem o mesmo padrão auto-contido (template → build → `app/*.html`).

`app/orcamento.html` — três perguntas ao Orçamento: o investimento repõe o capital que se deprecia? A despesa corrente cresce menos do que a economia? Quanto vale o Estado e quanto deve? Inclui o Quadro de Políticas Invariantes do OE2027 com a linha que lhe falta (depreciação do capital público). Fontes: Eurostat, Ministério das Finanças, CFP, Tribunal de Contas; cada número indica se é oficial ou citado e por verificar. Ver [docs/orcamento.md](docs/orcamento.md).

`app/contratos.html` — contratação pública: indicadores de risco (ajuste direto, proximidade de limiares legais, fracionamento) e cruzamento por NIF com os beneficiários do Portugal 2030. Fonte: Portal BASE/IMPIC + AD&C via dados.gov.pt. Ver [docs/contratos.md](docs/contratos.md).

`app/emprego.html` — trabalho e população: contabilidade do mercado de trabalho (quem trabalha, quem está registado, quem fica de fora) e jovens nem-nem (NEET), 2014–2024. Fonte: Eurostat. Ver [docs/emprego.md](docs/emprego.md).

`app/iefp.html` — desemprego registado: série anual 2004–2025, dimensões (escolaridade, idade, longa duração, território) e retrato atual. Fontes: IEFP, PORDATA. Ver [docs/iefp.md](docs/iefp.md).

Pipelines em `etl/contratos/`, `etl/emprego/`, `etl/orcamento/` e `etl/programas/`; dados curados à mão (com fonte) em `data/manual/`; geradores `etl/build_contratos.py`, `etl/build_emprego.py`, `etl/build_iefp.py`, `etl/build_orcamento.py`, `etl/build_programas.py`; navegação partilhada via `etl/build_nav.py`. Base analítica em `democracy_contratos_2026.sqlite`.

## Actualizar os dados

```bash
cd etl
python3 fetch.py L17        # descarrega os JSON oficiais para data/raw/
python3 process.py L17      # gera data/processed/
python3 aggregate.py        # agregados de evolução (todas as legislaturas presentes)
python3 build_app.py L17    # regenera app/index.html e app/evolucao.html
```

Sem dependências externas — só Python 3 e a biblioteca padrão.

## Participação (camada 3) — protótipo funcional

`participacao/` — backend FastAPI + SQLite com propostas, discussão por tema, votação e **delegação de voto líquida** (por proposta, por tema ou global; transitiva, com detecção de ciclos; voto directo vence sempre), livro-razão hash-chain auditável e UI web. Modelo completo em [docs/participacao.md](docs/participacao.md).

```bash
cd participacao
pip install -r requirements.txt
uvicorn main:app --reload      # UI em http://localhost:8000 · API docs em /docs
python3 test_api.py            # testes ponta-a-ponta
```

## Estrutura

```
app/          dashboards (index.html e evolucao.html gerados; template*.html são a fonte)
etl/          config.py (URLs oficiais) · fetch.py · process.py · aggregate.py · build_app.py
data/         raw/ (JSON oficiais, ~700 MB p/ 10 legislaturas, não versionar) · processed/
participacao/ camada 3: FastAPI + SQLite + democracia líquida + ledger + UI
data/manual/  dados curados à mão: referências orçamentais citadas, registo de promessas eleitorais
docs/         concepcao.md · concelhos.md (piloto Cascais/Lisboa) · participacao.md · orcamento.md · programas.md
```

## Notas

- O sentido de voto é registado pela AR por grupo parlamentar; votos individuais divergentes aparecem no detalhe de cada votação.
- A classificação temática do protótipo é por palavras-chave; a versão final usará IA sobre o texto integral.
