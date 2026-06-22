# Projeto Democracy — Mapeamento de Fontes de Dados Públicos (Portugal)

**Âmbito:** Governação / orçamento + eleições e democracia · **Objetivo:** fiscalização e transparência
**Fase:** exploração inicial — inventário verificado de fontes e avaliação de viabilidade
**Data:** 19 de junho de 2026

---

## 1. Sumário executivo

Para sustentar decisões e escrutínio com base em factos, Portugal dispõe hoje de um ecossistema de dados abertos mais maduro do que há cinco anos, ancorado num catálogo central (**dados.gov.pt**, em CKAN, com API REST gratuita) que indexa portais setoriais e locais. As fontes de maior valor imediato para fiscalização são as que já publicam dados estruturados e atualizados: contratação pública (Portal BASE/IMPIC, em formato OCDS, atualização semanal), execução orçamental (DGO), beneficiários de fundos europeus (Portal Mais Transparência / Portugal 2030) e estatística de contexto (INE, com API JSON/XML). O elo mais fraco — e por isso o de maior esforço — é o conteúdo não estruturado: relatórios de auditoria do Tribunal de Contas (PDF) e, sobretudo, o financiamento político, onde uma alteração recente (abril de 2026) deixou de permitir identificar os doadores de partidos e campanhas.

A viabilidade técnica de correlação é boa porque existem **chaves comuns** entre fontes: o NIF/NIPC das entidades (liga contratos, fundos e contas de partidos), os códigos CPV (categorias de contratos), e os códigos de município/NUTS e o ano (ligam despesa, eleições e indicadores socioeconómicos). O principal trabalho de engenharia será a normalização de entidades (nomes vs. NIF) e a extração estruturada de PDFs.

---

## 2. Inventário de fontes verificadas

### 2.1 Catálogo central e infraestrutura

| Fonte | O que tem | Acesso / formato | Notas para fiscalização |
|---|---|---|---|
| **dados.gov.pt** | Catálogo central de dados abertos da Administração Pública; agrega e indexa portais setoriais (saúde, justiça, ambiente) e locais | API REST gratuita (CKAN); chave necessária só para escrita | Ponto de entrada único; descobrir datasets por organização (ex.: IMPIC, DGO, AD&C) |

### 2.2 Orçamento, despesa e contratação pública

| Fonte | O que tem | Acesso / formato | Notas para fiscalização |
|---|---|---|---|
| **Portal BASE / IMPIC** | Todos os contratos públicos celebrados em território nacional (2012–2026) | **OCDS** (Open Contracting Data Standard); `.xlsx` e `.json` em dados.gov; API dedicada mediante pedido autorizado (helpdesk IMPIC); **atualização semanal** | Núcleo da deteção de irregularidades: ajustes diretos, concentração de fornecedores, valores anómalos |
| **Direção-Geral do Orçamento (DGO)** | Execução orçamental mensal, trimestral e anual; despesa por classificação económica; indicadores da Administração Central | Datasets em dados.gov; contabilidade pública consolidada | Quase tempo real sobre o estado das contas públicas; base para variância orçamento vs. execução |
| **Tribunal de Contas** | Relatórios de auditoria (2005–2026), pareceres, fiscalização prévia; plataforma eContas; jurisprudência (TCJure) | Site oficial (tcontas.pt) — sobretudo **PDF não estruturado** | Alto valor qualitativo, baixa estrutura: requer extração/OCR + processamento de texto |
| **Portal Mais Transparência — Portugal 2030** | Beneficiários e projetos de fundos europeus; valores de apoio, fonte de financiamento, aviso, distribuição geográfica | transparencia.gov.pt; baseado em dados abertos da AD&C via dados.gov | Cruzar beneficiários (NIF) com contratos e contas de partidos |

### 2.3 Eleições e financiamento político

| Fonte | O que tem | Acesso / formato | Notas para fiscalização |
|---|---|---|---|
| **SGMAI / Portal das Eleições / Portal do Eleitor** | Resultados (provisórios e históricos), recenseamento eleitoral | eleicoes.mai.gov.pt, portaldoeleitor.pt, sg.mai.gov.pt; secção de dados abertos | Formatos historicamente heterogéneos entre atos eleitorais — normalização necessária |
| **Arquivo.pt** | Preservação de conteúdos web eleitorais (Legislativas 2022/2024/2025, Autárquicas 2025) | Datasets de preservação | Útil para análise de campanha e contexto, não para resultados estruturados |
| **Entidade das Contas e Financiamentos Políticos (ECFP, junto do Tribunal Constitucional)** | Contas anuais dos partidos e contas de campanhas | Site do TC | ⚠️ **Constrangimento recente (abr/2026):** passou a divulgar a lista de donativos e valores **sem identificação dos doadores** — limita a rastreabilidade do financiamento |
| **Assembleia da República — Dados Abertos** | Votações, iniciativas, diplomas aprovados, deputados, grupos parlamentares, petições, perguntas ao Governo | **XML e JSON** (parlamento.pt/Cidadania); comunidade: votacoes.pt, openAR, GitHub centraldedados/parlamento | Boa estrutura; liga atividade legislativa a temas e atores |

### 2.4 Estatística e contexto socioeconómico

| Fonte | O que tem | Acesso / formato | Notas para fiscalização |
|---|---|---|---|
| **INE — Instituto Nacional de Estatística** | Todos os indicadores públicos da base de dados do INE | **API REST JSON/XML gratuita**, PT/EN, com filtros por indicador e dimensões | Denominadores para normalizar (per capita, por região); deflacionar valores |
| **PORDATA** | ~643 indicadores certificados (23 temas), nível nacional, municipal e NUTS; também dados europeus | Exportação Excel/PDF por indicador; ~60 fontes oficiais (INE, Eurostat, OCDE) | Sem API pública formal — usar exportações; bom para contexto municipal |
| **Eurostat / data.europa.eu** | Indicadores comparáveis entre Estados-Membros | APIs e downloads | Benchmarking de Portugal face à UE |

---

## 3. Como correlacionar — chaves comuns

A integração é viável porque as fontes partilham identificadores:

- **NIF / NIPC (entidades):** liga fornecedores de contratos (BASE), beneficiários de fundos (PT2030) e, quando disponível, entidades doadoras/financiadoras. É o eixo central da deteção de conflitos e concentração.
- **Códigos CPV (Common Procurement Vocabulary):** categorização dos contratos para análise por setor.
- **Código de município / NUTS:** junção geográfica entre despesa, projetos, resultados eleitorais e indicadores do INE/PORDATA.
- **Ano / período:** alinhamento temporal entre execução orçamental, ciclos eleitorais e estatística.

Exemplos de cruzamentos de alto valor para fiscalização: concentração de adjudicações por fornecedor e por entidade adjudicante ao longo do tempo; sobreposição entre beneficiários de fundos europeus e adjudicatários de contratos; correlação entre execução de despesa por região e indicadores socioeconómicos; relação entre ciclos eleitorais e padrões de contratação.

---

## 4. Obstáculos e riscos a planear

1. **Conteúdo não estruturado (Tribunal de Contas).** A maior parte do valor qualitativo está em PDFs. Exige um pipeline de extração (texto, tabelas, OCR quando necessário) e processamento por linguagem para tornar pesquisável e cruzável.
2. **Opacidade do financiamento político (abr/2026).** A anonimização dos doadores reduz a rastreabilidade; a análise terá de assentar em valores agregados e séries temporais, não em identidade de financiadores.
3. **Acesso à API do BASE.** A API dedicada do IMPIC requer pedido e autorização; entretanto, os ficheiros OCDS em dados.gov (atualização semanal) cobrem a maioria dos casos.
4. **Heterogeneidade dos dados eleitorais.** Formatos variam entre atos e anos — normalização e harmonização de circunscrições são necessárias.
5. **Desambiguação de entidades.** Nomes diferentes para o mesmo NIF, alterações de denominação social e ausência de NIF em alguns registos exigem uma camada de *entity resolution*.
6. **Licenciamento e atualização.** Confirmar licença de cada dataset (a maioria é aberta) e cadência de atualização antes de automatizar.

---

## 5. Proposta de arranque (próximos passos)

Sugiro um piloto estreito mas ponta-a-ponta, para validar a abordagem antes de escalar:

1. **Escolher um eixo inicial de fiscalização** — recomendo *contratação pública* (BASE/OCDS), por ser o dataset mais estruturado, atualizado e rico em sinais de risco.
2. **Ingerir e estruturar** os contratos numa base de dados (o Supabase já ligado serve para isto), normalizando entidades por NIF.
3. **Enriquecer** com um cruzamento: beneficiários do Portugal 2030 (mesmos NIF) e um indicador de contexto do INE por município.
4. **Definir 3–5 indicadores de risco** (ex.: peso do ajuste direto por entidade, concentração por fornecedor, contratos próximos de limiares legais).
5. **Visualizar** num painel simples e iterar.

Em paralelo, posso preparar um segundo piloto sobre o conteúdo não estruturado do Tribunal de Contas (extração de relatórios), se for prioritário.

---

## 6. Fontes

- [dados.gov.pt — Portal de dados abertos da Administração Pública](https://dados.gov.pt/) · [Documentação da API](https://dados.gov.pt/en/docapi/)
- [Contratos Públicos — Portal BASE / IMPIC (dados.gov)](https://dados.gov.pt/en/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026/) · [Formas de obter dados sobre contratos públicos](https://www.base.gov.pt/Base4/pt/documentacao/formas-de-obter-dados-sobre-os-contratos-publicos/) · [API para consulta de dados do Portal Base (2025)](https://www.base.gov.pt/Base4/pt/noticias/2025/api-para-consulta-de-dados-do-portal-base/)
- [DGO — Execução orçamental (dados.gov)](https://dados.gov.pt/en/organizations/direcao-geral-do-orcamento/) · [Despesa por classificação económica](https://dados.gov.pt/pt/datasets/execucao-orcamental-despesa-por-classificacao-economica/) · [DGO](https://www.dgo.gov.pt/)
- [Tribunal de Contas — Relatórios de auditoria](https://www.tcontas.pt/pt-pt/ProdutosTC/Relatorios/RelatoriosAuditoria/Pages/Anos.aspx) · [TCJure](https://tcjure.tcontas.pt/)
- [Portal Mais Transparência — Beneficiários e projetos do Portugal 2030](https://transparencia.gov.pt/pt/fundos-europeus/pt2030/beneficiarios-projetos/) · [Anúncio do lançamento](https://portugal2030.pt/2025/05/14/portal-mais-transparencia-lanca-area-dedicada-aos-beneficiarios-e-projetos-do-portugal-2030/)
- [Portal das Eleições (SGMAI)](https://www.eleicoes.mai.gov.pt/) · [Portal do Eleitor — Histórico de resultados](https://www.portaldoeleitor.pt/pt/Resultados/HistoricoResultados/Pages/default.aspx) · [Dataset Autárquicas 2025 no Arquivo.pt](https://sobre.arquivo.pt/en/dataset-on-2025-portuguese-local-elections-at-arquivo-pt/)
- [Entidade das Contas e Financiamentos Políticos (TC)](https://www.tribunalconstitucional.pt/tc/contas.html) · [Alteração na divulgação de doadores (Público, abr/2026)](https://www.publico.pt/2026/04/15/politica/noticia/deixou-possivel-saber-financia-partidos-campanhas-politicas-2171378)
- [Assembleia da República — Dados Abertos](https://www.parlamento.pt/Cidadania/paginas/dadosabertos.aspx) · [Votações.pt](https://www.votacoes.pt/) · [openAR — metodologia](https://openar.pt/metodologia)
- [INE — API de dados](https://www.ine.pt/xportal/xmain?xpid=INE&xpgid=ine_api_v2)
- [PORDATA](https://www.pordata.pt/) · [Base de Dados dos Municípios](https://www.pordata.pt/municipios)
