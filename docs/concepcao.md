# Democracia PT — Documento de Concepção

*Versão 0.1 · Junho 2026*

## 1. Visão

Uma plataforma cívica portuguesa com dois propósitos complementares: dar à população **consciência** do que os seus representantes decidem (transparência) e dar-lhe **participação** real na vida comum (propostas e deliberação). Inspira-se na plataforma alemã [adhocracy+](https://adhocracy.plus/) da Liquid Democracy e.V. (Berlim), open-source sob AGPLv3, usada por centenas de municípios, e em projectos como [Decidim](https://decidim.org/) (Barcelona).

O sistema tem três camadas:

| Camada | Âmbito | Função |
|---|---|---|
| 1. Parlamento | Nacional | Projectos de lei, direcção de voto por partido/deputado, análise de objectivos |
| 2. Concelhos | Local | O mesmo, para deliberações de câmaras e assembleias municipais |
| 3. Participação | Nacional + local | Cidadãos agrupam-se, propõem alterações ou ideias novas com apoio de IA, e votam online |

## 2. Camada 1 — Transparência parlamentar

### 2.1 Fonte de dados

A Assembleia da República publica [Dados Abertos](https://www.parlamento.pt/Cidadania/Paginas/DadosAbertos.aspx) em JSON/XML, de reutilização livre com menção da fonte. Os ficheiros relevantes, por legislatura:

- **Iniciativas** — todas as iniciativas legislativas (Projetos/Propostas de Lei e de Resolução, etc.) com eventos de tramitação e, em cada votação, o campo `detalhe` com o sentido de voto por grupo parlamentar e os votos individuais divergentes.
- **Informação Base** — deputados, grupos parlamentares, círculos eleitorais, situação de mandato.
- **Atividades** — votos de condenação/saudação, moções, etc.

O protótipo incluído neste repositório (`app/index.html`) usa os ficheiros oficiais da XVII Legislatura: 1.684 iniciativas entradas até à data de geração, das quais 1.143 com votação em plenário e 1.044 com detalhe por partido.

**Limitação estrutural importante:** em Portugal o voto em plenário é por regra expresso pelo grupo parlamentar; só as declarações de voto individuais e os votos divergentes são registados nominalmente. Não há votação electrónica nominal sistemática. A "direcção de voto de cada deputado" obtém-se, portanto, por imputação: o voto do GP aplica-se a todos os seus deputados, excepto os registados como divergentes. O sistema deve mostrar isto com honestidade (o protótipo já distingue os dois níveis).

### 2.2 Análise de objectivos (IA)

Para "entender a direcção da governação e das oposições", a camada de IA deve, por iniciativa:

1. Ler o texto integral (PDF ligado em `IniLinkTexto`) e a exposição de motivos.
2. Produzir: resumo em linguagem clara (nível B1), objectivo declarado, quem é afectado, custo/receita estimados se declarados, e classificação temática (taxonomia tipo [CAP — Comparative Agendas Project](https://www.comparativeagendas.net/), já usada em ciência política para o parlamento português).
3. Agregações: por partido, que temas propõe e como vota em cada tema; índices de coesão e de alinhamento entre partidos (o protótipo já calcula a matriz de alinhamento a partir dos dados reais).

Salvaguardas: resumos sempre ligados à fonte oficial; rótulo claro de "resumo automático"; avaliação humana por amostragem; sem adjectivação política — o sistema descreve, não julga.

### 2.3 Projectos relacionados (a não duplicar, idealmente a cooperar)

[votoaberto.org](https://www.votoaberto.org) e a sua [API aberta](https://github.com/fsmunoz/parlamentodb) (AGPL), [hemiciclo.pt](https://hemiciclo.pt), [votacoes.pt](https://www.votacoes.pt/), [Demo.cratica](http://demo.cratica.org). A nossa diferenciação está nas camadas 2 e 3 e na análise de objectivos por IA.

## 3. Camada 2 — Concelhos

### 3.1 Realidade dos dados

Ao contrário da AR, **não existe um formato uniforme de dados abertos municipais**. As câmaras e assembleias municipais são obrigadas a publicar editais, actas e deliberações (Lei n.º 75/2013 e Código do Procedimento Administrativo), mas fazem-no em PDF nos seus sites, com estruturas diferentes. Alguns municípios publicam datasets em [dados.gov.pt](https://dados.gov.pt), poucos incluem deliberações estruturadas.

### 3.2 Estratégia

1. **Começar por 2–3 municípios piloto** (idealmente um grande, um médio, um pequeno) com scrapers dedicados às actas das reuniões de câmara e assembleia municipal.
2. **Pipeline IA de extracção**: OCR + LLM para transformar actas em registos estruturados — ponto da ordem de dia, proposta, votação (unanimidade/maioria, quem votou contra), resultado. As actas portuguesas registam tipicamente o sentido de voto por vereador/membro, o que até permite mais granularidade do que na AR.
3. **Validação humana** via interface de revisão (crowdsourcing moderado) antes de publicar.
4. A prazo, propor às autarquias um **formato aberto comum** de deliberações (o sucesso de meinBerlin com adhocracy mostra que os municípios aderem quando o custo é baixo).

A mesma análise da camada 1 aplica-se: direcção da governação municipal, coligações de facto, temas.

## 4. Camada 3 — Participação cidadã

### 4.1 Modelo (inspirado em adhocracy+ e Decidim)

O adhocracy+ organiza a participação em **processos modulares**: brainstorming, debate de texto (parágrafo a parágrafo), orçamento participativo, priorização. Adoptamos o mesmo princípio:

1. **Grupos** — qualquer pessoa cria ou junta-se a um grupo (nacional ou de um concelho).
2. **Propostas** — um grupo propõe: alteração a lei/regulamento existente (ligada ao objecto real da camada 1/2) ou proposta nova.
3. **Assistente IA** — ajuda a: clarificar a ideia (perguntas socráticas), verificar se já existe lei ou proposta semelhante (pesquisa nas camadas 1/2 e no [Diário da República](https://diariodarepublica.pt)), estruturar o texto em articulado, identificar impactos e custos prováveis, e fundir versões semelhantes de grupos diferentes. A IA **fomenta e clarifica — nunca decide**.
4. **Deliberação** — fase de comentários e emendas com regras de civilidade (moderação assistida por IA, decisão final humana).
5. **Votação** — as versões concorrentes vão a votação online; as vencedoras com apoio suficiente seguem para os canais formais.

### 4.2 Ligação aos canais formais existentes

Para ter efeito real, a plataforma deve desaguar nos instrumentos legais já existentes:

- **Iniciativa Legislativa de Cidadãos** (Lei n.º 17/2003, alterada): 20.000 assinaturas levam um projecto de lei à AR — já há recolha electrónica via portal da AR.
- **Petições públicas** à AR (apreciação em plenário acima de 7.500 assinaturas).
- **Direito de petição municipal** e orçamentos participativos municipais.

A plataforma funciona como "fábrica" de propostas de qualidade para estes canais — não substitui os mecanismos constitucionais.

### 4.3 Votação online "blindada" — análise de opções

Requisitos: elegibilidade (1 pessoa = 1 voto, residência para votações locais), segredo do voto, verificabilidade ponta-a-ponta (cada votante confirma que o seu voto foi contado), integridade pública (qualquer pessoa pode auditar a contagem), resistência à coerção tanto quanto possível.

| Opção | Como funciona | Prós | Contras |
|---|---|---|---|
| **A. Backend clássico + registo transparente** | Votos assinados criptograficamente; árvore de Merkle publicada (estilo certificate-transparency) | Simples, barato, auditável | Confiança no operador para o segredo do voto; sem verificabilidade E2E plena |
| **B. Helios** (e variantes) | Votação E2E-verificável com mixnets/homomorfismo; usado em universidades e associações | Académico maduro, open-source, E2E | O próprio autor desaconselha para eleições de alta coerção; UX exigente |
| **C. Vocdoni / protocolo DAVINCI** | Protocolo de votação anónima e verificável com zkSNARKs sobre blockchain; [usado pelo Decidim](https://democracy-technologies.org/voting/blockchain-voting-decidim-vocdoni/) e por organizações e municípios | E2E, anti-censura, anonimato por zero-knowledge, open-source, custo de voto nulo | Dependência de um ecossistema externo; complexidade |
| **D. Blockchain pública genérica (escrever votos on-chain)** | Cada voto é uma transacção | Imutável | Sem segredo do voto sem camada adicional; custos; escala; **não recomendado isoladamente** |

**Recomendação:** arquitectura por níveis de risco. Sondagens informais e priorizações → opção A (rápida, suficiente). Votações com efeito (que versão de proposta avança, apoio formal) → opção C (Vocdoni/DAVINCI), que é precisamente a escolha que o Decidim fez e evita construir criptografia própria. "Blockchain" não é o produto — é um dos componentes de garantia; o que blinda a votação é a combinação **identidade forte + anonimização criptográfica + verificabilidade pública**.

**Identidade:** o factor decisivo em Portugal é a **Chave Móvel Digital / Cartão de Cidadão** (autenticacao.gov.pt), que permite provar unicidade e residência sem guardar dados pessoais na plataforma (derivação de pseudónimo por eleição, com zero-knowledge na opção C). Sem isto, qualquer "blindagem" a jusante é inútil.

### 4.4 Decidim como base da camada de participação?

O [Decidim](https://github.com/decidim/decidim) (Barcelona) é um framework de democracia participativa em **Ruby on Rails**, licenciado em **AGPLv3** (código; conteúdos em CC BY-SA e dados em Open Database License). É modular: espaços participativos (processos, assembleias, iniciativas, consultas/votações, conferências) e componentes (propostas, **emendas**, votos, comentários, accountability). É governado pela comunidade Metadecidim e usado por Barcelona, Helsínquia, a UE (Conference on the Future of Europe), entre centenas de instâncias.

**Avaliação para este produto:**

- O encaixe conceptual é forte (*Initiatives* ≈ fluxo da ILC; *Amendments* ≈ edição colaborativa de articulado; *Accountability* ≈ seguimento do destino das propostas), mas **decidimos não adoptar o Decidim como base de código por ser Ruby on Rails** — stack que a equipa não quer operar (o nosso pipeline é Python).
- **O que aproveitamos do Decidim são os conceitos**, documentados publicamente: espaços participativos vs. componentes, fluxo de iniciativas com limiares de apoio, emendas com versões concorrentes, accountability. A implementação será própria (Python no backend; frontend web), reutilizando estes desenhos comprovados.
- O mesmo vale para o adhocracy+ (Python/Django, AGPLv3): serve de referência de desenho de módulos de deliberação e, sendo Python, partes dele podem eventualmente ser reutilizadas directamente.

### 4.5 Sistema de votação: Vocdoni — componentes e licença

O sistema de votação do Vocdoni é **open-source sob AGPLv3** em todos os componentes principais:

| Componente | O que é | Licença |
|---|---|---|
| [vocdoni-node](https://github.com/vocdoni/vocdoni-node) | Infra-estrutura descentralizada do protocolo "clássico" (Go) | AGPL-3.0 |
| [davinci-node](https://github.com/vocdoni/davinci-node) | Sequenciador do novo protocolo DAVINCI — processa votos com provas de conhecimento zero (Go) | AGPL-3.0 |
| [davinci-contracts](https://github.com/vocdoni/davinci-contracts) | Contratos EVM do DAVINCI (Solidity/TypeScript) | AGPL-3.0 |
| [vocdoni-sdk](https://github.com/vocdoni/vocdoni-sdk) | SDK TypeScript para integrar a votação em qualquer aplicação web | AGPL-3.0 |

Implicações práticas para nós:

1. **AGPLv3 é compatível com o projecto** (que será AGPLv3): podemos usar, modificar e auto-hospedar; qualquer modificação que sirvamos em rede tem de ser publicada — o que já é a nossa política.
2. **Integração sem Ruby:** o caminho natural é o **vocdoni-sdk (TypeScript)** no frontend para criar eleições e submeter votos, com o nosso backend Python a orquestrar censos (lista de pseudónimos elegíveis derivados da autenticação CMD) via API REST do Vocdoni.
3. **Dois modos de operação:** usar a rede/API hospedada do Vocdoni (rápido para o piloto) ou auto-hospedar um sequenciador DAVINCI (soberania total, mais operação). Recomendação: começar hospedado, migrar para auto-hospedado quando as votações tiverem efeito real.
4. A integração Decidim+Vocdoni demonstra que o sistema de votação é separável da plataforma de participação — exactamente o desacoplamento de que precisamos.
5. **Maturidade:** o protocolo clássico (vocdoni-node) está em produção há anos; o DAVINCI está em desenvolvimento activo e os próprios contratos avisam "work-in-progress, não usar em produção" (Jun 2026). Plano prudente: protocolo clássico/API hospedada para o piloto; DAVINCI quando estabilizar.

## 5. Arquitectura técnica (proposta)

```
┌────────────┐  ┌──────────────┐  ┌──────────────────┐
│ ETL AR     │  │ ETL Municí-  │  │ Participação      │
│ (JSON ofi- │  │ pios (actas  │  │ (grupos, propostas│
│ cial, diá- │  │ PDF→IA→rev.  │  │ deliberação)      │
│ rio)       │  │ humana)      │  │                   │
└─────┬──────┘  └──────┬───────┘  └────────┬──────────┘
      ▼                ▼                   ▼
┌─────────────────────────────────────────────────────┐
│ Base de dados comum (PostgreSQL) + índice de pesquisa│
│ Iniciativas · Votações · Actores · Temas · Propostas │
└──────────────┬───────────────────────┬───────────────┘
               ▼                       ▼
       ┌──────────────┐        ┌──────────────────┐
       │ API pública  │        │ Serviços IA       │
       │ (REST/JSON)  │        │ resumo·classif.·  │
       └──────┬───────┘        │ assistente·fusão  │
              ▼                └──────────────────┘
       ┌──────────────┐        ┌──────────────────┐
       │ Frontend web │        │ Votação segura    │
       │ (PT simples) │───────▶│ A: registo transp.│
       └──────────────┘        │ C: Vocdoni/zk     │
                               └──────────────────┘
Identidade: Chave Móvel Digital (autenticacao.gov.pt)
```

Princípios: open-source (AGPLv3, como adhocracy+), API pública desde o dia 1, dados sempre ligados à fonte oficial, IA explicável e rotulada, privacidade por desenho (RGPD; minimização — a plataforma não precisa de saber quem és, só que és único e elegível).

## 6. Roadmap

| Fase | Conteúdo | Estado |
|---|---|---|
| 0 | Protótipo camada 1 com dados oficiais da XVII Legislatura | **Feito — `app/index.html`** |
| 0b | Histórico VIII–XVII + evolução do alinhamento partidário | **Feito — `app/evolucao.html`** |
| 0c | Três perguntas ao Orçamento (capital vs. depreciação, despesa corrente vs. PIB, balanço do Estado) | **Feito — `app/orcamento.html`** (só dados oficiais Eurostat; documentos do OE2027, CFP e TC pendentes) |
| 0d | Métricas de execução dos programas eleitorais por partido | **Motor e página — `app/programas.html`** (registo de promessas por preencher) |
| 1 | ETL diário automatizado + resumos IA por iniciativa + perfis de deputado | |
| 2 | Piloto camada 2: Cascais e Lisboa (ver [concelhos.md](concelhos.md)) | |
| 3 | Camada 3 sem votação vinculativa: grupos, propostas, assistente IA, deliberação | |
| 4 | Identidade CMD + votação nível A; depois integração Vocdoni para votações com efeito | |
| 5 | Ligação formal: exportar propostas para ILC/petições; parceria com municípios | |

## 7. Riscos principais

**Captura e astroturfing** — grupos organizados a simular apoio popular; mitigação: 1 pessoa = 1 conta via CMD, detecção de coordenação, transparência de quem propõe. **Viés da IA** — resumos que enviesem a leitura política; mitigação: avaliação cega por painel plural, prompts públicos, botão "ver fonte". **Exclusão digital** — participação enviesada para quem domina tecnologia; mitigação: linguagem B1, mobile-first, sessões presenciais nos municípios piloto (modelo adhocracy/meinBerlin). **Desilusão** — participar sem consequência mata a plataforma; mitigação: desaguar nos canais legais (ILC, petições, OP municipais) e mostrar publicamente o que aconteceu a cada proposta. **Legal** — votações online da plataforma não têm valor jurídico vinculativo; são instrumentos de organização e demonstração de apoio — comunicar isto sempre com clareza.

## 8. Fontes

- [Dados Abertos da Assembleia da República](https://www.parlamento.pt/Cidadania/paginas/dadosabertos.aspx)
- [adhocracy+ — software open source](https://liqd.net/en/software/) · [GitHub liqd/adhocracy-plus](https://github.com/liqd/adhocracy-plus)
- [parlamentodb / votoaberto.org — API do Parlamento](https://github.com/fsmunoz/parlamentodb)
- [Decidim + Vocdoni (votação blockchain)](https://democracy-technologies.org/voting/blockchain-voting-decidim-vocdoni/)
- [Vocdoni — protocolo DAVINCI](https://blog.vocdoni.io/davinci-universal-voting-protocol/)
- [centraldedados/parlamento](https://github.com/centraldedados/parlamento) · [hemiciclo.pt](https://hemiciclo.pt) · [votacoes.pt](https://www.votacoes.pt/)
- [dados.gov.pt](https://dados.gov.pt) — dados abertos da administração pública
