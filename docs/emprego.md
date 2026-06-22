# Trabalho e população — quem trabalha, quem está registado, quem fica de fora

*Versão 0.1 · Junho 2026 · Portugal, série 2014–2024*

## Pergunta

Cruzar a população com os inscritos na Segurança Social e nos centros de emprego (IEFP) para ter uma visão mais realista da população que **não trabalha nem está registada** — incluindo desempregados de longa duração fora dos registos e os jovens "nem-nem" (NEET, que não estudam nem trabalham).

## Conclusão em três frases

A população em idade ativa (15–64) que **não trabalha** desceu de **2,67 milhões (2014) para 1,83 milhões (2024)**, e a taxa de emprego subiu de 60,9% para 72,7% — uma melhoria estrutural. Desse universo, a maior fatia não são desempregados (346 mil em 2024) mas **inativos (1,48 milhões)** — estudantes, reformados, quem cuida da família, com doença/incapacidade e desencorajados —, e **é justamente esta a população invisível aos registos administrativos**. Os jovens nem-nem caíram para metade, de 14,6% para 8,7% dos 15–29 (cerca de 145 mil), repartidos entre ~87 mil que procuram emprego e ~58 mil desligados.

## Porque é que "inscritos" engana — e o que medir em vez disso

Quase toda a população tem um número de Segurança Social (NISS), pelo que "inscritos na SS" no sentido literal é quase a população inteira e não diz nada. O que tem significado é quem **efetivamente trabalha e contribui** (trabalhadores com remunerações declaradas) versus quem está **registado como desempregado** no IEFP. Mas mesmo estes dois registos administrativos não somam a população: deixam de fora todos os que não trabalham e também não se inscrevem como desempregados — estudantes, reformados, domésticos, com incapacidade, desencorajados e quem trabalha na economia informal.

Por isso a leitura assenta na **contabilidade do mercado de trabalho** do Inquérito ao Emprego (Eurostat/INE), que mede a realidade independentemente da inscrição:

```
População (15–64) = Empregados + Desempregados + Inativos
                                  └─ Ativos ─┘
"Não trabalham" (15–64) = Desempregados + Inativos
```

Os registos administrativos encaixam assim: a **Segurança Social** aproxima-se dos *Empregados* (quem declara remunerações); o **IEFP** capta uma parte dos *Desempregados* (os que se inscrevem); **ninguém** capta sistematicamente os *Inativos*. A diferença entre o desemprego do inquérito (OIT) e o desemprego registado (IEFP), e entre a população inativa e zero registo, é a medida da "população invisível".

## Resultados (2014 → 2024)

| Indicador | 2014 | 2024 |
|---|---:|---:|
| População total | 10.444.092 | 10.639.726 |
| Em idade ativa (15–64) | 6.825.389 | 6.711.383 |
| Empregados | 4.158.000 | 4.882.000 |
| Desempregados (OIT) | 721.000 | 346.000 |
| Inativos (15–64) | 1.946.389 | 1.483.383 |
| **Não trabalham (15–64)** | **2.667.389** | **1.829.383** |
| Taxa de emprego (15–64) | 60,9% | 72,7% |
| Jovens nem-nem (15–29) | 14,6% (~247 mil) | 8,7% (~145 mil) |

A contabilidade reconcilia ao indivíduo: em 2024, 4.882.000 + 346.000 + 1.483.383 = 6.711.383 = população 15–64.

Leitura: a redução da população que não trabalha veio **mais da queda dos inativos** (–463 mil) e do desemprego (–375 mil) do que do crescimento demográfico (a população 15–64 até encolheu). O envelhecimento explica parte: muitos saíram dos 15–64 para os 65+. Os nem-nem que **procuram** emprego (87 mil) superam os **desligados** (58 mil), o que sugere que a maioria não está perdida do sistema — mas os ~58 mil desligados são o núcleo mais preocupante.

## Fontes (verificáveis)

Eurostat, API de dados abertos, Portugal, anual:

- `lfsi_emp_a` — ativos e empregados (milhares), 15–64 e 15–29.
- `demo_pjangroup` — população por grupo etário (agregação de bandas de 5 anos).
- `lfsi_neet_a` — taxa NEET 15–29.
- `edat_lfse_20` — NEET repartido entre desempregados (procuram) e inativos (desligados).

Empregados e desempregados seguem a definição do Inquérito ao Emprego (OIT), comparável internacionalmente.

## Limites e porque o municipal/administrativo ficou de fora

O âmbito pedido (por concelho, série temporal) não é viável em todos os eixos com dados públicos:

1. **Segurança Social por concelho não existe publicamente.** Em dados.gov.pt há o INE, o IEFP e a SS regional dos Açores, mas não os contribuintes da SS por município. Existe apenas a nível nacional (seg-social.pt / PORDATA). Não foi estimado para não comprometer o rigor.
2. **IEFP por concelho em dados abertos só cobre 2014–2015.** A série atual está no portal do IEFP (Excel mensal por concelho) e na PORDATA (anual por município), sem API — exigem recolha dedicada.
3. **Survey vs administrativo.** O Inquérito ao Emprego (usado aqui) e os registos administrativos medem coisas diferentes; não devem ser somados nem subtraídos diretamente. A economia informal e o trabalho transfronteiriço introduzem desvios adicionais.

## Como estender

Para a camada municipal e o contraste administrativo: (a) recolher os Excel mensais do IEFP por concelho (2016–presente) e a população residente por município do INE (Censos 2021 + estimativas anuais), construindo a taxa de desemprego registado por concelho; (b) obter os contribuintes da SS a nível nacional/distrital (PORDATA/seg-social) para o contraste administrativo vs inquérito; (c) acrescentar o NEET por NUTS II (Eurostat tem regional) para alguma desagregação territorial fiável.

## Caveat

Indicadores de leitura estrutural, não de juízo individual. "Não trabalha" inclui situações legítimas e desejáveis (estudar, reforma). O objetivo é tornar visível a dimensão e a evolução do universo que os registos administrativos não captam, não rotular pessoas.
