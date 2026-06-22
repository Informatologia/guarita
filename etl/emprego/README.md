# Pipeline — Trabalho e população (transparência socioeconómica)

Série nacional 2014–2024 da contabilidade do mercado de trabalho (Eurostat). Só Python stdlib.

```bash
python3 etl/emprego/fetch_eurostat.py     # recolhe séries Eurostat -> eurostat_nacional.json
python3 etl/emprego/compute_emprego.py    # calcula contabilidade + NEET -> emprego_nacional_processed.json (+ csv)
# copiar emprego_nacional_processed.json -> data/processed/emprego_nacional.json
python3 etl/build_emprego.py              # gera app/emprego.html (tema da plataforma, sem CDN)
```

Datasets Eurostat: lfsi_emp_a, demo_pjangroup, lfsi_neet_a, edat_lfse_20.
Ver metodologia, resultados e limites em docs/emprego.md.
