"""Gera app/contratos.html (Camada 2 — transparência municipal: contratação pública)
embebendo os dados processados no template. Espelha build_app.py.

Pré-requisito: data/processed/contratos_2026.json
(produzido pelo pipeline de contratos — ver etl/contratos/ ou docs/contratos.md)

Uso: python3 etl/build_contratos.py
"""
import datetime
from pathlib import Path

base = Path(__file__).parent.parent
tpl = (base / "app" / "template_contratos.html").read_text(encoding="utf-8")
data = (base / "data" / "processed" / "contratos_2026.json").read_text(encoding="utf-8")

out = (tpl.replace("__DATA__", data)
          .replace("__BUILD_DATE__", datetime.date.today().isoformat()))
dest = base / "app" / "contratos.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB)")
