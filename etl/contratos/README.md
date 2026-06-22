# Pipeline — Contratação pública (Camada 2)

Pipeline de ingestão e análise dos contratos públicos (Portal BASE/IMPIC, formato OCDS) com cruzamento Portugal 2030. Só Python 3 + `openpyxl` (para os XLSX do PT2030).

## Fontes (dados.gov.pt, domínio público)

- Contratos BASE/IMPIC (OCDS, JSON por ano, atualização quinzenal):
  `https://dados.gov.pt/pt/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026/`
  Descarregar o ZIP do ano pelo URL direto `https://dados.gov.pt/s/resources/.../contratosAAAA.zip`
  (o `/datasets/r/{id}` devolve HTML — usar o URL `/s/resources/...`).
- Portugal 2030 — Lista de Operações e Lista de Entidades (AD&C, XLSX):
  `https://dados.gov.pt/pt/organizations/agencia-para-o-desenvolvimento-e-coesao-ip/`

## Ordem de execução

```bash
# (a partir de uma pasta de trabalho com ex2026/Contratos2026.json e pt2030/*.xlsx)
python3 analise.py        # normaliza contratos, dedup por idcontrato, indicadores de risco -> saida/
python3 cruzamento.py     # cruza fornecedores x PT2030 por NIF + despesa por concelho -> saida/
python3 build_sqlite.py   # carrega tudo em /tmp/democracy.sqlite (copiar p/ raiz do projeto)
python3 build_dashboard.py# dashboard auto-contido (versão Chart.js, standalone)
```

Depois, para a página integrada na plataforma:

```bash
# copiar saida/dashboard_data.json + saida/cruzamento_data.json -> data/processed/contratos_2026.json
python3 etl/build_contratos.py   # gera app/contratos.html (tema da plataforma, sem CDN)
```

## Notas de rigor

- **Deduplicação:** removidos 142 duplicados exatos por `idcontrato` (2026). Valor reconciliado: 8.450.621.151,57 €.
- **NIF não divulgado (`-`):** placeholder na fonte; excluído do cruzamento por NIF; assinalado nos painéis.
- **Indicadores:** são sinais para investigação, não prova de irregularidade.
- **INE per-capita:** a coluna €/habitante em `concelho_contratos` está pronta (nullable); falta ligar a população residente por município (INE Censos 2021). Ver docs/contratos.md.
