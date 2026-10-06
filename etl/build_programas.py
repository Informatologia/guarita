"""Gera app/programas.html (métricas de execução dos programas eleitorais) a partir de
data/processed/programas_l17.json. Espelha build_app.py.

Pré-requisito: python3 etl/programas/compute_programas.py

Uso: python3 etl/build_programas.py
"""
import datetime
from pathlib import Path

base = Path(__file__).parent.parent
tpl = (base / "app" / "template_programas.html").read_text(encoding="utf-8")
data = (base / "data" / "processed" / "programas_l17.json").read_text(encoding="utf-8")
out = (tpl.replace("__DATA__", data)
          .replace("__BUILD_DATE__", datetime.date.today().isoformat()))
dest = base / "app" / "programas.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB)")
