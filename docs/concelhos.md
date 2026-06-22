# Camada 2 — Piloto municipal: Cascais e Lisboa

*Versão 0.1 · Junho 2026*

## Porquê estes dois

Lisboa é o maior município do país e tem a publicação institucional mais rica (Boletim Municipal pesquisável); Cascais é dos municípios com maior maturidade em dados abertos ([data.cascais.pt](https://data.cascais.pt/) e página na [dados.gov.pt](https://dados.gov.pt/en/organizations/camara-municipal-de-cascais/)). Juntos cobrem dois perfis de publicação diferentes — o que obriga o pipeline a ser generalizável desde o início.

## Fontes oficiais identificadas

### Lisboa

| Órgão | Fonte | Formato |
|---|---|---|
| Câmara Municipal | [Reuniões de Câmara](https://www.lisboa.pt/municipio/camara-municipal/reunioes-de-camara) — ordens de trabalho, propostas e actas | HTML + PDF |
| Câmara Municipal | [Boletim Municipal](https://bmpesquisa.cm-lisboa.pt) — publicação obrigatória das deliberações com eficácia externa; arquivo pesquisável | PDF (pesquisável) |
| Assembleia Municipal | [am-lisboa.pt — Propostas](https://www.am-lisboa.pt/301000/1/index.htm) — propostas com resultado de votação por força política | HTML |

Nota: a AM de Lisboa publica as votações de forma relativamente estruturada (proposta, partido, sentido), o que a torna o melhor ponto de partida para a primeira extracção.

### Cascais

| Órgão | Fonte | Formato |
|---|---|---|
| Câmara Municipal | [Reuniões da Câmara](https://www.cascais.pt/reunioes/camara/2025) — agendas e minutas de actas por ano | HTML + PDF |
| Câmara Municipal | [Boletim Municipal](https://www.cascais.pt/boletim-municipal) — deliberações das reuniões ordinárias | PDF mensal |
| Assembleia Municipal | [Reuniões da Assembleia](https://www.cascais.pt/reunioes/assembleia/2025) | HTML + PDF |
| Dados abertos | [data.cascais.pt](https://data.cascais.pt/) | vários (sem deliberações estruturadas, à data) |

## Pipeline de extracção

```
1. Scraper por município (listas de reuniões → PDFs/HTML das actas e boletins)
2. Extracção de texto (pdfminer/OCR quando digitalizado)
3. LLM com schema fixo → registos estruturados:
   {reuniao, data, orgao, ponto, proposta, proponente(s),
    resultado, votacao: {força política → sentido}, tema}
4. Validação: regras (somas, partidos válidos no mandato) + revisão humana
   por amostragem (UI de revisão) antes de publicar
5. Carregamento na mesma base de dados da camada 1 → mesmo dashboard
```

Diferença favorável face à AR: as actas municipais registam normalmente o sentido de voto **por vereador/membro nominalmente**, o que permite mais granularidade do que o voto por grupo parlamentar.

Composições 2025–2029 (para validação dos registos extraídos): confirmar no momento da implementação com os mapas oficiais da CNE/DGAL — o pipeline deve carregar a lista de eleitos por órgão e mandato antes de validar votações.

## MVP do piloto (8–10 semanas)

1. Scraper + extracção das actas de câmara de **2025–2026** dos dois municípios.
2. Painel idêntico ao parlamentar: deliberações, sentido de voto por força política, temas, taxa de aprovação do executivo vs. oposição.
3. Métrica de qualidade: % de registos validados sem correcção; alvo ≥ 95% antes de abrir ao público.
4. Relatório de lições: custo por acta, erros típicos do LLM, gaps de publicação de cada município.

## Riscos específicos

PDFs digitalizados antigos (OCR caro e falível — limitar o piloto a 2024+); mudança de layout dos sites (scrapers frágeis — monitorizar com testes); actas aprovadas com semanas de atraso (mostrar sempre a data da fonte); direitos: actas e boletins são documentos públicos — citar sempre a fonte e ligar ao original.
