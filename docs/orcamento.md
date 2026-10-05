# Orçamento — três perguntas

*Versão 0.1 · Outubro 2026*

## Porquê

Enquadramento: Pedro Santa Clara, ["A despesa que não vota"](https://eco.sapo.pt/especiais/a-despesa-que-nao-vota/) (ECO, out/2026). A tese: o Estado português gasta de mais no que desaparece (salários, pensões, subsídios) e de menos no que fica (capital público), não sabe quanto vale, e nenhuma regra o obriga a saber. A despesa que fica "não tem sindicato, não dá entrevistas e não vota" — por isso foi a que se cortou entre 2010 e 2024.

O artigo propõe três perguntas que qualquer cidadão pode fazer ao ministro das Finanças com uma calculadora. A página `app/orcamento.html` responde a cada uma com **uma palavra, um número e uma frase**:

| # | Pergunta | Medida | Resposta possível |
|---|---|---|---|
| 1 | O investimento chega para repor o que se deprecia? | FBCF das AP (P51G) − consumo de capital fixo (P51C), % do PIB | Sim · À justa (±0,25 p.p.) · Não |
| 2 | A despesa corrente cresce mais ou menos do que a economia? | Δ% despesa corrente primária vs Δ% PIB nominal | Menos · Mais |
| 3 | Quanto vale o Estado e quanto deve? | Balanço com ativos valorizados e depreciados | Não sabemos (não é publicado) |

A terceira resposta é, por agora, sempre "não sabemos": a ausência do balanço é ela própria a informação. A página mostra o que se conhece (dívida, ativos financeiros) e a lei que manda publicar o resto (LEO 2015, aplicação plena adiada para o OE2027).

## Separadores

- **Três perguntas** — as respostas, com a observação oficial mais recente quando as séries Eurostat estão carregadas.
- **OE 2027** — o Quadro de Políticas Invariantes (pensões, salários, juros) com a linha que lhe falta: a depreciação do capital público (≈ 2,8% do PIB).
- **Capital público** — investimento vs. depreciação ao longo do tempo; onde se cortou entre 2010 e 2024.
- **Execução** — orçamentado vs. executado; dependência dos fundos europeus; despesa fiscal sem quantificação.
- **Método e fontes** — fórmulas e estado de verificação de cada número.

## Dados e verificação

Duas camadas, com prioridade para a oficial:

1. `data/manual/orcamento_referencias.json` — valores **citados** (artigo), cada um com a fonte primária indicada, o meio (`via`) e `verificado: false`. Na página aparecem com a etiqueta *citado · por verificar*.
2. `data/processed/orcamento_eurostat.json` — séries **oficiais** descarregadas por `etl/orcamento/fetch_eurostat_gov.py` (etiqueta *fonte oficial*):

| Série | Dataset Eurostat | Filtros |
|---|---|---|
| PIB nominal | `nama_10_gdp` | `B1GQ`, `CP_MEUR` |
| Investimento (FBCF) | `nasa_10_nf_tr` | `S13`, `P51G`, `CP_MEUR` |
| Depreciação (CCF) | `nasa_10_nf_tr` | `S13`, `P51C`, `CP_MEUR` |
| Despesa total, formação de capital, ativos não produzidos, transf. de capital, juros | `gov_10a_main` | `S13`, `TE`, `P5`, `NP`, `D9PAY`, `D41PAY`, `MIO_EUR` |
| Dívida bruta | `gov_10dd_edpt1` | `S13`, `GD`, `PC_GDP` |
| Ativos / passivos financeiros | `nasa_10_f_bs` | `S13`, `CO`, `ASS`/`LIAB`, `F`, `PC_GDP` |

Despesa corrente primária = TE − P5 − NP − D9 − D41.

**Estado:** o script de recolha não foi executado no ambiente em que foi escrito (acesso ao Eurostat bloqueado). A página publicada usa, por isso, só os valores citados, com aviso visível. Ao correr o script num ambiente com acesso, confirmar os códigos na tabela de verificação impressa; qualquer série em falta fica listada em "Método e fontes" e a página recorre à referência.

```bash
python3 etl/orcamento/fetch_eurostat_gov.py   # séries oficiais (opcional, requer rede)
python3 etl/build_orcamento.py                # gera app/orcamento.html e data/processed/orcamento.json
```

## Próximos passos

1. Correr a recolha Eurostat e marcar como `verificado: true` as referências confirmadas na fonte primária (QPI no relatório do OE2027; CFP; Tribunal de Contas).
2. Execução orçamental mensal (DGO) para a pergunta 1 em tempo quase real: investimento executado vs. orçamentado no ano corrente.
3. Registo de grandes projetos (regra 3 do artigo): custo, análise custo-benefício publicada (sim/não), custo de manutenção previsto.
4. Registo de benefícios fiscais (regra 5): valor quantificado ou "sem quantificação", data de caducidade.
5. Ligar à página de Programas: natureza (capital/corrente) das promessas de cada partido.

## Neutralidade

As regras são as propostas no artigo e aparecem como critérios verificáveis, não como posição da plataforma. Cada número mostra a fonte e o estado de verificação.
