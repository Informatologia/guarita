# Programas eleitorais — métricas de execução

*Versão 0.1 · Outubro 2026*

## Objetivo

Medir, para cada partido, a distância entre o que prometeu no programa eleitoral e o que fez — com o mesmo método para todos, evidência ligada a cada avaliação e as votações da AR (camada 1) como prova automática sempre que possível. A página é `app/programas.html`.

## O que conta como promessa

Seguimos a definição do *Comparative Party Pledges Group* (Thomson et al., 2017): **um compromisso de fazer algo ou de atingir um resultado, escrito de forma a que seja possível verificar objetivamente se foi cumprido.**

- ✅ "Reduzir o IRC em 1 p.p. por ano até 2028" · "Contratar 1.000 médicos de família até 2027"
- ❌ "Defender o SNS" · "Uma economia mais competitiva" (declarações de valores, não verificáveis)

A unidade de avaliação é o **programa**: uma coligação (AD = PSD + CDS-PP) tem um único programa, e os votos e iniciativas de todos os seus grupos parlamentares contam para ele.

## Registo: `data/manual/promessas_l17.csv`

Uma promessa por linha, separador `;`, UTF-8. Listas separadas por `|`.

| Coluna | Conteúdo |
|---|---|
| `id` | identificador único (ex.: `AD-023`) |
| `programa` | chave em `data/manual/programas_l17.json` (AD, PS, CH, IL, L, CDU, BE, PAN, JPP) |
| `tema` | tema da camada 1 (Habitação, Saúde, …) |
| `texto` | citação literal do programa |
| `fonte_pagina` | página no documento do programa |
| `tipo` | `acao` (fazer X) ou `resultado` (atingir Y) |
| `mensuravel` | `sim` se tem indicador e meta verificáveis |
| `indicador`, `meta`, `prazo` | ex.: "taxa de IRC", "17%", "2028" |
| `custo_meur` | custo anual declarado pelo partido, em M€ (vazio se não declarado) |
| `natureza` | `capital` (fica) · `corrente` (desaparece) · `receita` · `regulatoria` · `indefinida` — liga à página Orçamento |
| `palavras_chave` | termos para sugerir iniciativas relacionadas |
| `iniciativas_avanca` | ids AR de iniciativas que concretizam a promessa (confirmadas) |
| `iniciativas_contraria` | ids AR de iniciativas que vão contra a promessa (confirmadas) |
| `estado` | `cumprida` · `parcial` · `em_curso` · `nao_iniciada` · `quebrada` · `nao_avaliavel` (vazio = por avaliar) |
| `evidencia` | diploma publicado, votação, dado oficial que sustenta o estado |
| `revisto_por`, `data_revisao` | revisão humana |

## Temas comuns

Todas as promessas, de todos os partidos, são classificadas numa única taxonomia de 20 temas (`data/manual/temas_programas.json`): Impostos e Finanças Públicas · Economia, Empresas e Inovação · Trabalho e Rendimentos · Segurança Social, Pensões e Natalidade · Saúde · Educação · Ciência e Ensino Superior · Habitação · Transportes e Infraestruturas · Ambiente, Clima e Energia · Agricultura, Florestas e Mar · Justiça, Transparência e Corrupção · Segurança, Proteção Civil e Defesa · Migrações · Estado, Administração Pública e Democracia · Território, Regiões e Coesão · Igualdade, Direitos e Inclusão · Cultura, Comunicação e Desporto · Europa e Política Externa · Proteção Animal.

O tema descreve o *objeto* da promessa, não a secção do programa onde aparece — assim, uma medida de habitação escrita no capítulo "Jovens" de um partido fica junto das medidas de habitação dos outros. A página tem um separador **Por tema**: matriz tema × partido e, para cada tema, as promessas de todos os partidos lado a lado.

## Métricas por programa

| Métrica | Definição | Para quem é relevante |
|---|---|---|
| **Mensuráveis** | % de promessas com indicador e meta | todos — qualidade do programa |
| **Com custo** | % de promessas com custo declarado | todos — honestidade orçamental |
| **Natureza** | n.º de promessas de capital / corrente / receita / regulatórias | todos — "a despesa que fica vs. a que desaparece" |
| **Execução** | (cumpridas + ½ parciais) ÷ avaliadas (exclui `nao_avaliavel` e por avaliar) | sobretudo o programa de governo |
| **Iniciativa própria** | % de promessas com ≥ 1 iniciativa que as avança, da autoria do partido (ou do Governo, no programa de governo) | oposição — esforço |
| **Coerência de voto** | nas iniciativas ligadas: % de votos coerentes (a favor do que avança, contra o que contraria) na votação mais decisiva (final global > global > generalidade > deliberação); abstenções à parte | todos |

As correspondências por palavras-chave são **apenas sugestões** para o revisor; só as ligações confirmadas nas colunas `iniciativas_*` entram nas métricas.

## Fluxo de trabalho

1. **Obter os programas** das Legislativas de 18/05/2025, **apenas dos sites oficiais dos partidos** e **apenas dos partidos com assento parlamentar** (o filtro usa os lugares em `data/processed/partidos_l17.json`; na XVII Legislatura são 9 programas: AD, CH, PS, IL, L, CDU, BE, PAN, JPP). `etl/programas/fetch_programas.py` procura no `site` de cada partido ligações para PDF com "programa"; confirma-se o documento certo, preenche-se `url` e volta a correr-se para descarregar e extrair o texto por página (`data/raw/programas/<PROG>.txt`). O hash SHA-256, o n.º de páginas e a data ficam registados na configuração — prova de qual versão do documento foi avaliada.
2. **Extração assistida por IA** — por secção do programa, com o prompt abaixo. Saída diretamente em linhas do CSV.
3. **Revisão humana** de cada promessa extraída (é mesmo verificável? a citação é literal?). Idealmente dois revisores de sensibilidades políticas diferentes.
4. **Ligação a iniciativas**: correr o cálculo, rever as sugestões de cada promessa e confirmar as relevantes.
5. **Avaliação de estado** com evidência; reavaliar trimestralmente e no fecho de cada Orçamento.

```bash
python3 etl/programas/fetch_programas.py      # programas dos sites oficiais (requer rede e pdftotext)
python3 etl/programas/compute_programas.py   # métricas -> data/processed/programas_l17.json
python3 etl/build_programas.py               # gera app/programas.html
python3 etl/programas/test_programas.py      # testes do motor
```

### Importação e validação

A extração (IA) produz JSONL; `etl/programas/importar_extracao.py` valida cada promessa antes de a aceitar:
a citação tem de existir **literalmente** no texto do programa, na página indicada (ignorando espaços, quebras de linha e hifenização);
tema, tipo e natureza têm de ser valores válidos. Duplicados são fundidos e os ids (`AD-001`, …) seguem a ordem das páginas.
O script recusa substituir promessas que já tenham revisão humana.

```bash
python3 etl/programas/importar_extracao.py AD extracao/AD_*.jsonl --verificar   # só valida
python3 etl/programas/importar_extracao.py AD extracao/AD_*.jsonl               # importa
```

### Prompt de extração (rascunho)

```
És um analista neutro. Do excerto do programa eleitoral abaixo, extrai apenas PROMESSAS:
compromissos de fazer algo ou atingir um resultado cuja concretização possa ser verificada
objetivamente. Ignora declarações de valores, diagnósticos e intenções vagas.
Para cada promessa devolve uma linha CSV (separador ;) com:
id;programa;tema;texto;fonte_pagina;tipo;mensuravel;indicador;meta;prazo;custo_meur;natureza;palavras_chave
- texto: citação literal, sem paráfrase
- tipo: acao | resultado
- mensuravel: sim se houver indicador e meta explícitos
- custo_meur: só se o programa o declarar; nunca estimes
- natureza: capital (cria capacidade futura), corrente (repete-se todos os anos), receita (impostos/taxas),
  regulatoria (sem custo direto), indefinida
- palavras_chave: 2–4 termos que apareceriam no título de uma iniciativa legislativa sobre o tema
Não avalies se a promessa é boa ou má.
```

## Salvaguardas

- O mesmo método e o mesmo nível de detalhe para todos os programas; publicar o n.º de promessas extraídas por programa.
- Citação literal e página para cada promessa; evidência para cada estado.
- A Guarita mede o cumprimento, não o mérito das promessas.
- Execução e coerência são métricas diferentes: a oposição raramente consegue *cumprir*, mas pode *propor* e *votar* de acordo com o que prometeu.

## Estado

Recolha feita a 2026-10-05 nos sites oficiais. Os PDFs e o texto extraído ficam em `data/raw/programas/` (não versionado); o URL, a página de origem, o SHA-256, o n.º de páginas e a data ficam em `data/manual/programas_l17.json`.

| Programa | Documento | Páginas | Estado |
|---|---|---:|---|
| AD | Programa Eleitoral AD (PSD/CDS) — psd.pt | 277 | ✅ |
| PS | Programa Eleitoral 2025 "Um novo impulso para Portugal" — ps.pt | 236 | ✅ |
| IL | "Acelerar Portugal" — iniciativaliberal.pt | 139 | ✅ |
| L | Programa integral Legislativas 2025 — partidolivre.pt | 200 | ✅ |
| CDU | Compromisso Eleitoral do PCP — cdu.pt | 106 | ✅ |
| BE | Manifesto Eleitoral "Mudar de vida" — bloco.org | 16 | ✅ + Programa 2024 (programa2024.bloco.org, 275 pp.), declarado mandato para a legislatura |
| PAN | "Alternativa útil para o futuro" — pan.com.pt | 258 | ✅ |
| CH | Programa Eleitoral 2025 — partidochega.pt (cópia obtida manualmente) | 310 | ✅ |
| JPP | — | — | ➖ sem programa para as Legislativas 2025; documentos do site são para as Regionais da Madeira |

Para o CH e o JPP: descarregar o PDF à mão do site oficial para `data/raw/programas/CH.pdf` / `JPP.pdf` e correr `python3 etl/programas/fetch_programas.py CH JPP` (extrai o texto e regista o hash); depois preencher `url` com o endereço de origem.

### Promessas extraídas (2026-10-05)

| Programa | Promessas | Mensuráveis | Notas |
|---|---:|---:|---|
| AD | 752 | 8% | Parte I ("resultados") excluída por ser balanço; 27 medidas de ensino superior reclassificadas de Educação para Ciência e Ensino Superior |
| PS | 945 | 6% | |
| IL | 487 | 5% | Texto extraído pela ordem de leitura (paginação a duas colunas); 4 citações incompletas (pp. 16, 25, 27, 31) |
| L | 1185 | 5% | |
| CDU | 485 | 13% | O Compromisso de 2025 integra e reafirma o programa de 2024 |
| BE | 703 | — | Manifesto 2025 (28) + programa 2024 (675, ids `BE-2024-NNN`), que o manifesto declara "mandato para a próxima legislatura" |
| PAN | 1030 | 7% | |
| CH | 747 | — | Site bloqueia acesso automático: cópia do PDF oficial obtida manualmente (via Google Drive), identificada por SHA-256; texto pela ordem de leitura; ~12 citações parciais por colunas intercaladas |
| JPP | — | — | Sem programa para as Legislativas 2025 encontrado; os documentos no site são para a Assembleia Legislativa da Madeira |

Extração assistida por IA, uma promessa por citação literal validada contra o texto do PDF, na página indicada. **Ainda sem revisão humana**: o estado de execução, as ligações às iniciativas da AR e a coerência de voto estão por avaliar. As contagens dependem do estilo de cada programa (listas de medidas vs. texto corrido) e não devem ser lidas como "mais promessas = melhor programa".

Próximo passo: revisão humana por amostragem, confirmação das ligações sugeridas às iniciativas da AR e avaliação do estado das promessas do programa de governo.
