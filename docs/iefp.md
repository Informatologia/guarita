# Desemprego registado (IEFP) — análise dimensional

*Versão 0.2 · Junho 2026 · Dados: microdados out/2015 (por concelho, com escolaridade) + retrato abr/2025 (Estatísticas Mensais)*

## Dados e âmbito

Microdados do IEFP "Desempregados registados por concelho", publicados em dados.gov.pt. Cada registo é uma **contagem cruzada** por região, concelho, escolaridade, categoria (1.º emprego / novo emprego), tempo de inscrição, grupo etário e sexo — o que permite uma análise multidimensional rica.

Limite importante de cobertura: a série aberta vai de **fev/2014 a out/2015**; out/2015 é o mês mais recente. Cobre o **continente** (5 regiões; sem Açores/Madeira, que têm serviços próprios). É um retrato do período de **recuperação pós-crise** — útil para a estrutura, não para o nível atual. Valores correntes exigem o portal do IEFP (Excel mensais).

Definição: "desemprego registado" = pedidos de emprego no fim do mês, categorias *1.º emprego* + *novo emprego*. **Não é** o desemprego do Inquérito ao Emprego (OIT) usado em [emprego.md](emprego.md) — são conceitos diferentes e não comparáveis diretamente.

## O que os dados mostram (out/2015)

**Total: 508.850 inscritos** (continente), em queda de 664.713 (fev/2014) — menos 23% em 20 meses.

**Escolaridade — o eixo mais revelador.** 61% tinham no máximo o 3.º ciclo e apenas 14% o ensino superior. E o tempo de inscrição agrava-se de forma monótona à medida que a escolaridade desce:

| Escolaridade | Inscritos | % do total | % há ≥12 meses |
|---|---:|---:|---:|
| < 1.º ciclo | 29.307 | 5,8% | 67,5% |
| 1.º ciclo | 103.835 | 20,4% | 63,8% |
| 2.º ciclo | 78.217 | 15,4% | 50,2% |
| 3.º ciclo | 99.315 | 19,5% | 44,9% |
| Secundário | 125.614 | 24,7% | 39,6% |
| Superior | 72.562 | 14,3% | 37,5% |

A escolaridade é o melhor "amortecedor" contra o desemprego de longa duração: quem tem menos do que o 1.º ciclo tem quase o dobro da probabilidade de estar cronicamente desempregado face a quem tem superior.

**Longa duração.** 48,5% estavam inscritos há 12 meses ou mais — quase metade. É o indicador mais próximo da "situação económica difícil": desemprego prolongado, com erosão de competências e de proteção social.

**Idade e situação.** A maioria está na meia-idade (35-54 anos: 44,9%), seguida dos 55+ (22,8%). Os jovens <25 são só 13% — mas entre eles **60% procuram o 1.º emprego** (nunca trabalharam), contra 1,9% nos 35-54. No total, 88,4% já tinham trabalhado antes ("novo emprego") e 11,6% procuravam o primeiro.

**Sexo.** Ligeiro predomínio feminino: 53,1% mulheres, 46,9% homens.

**Território (por distrito).** A análise territorial é feita por **distrito** (18) e não por concelho — com dados de 2015, a granularidade municipal acrescenta ruído de pequena área sem relevância atual, enquanto o distrito capta padrões estruturais mais estáveis. O código de concelho do IEFP embute o código de distrito, o que permite a agregação direta. **Porto** concentra um quarto dos inscritos (130.458; 25,6%) e tem a maior cronicidade (55,5% de longa duração); **Lisboa** segue-se (98.461; 19,3%). Dois padrões geográficos: a **longa duração** é mais alta no Norte e interior (Porto 55,5%, Castelo Branco 52,1%, Vila Real 51,9%) e mais baixa no litoral sul (Faro 37,4%, Santarém 39,4%); e o **ensino superior** entre os desempregados é muito desigual — alto em **Coimbra (21,2%)** e Lisboa (16,2%), cidades universitárias, e baixo em distritos do interior (Beja e Portalegre, 9,9%), onde domina a baixa escolaridade (Portalegre 66,6% até ao 3.º ciclo).

## Variação anual 2004–2025 (média anual, PORDATA)

Para a série longa contínua usei a PORDATA (desempregados inscritos, média anual), que evita o problema dos PDFs mensais avulsos. Total (Portugal, milhares):

| Ano | Total (mil) | % longa duração | % superior | % baixa escolaridade |
|---:|---:|---:|---:|---:|
| 2008 | 394,5 | 39,1% | 9,8% | 73,0% |
| 2013 (pico) | 707,8 | 45,0% | 13,4% | 63,1% |
| 2019 | 314,3 | — | — | — |
| 2020 | 384,9 | 36,1% | 13,7% | 55,3% |
| 2022 | 305,0 | 46,4% | 13,8% | 55,6% |
| 2024 | 318,7 | 36,9% | 12,6% | 51,4% |
| 2025* | 309,9 | 38,1% | 12,5% | 50,2% |

*2025 provisório (média do ano ainda incompleto). Total e duração = Portugal; escolaridade = Continente.

Leitura da série: o desemprego registado atingiu o pico em **2013 (707,8 mil)**, no auge da crise da dívida, recuou até mínimos em 2019, teve o choque da pandemia em 2020-21 e estabilizou desde 2022 em torno dos **300-320 mil**. Duas tendências estruturais ao longo de quinze anos: a **escolarização do desemprego** — o peso de quem tem no máximo o ensino básico caiu de **73% (2008) para 50% (2025)** e o do ensino superior subiu de 9,8% para ~13% (reflexo da subida geral da escolaridade da população) — e uma **longa duração persistente**, que oscila com os ciclos mas raramente baixa dos ~36%.

## Atualização: abril de 2025 (Estatísticas Mensais)

As edições mensais atuais do IEFP (PDF) permitem atualizar o retrato, com uma limitação: **a escolaridade deixou de ser publicada** — esse detalhe só existe nos microdados de 2014-2015. Os valores foram extraídos diretamente dos quadros do PDF (Q1 total e 1.º/novo emprego; Q3 sexo; Q6 tempo de inscrição × grupo etário) e reconciliam ao indivíduo.

Retrato de **abril de 2025**: 313.623 desempregados registados a nível nacional (302.748 no continente). Comparando com out/2015 (continente):

| Indicador (continente) | out/2015 | abr/2025 |
|---|---:|---:|
| Total | 508.850 | 302.748 |
| % longa duração (≥1 ano) | 48,5% | 38,2% |
| % com 55 anos e + | 22,8% | 27,9% |
| % com < 25 anos | 13,0% | 10,7% |
| % mulheres | 53,1% | 55,7% |
| % procura 1.º emprego | 11,6% | 9,5% |

(Nota de cautela: out/2015 vs abr/2025 são meses diferentes — há sazonalidade; as variações estruturais, porém, são robustas.)

Em dez anos o desemprego registado **caiu ~40%**, mas o universo que resta **envelheceu** (mais 55+), **feminizou-se** e tem **menos peso de jovens**. A longa duração desceu mas continua em quase 4 de cada 10 — e o perfil de maior risco (mais velho, longa duração) ganhou peso relativo. É coerente com a leitura de [emprego.md](emprego.md): à medida que o mercado recupera, quem fica nos registos é cada vez mais o núcleo estrutural mais difícil de recolocar.

## Leitura

Três perfis de risco sobrepõem-se: **baixa escolaridade**, **idade mais avançada** e **longa duração** — e reforçam-se mutuamente. O grupo mais vulnerável não são os jovens (que, apesar de procurarem o 1.º emprego, rodam mais depressa), mas os **adultos de meia-idade com baixa escolaridade e inscrição prolongada**, sobretudo no Norte. É também este o perfil que mais facilmente escorrega para fora dos registos (desistência da inscrição), ligando-se à "população invisível" de [emprego.md](emprego.md).

## Verificação e dados

Reconciliação: a soma por escolaridade, por idade e por distrito coincide com o total (508.850). Tabelas na base `democracy_contratos_2026.sqlite`: `iefp_distrito_2015` (18 distritos), `iefp_dimensao_2015` (todas as dimensões), `iefp_serie_anual` (2004-2025) e `iefp_atual_2025`. Pipeline em `etl/emprego/analise_iefp.py`; vista integrada em `app/iefp.html` (`etl/build_iefp.py`).

## Limites

Dados de 2015 (não atuais). "Situação económica" não é uma variável direta — é aproximada por escolaridade, longa duração e idade. O tipo de emprego anterior detalhado (profissão/setor) não consta deste ficheiro; existe noutras séries do IEFP. Para atualizar: recolher os Excel mensais por concelho do portal do IEFP (2016–presente) e aplicar o mesmo pipeline.
