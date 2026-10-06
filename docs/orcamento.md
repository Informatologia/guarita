# Orçamento — três perguntas

*Versão 0.1 · Outubro 2026*

## Porquê

Três perguntas simples sobre as contas públicas, respondidas **só com estatísticas oficiais**:

| # | Pergunta | Medida oficial (SEC 2010) |
|---|---|---|
| 1 | O investimento público cobre a depreciação do capital público? | FBCF das AP (P51G) − consumo de capital fixo (P51C), % do PIB |
| 2 | A despesa corrente primária cresce mais ou menos do que a economia? | Δ% despesa corrente primária (TE − P5 − NP − D9 − D41) vs Δ% PIB nominal |
| 3 | Quanto vale o Estado e quanto deve? | Ativos fixos líquidos (N11N) + ativos financeiros − passivos financeiros; dívida bruta |

As respostas comparam valores; não aplicam limiares nem regras próprias. O tema foi sugerido pelo artigo ["A despesa que não vota"](https://eco.sapo.pt/especiais/a-despesa-que-nao-vota/) (Pedro Santa Clara, ECO), que fica como **leitura de enquadramento**: nenhum número nem regra do artigo é usado. Exemplo de porquê: o artigo diz que repor o capital exigia "perto de 3,5% do PIB" em 2016; o consumo de capital fixo oficial das AP nesse ano foi 2,75%.

### Regra de dados da Guarita

Só se publicam números de documentos e estatísticas oficiais, descarregados pelo pipeline e verificáveis. Opiniões e artigos de imprensa podem inspirar perguntas, nunca fornecer dados. Documentos oficiais ainda não carregados aparecem como pendentes, sem números.

## Separadores

- **Três perguntas** — resposta, número e fonte de cada pergunta (último ano disponível).
- **Investimento e depreciação** — série 1995–presente e tabela do investimento líquido.
- **Despesa corrente** — crescimento anual da despesa corrente primária vs. PIB nominal.
- **Ativos e dívida** — ativos fixos, ativos financeiros, passivos e dívida, % do PIB.
- **Método e fontes** — definições, datasets, documentos pendentes e leitura de enquadramento.

## Dados

`etl/orcamento/fetch_eurostat_gov.py` → `data/processed/orcamento_eurostat.json`:

| Série | Dataset Eurostat | Filtros |
|---|---|---|
| PIB nominal | `nama_10_gdp` | `B1GQ`, `CP_MEUR` |
| Investimento (FBCF), depreciação (CCF) | `gov_10a_main` | `S13`, `P51G` / `P51C`, `MIO_EUR` |
| Componentes da despesa | `gov_10a_main` | `S13`, `TE`, `P5`, `NP`, `D9PAY`, `D41PAY`, `MIO_EUR` |
| Dívida bruta | `gov_10dd_edpt1` | `S13`, `GD`, `PC_GDP` |
| Ativos / passivos financeiros | `nasa_10_f_bs` | `S13`, `CO`, `ASS`/`LIAB`, `F`, `PC_GDP` |
| Ativos fixos líquidos | `nama_10_nfa_bs` | `S13`, `N11N`, `CP_MEUR` (terrenos não publicados para PT) |

`data/manual/orcamento_fontes.json` lista as leituras de enquadramento e os documentos oficiais pendentes.

```bash
python3 etl/orcamento/fetch_eurostat_gov.py
python3 etl/build_orcamento.py
```

## Próximos passos

1. Carregar o Quadro de Políticas Invariantes e o Relatório do OE2027 (Ministério das Finanças) para a despesa já comprometida em 2027.
2. Execução do investimento (orçamentado vs. executado) a partir dos relatórios da DGO / CFP.
3. Parecer do Tribunal de Contas sobre a Conta Geral do Estado (reservas, despesa fiscal).
4. Ligar à página de Programas: natureza (capital/corrente) das promessas de cada partido.

## Neutralidade

A página descreve, não julga: as respostas são comparações de valores oficiais, apresentadas sem cores de "bom/mau". Cada número indica o dataset de origem.
